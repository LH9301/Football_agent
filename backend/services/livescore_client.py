import os
import requests
from typing import Dict, Any, Optional


class LiveScoreClient:
    """HTTP GET client for Live Score API endpoints (Fixtures, History, Standings, Livescores)."""

    def __init__ ( self ) -> None:
        self.api_key: Optional [ str ] = os.getenv ( "LIVESCORE_API_KEY" )
        self.api_secret: Optional [ str ] = os.getenv ( "LIVESCORE_API_SECRET" )
        self.base_url: str = os.getenv ( "LIVESCORE_BASE_URL", "https://live-score-api.com/football-api" )

        if not self.api_key or not self.api_secret:
            raise ValueError ( "Missing LIVESCORE_API_KEY or LIVESCORE_API_SECRET in environment variables." )

    def _execute_get ( self, endpoint_path: str, extra_params: Optional [ Dict [ str, Any ] ] = None ) -> Dict [ str, Any ]:
        # Build query parameters with required authentication credentials
        query_params: Dict [ str, Any ] = {
            "key": self.api_key,
            "secret": self.api_secret
        }
        if extra_params:
            query_params.update ( extra_params )

        request_url: str = f"{self.base_url.rstrip ( '/' )}/{endpoint_path.lstrip ( '/' )}"

        try:
            # Live Score API strictly supports HTTP GET requests
            response = requests.get ( request_url, params = query_params, timeout = 15 )
            response.raise_for_status ( )
            payload: Dict [ str, Any ] = response.json ( )

            if not payload.get ( "success", True ):
                error_detail = payload.get ( "error", "Unknown Live Score API error" )
                raise RuntimeError ( f"Live Score API returned error: {error_detail}" )

            return payload

        except requests.exceptions.RequestException as network_error:
            raise ConnectionError ( f"Network error calling Live Score API ({endpoint_path}): {network_error}" ) from network_error

    def get_fixtures ( self, competition_id: str, round_number: Optional [ str ] = None ) -> Dict [ str, Any ]:
        # Retrieve upcoming scheduled matches for the selected competition
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        if round_number:
            params [ "round" ] = round_number
        return self._execute_get ( "fixtures/matches.json", params )

    def get_history ( self, competition_id: str, from_date: Optional [ str ] = None ) -> Dict [ str, Any ]:
        # Retrieve completed historical matches to compute recent form
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        if from_date:
            params [ "from" ] = from_date
        return self._execute_get ( "scores/history.json", params )

    def get_standings ( self, competition_id: str ) -> Dict [ str, Any ]:
        # Retrieve current league standings table
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        return self._execute_get ( "leagues/table.json", params )

    def get_livescores ( self, competition_id: str ) -> Dict [ str, Any ]:
        # Retrieve active matches or matches finished within the last 3 to 4 hours
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        return self._execute_get ( "scores/live.json", params )