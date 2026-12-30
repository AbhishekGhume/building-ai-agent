from rag import search

from fastmcp import FastMCP

mcp = FastMCP("KnowledgeBase Server")

@mcp.tool()
def search_knowledge_base(query):
    """Searches for Zorvex Technologies company knowledge base: leave, manager, hr hiring, tech, incident, reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source."""
    results = search(query, 3)

    blocks_str = ""

    for r in results:
        filename = r["source"]
        chunk_id = r["chunk_id"]
        chunk_text = r["text"]

        header = f"[{filename} #{chunk_id}]"
        blocks_str += f"{header}\n{chunk_text}\n\n"

    return blocks_str

mcp.run()