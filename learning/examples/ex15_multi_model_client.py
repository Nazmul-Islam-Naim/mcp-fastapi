"""একই MCP সার্ভার, একাধিক AI মডেল (Claude / OpenAI / Gemini)।

MCP-র দিক সব মডেলে এক। শুধু প্রতিটি মডেলের জন্য ছোট একটা adapter আলাদা।
যে মডেলের SDK ও API key আছে, শুধু সেটাই লাগবে (SDK লোড হয় দরকার হলে)।

  pip install anthropic openai google-genai     # যেগুলো ব্যবহার করবেন
  export ANTHROPIC_API_KEY=...  OPENAI_API_KEY=...  GEMINI_API_KEY=...   # কোডে key লিখবেন না

ব্যবহার:
  python ex15_multi_model_client.py all "2 আর 3 যোগ করো"
  python ex15_multi_model_client.py openai "2 আর 3 যোগ করো" http://127.0.0.1:8001/mcp
মডেলের নাম বদলাতে: ANTHROPIC_MODEL / OPENAI_MODEL / GEMINI_MODEL পরিবেশ-ভেরিয়েবল।
"""

import asyncio
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVER_PY = Path(__file__).resolve().parents[2] / "server.py"
MAX_ROUNDS = 10  # tool কলের অসীম লুপ (ও খরচ) ঠেকাতে


@dataclass
class ToolCall:  # সব মডেলের "কল করো" অনুরোধের সাধারণ রূপ
    id: str | None
    name: str
    args: dict


# প্রতিটি adapter-এর একই দুটো কাজ:
#   step()        -> মডেলকে ডাকে; (টেক্সট, [ToolCall]) ফেরত দেয়
#   add_results() -> tool-এর ফল মডেলের নিজস্ব ফরম্যাটে ইতিহাসে যোগ করে


class ClaudeAdapter:
    key_env, model_env, default_model = "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "claude-sonnet-5-5"

    def __init__(self, mcp_tools, question, llm=None):
        from anthropic import AsyncAnthropic

        self.llm = llm or AsyncAnthropic()
        self.model = os.environ.get(self.model_env, self.default_model)
        # MCP inputSchema -> Claude input_schema
        self.tools = [
            {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
            for t in mcp_tools
        ]
        self.messages = [{"role": "user", "content": question}]

    async def step(self):
        r = await self.llm.messages.create(
            model=self.model, max_tokens=1024, tools=self.tools, messages=self.messages
        )
        self.messages.append({"role": "assistant", "content": r.content})
        text = "".join(b.text for b in r.content if b.type == "text")
        calls = [ToolCall(b.id, b.name, b.input) for b in r.content if b.type == "tool_use"]
        return text, calls

    def add_results(self, results):  # [(ToolCall, text, is_error)]
        self.messages.append({
            "role": "user",
            "content": [
                {"type": "tool_result", "tool_use_id": c.id, "content": t, "is_error": e}
                for c, t, e in results
            ],
        })


class OpenAIAdapter:
    key_env, model_env, default_model = "OPENAI_API_KEY", "OPENAI_MODEL", "gpt-4o-mini"

    def __init__(self, mcp_tools, question, llm=None):
        from openai import AsyncOpenAI

        self.llm = llm or AsyncOpenAI()
        self.model = os.environ.get(self.model_env, self.default_model)
        # MCP inputSchema -> OpenAI function.parameters
        self.tools = [
            {"type": "function",
             "function": {"name": t.name, "description": t.description or "", "parameters": t.input_schema}}
            for t in mcp_tools
        ]
        self.messages = [{"role": "user", "content": question}]

    async def step(self):
        r = await self.llm.chat.completions.create(
            model=self.model, messages=self.messages, tools=self.tools
        )
        msg = r.choices[0].message
        self.messages.append(msg)  # role:"tool" মেসেজের আগে tool_calls-সহ assistant মেসেজ থাকতে হয়
        # OpenAI আর্গুমেন্ট দেয় JSON *স্ট্রিং* হিসেবে, তাই json.loads
        calls = [
            ToolCall(tc.id, tc.function.name, json.loads(tc.function.arguments or "{}"))
            for tc in (msg.tool_calls or [])
        ]
        return msg.content or "", calls

    def add_results(self, results):
        for c, t, e in results:  # OpenAI-তে is_error নেই, তাই লেখায় জানাই
            self.messages.append(
                {"role": "tool", "tool_call_id": c.id, "content": f"Error: {t}" if e else t}
            )


class GeminiAdapter:
    key_env, model_env, default_model = "GEMINI_API_KEY", "GEMINI_MODEL", "gemini-2.5-flash"

    def __init__(self, mcp_tools, question, llm=None):
        from google import genai
        from google.genai import types

        self.types = types
        self.llm = llm or genai.Client()
        self.model = os.environ.get(self.model_env, self.default_model)
        # MCP inputSchema -> Gemini parameters_json_schema (সরাসরি JSON Schema নেয়)
        decls = [
            types.FunctionDeclaration(
                name=t.name, description=t.description or "", parameters_json_schema=t.input_schema
            )
            for t in mcp_tools
        ]
        self.config = types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=decls)],
            # SDK নিজে tool চালিয়ে ফেলবে না; আমরা MCP দিয়ে চালাব
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        self.contents = [types.Content(role="user", parts=[types.Part(text=question)])]

    async def step(self):
        r = await self.llm.aio.models.generate_content(
            model=self.model, contents=self.contents, config=self.config
        )
        self.contents.append(r.candidates[0].content)
        calls = [ToolCall(fc.id, fc.name, dict(fc.args or {})) for fc in (r.function_calls or [])]
        text = "" if calls else (r.text or "")
        return text, calls

    def add_results(self, results):
        t = self.types
        parts = [
            t.Part(function_response=t.FunctionResponse(
                id=c.id, name=c.name, response={"error": text} if e else {"result": text}
            ))
            for c, text, e in results
        ]
        self.contents.append(t.Content(role="user", parts=parts))


