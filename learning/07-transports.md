# 07 — Transport: stdio বনাম HTTP

Transport হলো client ও server-এর যোগাযোগের পথ।

![stdio vs HTTP](images/transports.svg)

| | stdio | Streamable HTTP |
|--|-------|-----------------|
| কীভাবে | client সার্ভারকে সাবপ্রসেস হিসেবে চালায়, stdin/stdout-এ কথা হয় | সার্ভার ওয়েব সার্ভার হিসেবে চলে, URL দিয়ে যোগাযোগ |
| কোথায় | নিজের কম্পিউটারে | রিমোট / একাধিক ইউজার |
| সেটআপ | সহজ (ডিফল্ট) | পোর্ট, URL লাগে |
| কখন | লোকাল ডেভেলপমেন্ট | ডিপ্লয় করলে |

## Streamable HTTP আলাদা প্রোটোকল নয়
HTTP হলো প্রোটোকল (রাস্তা)। Streamable HTTP হলো সেই রাস্তায় MCP চালানোর নিয়ম। ভেতরের মালপত্র JSON-RPC মেসেজ।

![রাস্তার উদাহরণ](images/road-analogy.svg)

## stdio (ডিফল্ট)
```python
mcp.run()                         # = stdio
```
**সতর্কতা:** stdio মোডে `print()` করবেন না! stdout-ই প্রোটোকলের চ্যানেল, `print` করলে মেসেজ নষ্ট হয়। ডিবাগ লগ `stderr`-এ দিন:
```python
import sys
print("debug", file=sys.stderr)
```

## HTTP
```python
mcp.run(transport="streamable-http")
```
সার্ভার চালু হলে সাধারণত `http://127.0.0.1:8000/mcp`-এ পাওয়া যায়।
Inspector-এ transport "Streamable HTTP" বেছে ওই URL দিন।

উদাহরণ: [examples/ex07_http.py](examples/ex07_http.py)

## curl দিয়ে আসল সেশন
সার্ভার চালু রেখে (`./.venv/Scripts/python.exe learning/examples/ex07_http.py`) অন্য টার্মিনালে। নিচের আউটপুট আসল রান থেকে নেওয়া (সংক্ষেপিত)।

```bash
H='-H Content-Type:application/json -H Accept:application/json,text/event-stream'
```

**১) initialize** → `200`, `content-type: text/event-stream`, আর `mcp-session-id` header:
```bash
curl -i $H http://127.0.0.1:8000/mcp -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'
```
```
HTTP/1.1 200 OK
content-type: text/event-stream
mcp-session-id: 3369b8419f5949ebb2dc02fb01881964

event: message
data: {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18","serverInfo":{"name":"http-demo",...}}}
```

**সেশন id সংরক্ষণ (জরুরি):** `curl` নিজে id মনে রাখে না। উত্তরের `mcp-session-id` header নিয়ে `$SID`-তে রাখুন, নইলে পরের কলগুলোতে `400 Missing session ID` আসবে। সবচেয়ে সহজ উপায়, ধাপ ১ এর বদলে এটা চালান:
```bash
SID=$(curl -s -D - -o /dev/null $H http://127.0.0.1:8000/mcp -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}' | grep -i '^mcp-session-id' | awk '{print $2}' | tr -d '\r')
echo $SID
```
> `$H` আর `$SID` শুধু ওই টার্মিনালে থাকে। নতুন টার্মিনাল খুললে আবার সেট করতে হবে।

**২) initialized notification** → `202 Accepted`, body খালি:
```bash
curl -i $H -H "Mcp-Session-Id: $SID" http://127.0.0.1:8000/mcp -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```
```
HTTP/1.1 202 Accepted
content-length: 0
```

**৩) tool কল**
```bash
curl -i $H -H "Mcp-Session-Id: $SID" http://127.0.0.1:8000/mcp -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
```
```
HTTP/1.1 200 OK
content-type: text/event-stream

event: message
data: {"jsonrpc":"2.0","id":2,"result":{"content":[{"text":"pong","type":"text"}],"isError":false,"structuredContent":{"result":"pong"}}}
```
### উত্তর দুই রকম মোড়কে আসতে পারে
`POST`-এর উত্তরে ভেতরের JSON একই থাকে, শুধু মোড়ক আলাদা হতে পারে:

| রকম | `content-type` | চেহারা | উপমা |
|-----|----------------|--------|------|
| ১ | `application/json` | body-তে সরাসরি JSON, এক ঝটকায় শেষ | চিঠি |
| ২ | `text/event-stream` | `event: message` + `data: {JSON}`, সংযোগ খোলা থাকে | ফোন কল |

```
# রকম ১                                  # রকম ২
content-type: application/json           content-type: text/event-stream

{"jsonrpc":"2.0","id":2,...}             event: message
                                         data: {"jsonrpc":"2.0","id":2,...}
```

**এই SDK সবসময় রকম ২ দেয়**, `ping`-এর মতো ছোট কাজেও (একটাই `event: message` আসে)। স্পেকে দুটোই বৈধ।

- **curl-এ পড়ার সময়:** `data: ` লেখাটা বাদ দিন, ভেতরের JSON-ই আসল উত্তর।
- **Claude Code / Inspector:** নিজেই দুটো সামলায়, আপনাকে কিছু করতে হবে না।
- **নিজে client লিখলে:** `content-type` দেখে দুই রকমের জন্যই কোড রাখতে হবে।

**৪) `Mcp-Session-Id` ছাড়া** → `400`:
```
{"jsonrpc":"2.0","id":null,"error":{"code":-32600,"message":"Bad Request: Missing session ID"}}
```

**৫) `DELETE`** → `200`, সেশন শেষ। এরপর একই id দিয়ে কল করলে **৬) `404`**:
```
{"jsonrpc":"2.0","id":null,"error":{"code":-32600,"message":"Session not found"}}
```

> সঠিক প্যারামিটারের নাম SDK ভার্সনে বদলাতে পারে। না চললে চেক করুন:
> `./.venv/Scripts/python.exe -c "from mcp.server.mcpserver import MCPServer; help(MCPServer.run)"`

পরের ধাপ: [08-connect-claude.md](08-connect-claude.md)
