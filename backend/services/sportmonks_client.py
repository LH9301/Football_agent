import os
import requests
from typing import Dict, Any, Optional


class SportmonksClient:
    """On-demand HTTP GET client for Sportmonks Liga MX advanced metrics (180 total calls budget)."""

    def __init__ ( self, max_calls_budget: int = 180 ) -> None:
        self.api_token: Optional [ str ] = os.getenv ( "SPORTMONKS_API_TOKEN" )
        self.base_url: str = os.getenv ( "SPORTMONKS_BASE_URL", "https://api.sportmonks.com/v3/football" )
        self.max_calls_budget: int = max_calls_budget
        self.calls_executed: int = 0

        if not self.api_token:
            raise ValueError ( "Missing SPORTMONKS_API_TOKEN in environment variables." )

    def _execute_get ( self, resource_path: str, extra_params: Optional [ Dict [ str, Any ] ] = None ) -> Dict [ str, Any ]:
        # Guard against exceeding the 180 API calls limit
        if self.calls_executed >= self.max_calls_budget:
            raise RuntimeError ( "Sportmonks API budget limit (180 calls) reached for this session." )

        query_params: Dict [ str, Any ] = { "api_token": self.api_token }
        if extra_params:
            query_params.update ( extra_params )

        request_url: str = f"{self.base_url.rstrip ( '/' )}/{resource_path.lstrip ( '/' )}"

        try:
            response = requests.get ( request_url, params = query_params, timeout = 20 )
            self.calls_executed += 1
            response.raise_for_status ( )
            return response.json ( )

        except requests.exceptions.RequestException as network_error:
            raise ConnectionError ( f"Network error calling Sportmonks ({resource_path}): {network_error}" ) from network_error

    def get_season_standings_split ( self, season_id: str ) -> Dict [ str, Any ]:
        # Fetch home/away standings split (Home/Away Won, Draws, Lost, Scored, Conceded, Points)
        return self._execute_get ( f"standings/seasons/{season_id}", { "include": "details;participant" } )

    def get_team_advanced_profile ( self, team_id: str, season_id: str ) -> Dict [ str, Any ]:
        # Fetch team statistics, expected goals (xG), and active injuries/suspensions in a single call
        params: Dict [ str, Any ] = {
            "include": "statistics;sidelined",
            "filters": f"teamStatisticSeasons:{season_id}"
        }
        raw_payload: Dict [ str, Any ] = self._execute_get ( f"teams/{team_id}", params )
        return self._normalize_liga_mx_fields ( raw_payload )

    def _normalize_liga_mx_fields ( self, payload: Dict [ str, Any ] ) -> Dict [ str, Any ]:
        # Safely handle attributes marked as 'Not in this league' for Liga MX (e.g., streak, counter attacks)
        data_node: Dict [ str, Any ] = payload.get ( "data", { } )
        data_node.setdefault ( "statistics", [ ] )
        data_node.setdefault ( "sidelined", [ ] )
        return data_node