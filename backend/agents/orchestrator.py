import json
import sqlite3
from typing import Dict, Any, List
from backend.agents import ModelsOR
from backend.agents.openrouter_client import OpenRouterClient
from backend.agents.data_agent import DataAgent
from backend.agents.analysis_agent import AnalysisAgent
from backend.agents.explanation_agent import ExplanationAgent


class OrchestratorAgent:
    """Coordinates DataAgent, AnalysisAgent, and ExplanationAgent, and logs predictions."""

    def __init__ (
        self,
        data_agent: DataAgent,
        analysis_agent: AnalysisAgent,
        explanation_agent: ExplanationAgent,
        sqlite_db_path: str = "database/liga_mx.db",
        prompt_path: str = "backend/prompts/orchestrator_prompt.txt",
        model_version: str = "multinomial_logreg_v1"
    ) -> None:
        self.data_agent: DataAgent = data_agent
        self.analysis_agent: AnalysisAgent = analysis_agent
        self.explanation_agent: ExplanationAgent = explanation_agent
        self.sqlite_db_path: str = sqlite_db_path
        self.model_version: str = model_version
        self.llm_client: OpenRouterClient = OpenRouterClient (
            model_url = ModelsOR.NEMOTRON_3_ULTRA [ "url" ],
            temperature = 0.1
        )
        self.system_prompt: str = OpenRouterClient.load_prompt_file ( prompt_path )

    def _persist_prediction_log ( self, match_output: Dict [ str, Any ] ) -> None:
        connection = sqlite3.connect ( self.sqlite_db_path )
        cursor = connection.cursor ( )
        insert_sql: str = """
            INSERT INTO prediction_logs (
                fixture_id, home_team, away_team,
                prob_home_win, prob_draw, prob_away_win,
                confidence_level, model_version, llm_explanation
            ) VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ? )
        """
        cursor.execute ( insert_sql, (
            match_output [ "fixture_id" ],
            match_output [ "home_team" ],
            match_output [ "away_team" ],
            match_output [ "prob_home_win" ],
            match_output [ "prob_draw" ],
            match_output [ "prob_away_win" ],
            match_output [ "confidence_level" ],
            self.model_version,
            match_output [ "explanation" ]
        ) )
        connection.commit ( )
        connection.close ( )

    def run_round_pipeline (
        self,
        livescore_comp_id: str,
        sportmonks_season_id: str,
        round_number: str,
        sportmonks_team_ids: List [ str ],
        match_date: Optional [ str ] = None
    ) -> Dict [ str, Any ]:
        # Step 1: Data ingestion, feature engineering, and missing-data audit
        prepared_bundle: Dict [ str, Any ] = self.data_agent.prepare_round_dataset (
            livescore_comp_id = livescore_comp_id,
            sportmonks_season_id = sportmonks_season_id,
            round_number = round_number,
            sportmonks_team_ids = sportmonks_team_ids,
            match_date = match_date
        )

        # Step 2: Statistical probability calculation (Logistic Regression) and driver extraction
        analyzed_matches: List [ Dict [ str, Any ] ] = self.analysis_agent.analyze_round_matches (
            prepared_matches = prepared_bundle [ "matches" ]
        )

        # Step 3: Natural-language explanation generation and SQLite persistence
        final_predictions: List [ Dict [ str, Any ] ] = [ ]
        for item in analyzed_matches:
            explanation: str = self.explanation_agent.generate_match_explanation ( item )
            record: Dict [ str, Any ] = {
                "fixture_id": item [ "fixture_id" ],
                "date": item [ "date" ],
                "round": item [ "round" ],
                "home_team": item [ "home_team" ],
                "away_team": item [ "away_team" ],
                "venue_name": item [ "venue_name" ],
                "prob_home_win": item [ "prob_home_win" ],
                "prob_draw": item [ "prob_draw" ],
                "prob_away_win": item [ "prob_away_win" ],
                "confidence_level": item [ "confidence_level" ],
                "explanation": explanation,
                "missing_fields": item [ "missing_fields" ]
            }
            self._persist_prediction_log ( record )
            final_predictions.append ( record )

        return {
            "league": "Liga MX",
            "round": round_number,
            "data_quality_audit": prepared_bundle [ "data_quality_audit" ],
            "predictions": final_predictions
        }