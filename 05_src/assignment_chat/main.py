from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
from assignment_chat.prompts import return_instructions_root
import json
import requests
from utils.logger import get_logger
import os
from assignment_chat.university_search import get_university_info
from assignment_chat.univ_rank_embeddings import get_collection


_logs = get_logger(__name__)


# Load .env and .secrets relative to the 05_src directory (one level up)
base_dir = Path(__file__).parent.parent
load_dotenv(base_dir / ".env")
load_dotenv(base_dir / ".secrets")

client = OpenAI(base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
                default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')})

open_ai_model = os.getenv("OPENAI_MODEL", "gpt-4")

tools = [
    {
        "type": "function",
        "name": "get_university_details",
        "description": "This tool retrieves details about a university, including its name, country, and web pages.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "university_name": {
                    "type": "string",
                    "description": "The name of the university to search for."
                },
                "country": {
                    "type": "string",
                    "description": "The country where the university is located."                    
                }
            },
            "required": ["university_name", "country"],            
            "additionalProperties": False
        },
    },
    {
        "type": "function",
        "name": "get_university_rankings",
        "description": "This tool retrieves rankings for a university in the Americas region based on either university name or country.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "university_name": {
                    "type": "string",
                    "description": "The name of the university to search for."
                },
                "country": {
                    "type": "string",
                    "description": "The country where the university is located."                    
                }
            },
            "required": ["university_name", "country"],            
            "additionalProperties": False
        },
    }
]

def get_university_details(university_name: str, country: str) -> str:
    """
    Fetches university details using the university_search module.

    Args:
        university_name (str): The name of the university to search for.
        country (str, optional): The country where the university is located. Defaults to None.

    Returns:
        str: A formatted string containing university details such as name, country, and web pages.
    """
    return get_university_info(university_name, country)


def chat_orchestrator(message: str, history: list[dict] = []) -> str:
    _logs.info(f'User message: {message}')
    
    instructions = return_instructions_root()
    
    user_msg = {
        "role": "user",
        "content": message
    }
    
    conversation_input = sanitize_history(history) + [user_msg]
    
    response = client.responses.create(
        model=open_ai_model,  
        instructions=instructions,
        input=conversation_input,
        tools=tools,        
    )
    
    conversation_input += response.output

    # Handle function calls if any
    for item in response.output:
        if item.type == "function_call":
            if item.name == "get_university_details":
                args = json.loads(item.arguments)                    
                _logs.info(f'Getting University Details with function call args: {args}')

                # Call the university details function
                university_result = get_university_details(**args)

                # Add function call result to conversation
                func_call_output = {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": json.dumps({
                        "university_details": university_result
                    })
                }

                _logs.debug(f"Function call output: {func_call_output}")

                conversation_input = conversation_input + [func_call_output]

                # Make second API call with function result
                response = client.responses.create(
                    model=open_ai_model,
                    instructions=instructions,
                    tools=tools,
                    input=conversation_input
                )
                break
            if item.name == "get_university_rankings":
                args = json.loads(item.arguments)
                context_docs = get_university_rankings(**args)
                
                func_call_output = {
                    "type": "function_call_output",
                    "call_id": item.call_id,   
                    "output": json.dumps({"rankings": context_docs})
                }
                conversation_input += [func_call_output]
                
                response = client.responses.create(
                    model=open_ai_model,
                    instructions=instructions,
                    tools=tools,
                    input=conversation_input
                )
                break
    
    return response.output_text

def sanitize_history(history: list[dict]) -> list[dict]:
    clean_history = []
    for msg in history:
        clean_history.append({
            "role": msg.get("role"),
            "content": msg.get("content")
        })
    return clean_history

def get_university_rankings(university_name: str, country: str) -> list[str]:
    collection = get_collection()
    response = collection.query(
        query_texts=[f"Rankings for university {university_name} in {country}"],
        n_results=3
    )
    docs = response['documents'][0]
    return docs