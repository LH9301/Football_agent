import os
import json
import datetime
import platform
import requests
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
from backend.agents import ModelsOR

load_dotenv ( )


class OpenRouterClient:
    """Reusable OpenRouter HTTP client derived from NemotronOcelSM.py with temporal metadata injection."""

    def __init__ (
        self,
        model_url: str = ModelsOR.NEMOTRON_3_ULTRA [ "url" ],
        temperature: float = 0.2,
        timeout_seconds: int = 45
    ) -> None:
        self.api_key: Optional [ str ] = os.getenv ( "OPENROUTER_API_KEY" )
        if not self.api_key:
            raise ValueError ( "Error: Please set the OPENROUTER_API_KEY environment variable." )

        self.api_endpoint: str = "https://openrouter.ai/api/v1/chat/completions"
        self.model_url: str = model_url
        self.temperature: float = temperature
        self.timeout_seconds: int = timeout_seconds

        self.request_headers: Dict [ str, str ] = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        operating_system_info: str = platform.system ( ) + " " + platform.release ( )
        python_version_info: str = platform.python_version ( )
        self.system_env_tag: str = f"[System Environment: {operating_system_info}, Python {python_version_info}]"

    @staticmethod
    def load_prompt_file ( prompt_path: str ) -> str:
        # Read agent system instructions from disk
        if os.path.exists ( prompt_path ):
            with open ( prompt_path, "r", encoding = "utf-8" ) as file:
                return file.read ( ).strip ( )
        raise FileNotFoundError ( f"Prompt file not found at: {prompt_path}" )

    def invoke (
        self,
        system_prompt: str,
        user_payload: str,
        enforce_json: bool = False
    ) -> str:
        # Inject environment metadata into the system message
        enhanced_system_prompt: str = f"{system_prompt}\n\n{self.system_env_tag}"

        # Inject current date, time, and weekday metadata as in NemotronOcelSM.py
        current_datetime: datetime.datetime = datetime.datetime.now ( )
        formatted_time: str = current_datetime.strftime ( "%Y-%m-%d %H:%M:%S" )
        weekday_name: str = current_datetime.strftime ( "%A" )
        metadata_prefix: str = f"[Date: {formatted_time} | Day: {weekday_name}]"

        enhanced_user_input: str = f"{metadata_prefix}\n{user_payload}"

        messages: List [ Dict [ str, str ] ] = [
            { "role": "system", "content": enhanced_system_prompt },
            { "role": "user", "content": enhanced_user_input }
        ]

        request_payload: Dict [ str, Any ] = {
            "model": self.model_url,
            "messages": messages,
            "temperature": self.temperature
        }

        if enforce_json:
            request_payload [ "response_format" ] = { "type": "json_object" }

        http_response: Optional [ requests.Response ] = None
        try:
            http_response = requests.post (
                self.api_endpoint,
                headers = self.request_headers,
                json = request_payload,
                timeout = self.timeout_seconds
            )
            http_response.raise_for_status ( )
            parsed_json: Dict [ str, Any ] = http_response.json ( )
            return parsed_json [ "choices" ] [ 0 ] [ "message" ] [ "content" ].strip ( )

        except requests.exceptions.RequestException as network_error:
            error_details: str = http_response.text if ( http_response is not None and http_response.text ) else ""
            raise ConnectionError ( f"OpenRouter request failed ({self.model_url}): {network_error} | {error_details}" ) from network_error