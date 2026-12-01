# 12 — MCP Client ও "মডেল-ওয়াইজ" client

> **যাচাইয়ের অবস্থা:**
> - "মডেল ছাড়া সাধারণ client" (`ex13`): আসলে চালানো হয়েছে।
> - "Claude দিয়ে client" (`ex14`): নকল Claude দিয়ে লুপ যাচাই হয়েছে, **আসল Claude API কল চালানো হয়নি** (API key ছিল না)।
> - "একাধিক মডেল" (`ex15`): তিন adapter-ই আসল MCP সার্ভারে stub মডেল দিয়ে যাচাই হয়েছে; OpenAI/Gemini-র ফিল্ডের নাম অফিসিয়াল ডকের সাথে মেলানো হয়েছে। **কোনো কোম্পানির আসল API কল চালানো হয়নি।**
> - ওপরের "মডেল-ওয়াইজ তুলনা টেবিল"-এর Gemini অংশ (`function_declarations` ইত্যাদি) পুরনো স্মৃতি থেকে লেখা ছিল। সঠিক ও যাচাই করা তুলনা `ex15` অংশের টেবিলে।
> - API বদলায়, ব্যবহারের আগে অফিসিয়াল ডক দেখুন।

## এক নজরে (সারাংশ)

**১. কথোপকথনের পথ**
```
Client ──(JSON-RPC 2.0, stdio বা Streamable HTTP দিয়ে)──▶ Server
```

**২. tool চালানোর ধাপ**
1. **Model** ঠিক করে কোন tool লাগবে (শুধু বলে, নিজে চালায় না)।
2. **Client** সেই tool সার্ভারে চালায় (`tools/call`)।
3. **Server** ফল পাঠায় **JSON-RPC 2.0** ফরম্যাটে।
4. Client ফল model-কে ফেরত দেয়, model চূড়ান্ত উত্তর বানায়।

```
Model ──"add কল করো"──▶ Client ──tools/call──▶ Server
Model ◀──────ফল────── Client ◀──JSON-RPC ফল── Server
```

**৩. মডেল অনুযায়ী client-এর গঠন আলাদা হতে পারে**
- MCP অংশ (`list_tools`, `call_tool`) সব মডেলে এক।
- মডেলের দিক (tool তালিকা পাঠানো, "কল করো" পড়া, ফল ফেরত) Claude/OpenAI/Gemini-তে আলাদা। এটুকু বদলানোর কোডই **adapter**।
- সার্ভার একটাই থাকে। আলাদা হয় শুধু adapter, পুরো client নয়।
- Claude Code/Desktop-এর মতো তৈরি অ্যাপে নিজে client লিখতেই হয় না।

### Client বনাম Adapter

| | **Client** (পুরো অ্যাপ) | **Adapter** (client-এর ভেতরের একটা অংশ) |
|---|---|---|
| কী | MCP সার্ভার আর AI মডেলের মাঝের পুরো প্রোগ্রাম | শুধু একটা মডেলের ফরম্যাট বদলানোর ছোট কোড |
| কাজ | সার্ভারে যুক্ত হওয়া, tool তালিকা আনা, লুপ চালানো, `call_tool` করা, মডেলকে ডাকা | MCP tool ↔ ওই মডেলের ফরম্যাটে অনুবাদ |
| সংখ্যা | একটা অ্যাপ | মডেল প্রতি একটা |
| মডেল বদলালে | একই থাকে | বদলায় (বা নতুন একটা যোগ হয়) |
| `ex15`-এ | পুরো ফাইল: `main()`, `run()` লুপ, `mcp.Client(...)` | `ClaudeAdapter`, `OpenAIAdapter`, `GeminiAdapter` |

সম্পর্ক: **client-এর ভেতরে adapter থাকে** (client *has* adapter)। উপমা: client হলো পুরো ল্যাপটপ, adapter হলো চার্জারের প্লাগ-অ্যাডাপ্টার। দেশ (মডেল) বদলালে অ্যাডাপ্টার বদলান, ল্যাপটপ নয়।

