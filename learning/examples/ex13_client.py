"""মডেল ছাড়া সাধারণ MCP client।

ব্যবহার:
  python ex13_client.py                              # server.py কে সাবপ্রসেস হিসেবে চালায় (stdio)
  python ex13_client.py http://127.0.0.1:8001/mcp    # চালু থাকা HTTP সার্ভারে যুক্ত হয়
"""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVER_PY = Path(__file__).resolve().parents[2] / "server.py"


async def main(target: str | StdioServerParameters) -> None:
    # async with: ঢুকলে initialize হয়, বেরোলে সংযোগ বন্ধ হয়
    async with Client(target) as client:
        print("সার্ভার:", client.server_info.name)

        # ১) tool তালিকা (tools/list)
        tools = await client.list_tools()
        print("\n[tools]")
        for t in tools.tools:
            print(f"  {t.name}: {t.description}  schema={t.input_schema['properties'].keys()}")

        # ২) tool কল (tools/call)
        result = await client.call_tool("add", {"a": 2, "b": 3})
        print("\n[call add(2,3)]", result.content[0].text, "| isError =", result.is_error)

        # ৩) resource পড়া (resources/read)
        res = await client.read_resource("study-version://")
        print("\n[resource study-version://]", res.contents[0].text)
        res = await client.read_resource("greeting://Rahim")
        print("[resource greeting://Rahim]", res.contents[0].text)

        # ৪) prompt আনা (prompts/get)
        prompt = await client.get_prompt("review_code", {"code": "print('hi')"})
        print("\n[prompt review_code]")
        for m in prompt.messages:
            print(f"  role={m.role}:", m.content.text.replace("\n", " "))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows কনসোলে বাংলা print-এর জন্য (cp1252 পারে না)
    if len(sys.argv) > 1:
        target = sys.argv[1]  # URL → Streamable HTTP
    else:
        target = StdioServerParameters(command=sys.executable, args=[str(SERVER_PY)])
    asyncio.run(main(target))
