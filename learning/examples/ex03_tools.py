from mcp.server.mcpserver import MCPServer

mcp = MCPServer("tools-demo")


@mcp.tool()
def add(a: int, b: int) -> int:
    """দুটি পূর্ণসংখ্যা যোগ করে"""
    return a + b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """a কে b দিয়ে ভাগ করে"""
    if b == 0:
        raise ValueError("শূন্য দিয়ে ভাগ করা যায় না")
    return a / b


@mcp.tool()
def greet(name: str, excited: bool = False) -> str:
    """নাম ধরে শুভেচ্ছা জানায়। excited=True হলে বিস্ময়বোধক চিহ্ন যোগ হয়"""
    return f"Hello {name}" + ("!" if excited else ".")


if __name__ == "__main__":
    mcp.run()
