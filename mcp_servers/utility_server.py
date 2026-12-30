from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time as formatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_my_location():
    """Returns the location where I live currently. Use it when user is talking about his or her location or home"""
    return "Mumbai"

mcp.run()