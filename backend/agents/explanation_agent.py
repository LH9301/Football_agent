import json
from typing import Dict, Any
from backend.agents import ModelsOR
from backend.agents.openrouter_client import OpenRouterClient


class ExplanationAgent:
    """Generates clear, grounded Spanish explanations strictly from verified model outputs."""

    def __init__ (
        self,
        prompt_path: str = "backend/prompts/explanation_agent_prompt.txt"
    ) -> None:
        self.llm_client: OpenRouterClient = OpenRouterClient (
            model_url = ModelsOR.NEMOTRON_3_ULTRA [ "url" ],
            temperature = 0.3
        )
        self.system_prompt: str = OpenRouterClient.load_prompt_file ( prompt_path )

    def generate_match_explanation ( self, analyzed_match: Dict [ str, Any ] ) -> str:
        # Build strictly grounded context payload without allowing external hallucination
        grounded_context: str = json.dumps ( {
            "league": "Liga MX",
            "date": analyzed_match [ "date" ],
            "round": analyzed_match [ "round" ],
            "home_team": analyzed_match [ "home_team" ],
            "away_team": analyzed_match [ "away_team" ],
            "venue_name": analyzed_match [ "venue_name" ],
            "probabilities": {
                "local_gana": analyzed_match [ "prob_home_win" ],
                "empate": analyzed_match [ "prob_draw" ],
                "visitante_gana": analyzed_match [ "prob_away_win" ]
            },
            "confidence_level": analyzed_match [ "confidence_level" ],
            "features": analyzed_match [ "features" ],
            "statistical_drivers": analyzed_match [ "statistical_drivers" ],
            "missing_fields": analyzed_match [ "missing_fields" ]
        }, ensure_ascii = False )

        explanation_text: str = self.llm_client.invoke (
            system_prompt = self.system_prompt,
            user_payload = grounded_context,
            enforce_json = False
        )
        return explanation_text