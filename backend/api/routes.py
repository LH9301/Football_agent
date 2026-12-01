import os
import sqlite3
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query
from backend.services.livescore_client import LiveScoreClient
from backend.services.sportmonks_client import SportmonksClient
from backend.repositories.sqlite_cache_store import SQLiteCacheStore
from backend.repositories.hybrid_match_repository import HybridMatchRepository
from backend.models.logistic_regression_predictor import LogisticRegressionPredictor
from backend.agents.data_agent import DataAgent
from backend.agents.analysis_agent import AnalysisAgent
from backend.agents.explanation_agent import ExplanationAgent
from backend.agents.orchestrator import OrchestratorAgent

router = APIRouter ( prefix = "/api/v1", tags = [ "Liga MX Predictions" ] )

SQLITE_DB_PATH: str = os.getenv ( "SQLITE_DB_PATH", "database/liga_mx.db" )


def build_orchestrator ( ) -> OrchestratorAgent:
    # Assemble dependencies via dependency injection
    livescore_client = LiveScoreClient ( )
    sportmonks_client = SportmonksClient ( max_calls_budget = 180 )
    cache_store = SQLiteCacheStore ( sqlite_db_path = SQLITE_DB_PATH )
    hybrid_repo = HybridMatchRepository (
        livescore_client = livescore_client,
        sportmonks_client = sportmonks_client,
        cache_store = cache_store
    )

    predictor = LogisticRegressionPredictor (
        artifact_path = "backend/models/artifacts/multinomial_logreg_v1.joblib"
    )
    data_agent = DataAgent (
        hybrid_repository = hybrid_repo,
        sqlite_db_path = SQLITE_DB_PATH
    )
    analysis_agent = AnalysisAgent ( statistical_predictor = predictor )
    explanation_agent = ExplanationAgent ( )

    return OrchestratorAgent (
        data_agent = data_agent,
        analysis_agent = analysis_agent,
        explanation_agent = explanation_agent,
        sqlite_db_path = SQLITE_DB_PATH
    )


@router.get ( "/health" )
def health_check ( ) -> Dict [ str, str ]:
    return { "status": "ok", "league": "Liga MX" }


@router.get ( "/teams" )
def list_liga_mx_teams ( ) -> Dict [ str, Any ]:
    # Return distinct normalized teams stored in the historical SQLite database
    if not os.path.exists ( SQLITE_DB_PATH ):
        raise HTTPException ( status_code = 404, detail = "Historical SQLite database not initialized." )

    connection = sqlite3.connect ( SQLITE_DB_PATH )
    cursor = connection.cursor ( )
    cursor.execute ( "SELECT DISTINCT home_team FROM matches ORDER BY home_team ASC" )
    teams: List [ str ] = [ row [ 0 ] for row in cursor.fetchall ( ) ]
    connection.close ( )

    return { "league": "Liga MX", "teams": teams }


@router.get ( "/rounds/{round_number}/predictions" )
def get_round_predictions (
    round_number: str,
    team_ids: Optional [ str ] = Query ( default = "", description = "Comma-separated Sportmonks team IDs" ),
    date: Optional [ str ] = Query ( default = None, description = "Optional match date YYYY-MM-DD" )
) -> Dict [ str, Any ]:
    livescore_comp_id: str = os.getenv ( "LIGA_MX_LIVESCORE_ID", "" )
    sportmonks_season_id: str = os.getenv ( "LIGA_MX_SPORTMONKS_SEASON_ID", "" )
    parsed_team_ids: List [ str ] = [ t.strip ( ) for t in team_ids.split ( "," ) if t.strip ( ) ]

    try:
        orchestrator: OrchestratorAgent = build_orchestrator ( )
        result_bundle: Dict [ str, Any ] = orchestrator.run_round_pipeline (
            livescore_comp_id = livescore_comp_id,
            sportmonks_season_id = sportmonks_season_id,
            round_number = round_number,
            sportmonks_team_ids = parsed_team_ids,
            match_date = date
        )
        return result_bundle

    except Exception as pipeline_error:
        raise HTTPException ( status_code = 500, detail = str ( pipeline_error ) ) from pipeline_error


@router.get ( "/predictions/history" )
def get_persisted_predictions ( limit: int = 20 ) -> Dict [ str, Any ]:
    # Retrieve previously generated predictions stored in SQLite
    if not os.path.exists ( SQLITE_DB_PATH ):
        return { "predictions": [ ] }

    connection = sqlite3.connect ( SQLITE_DB_PATH )
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor ( )
    cursor.execute (
        """
        SELECT prediction_id, fixture_id, home_team, away_team,
               prob_home_win, prob_draw, prob_away_win,
               confidence_level, model_version, llm_explanation, generated_at
        FROM prediction_logs
        ORDER BY prediction_id DESC
        LIMIT ?
        """,
        ( limit, )
    )
    rows = [ dict ( r ) for r in cursor.fetchall ( ) ]
    connection.close ( )

    return { "predictions": rows }