## MCP client কী
আপনার লেখা MCP সার্ভারের সাথে কথা বলে এমন প্রোগ্রামই **client**। এতদিন আমরা এগুলো client হিসেবে ব্যবহার করেছি:

| client | কে বানিয়েছে |
|--------|--------------|
| Inspector | MCP টিম ([06](06-inspector.md)) |
| `curl` | হাতে JSON-RPC পাঠানো ([07](07-transports.md)) |
| Claude Code / Desktop | Anthropic ([08](08-connect-claude.md)) |

নিজের অ্যাপ বা চ্যাটবট বানালে তার ভেতরেই একটা client লিখতে হয়।

## কেন মাঝখানে client লাগে
AI মডেল (Claude, GPT, Gemini) JSON-RPC বা MCP বোঝে না। সে শুধু নিজের কোম্পানির API-র ফরম্যাট বোঝে। **client অ্যাপ অনুবাদকের কাজ করে:** এক হাতে MCP সার্ভার, অন্য হাতে মডেল API।

## ৬ ধাপের ফ্লো

![Client flow](images/client-flow.svg)

| ধাপ | কী হয় |
|-----|--------|
| ১ | client সার্ভারকে `tools/list` পাঠায়, `add(a, b)` পায় |
| ২ | ইউজারের প্রশ্ন ("2 আর 3 যোগ করো") আর tool তালিকা মডেলকে পাঠায় |
| ৩ | মডেল উত্তর দেয়: "`add(2, 3)` কল করো" |
| ৪ | client সার্ভারে `tools/call add {a:2, b:3}` পাঠায়, ফল `5` পায় |
| ৫ | ফল `5` মডেলকে ফেরত দেয় |
| ৬ | মডেল চূড়ান্ত উত্তর বানায়: "যোগফল 5" |

**মডেল নিজে কোনো tool চালায় না।** সে শুধু বলে কোনটা চালাতে হবে। চালায় client। ধাপ ২-৫ একাধিকবার ঘুরতে পারে।

## "মডেল-ওয়াইজ" মানে কী
- **MCP-র দিকটা সব মডেলে এক:** `tools/list`, `tools/call` ([09](09-protocol.md))।
- **মডেলের দিকটা কোম্পানিভেদে আলাদা।** প্রতিটির tool-calling ফরম্যাট নিজস্ব:

| | Claude | OpenAI (GPT) | Gemini |
|---|--------|--------------|--------|
| tool তালিকা পাঠানো | `tools=[{name, description, input_schema}]` | `tools=[{type:"function", function:{name, description, parameters}}]` | `function_declarations` |
| মডেল "কল করো" বলে | উত্তরে `tool_use` ব্লক | `tool_calls` | `function_call` |
| ফল ফেরত দেওয়া | `tool_result` ব্লক | `role: "tool"` মেসেজ | `function_response` |

MCP tool-এর `inputSchema` আর ওপরের schema প্রায় একই JSON Schema। তাই প্রতিটি মডেলের জন্য client-এ ছোট একটা **adapter** লাগে:

```
MCP tool তালিকা ──adapter──▶ মডেলের tool ফরম্যাট
মডেলের "কল করো" ──adapter──▶ MCP tools/call
```

একটাই MCP সার্ভার থাকে, মডেল বদলালে শুধু adapter বদলায়। এটাই "মডেল অনুযায়ী আলাদা client" কথাটার মানে।

## কখন নিজে client লিখতে হয়

| পরিস্থিতি | নিজে client লাগবে? |
|-----------|---------------------|
| Claude Code / Desktop-এ সার্ভার যুক্ত করা | না, তৈরিই আছে |
| Inspector-এ টেস্ট | না |
| নিজের চ্যাটবট / অ্যাপ বানানো, যা MCP tool ব্যবহার করবে | **হ্যাঁ** |
| সার্ভার ছাড়া শুধু tool কল করে দেখা (মডেল ছাড়া) | হ্যাঁ, তবে সেটা সাধারণ MCP client, মডেল লাগে না |

