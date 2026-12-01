"""Text-to-SQL MCP সার্ভার: data source যোগ করো, AI SQL লেখে, সার্ভার যাচাই করে চালায়।

AI (MCP client-এর Claude) schema দেখে SQL লেখে। সার্ভারে AI key লাগে না।
সুরক্ষা ৩ স্তরে: ১) শুধু একটি SELECT/WITH  ২) DB-তেই read-only  ৩) LIMIT + timeout।

চালানো (প্রজেক্ট রুট থেকে):
  npx @modelcontextprotocol/inspector ./.venv/Scripts/python.exe learning/real-world/text_to_sql_server.py
Postgres/MySQL লাগলে (শুধু তখনই):  pip install "psycopg[binary]" pymysql
"""

import re
import sqlite3
import time
from pathlib import Path
from urllib.parse import unquote, urlparse

from mcp.server.mcpserver import MCPServer

HERE = Path(__file__).parent
MAX_ROWS = 100
TIMEOUT_S = 5
SOURCES: dict[str, dict] = {}  # ponytail: শুধু মেমরিতে। সংরক্ষণ করলে dsn encrypt করুন (cryptography আছে)

mcp = MCPServer("text-to-sql")


# ---------- সংযোগ (প্রতিটি DB-তে read-only) ----------
def _deny_writes(action, *_):
    ok = (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION)
    return sqlite3.SQLITE_OK if action in ok else sqlite3.SQLITE_DENY


def _connect(src: dict, strict: bool = True):
    kind, dsn = src["kind"], src["dsn"]
    if kind == "sqlite":
        con = sqlite3.connect(f"file:{dsn}?mode=ro", uri=True)  # ফাইলই read-only
        if strict:
            con.set_authorizer(_deny_writes)  # SELECT ছাড়া সব বাতিল (PRAGMA/ATTACH সহ)
            t0 = time.time()
            con.set_progress_handler(lambda: time.time() - t0 > TIMEOUT_S, 10000)
        return con
    if kind == "postgres":
        import psycopg

        return psycopg.connect(
            dsn, options=f"-c default_transaction_read_only=on -c statement_timeout={TIMEOUT_S * 1000}"
        )
    if kind == "mysql":  # dsn: mysql://user:pass@host:3306/db
        import pymysql

        u = urlparse(dsn)
        con = pymysql.connect(
            host=u.hostname, port=u.port or 3306, user=unquote(u.username or ""),
            password=unquote(u.password or ""), database=u.path.lstrip("/"), read_timeout=TIMEOUT_S,
        )
        with con.cursor() as cur:
            cur.execute("SET SESSION TRANSACTION READ ONLY")
        return con
    raise ValueError("kind হবে sqlite / postgres / mysql")


def _schema(src: dict) -> str:
    con = _connect(src, strict=False)  # schema পড়তে PRAGMA লাগে, তাই এখানে শিথিল (তবু mode=ro)
    cur = con.cursor()
    if src["kind"] == "sqlite":
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [r[0] for r in cur.fetchall()]
        out = []
        for t in tables:
            cur.execute(f'PRAGMA table_info("{t}")')  # t আসে DB থেকে, ইউজার থেকে নয়
            out.append(f"{t}(" + ", ".join(f"{c[1]} {c[2]}" for c in cur.fetchall()) + ")")
    else:
        where = "table_schema='public'" if src["kind"] == "postgres" else "table_schema=DATABASE()"
        cur.execute(
            "SELECT table_name, column_name, data_type FROM information_schema.columns "
            f"WHERE {where} ORDER BY table_name, ordinal_position"
        )
        tables: dict[str, list[str]] = {}
        for t, c, d in cur.fetchall():
            tables.setdefault(t, []).append(f"{c} {d}")
        out = [f"{t}({', '.join(cols)})" for t, cols in tables.items()]
    con.close()
    return "\n".join(out)


