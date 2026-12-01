# Real-life ১: Customer Support AI Assistant

## সমস্যা
সাপোর্ট এজেন্টরা অর্ডার স্ট্যাটাস, রিফান্ড ও টিকেটের জন্য ৫টা আলাদা সিস্টেমে ঢোকে। সময় নষ্ট হয়, ভুল হয়।

## সমাধান
একটি MCP server (FastAPI) tools দেয়: `get_order`, `create_ticket` (পরে `check_refund_eligibility`)। AI client (Claude) এজেন্টের প্রশ্ন বুঝে সঠিক tool ডাকে।

![Support Assistant আর্কিটেকচার](../images/rw-support-architecture.svg)

একটি অনুরোধ যে গেটগুলো পার হয়:

![৪টি নিরাপত্তা গেট](../images/rw-security-gates.svg)

## সুবিধা
| সুবিধা | ব্যাখ্যা |
|---|---|
| একবার বানাও, সবখানে চালাও | একই server Claude, IDE ও অন্য client থেকে চলে |
| Integration কম | প্রতিটি AI-র জন্য আলাদা কোড লাগে না |
| Business logic এক জায়গায় | AI শুধু tool ডাকে, নিয়ম server-এ |
| Audit সহজ | প্রতিটি tool call লগ হয় |
| REST + MCP একসাথে | [11](../11-fastapi-mount.md)-এর মতো একই অ্যাপে `/health`, `/docs` |

## নিরাপত্তা (এই প্রজেক্টে কোথায় আছে)
| ঝুঁকি | ব্যবস্থা | [support_server.py](support_server.py)-এ |
|---|---|---|
| বেনামি access | Bearer key, constant-time তুলনা | `require_api_key` |
| ভুল/বিপজ্জনক input | দৈর্ঘ্য ও অস্তিত্ব যাচাই | `create_ticket` |
| Secret ফাঁস | key পরিবেশ-ভেরিয়েবলে | `SUPPORT_API_KEY` |
| অস্বীকার/তদন্ত | audit log (কে/কী) | `audit.info(...)` |
| নেটওয়ার্ক | শুধু `127.0.0.1`; বাইরে HTTPS proxy | `uvicorn.run` |

বাকি দফা: [03-security-checklist.md](03-security-checklist.md)।

## চালিয়ে দেখুন
```bash
SUPPORT_API_KEY=my-secret ./.venv/Scripts/python.exe learning/real-world/support_server.py
curl -i http://127.0.0.1:8002/health                                        # 401
curl -i -H "Authorization: Bearer my-secret" http://127.0.0.1:8002/health   # 200
```
Claude Code-এ যোগ: `claude mcp add --transport http support http://127.0.0.1:8002/mcp --header "Authorization: Bearer my-secret"` ([08](../08-connect-claude.md))।
