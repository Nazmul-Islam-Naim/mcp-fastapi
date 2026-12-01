# Real-life ৩: Text-to-SQL (data source যোগ + query তৈরি)

## কাজ
১. ইউজার data source যোগ করে (SQLite / PostgreSQL / MySQL)।
২. সার্ভার schema পড়ে AI-কে দেয়।
৩. AI প্রশ্ন থেকে SQL লেখে, সার্ভার যাচাই করে নিরাপদে চালায়।

![Text-to-SQL ফ্লো](../images/rw-text-to-sql-flow.svg)

## Tools
| Tool | কাজ |
|---|---|
| `add_data_source(name, kind, dsn)` | source যোগ। আগে সংযোগ যাচাই হয়, dsn কখনো ফেরত আসে না |
| `list_sources()` | নাম ও ধরন (dsn ছাড়া) |
| `get_schema(source)` | table ও column |
| `run_query(source, sql)` | একটি SELECT চালায়, সর্বোচ্চ ১০০ সারি, ৫ সেকেন্ড |
| prompt `ask_data(source, question)` | schema + প্রশ্ন একসাথে; AI-র SQL লেখার ছাঁচ |

SQL **AI লেখে**, সার্ভার নয়, তাই সার্ভারে API key লাগে না। কোড: [text_to_sql_server.py](text_to_sql_server.py)।

## নিরাপত্তা: ৩ স্তর
| স্তর | কী করে | ভাঙলে কী হয় |
|---|---|---|
| ১. SQL যাচাই | একটিমাত্র `SELECT`/`WITH`, `;` নয় | মোটামুটি ছাঁকনি, তাই একা ভরসা নয় |
| ২. DB-তেই read-only | SQLite `mode=ro` + authorizer (শুধু SELECT); Postgres `default_transaction_read_only`; MySQL `READ ONLY` | **আসল প্রাচীর।** স্তর ১ ফসকালেও লেখা যায় না |
| ৩. সীমা | `LIMIT 100` + ৫ সেকেন্ড timeout | বড় ডেটা ও ভারী query ঠেকায় |

`test_text_to_sql.py` এ `DROP`, `DELETE`, `ATTACH`, `PRAGMA` ও CTE-র ভেতরে লুকানো `DELETE` পর্যন্ত আটকানো যাচাই করা আছে।

## সীমাবদ্ধতা (প্রোডাকশনের আগে)
- Source শুধু মেমরিতে থাকে, রিস্টার্টে হারায়। সংরক্ষণ করলে dsn **encrypt** করুন।
- SQLite-এ যেকোনো ফাইলের পথ দেওয়া যায়। বহু-ইউজার হলে পথ সীমাবদ্ধ করুন।
- পাসওয়ার্ডসহ dsn চ্যাটে না দিয়ে সার্ভারের কনফিগ/env থেকে নিন, আর DB-তে আলাদা read-only user বানান।
- বহু-ইউজারে প্রতি ইউজারের নিজের source আলাদা করতে auth লাগবে ([01](01-support-assistant.md)-এর মতো)।
- Postgres/MySQL সরাসরি চালিয়ে দেখা হয়নি (driver ও সার্ভার নেই)। SQLite পুরো যাচাই হয়েছে।

## চালানো
```bash
# যাচাই
./.venv/Scripts/python.exe learning/real-world/test_text_to_sql.py
# Inspector-এ
npx @modelcontextprotocol/inspector ./.venv/Scripts/python.exe learning/real-world/text_to_sql_server.py
```
প্রথমবার `demo.db` (products, orders) নিজে তৈরি হয় এবং `demo` নামে যোগ থাকে। Inspector-এ `ask_data` prompt বা `run_query` চালিয়ে দেখুন। Postgres/MySQL-এর জন্য: `pip install "psycopg[binary]" pymysql`।
