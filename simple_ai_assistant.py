from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import json
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def chat():
    messages = [
        {
            "role": "system",
            "content": """
            You are a helpful AI assistant.

            Rules:
            1. Use only the tools explicitly provided in the tools list.
            2. Never invent or generate names of tools.
            3. Never generate JSON pretending to call a function.
            4. If you don't have information, answer honestly.
            5. Use tools only when necessary.
            6. Keep answers within 50 words.
            """
        }
    ]

    while True:
        msg = input("\nYou: ")

        if msg.lower() == "exit":
            break

        messages.append({
            "role": "user",
            "content": msg
        })

        while True:

            response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            # Preserve complete assistant message
            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            requiredTools = assistant_message.tool_calls

            # No tool calls: display final response
            if not requiredTools:
                print("\nAssistant:", assistant_message.content)
                break

            # Execute requested tools
            for tool_call in requiredTools:

                func_name = tool_call.function.name  # it gives function which is of type string

                func_args = json.loads(tool_call.function.arguments or "{}")  # it gives dictionary which gives argument variable name and its value. json.loads converts json to dictionary

                fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]

                result = fn(**func_args)  # ** is for unpacking the dictionary. which looks like name="Abhishek"

                print(f"\nExecuting: {func_name}")
                print(f"Result: {result}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })


chat()
