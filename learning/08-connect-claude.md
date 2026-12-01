# 08 — Claude Code-এ সার্ভার যুক্ত করা

## কমান্ড দিয়ে (stdio সার্ভার)
প্রজেক্ট ফোল্ডারে বসে:

```bash
claude mcp add mcp-demo -- "F:/naim/learning/mcp-fastapi/.venv/Scripts/python.exe" "F:/naim/learning/mcp-fastapi/server.py"
```
- `--` এর পরের অংশ হলো সার্ভার চালানোর কমান্ড।
- **পুরো (absolute) পাথ** দিন, কারণ Claude অন্য ডিরেক্টরি থেকে চালাতে পারে।

## `.mcp.json` ফাইল দিয়ে (প্রজেক্ট-স্কোপ)
```json
{
  "mcpServers": {
    "mcp-demo": {
      "command": "F:/naim/learning/mcp-fastapi/.venv/Scripts/python.exe",
      "args": ["F:/naim/learning/mcp-fastapi/server.py"]
    }
  }
}
```
JSON-এ `\` লিখতে হলে `\\` দিতে হয়, তাই `/` ব্যবহার করাই সহজ।

## HTTP সার্ভার হলে
```bash
claude mcp add --transport http mcp-demo http://127.0.0.1:8000/mcp
```

## যাচাই
```bash
claude mcp list
```
Claude Code-এর ভেতরে `/mcp` লিখে স্ট্যাটাস দেখুন। তারপর বলুন "add tool দিয়ে 5 আর 7 যোগ করো", Claude আপনার `add` tool কল করবে।

## শেখার পথ (এরপর কী?)
- আসল API/ডাটাবেস tool হিসেবে যুক্ত করুন (যেমন `httpx` দিয়ে API কল)
- `async def` tool লিখুন
- FastAPI অ্যাপের ভেতরে MCP mount করুন (একই প্রজেক্টে REST + MCP)
