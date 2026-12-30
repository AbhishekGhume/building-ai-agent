import asyncio
from pathlib import Path
from fastmcp import Client

SERVER_FILE = "mcp_servers/knowledgeBase/knowledge_base_server.py"

def result_to_text(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return "\n".join(parts).strip()

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"Number of tools: {len(tools)}")

        for tool in tools:
            print(tool.name)
            print(tool.description)
            print(tool.input_schema)

            result = await client.call_tool(tool.name, {"query" : "Explain me maternity leave policy"})
            print(result_to_text(result))
            print


asyncio.run(main())