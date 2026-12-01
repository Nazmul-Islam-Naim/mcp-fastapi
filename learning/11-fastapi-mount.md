# 11 — FastAPI-তে MCP mount করা

লক্ষ্য: **একটাই অ্যাপ, একটাই পোর্ট**, যেখানে সাধারণ REST API আর MCP সার্ভার দুটোই চলবে।

| URL | কে সামলায় |
|-----|-----------|
| `GET /health`, `GET /api/add`, `/docs` | FastAPI (REST) |
| `POST /mcp` | MCP (Streamable HTTP) |

## কেন দরকার
`mcp.run(transport="streamable-http")` একটা আলাদা সার্ভার চালায়। কিন্তু আপনার যদি আগে থেকেই FastAPI অ্যাপ থাকে (লগইন, ডাটাবেস, REST), MCP-কে তার ভেতরেই বসানো যায়, আলাদা প্রসেস লাগে না।

## কোড
[examples/ex11_fastapi_mount.py](examples/ex11_fastapi_mount.py) (সংক্ষেপে):

```python
mcp = MCPServer("mounted-demo")

@mcp.tool()
def add(a: int, b: int) -> int: ...

mcp_app = mcp.streamable_http_app()            # ১) MCP-কে ASGI অ্যাপ বানাও

@asynccontextmanager
async def lifespan(_):                          # ২) session manager চালু করো
    async with mcp.session_manager.run():
        yield

app = FastAPI(lifespan=lifespan)

@app.get("/health")                             # ৩) সাধারণ REST route
def health(): return {"status": "ok"}

app.mount("/", mcp_app)                         # ৪) সবার শেষে mount
```

## চারটি জরুরি বিষয়

### ১) `streamable_http_app()`
`MCPServer`-কে একটা Starlette (ASGI) অ্যাপে রূপান্তর করে। ভেতরে endpoint থাকে `/mcp`।

### ২) lifespan (সবচেয়ে বেশি ভুল হয় এখানে)
Mount করা সাব-অ্যাপের নিজের lifespan FastAPI **চালায় না**। তাই `mcp.session_manager.run()` নিজে চালু করতে হয়, নইলে MCP রিকোয়েস্টে error আসে।

### ৩) কেন `"/"` এ mount, `"/mcp"` এ নয়
`app.mount("/mcp", mcp_app)` করলে `POST /mcp` কে সার্ভার `307` redirect করে `/mcp/`-এ পাঠায় (আসল রানে দেখা)। সব MCP client redirect মানে না। তাই `"/"` এ mount করা হয়েছে।

### ৪) mount সবার শেষে
`"/"` এ mount সব URL ধরে ফেলে। তাই `@app.get(...)` route গুলো আগে লিখুন, `app.mount("/", ...)` শেষে। নইলে `/health` আর `/docs` ঢাকা পড়ে যাবে।

## চালানো ও টেস্ট
```bash
./.venv/Scripts/python.exe learning/examples/ex11_fastapi_mount.py   # পোর্ট 8001
```
আসল রানের ফল:

| রিকোয়েস্ট | উত্তর |
|------------|-------|
| `GET /health` | `{"status":"ok"}` |
| `GET /api/add?a=2&b=3` | `{"result":5}` |
| `GET /docs` | `200` (Swagger UI) |
| MCP `initialize` → `tools/call add` | `5` |

MCP অংশ টেস্টের কমান্ড [07-transports.md](07-transports.md)-এর curl সেকশনের মতোই, শুধু URL `http://127.0.0.1:8001/mcp`। Inspector-এ transport "Streamable HTTP" বেছে ওই URL দিন।

Inspector UI-তে ধাপে ধাপে স্ক্রিনশটসহ দেখতে: [06-inspector.md](06-inspector.md)-এর "Inspector v2.17 UI" অংশ।

## সুবিধা
- একই ফাংশন (`add`) REST ও MCP দুই জায়গায় ব্যবহার করা যায়।
- FastAPI-র middleware, auth, CORS একই অ্যাপে।
- একটাই ডিপ্লয়, একটাই পোর্ট।

## সতর্কতা
- ইন্টারনেটে খুললে MCP endpoint-এও authentication লাগান ([07](07-transports.md)-এর নিরাপত্তা নোট দেখুন)।
- পোর্ট 8000 অন্য কিছু ব্যবহার করলে `Errno 10048` আসে, তাই এই উদাহরণ 8001 ব্যবহার করে।