## কোড: মডেল ছাড়া সাধারণ client
[examples/ex13_client.py](examples/ex13_client.py): কোনো AI মডেল বা API key লাগে না। এটা শুধু MCP সার্ভারের সাথে যুক্ত হয়ে tool, resource ও prompt ব্যবহার করে। ওপরের ৬ ধাপের "মডেল" অংশ বাদ দিলে যা থাকে, ঠিক সেটাই (ধাপ ১ ও ৪)।

```python
from mcp import Client, StdioServerParameters

async with Client(StdioServerParameters(command=sys.executable, args=["server.py"])) as client:
    tools  = await client.list_tools()                              # tools/list
    result = await client.call_tool("add", {"a": 2, "b": 3})        # tools/call
    res    = await client.read_resource("greeting://Rahim")         # resources/read
    prompt = await client.get_prompt("review_code", {"code": "x"})  # prompts/get
```

- `async with` ঢুকলেই `initialize` হয়ে যায় ([09](09-protocol.md)-এর lifecycle), বেরোলে সংযোগ বন্ধ।
- `Client(...)`-এ কী দেবেন তা transport ঠিক করে: `StdioServerParameters(...)` দিলে সার্ভারকে সাবপ্রসেস হিসেবে চালায় (stdio), URL স্ট্রিং দিলে Streamable HTTP।

**চালানো** (প্রজেক্ট রুট থেকে):
```bash
# stdio: client নিজেই server.py চালু করে
./.venv/Scripts/python.exe learning/examples/ex13_client.py

# HTTP: আগে অন্য টার্মিনালে ex11_fastapi_mount.py চালু রাখুন
./.venv/Scripts/python.exe learning/examples/ex13_client.py http://127.0.0.1:8001/mcp
```

আসল রানের আউটপুট (দুই মোডেই একই ফল; শুধু সার্ভারের নাম আলাদা):
```
সার্ভার: mcp-demo-fastapi

[tools]
  add:  add two numbers   schema=dict_keys(['a', 'b'])

[call add(2,3)] 5 | isError = False

[resource study-version://] Study version: v1.0.0
[resource greeting://Rahim] Hello Mr. Rahim

[prompt review_code]
  role=user: Please review this code:  print('hi')
```

> **Windows-এ বাংলা print:** কনসোলের ডিফল্ট `cp1252` এনকোডিং বাংলা ছাপতে পারে না (`UnicodeEncodeError`)। তাই কোডে `sys.stdout.reconfigure(encoding="utf-8")` আছে।

এই client-এ মডেল যোগ করলেই ওপরের পুরো ৬ ধাপের ফ্লো হয়: মডেলকে `tools` তালিকা দিতে হবে আর তার "কল করো" অনুরোধ `call_tool`-এ পাঠাতে হবে। সেটাই মডেল-ওয়াইজ adapter-এর কাজ।

## কোড: Claude দিয়ে client
[examples/ex14_claude_client.py](examples/ex14_claude_client.py): ওপরের ৬ ধাপের পুরোটা। Claude নিজে ঠিক করে কোন tool কল করবে।

**লাগবে:** `pip install anthropic` এবং পরিবেশে `ANTHROPIC_API_KEY` (কোডে key লিখবেন না, চ্যাটেও শেয়ার করবেন না)।

কোডের মূল দুটো adapter (এটাই "মডেল-ওয়াইজ" অংশ):

```python
# adapter ১: MCP tool তালিকা → Claude-র ফরম্যাট
def mcp_tools_to_claude(mcp_tools):
    return [{"name": t.name, "description": t.description or "",
             "input_schema": t.input_schema} for t in mcp_tools]      # inputSchema → input_schema

# লুপ: Claude "tool_use" বললে MCP-তে কল করে ফল ফেরত দাও
resp = await llm.messages.create(model=MODEL, max_tokens=1024, tools=tools, messages=messages)
while resp.stop_reason == "tool_use":
    for block in resp.content:
        if block.type == "tool_use":
            r = await mcp.call_tool(block.name, block.input)          # MCP tools/call
            # adapter ২: MCP ফল → Claude-র tool_result
            {"type": "tool_result", "tool_use_id": block.id, "content": text, "is_error": r.is_error}
```

