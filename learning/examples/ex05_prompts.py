from mcp.server.mcpserver import MCPServer

mcp = MCPServer("prompts-demo")


@mcp.prompt()
def review_code(code: str) -> str:
    """কোড রিভিউ প্রম্পট"""
    return f"Please review this code:\n\n{code}"


@mcp.prompt()
def translate(text: str, language: str = "Bangla") -> str:
    """টেক্সট অনুবাদের প্রম্পট"""
    return f"Translate the following text to {language}:\n\n{text}"


@mcp.prompt()
def explain_error(error: str) -> str:
    """error মেসেজ ব্যাখ্যার প্রম্পট"""
    return f"Explain this error in simple words and suggest a fix:\n\n{error}"


if __name__ == "__main__":
    mcp.run()
