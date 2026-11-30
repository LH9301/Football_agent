import pandas as pd
import numpy as np
from typing import Dict, Any, List


class MatchFeatureBuilder:
    """Computes leakage-free historical, recent form, home/away split, and H2H features."""

    def __init__ ( self, form_window: int = 5, h2h_window: int = 5 ) -> None:
        self.form_window: int = form_window
        self.h2h_window: int = h2h_window

    def build_historical_feature_matrix ( self, matches_df: pd.DataFrame ) -> pd.DataFrame:
        # Ensure chronological ordering before computing rolling historical features
        ordered_df: pd.DataFrame = matches_df.sort_values ( by = "date" ).reset_index ( drop = True ).copy ( )
        feature_rows: List [ Dict [ str, Any ] ] = [ ]

        for idx, row in ordered_df.iterrows ( ):
            match_date = row [ "date" ]
            home_team: str = row [ "home_team" ]
            away_team: str = row [ "away_team" ]

            # Strictly filter matches played prior to the current match date
            past_matches: pd.DataFrame = ordered_df.iloc [ :idx ]

            home_features: Dict [ str, float ] = self._compute_team_snapshot (
                past_matches = past_matches,
                team_name = home_team,
                is_home_context = True
            )
            away_features: Dict [ str, float ] = self._compute_team_snapshot (
                past_matches = past_matches,
                team_name = away_team,
                is_home_context = False
            )
            h2h_features: Dict [ str, float ] = self._compute_h2h_snapshot (
                past_matches = past_matches,
                home_team = home_team,
                away_team = away_team
            )

            combined_record: Dict [ str, Any ] = {
                "match_id": row [ "match_id" ],
                "date": match_date,
                "season": row [ "season" ],
                "round": row [ "round" ],
                "home_team": home_team,
                "away_team": away_team,
                "target_result": row [ "result" ]
            }

            for key, val in home_features.items ( ):
                combined_record [ f"home_{key}" ] = val
            for key, val in away_features.items ( ):
                combined_record [ f"away_{key}" ] = val
            combined_record.update ( h2h_features )

            feature_rows.append ( combined_record )

        return pd.DataFrame ( feature_rows )

    def _compute_team_snapshot (
        self,
        past_matches: pd.DataFrame,
        team_name: str,
        is_home_context: bool
    ) -> Dict [ str, float ]:
        team_games: pd.DataFrame = past_matches [
            ( past_matches [ "home_team" ] == team_name ) | ( past_matches [ "away_team" ] == team_name )
        ]

        if team_games.empty:
            return {
                "hist_win_rate": 0.33,
                "hist_gf_avg": 1.20,
                "hist_ga_avg": 1.20,
                "form_pts_5": 5.0,
                "form_gf_5": 6.0,
                "form_ga_5": 6.0,
                "venue_win_rate": 0.33,
                "venue_gf_avg": 1.20,
                "venue_ga_avg": 1.20
            }

        # Overall historical performance
        total_games: int = len ( team_games )
        wins: int = 0
        gf_total: int = 0
        ga_total: int = 0

        for _, g in team_games.iterrows ( ):
            if g [ "home_team" ] == team_name:
                gf_total += int ( g [ "home_score" ] )
                ga_total += int ( g [ "away_score" ] )
                if g [ "result" ] == "H":
                    wins += 1
            else:
                gf_total += int ( g [ "away_score" ] )
                ga_total += int ( g [ "home_score" ] )
                if g [ "result" ] == "A":
                    wins += 1

        # Recent form over the last N matches
        recent_games: pd.DataFrame = team_games.tail ( self.form_window )
        form_pts: int = 0
        form_gf: int = 0
        form_ga: int = 0

        for _, g in recent_games.iterrows ( ):
            if g [ "home_team" ] == team_name:
                form_gf += int ( g [ "home_score" ] )
                form_ga += int ( g [ "away_score" ] )
                if g [ "result" ] == "H":
                    form_pts += 3
                elif g [ "result" ] == "D":
                    form_pts += 1
            else:
                form_gf += int ( g [ "away_score" ] )
                form_ga += int ( g [ "home_score" ] )
                if g [ "result" ] == "A":
                    form_pts += 3
                elif g [ "result" ] == "D":
                    form_pts += 1

        # Venue-specific split (home performance for home team, away performance for away team)
        if is_home_context:
            venue_games: pd.DataFrame = past_matches [ past_matches [ "home_team" ] == team_name ]
            venue_wins: int = len ( venue_games [ venue_games [ "result" ] == "H" ] )
            venue_gf: float = float ( venue_games [ "home_score" ].mean ( ) ) if not venue_games.empty else 1.35
            venue_ga: float = float ( venue_games [ "away_score" ].mean ( ) ) if not venue_games.empty else 1.05
        else:
            venue_games = past_matches [ past_matches [ "away_team" ] == team_name ]
            venue_wins = len ( venue_games [ venue_games [ "result" ] == "A" ] )
            venue_gf = float ( venue_games [ "away_score" ].mean ( ) ) if not venue_games.empty else 1.05
            venue_ga = float ( venue_games [ "home_score" ].mean ( ) ) if not venue_games.empty else 1.35

        venue_count: int = len ( venue_games )
        venue_win_rate: float = ( venue_wins / venue_count ) if venue_count > 0 else 0.33

        return {
            "hist_win_rate": round ( wins / total_games, 4 ),
            "hist_gf_avg": round ( gf_total / total_games, 4 ),
            "hist_ga_avg": round ( ga_total / total_games, 4 ),
            "form_pts_5": float ( form_pts ),
            "form_gf_5": float ( form_gf ),
            "form_ga_5": float ( form_ga ),
            "venue_win_rate": round ( venue_win_rate, 4 ),
            "venue_gf_avg": round ( venue_gf, 4 ),
            "venue_ga_avg": round ( venue_ga, 4 )
        }

    def _compute_h2h_snapshot (
        self,
        past_matches: pd.DataFrame,
        home_team: str,
        away_team: str
    ) -> Dict [ str, float ]:
        h2h_games: pd.DataFrame = past_matches [
            ( ( past_matches [ "home_team" ] == home_team ) & ( past_matches [ "away_team" ] == away_team ) ) |
            ( ( past_matches [ "home_team" ] == away_team ) & ( past_matches [ "away_team" ] == home_team ) )
        ].tail ( self.h2h_window )

        if h2h_games.empty:
            return {
                "h2h_home_wins": 0.0,
                "h2h_draws": 0.0,
                "h2h_away_wins": 0.0,
                "h2h_goal_diff": 0.0
            }

        home_wins: int = 0
        draws: int = 0
        away_wins: int = 0
        goal_diff: int = 0

        for _, g in h2h_games.iterrows ( ):
            if g [ "home_team" ] == home_team:
                diff: int = int ( g [ "home_score" ] ) - int ( g [ "away_score" ] )
            else:
                diff = int ( g [ "away_score" ] ) - int ( g [ "home_score" ] )

            goal_diff += diff
            if diff > 0:
                home_wins += 1
            elif diff == 0:
                draws += 1
            else:
                away_wins += 1

        return {
            "h2h_home_wins": float ( home_wins ),
            "h2h_draws": float ( draws ),
            "h2h_away_wins": float ( away_wins ),
            "h2h_goal_diff": float ( goal_diff )
        }