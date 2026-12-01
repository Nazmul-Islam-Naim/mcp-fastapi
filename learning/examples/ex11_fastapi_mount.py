from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from mcp.server.mcpserver import MCPServer

# ১) MCP সার্ভার (tool আগের মতোই)
mcp = MCPServer("mounted-demo")


@mcp.tool()
def add(a: int, b: int) -> int:
    """দুটি পূর্ণসংখ্যা যোগ করে"""
    return a + b


@mcp.resource("study-version://")
def study_version() -> str:
    """স্টাডি ভার্সন পড়ে"""
    return "Study version: v1.0.0"


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """নাম ধরে শুভেচ্ছা"""
    return f"Hello Mr. {name}"


@mcp.prompt()
def review_code(code: str) -> str:
    """কোড রিভিউ করার প্রম্পট"""
    return f"Please review this code:\n\n{code}"


# ২) MCP-র ASGI অ্যাপ। ভেতরের path "/mcp" (ডিফল্ট), তাই নিচে "/" এ mount করব
mcp_app = mcp.streamable_http_app()


# ৩) জরুরি: FastAPI-কে MCP-র session manager চালু করতে হয়, নইলে প্রথম রিকোয়েস্টেই error
@asynccontextmanager
async def lifespan(_: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="REST + MCP", lifespan=lifespan)


# ৪) সাধারণ REST endpoint, MCP-র সাথে একই অ্যাপে
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/add")
def rest_add(a: int, b: int):
    return {"result": add(a, b)}  # একই ফাংশন REST ও MCP দুই জায়গায় ব্যবহার


# ৫) mount সবার শেষে। FastAPI-র নিজের route (/health, /docs) আগে মেলে, বাকি সব (/mcp) MCP পায়।
#    "/mcp" এ mount করলে POST /mcp কে 307 redirect করে /mcp/ এ পাঠায়, তাই "/" এ mount করা হলো।
app.mount("/", mcp_app)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
