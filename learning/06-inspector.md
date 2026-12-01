# 06 — MCP Inspector দিয়ে টেস্ট

Inspector হলো ব্রাউজার-ভিত্তিক টুল, যা দিয়ে সার্ভারের tool/resource/prompt হাতে-কলমে চালিয়ে দেখা যায়, Claude ছাড়াই।

![Inspector flow](images/inspector-flow.svg)

## চালানোর কমান্ড

**Git Bash** (`/` ব্যবহার করুন, `\` নয়):
```bash
npx @modelcontextprotocol/inspector ./.venv/Scripts/python.exe server.py
```

**PowerShell**:
```powershell
npx @modelcontextprotocol/inspector .\.venv\Scripts\python.exe server.py
```

কেন আলাদা? Git Bash-এ `\` এস্কেপ ক্যারেক্টার, তাই `.\.venv\Scripts` হয়ে যায় `..venvScripts` এবং error আসে।

## ব্রাউজারে কী করবেন
1. টার্মিনালের দেওয়া URL খুলুন (`http://127.0.0.1:6274?...TOKEN=...`)। **token শেয়ার করবেন না।**
2. **Connect** চাপুন।
3. ট্যাব:
   - **Tools** → List Tools → `add` বেছে `a=2, b=3` → Run → `5`
   - **Resources** → `study-version://` পড়ুন; Templates-এ `greeting://{name}` এ নাম দিন
   - **Prompts** → `review_code` বেছে `code` দিন → Get Prompt

## Inspector v2.17 UI: HTTP সার্ভার যুক্ত করার ধাপ (স্ক্রিনশটসহ)
নিচের স্ক্রিনশটগুলো আসল রান থেকে নেওয়া ([11-fastapi-mount.md](11-fastapi-mount.md)-এর সার্ভার, `http://127.0.0.1:8001/mcp`)। নতুন Inspector-এ সার্ভার আগে থেকে তালিকায় থাকে না, নিজে যোগ করতে হয়।

> সার্ভার আগে চালু করুন: `./.venv/Scripts/python.exe learning/examples/ex11_fastapi_mount.py`
> তারপর Inspector: `npx @modelcontextprotocol/inspector` (টার্মিনালের URL-টা ব্রাউজারে খুলুন)।

**ধাপ ১: Add Servers → Add manually।** `Server ID` দিন (যেমন `mounted-demo`)।

![Add server](images/inspector-ui-01-add-server.png)

**ধাপ ২: Transport = `streamable-http`, URL = `http://127.0.0.1:8001/mcp`**, তারপর **Add**।

![ফর্ম পূরণ](images/inspector-ui-02-form-filled.png)

**ধাপ ৩: কার্ডের সুইচ চালু করলে Connected।** ডানের Messages প্যানেলে দেখা যায় Inspector নিজে `tools/list`, `prompts/list`, `resources/templates/list` পাঠিয়েছে (এগুলো [09-protocol.md](09-protocol.md)-এর JSON-RPC method)।

![Connected](images/inspector-ui-03-connected.png)

**ধাপ ৪: উপরের Tools ট্যাব → `add` বেছে `A=2`, `B=3` দিন।**

![Tool ফর্ম](images/inspector-ui-04-tool-form.png)

**ধাপ ৫: Execute Tool।** Results-এ `5` আর Structured Output `{"result": 5}`। ডানে `TOOLS/CALL add` এ `OK`।

![ফলাফল](images/inspector-ui-05-result.png)

### Prompts ট্যাব
উপরের **Prompts** ট্যাবে `review_code` প্রম্পট দেখা যায়। `code` আর্গুমেন্টে `def add(a, b): return a + b` দিয়ে **Get Prompt** চাপলে সার্ভারের তৈরি পূর্ণ মেসেজ আসে: `role: user`, টেক্সট "Please review this code: ..."। ডানে `PROMPTS/GET review_code` `OK`।

![Prompts ট্যাব](images/inspector-ui-06-prompts.png)

### Resources ট্যাব
**Resources** ট্যাবে দুই ভাগ: **URIs** (ফিক্সড ঠিকানা) আর **Templates** (প্যারামিটারসহ)।

**URIs:** `study_version` চাপলে `study-version://` পড়া হয়, ফল "Study version: v1.0.0" (`text/plain`)। ডানে `RESOURCES/READ`।

![Resources ট্যাব](images/inspector-ui-07-resources.png)

**Templates:** `greeting` বেছে `name = Rahim` দিয়ে **Read Resource** চাপলে URI হয় `greeting://Rahim`, ফল "Hello Mr. Rahim"। অর্থাৎ `{name}` এর জায়গায় আপনার দেওয়া মান বসেছে ([04-resources.md](04-resources.md) দেখুন)।

![Resource template](images/inspector-ui-08-resource-template.png)

> **v2 ও আগের UI-র পার্থক্য:** আগের ভার্সনে "Connect" বাটন আর "List Tools" ছিল। v2.17-এ সুইচ চালু করলেই tools নিজে লোড হয়। ওপরের "Connect বাটন" ও "List Tools" ধাপগুলো পুরনো ভার্সনের জন্য।

## সমস্যা হলে
| লক্ষণ | কারণ |
|-------|------|
| `is not recognized` | পাথে `\` সমস্যা, `/` ব্যবহার করুন |
| Connect হয় না | সার্ভারে import error, সরাসরি `python server.py` চালিয়ে দেখুন |
| Tool দেখায় না | `@mcp.tool()` এর `()` ভুলে গেছেন |

পরের ধাপ: [07-transports.md](07-transports.md)
