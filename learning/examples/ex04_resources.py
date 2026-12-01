from pathlib import Path

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("resources-demo")


@mcp.resource("study-version://")
def study_version() -> str:
    """স্ট্যাটিক resource"""
    return "Study version: v1.0.0"


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Template resource: {name} ফাংশনের প্যারামিটারের সাথে মেলে"""
    return f"Hello Mr. {name}"


@mcp.resource("notes://{filename}")
def read_note(filename: str) -> str:
    """notes/ ফোল্ডার থেকে ফাইল পড়ে"""
    notes_dir = Path(__file__).parent / "notes"
    path = (notes_dir / filename).resolve()
    if notes_dir.resolve() not in path.parents:  # পাথ ট্রাভার্সাল ঠেকাতে
        raise ValueError("অনুমতি নেই")
    return path.read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
