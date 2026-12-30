from datetime import datetime
import requests
import json
from Utilities.utilities import log
from mcp_servers.knowledgeBase.rag import search

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city: str):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # This will raise HTTP Error if something goes wrong
    return response.text

def get_my_location():
    return "Mumbai"

def search_knowledge_base(query):
    results = search(query, 3)

    blocks_str = ""

    for r in results:
        filename = r["source"]
        chunk_id = r["chunk_id"]
        chunk_text = r["text"]

        header = f"[{filename} #{chunk_id}]"
        blocks_str += f"{header}\n{chunk_text}\n\n"

    return blocks_str


TOOLS = [
    {
        "type" : "function",
        "function" : {
            "name" : "get_current_time",
            "description" : "Returns the current date and time as formatted string",
            "parameters" : {"type" : "object", "properties" : {}}
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_city_weather",
            "description" : "Returns the current weather of the given city",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "city" : {
                        "type" : "string",
                        "description" : "city to get weather for"
                    }
                },
                "required" : ["city"]
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_my_location",
            "description" : "Returns the location where I live currently. Use it when user is talking about his or her location or home",
            "parameters" : {"type" : "object", "properties" : {}}
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "search_knowledge_base",
            "description" : "Searches for Zorvex Technologies company knowledge base: leave, manager, hr hiring, tech, incident, reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source.",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "query" : {
                        "type" : "string",
                        "description" : "The user's question, rewritten as  a short, self contained search query."
                    }
                },
                "required" : ["query"]
            }
        }
    }
]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time" : get_current_time,
    "get_city_weather" : get_city_weather,
    "get_my_location" : get_my_location,
    "search_knowledge_base" : search_knowledge_base
}


def run_tool(tool_call):
    func_name = tool_call.function.name  # it gives function which is of type string
    func_args = {}
    
    try: 
        func_args = json.loads(tool_call.function.arguments or "{}")  # it gives dictionary which gives argument variable name and its value. json.loads converts json to dictionary
        log(f"🔧 {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)  # ** is for unpacking the dictionary. which looks like name="Abhishek"
    except Exception as e:
        result = f"Error while running {func_name} : {e}"
    
    log(f"  🔺 {result}")

    return str(result)