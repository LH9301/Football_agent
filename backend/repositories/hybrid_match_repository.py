from typing import Dict, Any, List


class HybridMatchRepository:
    """Coordinates Live Score API (frequent) and Sportmonks API (cached on-demand)."""

    def __init__ ( self, livescore_client: Any, sportmonks_client: Any, cache_store: Any ) -> None:
        self.livescore_client = livescore_client
        self.sportmonks_client = sportmonks_client
        self.cache_store = cache_store

    def get_round_analysis_bundle (
        self,
        livescore_comp_id: str,
        sportmonks_season_id: str,
        round_number: str,
        sportmonks_team_ids: List [ str ]
    ) -> Dict [ str, Any ]:
        # 1. Fetch fresh fixtures and standings from Live Score API (1500 req/day allowance)
        fixtures_data = self.livescore_client.get_fixtures ( livescore_comp_id, round_number )
        standings_data = self.livescore_client.get_standings ( livescore_comp_id )

        # 2. Check local persistent cache before invoking Sportmonks API (180 total calls limit)
        cached_standings_split = self.cache_store.get ( f"sm_standings_{sportmonks_season_id}_{round_number}" )
        if not cached_standings_split:
            cached_standings_split = self.sportmonks_client.get_season_standings_split ( sportmonks_season_id )
            self.cache_store.save ( f"sm_standings_{sportmonks_season_id}_{round_number}", cached_standings_split )

        team_profiles: Dict [ str, Any ] = { }
        for team_id in sportmonks_team_ids:
            cache_key: str = f"sm_team_{team_id}_{sportmonks_season_id}_{round_number}"
            profile = self.cache_store.get ( cache_key )

            if not profile:
                profile = self.sportmonks_client.get_team_advanced_profile ( team_id, sportmonks_season_id )
                self.cache_store.save ( cache_key, profile )

            team_profiles [ team_id ] = profile

        return {
            "fixtures": fixtures_data,
            "standings": standings_data,
            "standings_split": cached_standings_split,
            "team_profiles": team_profiles
        }