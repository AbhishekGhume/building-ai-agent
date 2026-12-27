from datetime import datetime
import requests
import json
from Utilities.utilities import log

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city: str):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # This will raise HTTP Error if something goes wrong
    return response.text

def get_my_location():
    return "Mumbai"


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
    }
]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time" : get_current_time,
    "get_city_weather" : get_city_weather,
    "get_my_location" : get_my_location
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