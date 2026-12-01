# 10 — Async Tools

Tool-এ `def`-এর বদলে `async def` লিখলেই সেটা async tool। কিছু বদলাতে হয় না: `@mcp.tool()`, টাইপ হিন্ট, docstring আগের মতোই।

```python
@mcp.tool()
async def slow_add(a: int, b: int, delay: float = 1.0) -> int:
    """delay সেকেন্ড অপেক্ষা করে a + b ফেরত দেয়"""
    await asyncio.sleep(delay)
    return a + b
```

## কখন async লাগে
যখন tool-কে **অপেক্ষা করতে হয়**: API কল, ডাটাবেস কুয়েরি, ফাইল/নেটওয়ার্ক I/O।

| কাজের ধরন | কী লিখবেন |
|-----------|-----------|
| শুধু গণনা (`a + b`) | সাধারণ `def` |
| অপেক্ষার কাজ (HTTP, DB) | `async def` + `await` |

`await` এর জায়গায় সার্ভার অন্য কাজ করার সুযোগ পায়, আটকে থাকে না।

## একসাথে একাধিক কাজ: `asyncio.gather`
[examples/ex10_async.py](examples/ex10_async.py)-এর `fetch_all`:

```python
results = await asyncio.gather(_fetch("A", 1), _fetch("B", 1), _fetch("C", 1))
```

| পদ্ধতি | মোট সময় |
|--------|----------|
| একটার পর একটা `await` | ~3 সেকেন্ড |
| `asyncio.gather` | ~1 সেকেন্ড |

আসল রান করে পাওয়া উত্তর: `["A ok","B ok","C ok","took 1.0s"]`।

## আসল API কলের ছাঁচ
`httpx` (MCP SDK-র সাথেই ইনস্টল হয়):

```python
import httpx

@mcp.tool()
async def get_status(url: str) -> int:
    """একটি URL-এর HTTP status code ফেরত দেয়"""
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
        return r.status_code
```
`timeout` সবসময় দিন, নইলে ধীর সার্ভারে tool ঝুলে থাকবে।

## সাধারণ ভুল
- **`async def`-এর ভেতরে `time.sleep()` বা `requests.get()`:** এগুলো পুরো সার্ভার আটকে দেয়। `await asyncio.sleep()` আর `httpx.AsyncClient` ব্যবহার করুন।
- **`await` ভুলে যাওয়া:** `asyncio.sleep(1)` শুধু লিখলে কিছুই অপেক্ষা করে না।
- **stdio-তে `print()`:** এখানেও নিষেধ ([07](07-transports.md) দেখুন)।

## চালিয়ে দেখুন
```bash
npx @modelcontextprotocol/inspector ./.venv/Scripts/python.exe learning/examples/ex10_async.py
```
Tools ট্যাবে `fetch_all` চালান: প্রায় ১ সেকেন্ডে তিনটি উত্তর আসবে।
