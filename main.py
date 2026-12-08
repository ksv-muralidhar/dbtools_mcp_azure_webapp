from fastmcp import FastMCP

mcp = FastMCP("DB Tools")

@mcp.tool
def weather(location: str) -> str:
    '''
    returns weather at the specified location
    '''
    return f"Weather at {location} is windy"

app = mcp.http_app(transport="streamable-http")
