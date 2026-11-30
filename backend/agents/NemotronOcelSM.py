import os
import requests
import json
import datetime
import platform
from dotenv import load_dotenv
import ModelsOR

load_dotenv ( )

# --- Global Model Selection ---
# Change this variable to use a different model from the list above
SELECTED_MODEL = ModelsOR.NEMOTRON_3_ULTRA["url"]

CONTEXT_FILE_PATH = "context.txt"

def load_system_context ( file_path ):
	# Read the system context from a text file
	if os.path.exists ( file_path ):
		with open ( file_path, "r", encoding = "utf-8" ) as file:
			return file.read ( ).strip ( )
	else:
		# Fallback if the file does not exist
		print ( f"Warning: Context file '{file_path}' not found. Using default context." )
		return "You are a helpful AI assistant."


def chat_with_openrouter ( ):
	# Retrieve the API key from environment variables for security
	api_key = os.getenv ( "OPENROUTER_API_KEY" )

	if not api_key:
		print ( "Error: Please set the OPENROUTER_API_KEY environment variable." )
		return

	api_endpoint = "https://openrouter.ai/api/v1/chat/completions"

	request_headers = {
		"Authorization": f"Bearer {api_key}",
		"Content-Type": "application/json"
	}

	# Load system prompt from the text file
	system_prompt = load_system_context ( CONTEXT_FILE_PATH )

	# Gather additional system information to provide context to the model
	operating_system_info = platform.system ( ) + " " + platform.release ( )
	python_version_info = platform.python_version ( )

	# Inject system context once at the beginning
	enhanced_system_prompt = f"{system_prompt}\n\n[System Environment: {operating_system_info}, Python {python_version_info}]"

	# Initialize chat history with a system prompt
	conversation_history = [
		{ "role": "system", "content": enhanced_system_prompt }
	]

	print ( f"--- Chat Session Started ---" )
	print ( f"Active Model: {SELECTED_MODEL}" )
	print ( f"Loaded Context from: {CONTEXT_FILE_PATH}" )
	print ( "Type 'exit' or 'quit' to terminate the session.\n" )

	while True:
		user_input = input ( "You: " )

		# Check for exit commands
		if user_input.lower ( ) in [ "exit", "quit" ]:
			print ( "Terminating chat..." )
			break

		# Get current date, time, and weekday to append to every message
		current_datetime = datetime.datetime.now ( )
		formatted_time = current_datetime.strftime ( "%Y-%m-%d %H:%M:%S" )
		weekday_name = current_datetime.strftime ( "%A" )

		# Combine metadata with the user's input
		metadata_prefix = f"[Date: {formatted_time} | Day: {weekday_name}]"
		enhanced_user_input = f"{metadata_prefix}\n{user_input}"

		# Append enhanced user message to the history
		conversation_history.append ( { "role": "user", "content": enhanced_user_input } )

		request_payload = {
			"model": SELECTED_MODEL,
			"messages": conversation_history
		}

		try:
			# Execute the POST request to the API
			http_response = requests.post ( api_endpoint, headers = request_headers, json = request_payload )
			http_response.raise_for_status ( )

			# Parse the JSON response
			parsed_json = http_response.json ( )
			assistant_reply = parsed_json [ "choices" ] [ 0 ] [ "message" ] [ "content" ]

			print ( f"\nAssistant: {assistant_reply}\n" )

			# Append the assistant's reply to maintain context
			conversation_history.append ( { "role": "assistant", "content": assistant_reply } )

		except requests.exceptions.RequestException as network_error:
			print ( f"A network error occurred: {network_error}" )
			if http_response is not None and http_response.text:
				print ( f"Error details: {http_response.text}" )


if __name__ == "__main__":
	chat_with_openrouter ( )