ADAPTERS = {"claude": ClaudeAdapter, "openai": OpenAIAdapter, "gemini": GeminiAdapter}


async def run(adapter, mcp) -> str:
    """সব মডেলের জন্য এক লুপ। MCP অংশ (call_tool) এখানে একবারই লেখা।"""
    for _ in range(MAX_ROUNDS):
        text, calls = await adapter.step()
        if not calls:
            return text
        results = []
        for c in calls:
            print(f"    [tool] {c.name}({c.args})")
            r = await mcp.call_tool(c.name, c.args)  # MCP tools/call
            out = "".join(p.text for p in r.content if p.type == "text")
            print(f"    [ফল]  {out}")
            results.append((c, out, bool(r.is_error)))
        adapter.add_results(results)
    return "(সীমা পেরিয়ে গেছে: মডেল বারবার tool কল করছে)"


async def main(which: str, question: str, target) -> None:
    names = list(ADAPTERS) if which == "all" else [which]
    async with Client(target) as mcp:
        tools = (await mcp.list_tools()).tools  # একবারই; সব মডেল একই তালিকা পায়
        for name in names:
            cls = ADAPTERS[name]
            if not os.environ.get(cls.key_env):
                print(f"\n== {name}: বাদ ({cls.key_env} সেট নেই)")
                continue
            print(f"\n== {name} ({os.environ.get(cls.model_env, cls.default_model)})")
            try:
                print("  উত্তর:", await run(cls(tools, question), mcp))
            except Exception as e:  # একটি মডেল ব্যর্থ হলে বাকিগুলো চলুক
                print(f"  ব্যর্থ: {type(e).__name__}: {e}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which not in {*ADAPTERS, "all"}:
        sys.exit(f"প্রথম আর্গুমেন্ট: {' | '.join(ADAPTERS)} | all")
    question = sys.argv[2] if len(sys.argv) > 2 else "2 আর 3 যোগ করে ফল বলো"
    target = sys.argv[3] if len(sys.argv) > 3 else StdioServerParameters(
        command=sys.executable, args=[str(SERVER_PY)]
    )
    asyncio.run(main(which, question, target))
