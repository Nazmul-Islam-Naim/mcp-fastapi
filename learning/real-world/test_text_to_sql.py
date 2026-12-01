"""দ্রুত যাচাই: python learning/real-world/test_text_to_sql.py"""

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import text_to_sql_server as s


def rejects(fn, *a):
    try:
        fn(*a)
    except Exception:
        return True
    return False


assert "products(id INTEGER" in s.get_schema("demo")
r = s.run_query("demo", "SELECT p.name, SUM(o.qty) q FROM orders o JOIN products p ON p.id=o.product_id GROUP BY p.name ORDER BY q DESC")
assert r["rows"][0] == ["Mouse", 8], r

# SQL-স্তরে আটকায়
for bad in ["DROP TABLE orders", "SELECT 1; DROP TABLE orders", "DELETE FROM orders", "PRAGMA table_info(orders)"]:
    assert rejects(s.run_query, "demo", bad), bad

# DB-স্তরে আটকায় (SQL চেক পেরিয়ে গেলেও): authorizer ও mode=ro
con = s._connect(s.SOURCES["demo"])
assert rejects(con.execute, "WITH x AS (SELECT 1) DELETE FROM orders")
assert rejects(con.execute, "ATTACH DATABASE ':memory:' AS m")
assert rejects(sqlite3.connect(f"file:{s.SOURCES['demo']['dsn']}?mode=ro", uri=True).execute, "DELETE FROM orders")

# source যোগের নিয়ম
assert rejects(s.add_data_source, "Bad Name!", "sqlite", "x.db")
assert rejects(s.add_data_source, "x", "oracle", "x")
assert rejects(s.add_data_source, "x", "sqlite", "nonexistent.db")
assert "dsn" not in str(s.list_sources())
print("সব যাচাই পাস")
