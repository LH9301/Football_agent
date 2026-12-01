import json
from typing import Dict, Any, List
from backend.agents import ModelsOR
from backend.agents.openrouter_client import OpenRouterClient


class ExplanationAgent:
    """Translates model probabilities and key feature drivers into grounded Spanish explanations."""

    def __init__ (
        self,
        prompt_path: str = "backend/prompts/explanation_agent_prompt.txt"
    ) -> None:
        self.llm_client: OpenRouterClient = OpenRouterClient (
            model_url = ModelsOR.NEMOTRON_3_5_LIGHTNING [ "url" ],
            temperature = 0.25
        )
        self.system_prompt: str = OpenRouterClient.load_prompt_file ( prompt_path )

    def _build_statistical_fallback_explanation ( self, match_prediction: Dict [ str, Any ] ) -> str:
        home_team: str = str ( match_prediction.get ( "home_team", "Local" ) )
        away_team: str = str ( match_prediction.get ( "away_team", "Visitante" ) )
        venue: str = str ( match_prediction.get ( "venue_name", "su sede" ) )
        p_home: float = float ( match_prediction.get ( "prob_home_win", 0.0 ) )
        p_draw: float = float ( match_prediction.get ( "prob_draw", 0.0 ) )
        p_away: float = float ( match_prediction.get ( "prob_away_win", 0.0 ) )
        confidence: str = str ( match_prediction.get ( "confidence_level", "Media" ) )
        features: Dict [ str, Any ] = match_prediction.get ( "features", { } )

        home_form_pts: float = float ( features.get ( "home_form_pts_5", 0.0 ) )
        away_form_pts: float = float ( features.get ( "away_form_pts_5", 0.0 ) )
        home_venue_wr: float = round ( float ( features.get ( "home_venue_win_rate", 0.0 ) ) * 100.0, 1 )
        away_venue_wr: float = round ( float ( features.get ( "away_venue_win_rate", 0.0 ) ) * 100.0, 1 )

        return (
            f"El modelo de Regresión Logística Multinomial proyecta {p_home}% para la victoria de {home_team}, "
            f"{p_draw}% para el empate y {p_away}% para el triunfo de {away_team} en {venue} "
            f"(nivel de confianza: {confidence}). {home_team} llega con {home_form_pts:.0f} puntos en sus últimos 5 "
            f"encuentros y {home_venue_wr}% de efectividad como local, frente a {away_form_pts:.0f} puntos recientes "
            f"y {away_venue_wr}% de victorias como visitante de {away_team}. Nota: pronóstico basado en rendimiento "
            f"histórico y racha reciente ante ausencia de métricas avanzadas en tiempo real."
        )

    def generate_match_explanation ( self, match_prediction: Dict [ str, Any ] ) -> str:
        user_payload: str = json.dumps ( match_prediction, ensure_ascii = False )

        try:
            raw_text: str = self.llm_client.invoke (
                system_prompt = self.system_prompt,
                user_payload = user_payload,
                enforce_json = False
            )
            cleaned_text: str = raw_text.strip ( ).strip ( '"' ).replace ( "*", "" )
            if cleaned_text:
                return cleaned_text
        except Exception:
            pass

        return self._build_statistical_fallback_explanation ( match_prediction )

    def explain_round ( self, analyzed_matches: List [ Dict [ str, Any ] ] ) -> List [ Dict [ str, Any ] ]:
        enriched_matches: List [ Dict [ str, Any ] ] = [ ]
        for match_item in analyzed_matches:
            explanation_text: str = self.generate_match_explanation ( match_item )
            enriched_item: Dict [ str, Any ] = dict ( match_item )
            enriched_item [ "explanation" ] = explanation_text
            enriched_matches.append ( enriched_item )
        return enriched_matches