**চালানো:**
```bash
export ANTHROPIC_API_KEY=...        # Git Bash; আপনার নিজের key
./.venv/Scripts/python.exe learning/examples/ex14_claude_client.py "2 আর 3 যোগ করো"
# HTTP সার্ভারে: শেষে URL যোগ করুন (আগে ex11 চালু রাখুন)
./.venv/Scripts/python.exe learning/examples/ex14_claude_client.py "2 আর 3 যোগ করো" http://127.0.0.1:8001/mcp
```

**যা যাচাই হয়েছে ও যা হয়নি:**
- **হয়েছে:** নকল (stub) Claude দিয়ে পুরো লুপ চালানো হয়েছে, আসল MCP সার্ভারের সাথে। adapter ঠিকঠাক `add` tool-কে Claude-ফরম্যাটে (`name`, `description`, `input_schema`) দিয়েছে, আর `tool_use` পেয়ে সার্ভারে `add(2,3)` কল করে `tool_result` (`"5"`, `is_error: False`) ফেরত পাঠিয়েছে। key না থাকলে পরিষ্কার বার্তা দিয়ে থামে।
- **হয়নি:** **আসল Claude API কল চালানো হয়নি**, কারণ এই পরিবেশে `ANTHROPIC_API_KEY` ছিল না। তাই Claude-র আসল উত্তর, মডেলের নাম `claude-sonnet-5-5` গ্রহণযোগ্য কিনা, আর আপনার অ্যাকাউন্টে ব্যবহার করা যায় কিনা, এসব নিশ্চিত নয়। না চললে `MODEL` বদলে দিন।

**সীমা:** `MAX_ROUNDS = 10` রাখা হয়েছে, নইলে মডেল বারবার tool কল করলে লুপ থামত না (আর প্রতি রাউন্ডে খরচ হয়)।

## কোড: একাধিক মডেলের পাশাপাশি client
[examples/ex15_multi_model_client.py](examples/ex15_multi_model_client.py): **একই MCP সার্ভার, তিন মডেল** (Claude, OpenAI, Gemini)। এটাই "মডেল-ওয়াইজ client"।

### গঠন
প্রতিটি মডেলের জন্য একটা ছোট adapter ক্লাস, সবার একই দুটো কাজ:

| মেথড | কাজ |
|------|-----|
| `__init__` | MCP tool তালিকাকে ওই মডেলের ফরম্যাটে সাজায় |
| `step()` | মডেলকে ডাকে, `(টেক্সট, [ToolCall])` ফেরত দেয় |
| `add_results()` | tool-এর ফল মডেলের নিজস্ব ফরম্যাটে ইতিহাসে যোগ করে |

আর **একটাই লুপ `run()`** সব মডেল চালায়। MCP-র `call_tool` কল সেখানে একবারই লেখা:

```python
async def run(adapter, mcp):
    for _ in range(MAX_ROUNDS):
        text, calls = await adapter.step()          # মডেল-নির্ভর
        if not calls:
            return text
        results = [(c, await mcp.call_tool(c.name, c.args)) for c in calls]   # MCP, সব মডেলে এক
        adapter.add_results(results)                # মডেল-নির্ভর
```

### তিন মডেলের পার্থক্য (কোডে যা সত্যিই আলাদা)

