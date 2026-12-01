# MCP + FastAPI শেখার ফোল্ডার

প্রতিটি টপিকের একটি `.md` (ব্যাখ্যা) আছে। যেখানে চালানোর মতো কোড আছে, সেখানে `examples/` ফোল্ডারে `.py` উদাহরণ আছে। ডায়াগ্রাম ও স্ক্রিনশট `images/` ফোল্ডারে।

## টপিক তালিকা

| # | টপিক | ব্যাখ্যা | উদাহরণ | কী আছে |
|---|------|---------|---------|--------|
| 01 | MCP কী | [01-mcp-intro.md](01-mcp-intro.md) | – | Host/Client/Server, Tool/Resource/Prompt, ডায়াগ্রাম |
| 02 | সার্ভার সেটআপ | [02-server-setup.md](02-server-setup.md) | [ex02_server.py](examples/ex02_server.py) | ইনস্টল, সবচেয়ে ছোট সার্ভার |
| 03 | Tools | [03-tools.md](03-tools.md) | [ex03_tools.py](examples/ex03_tools.py) | `@mcp.tool()`, error হ্যান্ডলিং, কল-ফ্লো ডায়াগ্রাম |
| 04 | Resources | [04-resources.md](04-resources.md) | [ex04_resources.py](examples/ex04_resources.py) | static URI, `{name}` template, ফাইল পড়া |
| 05 | Prompts | [05-prompts.md](05-prompts.md) | [ex05_prompts.py](examples/ex05_prompts.py) | `@mcp.prompt()`, একাধিক প্যারামিটার |
| 06 | Inspector দিয়ে টেস্ট | [06-inspector.md](06-inspector.md) | – | Git Bash/PowerShell কমান্ড, **v2.17 UI-র ৮টি স্ক্রিনশট** (Tools, Prompts, Resources) |
| 07 | Transport (stdio / HTTP) | [07-transports.md](07-transports.md) | [ex07_http.py](examples/ex07_http.py) | Streamable HTTP, রাস্তার উপমা ছবি, **curl-এর আসল সেশন**, JSON বনাম SSE উত্তর |
| 08 | Claude Code-এ সংযোগ | [08-connect-claude.md](08-connect-claude.md) | – | `claude mcp add`, `.mcp.json` |
| 09 | প্রোটোকল (JSON-RPC 2.0) | [09-protocol.md](09-protocol.md) | [ex03_tools.py](examples/ex03_tools.py) | Request/Response/Notification, lifecycle, আসল JSON |
| 10 | Async Tools | [10-async-tools.md](10-async-tools.md) | [ex10_async.py](examples/ex10_async.py) | `async def`, `asyncio.gather`, `httpx` ছাঁচ |
| 11 | FastAPI-তে MCP mount | [11-fastapi-mount.md](11-fastapi-mount.md) | [ex11_fastapi_mount.py](examples/ex11_fastapi_mount.py) | REST + MCP এক অ্যাপে, lifespan, `"/"` এ mount |
| 12 | MCP Client ও মডেল-ওয়াইজ client | [12-mcp-client.md](12-mcp-client.md) | [ex13_client.py](examples/ex13_client.py), [ex14_claude_client.py](examples/ex14_claude_client.py), [ex15_multi_model_client.py](examples/ex15_multi_model_client.py) | client কী, ৬ ধাপের ফ্লো, adapter, **মডেল ছাড়া client**, **Claude দিয়ে client**, **Claude/OpenAI/Gemini পাশাপাশি (এক লুপ, তিন adapter)** |

**Real-life উদাহরণ:** [real-world/](real-world/README.md) (Support Assistant, ফিনটেক, নিরাপত্তা চেকলিস্ট, চালানো যায় এমন সার্ভার, পোর্ট `8002`)

## পড়ার ক্রম
- **শুরু:** ০১ → ০২ → ০৩ → ০৪ → ০৫ (তিন ধরনের ক্ষমতা)
- **টেস্ট:** ০৬ (Inspector), ০৮ (Claude Code)
- **গভীরে:** ০৭ → ০৯ (transport ও প্রোটোকল), তারপর ১০, ১১, ১২ (client)

## ছবি ও স্ক্রিনশট (`images/`)

| ফাইল | কোথায় ব্যবহৃত |
|------|----------------|
| `architecture.svg`, `primitives.svg`, `tool-call-flow.svg` | ০১, ০২, ০৩, ০৫ |
| `inspector-flow.svg`, `inspector-ui-01…08.png` | ০৬ |
| `transports.svg`, `road-analogy.svg` | ০৭ |
| `jsonrpc-message.svg` | ০৯ |
| `client-flow.svg` | ১২ |

## উদাহরণ চালানোর নিয়ম
প্রজেক্ট রুট (`mcp-fastapi`) থেকে, Git Bash-এ (`/` ব্যবহার করুন, `\` নয়):

```bash
npx @modelcontextprotocol/inspector ./.venv/Scripts/python.exe learning/examples/ex03_tools.py
```

### কোন উদাহরণ কোন পোর্টে
HTTP উদাহরণ দুটো একই সাথে চালালে পোর্ট সংঘর্ষ হয় (`Errno 10048`), তাই আলাদা রাখা হয়েছে:

| উদাহরণ | transport | URL |
|--------|-----------|-----|
| `ex07_http.py` | Streamable HTTP | `http://127.0.0.1:8000/mcp` |
| `ex11_fastapi_mount.py` | FastAPI-তে mount | `http://127.0.0.1:8001/mcp` (+ `/health`, `/docs`) |

বাকি সব উদাহরণ stdio-তে চলে, পোর্ট লাগে না।

## আলাদা সেটআপ লাগে যেসব উদাহরণে
- `ex14_claude_client.py`: `pip install anthropic` ও `ANTHROPIC_API_KEY` পরিবেশ-ভেরিয়েবল।
- `ex15_multi_model_client.py`: `pip install anthropic openai google-genai` (যেগুলো লাগে) ও `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`। যে মডেলের key নেই সেটা বাদ যায়।
- key কোডে বা ডকে লিখবেন না, চ্যাটেও শেয়ার করবেন না।

## মনে রাখার বিষয়
- stdio সার্ভারে `print()` করবেন না, প্রোটোকল ভেঙে যায় ([07](07-transports.md))।
- Inspector চালালে টার্মিনালে API token ছাপা হয়, সেটা শেয়ার বা স্ক্রিনশটে রাখবেন না ([06](06-inspector.md))।
- Inspector-এর UI ভার্সনভেদে আলাদা। ০৬ নম্বরে v2.17-এর ধাপ আছে।
