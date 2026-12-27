from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS
from Utilities.utilities import log
from tools import run_tool
import os

load_dotenv()

#Safety limit: The max number of model rounds for one user question
MAX_STEPS = 5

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

        # Chain tool calling
        for step in range(MAX_STEPS):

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

            # print("\nResponse: ", response)

            requiredTools = assistant_message.tool_calls

            # No tool calls: display final response
            if not requiredTools:
                print("\nAssistant:", assistant_message.content or "")
                break

            log(f"Step {step+1}: model requested {len(assistant_message.tool_calls)} tool calls")

            # Execute requested tools
            for tool_call in requiredTools:

                result = run_tool(tool_call)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
        else: # this executes only when we use MAX_STEPS that is we completed loop.
            fallback = "Sorry, I could not finish this within step limit."
            messages.append({
                "role" : "assistant",
                "content" : fallback
            })
            print("\nAssistant: ", fallback)
            continue

chat()
