"""Real-life উদাহরণ: Customer Support MCP সার্ভার (FastAPI-তে mount, API-key auth, audit log)।

চালানো (প্রজেক্ট রুট থেকে):
  SUPPORT_API_KEY=my-secret ./.venv/Scripts/python.exe learning/real-world/support_server.py
টেস্ট:
  curl -i http://127.0.0.1:8002/mcp                       # -> 401 (key নেই)
  curl -i -H "Authorization: Bearer my-secret" http://127.0.0.1:8002/health   # -> 200

key কোডে লিখবেন না, পরিবেশ-ভেরিয়েবল থেকে আসে।
"""

import hmac
import logging
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from mcp.server.mcpserver import MCPServer

API_KEY = os.environ.get("SUPPORT_API_KEY")  # ponytail: একটা shared key; বহু user হলে JWT/OAuth
if not API_KEY:
    raise SystemExit("SUPPORT_API_KEY সেট করুন")

logging.basicConfig(level=logging.INFO, format="%(asctime)s AUDIT %(message)s")
audit = logging.getLogger("audit")

# mock ডেটা। আসল প্রজেক্টে এখানে DB (parameterized query) থাকবে
ORDERS = {
    1001: {"status": "shipped", "total": 2500},
    1002: {"status": "processing", "total": 900},
}
TICKETS: list[dict] = []

mcp = MCPServer("support")


@mcp.tool()
def get_order(order_id: int) -> dict:
    """অর্ডারের স্ট্যাটাস দেখায় (read-only)"""
    audit.info("tool=get_order order_id=%s", order_id)  # PII/secret লগে রাখবেন না
    order = ORDERS.get(order_id)
    if order is None:
        raise ValueError(f"অর্ডার {order_id} পাওয়া যায়নি")
    return order


@mcp.tool()
def create_ticket(order_id: int, issue: str) -> dict:
    """সাপোর্ট টিকেট খোলে (write: সীমিত দৈর্ঘ্য যাচাই সহ)"""
    if not 1 <= len(issue) <= 500:
        raise ValueError("issue ১–৫০০ অক্ষরের হতে হবে")
    if order_id not in ORDERS:
        raise ValueError(f"অর্ডার {order_id} পাওয়া যায়নি")
    ticket = {"id": len(TICKETS) + 1, "order_id": order_id, "issue": issue}
    TICKETS.append(ticket)
    audit.info("tool=create_ticket ticket_id=%s order_id=%s", ticket["id"], order_id)
    return ticket


mcp_app = mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Support MCP", lifespan=lifespan)


@app.middleware("http")
async def require_api_key(request: Request, call_next):
    sent = request.headers.get("authorization", "").removeprefix("Bearer ")
    if not hmac.compare_digest(sent, API_KEY):  # constant-time তুলনা
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/", mcp_app)  # সবার শেষে (ex11-এর মতো)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)  # শুধু localhost; বাইরে খুলতে HTTPS proxy লাগবে
