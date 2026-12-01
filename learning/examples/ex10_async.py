import asyncio
import time

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("async-demo")


@mcp.tool()
async def slow_add(a: int, b: int, delay: float = 1.0) -> int:
    """delay সেকেন্ড অপেক্ষা করে a + b ফেরত দেয় (async: অপেক্ষার সময় সার্ভার আটকে থাকে না)"""
    await asyncio.sleep(delay)
    return a + b


async def _fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)  # ধরুন এটা API কল
    return f"{name} ok"


@mcp.tool()
async def fetch_all() -> list[str]:
    """তিনটি কাজ একসাথে চালায়: মোট সময় ~1 সেকেন্ড, 3 সেকেন্ড নয়"""
    start = time.perf_counter()
    results = await asyncio.gather(_fetch("A", 1), _fetch("B", 1), _fetch("C", 1))
    return [*results, f"took {time.perf_counter() - start:.1f}s"]


if __name__ == "__main__":
    mcp.run()
