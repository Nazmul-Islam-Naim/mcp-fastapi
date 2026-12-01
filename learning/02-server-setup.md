# 02 — সার্ভার সেটআপ

![MCP architecture](images/architecture.svg)

## ইনস্টল
```bash
python -m venv .venv
./.venv/Scripts/python.exe -m pip install mcp
```

## সবচেয়ে ছোট সার্ভার
[examples/ex02_server.py](examples/ex02_server.py):

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("my-first-server")   # সার্ভারের নাম

if __name__ == "__main__":
    mcp.run()                         # ডিফল্ট transport: stdio
```

- `MCPServer("নাম")` — সার্ভার অবজেক্ট তৈরি। নামটা client-এ দেখায়।
- `mcp.run()` — সার্ভার চালু করে ও client-এর অনুরোধের অপেক্ষা করে।
- `if __name__ == "__main__"` — ফাইল সরাসরি চালালেই শুধু সার্ভার চালু হবে।

> সার্ভার চালালে টার্মিনালে কিছু দেখাবে না, কারণ stdio মোডে সে client-এর ইনপুটের অপেক্ষায় থাকে। টেস্ট করতে [Inspector](06-inspector.md) ব্যবহার করুন।

## কোড স্টাইলের টিপ
লাইনের শেষে `;` লাগবে না (`mcp = MCPServer("x");` কাজ করে, কিন্তু Python-এ অপ্রয়োজনীয়)।

পরের ধাপ: [03-tools.md](03-tools.md)
