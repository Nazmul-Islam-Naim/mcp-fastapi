from mcp.server.mcpserver import MCPServer

mcp = MCPServer("mcp-demo-fastapi");

@mcp.tool()
def add(a:int, b:int)->int:
    """ add two numbers """
    return a + b

@mcp.resource("study-version://")
def mcp_study_version():
    """ read study version"""
    return "Study version: v1.0.0"

@mcp.resource("greeting://{name}") 
def get_greeting(name: str)->str: 
    """ show greeting for this name """
    return f"Hello Mr. {name}"

@mcp.prompt()
def review_code(code: str)->str: 
    """ review this code """
    return f"Please review this code:\n\n{code}"

if __name__ == "__main__":
    mcp.run()


