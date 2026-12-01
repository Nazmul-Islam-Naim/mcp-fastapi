# MCP + FastAPI নিরাপত্তা চেকলিস্ট

| # | বিষয় | করণীয় |
|---|---|---|
| 1 | Authentication | OAuth 2.1 / JWT / অন্তত Bearer key। বেনামি access নয় |
| 2 | Authorization | প্রতিটি tool-এ role/scope চেক (least privilege)। যেমন `refund` শুধু supervisor |
| 3 | Input validation | type hint + দৈর্ঘ্য/সীমা যাচাই; SQL-এ parameterized query, string জোড়া নয় |
| 4 | Prompt injection | tool-এর ফল বা ডেটার ভেতরের লেখাকে instruction ধরবেন না; refund/delete-এ human confirmation |
| 5 | Rate limit ও timeout | abuse ও অসীম লুপ ঠেকায় (client-এ `MAX_ROUNDS`, [ex15](../examples/ex15_multi_model_client.py)) |
| 6 | Secrets | key কোডে নয়, env/secret manager-এ; চ্যাটে/লগে নয় |
| 7 | Network | HTTPS বাধ্যতামূলক; DB private network-এ; CORS সীমিত; dev-এ শুধু `127.0.0.1` |
| 8 | Audit log | user, tool, argument, সময়; PII mask |
| 9 | Read-only by default | write tool আলাদা ও সতর্কতার সাথে |

## প্রসঙ্গত
- stdio সার্ভারে `print()` নয়, লগ `stderr`-এ ([07](../07-transports.md))।
- Inspector-এর API token শেয়ার করবেন না ([06](../06-inspector.md))।
- এই ফোল্ডারের [support_server.py](support_server.py) দফা ১, ৩, ৬, ৭, ৮ দেখায়। বাকিগুলো আপনার সিস্টেম অনুযায়ী যোগ করতে হবে।
