import json
from typing import Dict, Any, List
from backend.agents import ModelsOR
from backend.agents.openrouter_client import OpenRouterClient


class AnalysisAgent:
    """Computes exact Home/Draw/Away probabilities via Logistic Regression and extracts key drivers."""

    def __init__ (
        self,
        statistical_predictor: Any,
        prompt_path: str = "backend/prompts/analysis_agent_prompt.txt"
    ) -> None:
        self.statistical_predictor = statistical_predictor
        self.llm_client: OpenRouterClient = OpenRouterClient (
            model_url = ModelsOR.NEMOTRON_3_5_LIGHTNING [ "url" ],
            temperature = 0.1
        )
        self.system_prompt: str = OpenRouterClient.load_prompt_file ( prompt_path )

    @staticmethod
    def _compute_confidence_label ( prob_home: float, prob_draw: float, prob_away: float ) -> str:
        # Determine confidence based on margin between top two outcome probabilities
        sorted_probs: List [ float ] = sorted ( [ prob_home, prob_draw, prob_away ], reverse = True )
        margin: float = sorted_probs [ 0 ] - sorted_probs [ 1 ]
        if margin >= 20.0:
            return "Alta"
        elif margin >= 10.0:
            return "Media"
        return "Baja"

    @staticmethod
    def _build_fallback_drivers ( features: Dict [ str, Any ] ) -> Dict [ str, Any ]:
        # Derive deterministic key drivers directly from historical model features when LLM quota is unavailable
        home_form: float = float ( features.get ( "home_form_pts_5", 0.0 ) )
        away_form: float = float ( features.get ( "away_form_pts_5", 0.0 ) )
        home_venue_wr: float = round ( float ( features.get ( "home_venue_win_rate", 0.0 ) ) * 100.0, 1 )
        away_venue_wr: float = round ( float ( features.get ( "away_venue_win_rate", 0.0 ) ) * 100.0, 1 )
        h2h_diff: float = float ( features.get ( "h2h_goal_diff", 0.0 ) )

        return {
            "source": "deterministic_feature_fallback",
            "top_drivers": [
                {
                    "factor": "recent_form_5_matches",
                    "home_value": home_form,
                    "away_value": away_form
                },
                {
                    "factor": "venue_win_rate_pct",
                    "home_value": home_venue_wr,
                    "away_value": away_venue_wr
                },
                {
                    "factor": "h2h_goal_difference",
                    "value": h2h_diff
                }
            ]
        }

    def analyze_round_matches ( self, prepared_matches: List [ Dict [ str, Any ] ] ) -> List [ Dict [ str, Any ] ]:
        analyzed_results: List [ Dict [ str, Any ] ] = [ ]

        for match_item in prepared_matches:
            # 1. Deterministic probability calculation via trained Multinomial Logistic Regression model
            probabilities: Dict [ str, float ] = self.statistical_predictor.predict_match_probabilities (
                feature_dict = match_item [ "features" ]
            )

            prob_home: float = round ( probabilities [ "H" ] * 100.0, 1 )
            prob_draw: float = round ( probabilities [ "D" ] * 100.0, 1 )
            # Adjust away probability so the three rounded percentages sum to exactly 100.0%
            prob_away: float = round ( 100.0 - prob_home - prob_draw, 1 )

            confidence: str = self._compute_confidence_label ( prob_home, prob_draw, prob_away )

            # 2. Pass ONLY verified numbers to the LLM to rank key statistical drivers (with fallback on 429)
            analysis_input: str = json.dumps ( {
                "home_team": match_item [ "home_team" ],
                "away_team": match_item [ "away_team" ],
                "probabilities": {
                    "home_win_pct": prob_home,
                    "draw_pct": prob_draw,
                    "away_win_pct": prob_away
                },
                "confidence": confidence,
                "features": match_item [ "features" ],
                "missing_fields": match_item [ "missing_fields" ]
            }, ensure_ascii = False )

            try:
                drivers_json_raw: str = self.llm_client.invoke (
                    system_prompt = self.system_prompt,
                    user_payload = analysis_input,
                    enforce_json = True
                )
                statistical_drivers: Dict [ str, Any ] = json.loads ( drivers_json_raw )
            except Exception:
                statistical_drivers = self._build_fallback_drivers ( match_item [ "features" ] )

            analyzed_results.append ( {
                "fixture_id": match_item [ "fixture_id" ],
                "date": match_item [ "date" ],
                "round": match_item [ "round" ],
                "home_team": match_item [ "home_team" ],
                "away_team": match_item [ "away_team" ],
                "venue_name": match_item [ "venue_name" ],
                "prob_home_win": prob_home,
                "prob_draw": prob_draw,
                "prob_away_win": prob_away,
                "confidence_level": confidence,
                "features": match_item [ "features" ],
                "missing_fields": match_item [ "missing_fields" ],
                "statistical_drivers": statistical_drivers
            } )

        return analyzed_results