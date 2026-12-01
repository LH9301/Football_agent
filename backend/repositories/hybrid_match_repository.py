from typing import Dict, Any, List, Optional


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
        sportmonks_team_ids: List [ str ],
        match_date: Optional [ str ] = None
    ) -> Dict [ str, Any ]:
        # 1. Fetch fresh fixtures and standings from Live Score API (competition_id=45)
        fixtures_data = self.livescore_client.get_fixtures (
            competition_id = livescore_comp_id,
            round_number = round_number,
            match_date = match_date
        )
        try:
            standings_data = self.livescore_client.get_standings ( livescore_comp_id )
        except Exception:
            standings_data = { "success": False, "data": { } }

        # 2. Check local persistent cache before invoking Sportmonks API (180 total calls limit)
        cached_standings_split: Dict [ str, Any ] = { }
        if sportmonks_season_id:
            cache_key_standings: str = f"sm_standings_{sportmonks_season_id}_{round_number}"
            cached_standings_split = self.cache_store.get ( cache_key_standings ) or { }
            if not cached_standings_split:
                try:
                    cached_standings_split = self.sportmonks_client.get_season_standings_split ( sportmonks_season_id )
                    self.cache_store.save ( cache_key_standings, cached_standings_split )
                except Exception:
                    cached_standings_split = { }

        team_profiles: Dict [ str, Any ] = { }
        if sportmonks_season_id and sportmonks_team_ids:
            for team_id in sportmonks_team_ids:
                cache_key: str = f"sm_team_{team_id}_{sportmonks_season_id}_{round_number}"
                profile = self.cache_store.get ( cache_key )

                if not profile:
                    try:
                        profile = self.sportmonks_client.get_team_advanced_profile ( team_id, sportmonks_season_id )
                        self.cache_store.save ( cache_key, profile )
                    except Exception:
                        profile = None

                if profile:
                    team_profiles [ team_id ] = profile

        return {
            "fixtures": fixtures_data,
            "standings": standings_data,
            "standings_split": cached_standings_split,
            "team_profiles": team_profiles
        }