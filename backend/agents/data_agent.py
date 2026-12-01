import json
import sqlite3
import pandas as pd
from typing import Dict, Any, List, Optional
from backend.agents import ModelsOR
from backend.agents.openrouter_client import OpenRouterClient
from backend.services.feature_builder import MatchFeatureBuilder
from backend.services.build_database import normalize_team_name


def extract_fixture_team_name ( fixture: Dict [ str, Any ], side: str ) -> str:
    candidates: List [ Any ] = [
        fixture.get ( f"{side}_name" ),
        fixture.get ( f"{side}_team" ),
        fixture.get ( side ),
        fixture.get ( "teams", { } ).get ( side ) if isinstance ( fixture.get ( "teams" ), dict ) else None
    ]

    for candidate in candidates:
        if isinstance ( candidate, dict ):
            nested_name = candidate.get ( "name" ) or candidate.get ( "team_name" )
            if nested_name and str ( nested_name ).strip ( ):
                return normalize_team_name ( str ( nested_name ).strip ( ) )
        elif isinstance ( candidate, str ) and candidate.strip ( ):
            return normalize_team_name ( candidate.strip ( ) )

    return "Unknown"


class DataAgent:
    """Retrieves fixtures, computes leakage-free historical features, and audits missing fields."""

    def __init__ (
        self,
        hybrid_repository: Any,
        sqlite_db_path: str = "database/liga_mx.db",
        prompt_path: str = "backend/prompts/data_agent_prompt.txt"
    ) -> None:
        self.hybrid_repository = hybrid_repository
        self.sqlite_db_path: str = sqlite_db_path
        self.feature_builder: MatchFeatureBuilder = MatchFeatureBuilder ( form_window = 5, h2h_window = 5 )
        self.llm_client: OpenRouterClient = OpenRouterClient (
            model_url = ModelsOR.NEMOTRON_3_5_LIGHTNING [ "url" ],
            temperature = 0.1
        )
        self.system_prompt: str = OpenRouterClient.load_prompt_file ( prompt_path )

    def _load_historical_matches_df ( self ) -> pd.DataFrame:
        connection = sqlite3.connect ( self.sqlite_db_path )
        query: str = "SELECT * FROM matches ORDER BY date ASC"
        df: pd.DataFrame = pd.read_sql_query ( query, connection )
        connection.close ( )
        return df

    def prepare_round_dataset (
        self,
        livescore_comp_id: str,
        sportmonks_season_id: str,
        round_number: str,
        sportmonks_team_ids: List [ str ],
        match_date: Optional [ str ] = None
    ) -> Dict [ str, Any ]:
        api_bundle: Dict [ str, Any ] = self.hybrid_repository.get_round_analysis_bundle (
            livescore_comp_id = livescore_comp_id,
            sportmonks_season_id = sportmonks_season_id,
            round_number = round_number,
            sportmonks_team_ids = sportmonks_team_ids,
            match_date = match_date
        )

        historical_df: pd.DataFrame = self._load_historical_matches_df ( )
        fixtures_data_node: Dict [ str, Any ] = api_bundle.get ( "fixtures", { } ).get ( "data", { } )
        raw_fixtures: List [ Dict [ str, Any ] ] = (
            fixtures_data_node.get ( "fixtures" )
            or fixtures_data_node.get ( "match" )
            or [ ]
        )

        prepared_matches: List [ Dict [ str, Any ] ] = [ ]

        for fixture in raw_fixtures:
            home_team: str = extract_fixture_team_name ( fixture, "home" )
            away_team: str = extract_fixture_team_name ( fixture, "away" )
            home_node: Any = fixture.get ( "home" )

            fixture_date: str = str ( fixture.get ( "date" ) or "" )
            fixture_round: str = str ( fixture.get ( "round" ) or round_number )
            venue_name: str = str (
                fixture.get ( "location" )
                or fixture.get ( "venue_name" )
                or ( home_node.get ( "stadium" ) if isinstance ( home_node, dict ) else None )
                or "No disponible"
            )

            home_snapshot: Dict [ str, float ] = self.feature_builder._compute_team_snapshot (
                past_matches = historical_df,
                team_name = home_team,
                is_home_context = True
            )
            away_snapshot: Dict [ str, float ] = self.feature_builder._compute_team_snapshot (
                past_matches = historical_df,
                team_name = away_team,
                is_home_context = False
            )
            h2h_snapshot: Dict [ str, float ] = self.feature_builder._compute_h2h_snapshot (
                past_matches = historical_df,
                home_team = home_team,
                away_team = away_team
            )

            feature_vector: Dict [ str, float ] = { }
            for k, v in home_snapshot.items ( ):
                feature_vector [ f"home_{k}" ] = v
            for k, v in away_snapshot.items ( ):
                feature_vector [ f"away_{k}" ] = v
            feature_vector.update ( h2h_snapshot )

            missing_fields: List [ str ] = [ ]
            if not api_bundle.get ( "team_profiles" ):
                missing_fields.extend ( [ "xg_avg", "possession_avg", "shots_on_target_avg", "sidelined_count" ] )

            prepared_matches.append ( {
                "fixture_id": str ( fixture.get ( "id", f"{fixture_date}_{home_team}_{away_team}" ) ),
                "date": fixture_date,
                "round": fixture_round,
                "home_team": home_team,
                "away_team": away_team,
                "venue_name": venue_name,
                "features": feature_vector,
                "missing_fields": missing_fields
            } )

        if not prepared_matches:
            return {
                "round": round_number,
                "matches": [ ],
                "data_quality_audit": {
                    "status": "no_fixtures_published",
                    "requested_date": match_date,
                    "caveat": "Live Score API has no published fixtures for the requested date yet."
                }
            }

        audit_payload: str = json.dumps ( {
            "league": "Liga MX",
            "round": round_number,
            "matches_count": len ( prepared_matches ),
            "matches": prepared_matches
        }, ensure_ascii = False )

        try:
            llm_audit_raw: str = self.llm_client.invoke (
                system_prompt = self.system_prompt,
                user_payload = audit_payload,
                enforce_json = True
            )
            data_quality_audit: Dict [ str, Any ] = json.loads ( llm_audit_raw )
        except Exception as llm_error:
            data_quality_audit = {
                "status": "degraded_fallback",
                "matches_audited": len ( prepared_matches ),
                "caveat": f"LLM audit skipped due to API limit: {llm_error}"
            }

        return {
            "round": round_number,
            "matches": prepared_matches,
            "data_quality_audit": data_quality_audit
        }