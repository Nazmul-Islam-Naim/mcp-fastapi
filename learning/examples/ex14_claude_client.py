"""Claude দিয়ে MCP client: Claude নিজে ঠিক করে কোন tool কল করবে।

লাগবে: pip install anthropic, আর পরিবেশে ANTHROPIC_API_KEY (কোডে key লিখবেন না)।

ব্যবহার:
  python ex14_claude_client.py "2 আর 3 যোগ করো"                     # server.py (stdio)
  python ex14_claude_client.py "2 আর 3 যোগ করো" http://127.0.0.1:8001/mcp   # HTTP
"""

import asyncio
import os
import sys
from pathlib import Path

from anthropic import AsyncAnthropic
from mcp import Client, StdioServerParameters

MODEL = "claude-sonnet-5-5"
SERVER_PY = Path(__file__).resolve().parents[2] / "server.py"
MAX_ROUNDS = 10  # tool কলের অসীম লুপ ঠেকাতে


def mcp_tools_to_claude(mcp_tools) -> list[dict]:
    """adapter ১: MCP tool তালিকা → Claude-র `tools` ফরম্যাট (inputSchema → input_schema)"""
    return [
        {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
        for t in mcp_tools
    ]


async def ask(question: str, target, llm=None) -> str:
    llm = llm or AsyncAnthropic()  # ANTHROPIC_API_KEY পরিবেশ থেকে নেয়
    async with Client(target) as mcp:
        tools = mcp_tools_to_claude((await mcp.list_tools()).tools)  # ধাপ ১
        messages = [{"role": "user", "content": question}]

        for _ in range(MAX_ROUNDS):
            resp = await llm.messages.create(  # ধাপ ২: প্রশ্ন + tool তালিকা
                model=MODEL, max_tokens=1024, tools=tools, messages=messages
            )
            messages.append({"role": "assistant", "content": resp.content})

            if resp.stop_reason != "tool_use":  # ধাপ ৬: Claude-র চূড়ান্ত উত্তর
                return "".join(b.text for b in resp.content if b.type == "text")

            results = []
            for block in resp.content:  # ধাপ ৩: Claude বলেছে "এই tool কল করো"
                if block.type != "tool_use":
                    continue
                print(f"  [tool] {block.name}({block.input})")
                r = await mcp.call_tool(block.name, block.input)  # ধাপ ৪: MCP tools/call
                text = "".join(c.text for c in r.content if c.type == "text")
                print(f"  [ফল]  {text}")
                results.append(  # adapter ২: MCP ফল → Claude-র tool_result
                    {"type": "tool_result", "tool_use_id": block.id, "content": text, "is_error": r.is_error}
                )
            messages.append({"role": "user", "content": results})  # ধাপ ৫: ফল Claude-কে ফেরত

    return "(সীমা পেরিয়ে গেছে: Claude বারবার tool কল করছে)"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows কনসোলে বাংলা print-এর জন্য
    sys.stderr.reconfigure(encoding="utf-8")  # sys.exit-এর বার্তাও stderr-এ যায়
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY সেট করা নেই। যেমন: export ANTHROPIC_API_KEY=... (Git Bash)")
    question = sys.argv[1] if len(sys.argv) > 1 else "2 আর 3 যোগ করে ফল বলো"
    target = sys.argv[2] if len(sys.argv) > 2 else StdioServerParameters(
        command=sys.executable, args=[str(SERVER_PY)]
    )
    print("প্রশ্ন:", question)
    print("উত্তর:", asyncio.run(ask(question, target)))
