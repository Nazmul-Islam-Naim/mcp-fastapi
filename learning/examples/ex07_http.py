from mcp.server.mcpserver import MCPServer

mcp = MCPServer("http-demo")


@mcp.tool()
def ping() -> str:
    """সার্ভার জীবিত কিনা পরীক্ষা করে"""
    return "pong"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")  # URL: http://127.0.0.1:8000/mcp
