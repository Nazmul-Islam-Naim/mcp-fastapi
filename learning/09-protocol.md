# 09 — MCP কোন প্রোটোকল ব্যবহার করে?

**সংক্ষেপে:** মেসেজের ফরম্যাট **JSON-RPC 2.0**। সেই মেসেজ বহন করে **stdio** অথবা **Streamable HTTP** (transport)।

| স্তর | কী | কাজ |
|------|----|-----|
| ওপরে | MCP method (`tools/call`, `resources/read`...) | কী চাওয়া হচ্ছে |
| মাঝে | **JSON-RPC 2.0** | মেসেজ কেমন দেখতে |
| নিচে | stdio / Streamable HTTP | মেসেজ কীভাবে যাবে |

## JSON-RPC 2.0-এর তিন ধরনের মেসেজ

![JSON-RPC message types](images/jsonrpc-message.svg)

| ধরন | ফিল্ড | উত্তর আসে? |
|-----|-------|------------|
| Request | `jsonrpc`, `id`, `method`, `params` | হ্যাঁ (একই `id` সহ) |
| Response | `jsonrpc`, `id`, `result` **অথবা** `error` | – |
| Notification | `jsonrpc`, `method`, `params` (**`id` নেই**) | না |

`id` দিয়েই request আর response মেলানো হয়।

## আসল উদাহরণ
নিচের সবগুলো [ex03_tools.py](examples/ex03_tools.py) চালিয়ে stdin-এ পাঠিয়ে পাওয়া আসল আউটপুট (এক লাইনে একটি মেসেজ, এখানে সাজিয়ে দেখানো হলো)।

### ১) initialize (Client → Server)
```json
{"jsonrpc":"2.0","id":1,"method":"initialize",
 "params":{"protocolVersion":"2025-06-18","capabilities":{},
           "clientInfo":{"name":"test","version":"1"}}}
```
Server-এর উত্তর: সে কী কী পারে (capabilities):
```json
{"jsonrpc":"2.0","id":1,"result":{
  "protocolVersion":"2025-06-18",
  "capabilities":{"tools":{"listChanged":false},
                  "resources":{"listChanged":false,"subscribe":false},
                  "prompts":{"listChanged":false}},
  "serverInfo":{"name":"tools-demo","version":""}}}
```

### ২) initialized (Notification, উত্তর নেই)
```json
{"jsonrpc":"2.0","method":"notifications/initialized"}
```

### ৩) tools/call (Request → Response)
```json
{"jsonrpc":"2.0","id":3,"method":"tools/call",
 "params":{"name":"add","arguments":{"a":2,"b":3}}}
```
```json
{"jsonrpc":"2.0","id":3,"result":{
  "content":[{"type":"text","text":"5"}],
  "structuredContent":{"result":5},
  "isError":false}}
```

### ৪) tool-এর error
`divide(1, 0)` এ `ValueError` হলে এটা JSON-RPC `error` নয়, বরং স্বাভাবিক `result`-এর ভেতরে `isError: true` আসে। এতে AI মডেল error দেখে নিজেকে শুধরে নিতে পারে:
```json
{"jsonrpc":"2.0","id":4,"result":{
  "content":[{"type":"text","text":"Error executing tool divide"}],
  "isError":true}}
```
> প্রোটোকল-স্তরের ভুল (অজানা method, ভুল JSON) আসে `"error":{"code":-32601,"message":"..."}` আকারে।

## Lifecycle (জীবনচক্র)
1. `initialize` request: দুই পক্ষ প্রোটোকল ভার্সন ও capability মেলায় (**capability negotiation**)
2. `notifications/initialized`: client জানায় প্রস্তুত
3. স্বাভাবিক কাজ: `tools/list`, `tools/call`, `resources/read`...
4. সংযোগ বন্ধ (stdin বন্ধ বা HTTP সেশন শেষ)

## মূল method তালিকা

| দিক | method | কাজ |
|-----|--------|-----|
| Client → Server | `tools/list`, `tools/call` | tool দেখা ও চালানো |
| Client → Server | `resources/list`, `resources/read` | resource দেখা ও পড়া |
| Client → Server | `prompts/list`, `prompts/get` | prompt দেখা ও আনা |
| দুই দিকেই | `ping` | সংযোগ জীবিত কিনা |
| Server → Client | `sampling/createMessage` | সার্ভার client-এর AI-কে দিয়ে লেখাতে চায় |
| Server → Client | `roots/list` | client-এর অনুমোদিত ফোল্ডার জানতে চায় |

যোগাযোগ **দ্বিমুখী**: সার্ভারও client-কে request পাঠাতে পারে।

## Transport-এ মেসেজ কেমন
- **stdio:** প্রতিটি মেসেজ এক লাইন JSON, শেষে newline। তাই stdout-এ `print()` করলে প্রোটোকল ভেঙে যায়।
- **Streamable HTTP:** মেসেজ HTTP `POST`-এ যায়; উত্তর সাধারণ JSON বা SSE স্ট্রিম হতে পারে।

## REST বনাম MCP

| | REST | MCP |
|--|------|-----|
| ফরম্যাট | URL + HTTP verb | JSON-RPC method |
| সংযোগ | সাধারণত stateless | stateful সেশন (initialize আছে) |
| আবিষ্কার | আগে থেকে ডক পড়তে হয় | `tools/list` দিয়ে runtime-এ জানা যায় |
| দিক | client → server | দুই দিকেই |

## নিজে চালিয়ে দেখুন
Git Bash-এ, প্রজেক্ট রুট থেকে:
```bash
printf '%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}' \
 '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
 '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"add","arguments":{"a":2,"b":3}}}' \
 | ./.venv/Scripts/python.exe learning/examples/ex03_tools.py
```
> `divide` এর মতো ধীর কল দেখতে পাইপের শেষে `sleep 3` দিয়ে stdin খোলা রাখুন, নইলে সার্ভার উত্তর দেওয়ার আগেই বন্ধ হয়ে যেতে পারে।
