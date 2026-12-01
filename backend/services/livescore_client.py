import os
import requests
from typing import Dict, Any, Optional, List


class LiveScoreClient:
    """HTTP GET client for Live Score API endpoints (Fixtures, History, Standings, Livescores)."""

    def __init__ ( self ) -> None:
        raw_key: Optional [ str ] = os.getenv ( "LIVESCORE_API_KEY" )
        raw_secret: Optional [ str ] = os.getenv ( "LIVESCORE_API_SECRET" )
        raw_url: str = os.getenv ( "LIVESCORE_BASE_URL", "https://livescore-api.com/api-client" )

        self.api_key: str = raw_key.strip ( ).strip ( '"' ).strip ( "'" ) if raw_key else ""
        self.api_secret: str = raw_secret.strip ( ).strip ( '"' ).strip ( "'" ) if raw_secret else ""
        self.base_url: str = raw_url.strip ( ).strip ( '"' ).strip ( "'" )

        if "live-score-api.com/football-api" in self.base_url:
            self.base_url = "https://livescore-api.com/api-client"

        if not self.api_key or not self.api_secret:
            raise ValueError ( "Missing LIVESCORE_API_KEY or LIVESCORE_API_SECRET in environment variables." )

        self.default_headers: Dict [ str, str ] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FootballAssistant/1.0",
            "Accept": "application/json"
        }

    def _execute_get ( self, endpoint_path: str, extra_params: Optional [ Dict [ str, Any ] ] = None ) -> Dict [ str, Any ]:
        query_params: Dict [ str, Any ] = {
            "key": self.api_key,
            "secret": self.api_secret
        }
        if extra_params:
            query_params.update ( extra_params )

        request_url: str = f"{self.base_url.rstrip ( '/' )}/{endpoint_path.lstrip ( '/' )}"

        try:
            response = requests.get (
                request_url,
                params = query_params,
                headers = self.default_headers,
                timeout = 15
            )
            response.raise_for_status ( )
        except requests.exceptions.RequestException as network_error:
            raise ConnectionError (
                f"Network error calling Live Score API ({endpoint_path}): {network_error}"
            ) from network_error

        raw_body: str = response.text.strip ( ) if response.text else ""
        if not raw_body:
            raise RuntimeError (
                f"Empty response (HTTP {response.status_code}) from {request_url}."
            )

        try:
            payload: Dict [ str, Any ] = response.json ( )
        except ValueError as json_err:
            raise RuntimeError (
                f"Invalid JSON (HTTP {response.status_code}) from {request_url}: {raw_body [ :200 ]}"
            ) from json_err

        if not payload.get ( "success", True ):
            error_detail = payload.get ( "error", "Unknown Live Score API error" )
            raise RuntimeError ( f"Live Score API returned error: {error_detail}" )

        return payload

    def get_fixtures ( self, competition_id: str, round_number: Optional [ str ] = None ) -> Dict [ str, Any ]:
        # 1. Try upcoming fixtures for the exact requested round
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        if round_number:
            params [ "round" ] = round_number

        try:
            response_data = self._execute_get ( "fixtures/list.json", params )
            fixtures_list: List [ Dict [ str, Any ] ] = response_data.get ( "data", { } ).get ( "fixtures", [ ] )
            if fixtures_list:
                return response_data
        except RuntimeError:
            pass

        # 2. If regular round is already played (e.g., during Liguilla), look up that round in history
        if round_number:
            try:
                history_payload = self.get_history ( competition_id )
                history_matches: List [ Dict [ str, Any ] ] = history_payload.get ( "data", { } ).get ( "match", [ ] )
                round_matches = [
                    m for m in history_matches
                    if str ( m.get ( "round", "" ) ).strip ( ) == str ( round_number ).strip ( )
                ]
                if round_matches:
                    return { "success": True, "data": { "fixtures": round_matches } }
            except RuntimeError:
                pass

        # 3. Fallback: return active competition fixtures regardless of round (e.g., 'Apertura - Quarter-f')
        return self._execute_get ( "fixtures/list.json", { "competition_id": competition_id } )

    def get_history ( self, competition_id: str, from_date: Optional [ str ] = None ) -> Dict [ str, Any ]:
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        if from_date:
            params [ "from" ] = from_date
        return self._execute_get ( "matches/history.json", params )

    def get_standings ( self, competition_id: str ) -> Dict [ str, Any ]:
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        return self._execute_get ( "competitions/table.json", params )

    def get_livescores ( self, competition_id: str ) -> Dict [ str, Any ]:
        params: Dict [ str, Any ] = { "competition_id": competition_id }
        return self._execute_get ( "matches/live.json", params )