| | Claude | OpenAI (Chat Completions) | Gemini (`google-genai`) |
|---|--------|--------------------------|-------------------------|
| tool ঘোষণা | `{name, description, input_schema}` | `{"type":"function","function":{name, description, parameters}}` | `FunctionDeclaration(parameters_json_schema=...)` |
| MCP `inputSchema` যায় | `input_schema`-এ | `parameters`-এ | `parameters_json_schema`-এ |
| "কল করো" আসে | `tool_use` ব্লক (`input` ডিকশনারি) | `message.tool_calls` (`arguments` **JSON স্ট্রিং**, তাই `json.loads`) | `response.function_calls` (`args` ডিকশনারি) |
| ফল ফেরত | `tool_result` ব্লক, `is_error` আছে | `{"role":"tool","tool_call_id":...}`, `is_error` নেই | `FunctionResponse(id, name, response={"result":...})` |
| ইতিহাসে আগে যোগ | assistant মেসেজ | tool_calls-সহ assistant মেসেজ (বাধ্যতামূলক) | মডেলের `content` |
| বিশেষ সতর্কতা | – | `arguments` স্ট্রিং, `role:"tool"` মেসেজের আগে assistant মেসেজ লাগে | SDK-র নিজে-tool-চালানো (`automatic_function_calling`) বন্ধ করতে হয়, নইলে MCP-র বদলে সে চালাতে চায় |

> OpenAI-র Responses API আলাদা ফরম্যাট ব্যবহার করে (`function_call_output`, `call_id`)। এই কোড Chat Completions-এর জন্য।

### চালানো
```bash
pip install anthropic openai google-genai          # যেগুলো লাগবে
export ANTHROPIC_API_KEY=...  OPENAI_API_KEY=...  GEMINI_API_KEY=...   # যেগুলো আছে

./.venv/Scripts/python.exe learning/examples/ex15_multi_model_client.py all "2 আর 3 যোগ করো"
./.venv/Scripts/python.exe learning/examples/ex15_multi_model_client.py openai "2 আর 3 যোগ করো"
```
`all` দিলে যে মডেলের key নেই সেটা "বাদ" দেখিয়ে এগিয়ে যায়, একটি ব্যর্থ হলেও বাকিগুলো চলে। মডেলের নাম বদলাতে `ANTHROPIC_MODEL`, `OPENAI_MODEL`, `GEMINI_MODEL` পরিবেশ-ভেরিয়েবল।

### যা যাচাই হয়েছে ও যা হয়নি
- **হয়েছে:** তিনটি adapter-ই **আসল MCP সার্ভারের** সাথে চালানো হয়েছে, মডেলের জায়গায় stub (নকল) বসিয়ে। প্রতিটি stub তার কোম্পানির আসল API-আকারে উত্তর দেয়। যাচাই হয়েছে tool ঘোষণার ফরম্যাট, `add(2,3)` কল, আর ফল ফেরতের ফরম্যাট (Claude `tool_result`, OpenAI `role:"tool"`, Gemini `function_response` = `{"result": "5"}`)। আসল SDK-র ক্লায়েন্ট ক্লাসও (নকল key দিয়ে, কোনো কল ছাড়া) তৈরি হয়েছে।
- **ফিল্ডের নাম মেলানো হয়েছে** OpenAI ও Gemini-র অফিসিয়াল ডকের সাথে (আগের টেবিলে স্মৃতি থেকে লেখা ছিল, এখন ডক দেখে)। ইনস্টল করা `google-genai` ভার্সনে `Part.from_function_response` এ `id` নেই বলে `FunctionResponse(id=...)` সরাসরি বানানো হয়েছে।
- **হয়নি:** **তিন কোম্পানির কারও আসল API কল চালানো হয়নি** (কোনো key ছিল না)। তাই আসল উত্তর, মডেলের নামগুলো (`claude-sonnet-5-5`, `gpt-4o-mini`, `gemini-2.5-flash`) আপনার অ্যাকাউন্টে চলে কিনা, নিশ্চিত নয়। না চললে পরিবেশ-ভেরিয়েবল দিয়ে নাম বদলান।

### মূল শিক্ষা
সার্ভার একটাই, কোনো পরিবর্তন লাগেনি। নতুন মডেল যোগ করতে চাইলে শুধু একটা নতুন adapter ক্লাস লিখলেই হয়।
