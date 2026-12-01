import json
import sqlite3
import pandas as pd
from typing import Dict, Any, List
from backend.agents import ModelsOR
from backend.agents.openrouter_client import OpenRouterClient
from backend.services.feature_builder import MatchFeatureBuilder
from backend.services.build_database import normalize_team_name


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
        sportmonks_team_ids: List [ str ]
    ) -> Dict [ str, Any ]:
        # 1. Fetch API bundle (Live Score API + cached Sportmonks enrichment)
        api_bundle: Dict [ str, Any ] = self.hybrid_repository.get_round_analysis_bundle (
            livescore_comp_id = livescore_comp_id,
            sportmonks_season_id = sportmonks_season_id,
            round_number = round_number,
            sportmonks_team_ids = sportmonks_team_ids
        )

        # 2. Load historical matches from SQLite to compute form, home/away split, and H2H
        historical_df: pd.DataFrame = self._load_historical_matches_df ( )
        fixtures_data_node: Dict [ str, Any ] = api_bundle.get ( "fixtures", { } ).get ( "data", { } )
        raw_fixtures: List [ Dict [ str, Any ] ] = (
            fixtures_data_node.get ( "fixtures" )
            or fixtures_data_node.get ( "match" )
            or [ ]
        )

        prepared_matches: List [ Dict [ str, Any ] ] = [ ]

        for fixture in raw_fixtures:
            home_team: str = normalize_team_name ( fixture.get ( "home_name", "" ) )
            away_team: str = normalize_team_name ( fixture.get ( "away_name", "" ) )
            match_date: str = str ( fixture.get ( "date", "" ) )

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

            # Track missing optional enrichment fields explicitly instead of fabricating values
            missing_fields: List [ str ] = [ ]
            if not api_bundle.get ( "team_profiles" ):
                missing_fields.extend ( [ "xg_avg", "possession_avg", "shots_on_target_avg", "sidelined_count" ] )

            prepared_matches.append ( {
                "fixture_id": str ( fixture.get ( "id", f"{match_date}_{home_team}_{away_team}" ) ),
                "date": match_date,
                "round": str ( fixture.get ( "round", round_number ) ),
                "home_team": home_team,
                "away_team": away_team,
                "venue_name": fixture.get ( "location", "No disponible" ),
                "features": feature_vector,
                "missing_fields": missing_fields
            } )

        # 3. Ask DataAgent LLM to validate schema completeness and flag data caveats
        audit_payload: str = json.dumps ( {
            "league": "Liga MX",
            "round": round_number,
            "matches_count": len ( prepared_matches ),
            "matches": prepared_matches
        }, ensure_ascii = False )

        llm_audit_raw: str = self.llm_client.invoke (
            system_prompt = self.system_prompt,
            user_payload = audit_payload,
            enforce_json = True
        )

        return {
            "round": round_number,
            "matches": prepared_matches,
            "data_quality_audit": json.loads ( llm_audit_raw )
        }