def _check_sql(sql: str) -> str:
    s = sql.strip().rstrip(";")
    # ponytail: ';' বা non-SELECT মোটামুটি আটকায়; আসল প্রাচীর হলো ওপরের DB-level read-only
    if ";" in s or not re.match(r"(?is)^(select|with)\b", s):
        raise ValueError("শুধু একটি SELECT/WITH অনুমোদিত")
    return s


def _get(name: str) -> dict:
    if name not in SOURCES:
        raise ValueError(f"source '{name}' নেই। list_sources দেখুন")
    return SOURCES[name]


# ---------- MCP tools ----------
@mcp.tool()
def add_data_source(name: str, kind: str, dsn: str) -> str:
    """নতুন data source যোগ করে। kind: sqlite | postgres | mysql।
    dsn: sqlite-এ ফাইলের পথ; postgres-এ postgresql://...; mysql-এ mysql://user:pass@host/db।
    সতর্কতা: dsn চ্যাটে দেবেন না যদি তাতে পাসওয়ার্ড থাকে; read-only DB user ব্যবহার করুন।"""
    if not re.fullmatch(r"[a-z0-9_]{1,30}", name):
        raise ValueError("name: ছোট হাতের অক্ষর/সংখ্যা/_ (সর্বোচ্চ ৩০)")
    src = {"kind": kind, "dsn": dsn}
    n = len(_schema(src).splitlines())  # সংযোগ যাচাই; ব্যর্থ হলে error, source যোগ হয় না
    SOURCES[name] = src
    return f"'{name}' যোগ হয়েছে ({n}টি table)"  # dsn কখনোই ফেরত দেওয়া হয় না


@mcp.tool()
def list_sources() -> list[dict]:
    """যোগ করা data source-এর তালিকা (dsn দেখানো হয় না)"""
    return [{"name": n, "kind": s["kind"]} for n, s in SOURCES.items()]


@mcp.tool()
def get_schema(source: str) -> str:
    """একটি source-এর table ও column। SQL লেখার আগে এটা দেখুন"""
    return _schema(_get(source))


@mcp.tool()
def run_query(source: str, sql: str) -> dict:
    """একটি SELECT চালায় (read-only, সর্বোচ্চ ১০০ সারি, ৫ সেকেন্ড)"""
    q = _check_sql(sql)
    con = _connect(_get(source))
    try:
        cur = con.cursor()
        cur.execute(f"SELECT * FROM ({q}) AS q LIMIT {MAX_ROWS}")
        cols = [d[0] for d in cur.description]
        rows = [[v if isinstance(v, (int, float, str, type(None))) else str(v) for v in r] for r in cur.fetchall()]
    finally:
        con.close()
    return {"columns": cols, "rows": rows, "row_limit": MAX_ROWS}


@mcp.prompt()
def ask_data(source: str, question: str) -> str:
    """প্রশ্ন থেকে SQL তৈরির প্রম্পট: schema সহ"""
    return (
        f"Database: {source}\nSchema:\n{_schema(_get(source))}\n\n"
        f"প্রশ্ন: {question}\n\n"
        "শুধু একটি SELECT লিখুন (এই schema-র table/column ব্যবহার করে), তারপর run_query দিয়ে চালান।"
    )


# ---------- ডেমো ডেটা ----------
def _seed_demo() -> None:
    path = HERE / "demo.db"
    if not path.exists():
        con = sqlite3.connect(path)
        con.executescript(
            """
            CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, price REAL);
            CREATE TABLE orders(id INTEGER PRIMARY KEY, product_id INTEGER, qty INTEGER, ordered_on TEXT);
            INSERT INTO products VALUES (1,'Mouse',500),(2,'Keyboard',1200),(3,'Monitor',9500);
            INSERT INTO orders VALUES (1,1,3,'2026-11-02'),(2,2,1,'2026-11-05'),
                                      (3,3,2,'2026-11-09'),(4,1,5,'2026-11-20');
            """
        )
        con.commit()
        con.close()
    SOURCES["demo"] = {"kind": "sqlite", "dsn": str(path)}


_seed_demo()

if __name__ == "__main__":
    mcp.run()
