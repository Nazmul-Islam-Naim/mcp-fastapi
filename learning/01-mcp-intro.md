# 01 — MCP কী?

**MCP (Model Context Protocol)** হলো AI মডেল (যেমন Claude) আর বাইরের জগতের (ডেটা, ফাংশন, API) মধ্যে একটি স্ট্যান্ডার্ড প্রোটোকল। USB-C যেমন যেকোনো ডিভাইস যেকোনো চার্জারে লাগায়, MCP তেমন যেকোনো AI অ্যাপকে যেকোনো টুলের সাথে লাগায়।

## মূল তিনটি অংশ

| অংশ | কাজ | উদাহরণ |
|-----|-----|---------|
| **Host** | AI অ্যাপ যেখানে ইউজার কাজ করে | Claude Code, Claude Desktop |
| **Client** | Host-এর ভেতরের অংশ, সার্ভারের সাথে কথা বলে | Claude Code-এর MCP client |
| **Server** | আপনার লেখা প্রোগ্রাম, ক্ষমতা expose করে | আমাদের `server.py` |

> নিজের অ্যাপে AI মডেলের সাথে MCP জুড়তে client কীভাবে কাজ করে, তার ব্যাখ্যা: [12-mcp-client.md](12-mcp-client.md)।

![MCP architecture](images/architecture.svg)

## সার্ভার তিন ধরনের ক্ষমতা দেয়

![Tool, Resource, Prompt](images/primitives.svg)

| ধরন | কে নিয়ন্ত্রণ করে | কী জন্য |
|-----|-------------------|---------|
| **Tool** | মডেল (AI নিজে কল করে) | কাজ করা: যোগ করা, DB লেখা, API কল |
| **Resource** | অ্যাপ/ইউজার | ডেটা পড়া: ফাইল, কনফিগ, রেকর্ড (read-only) |
| **Prompt** | ইউজার | আগে থেকে লেখা টেমপ্লেট (যেমন code review) |

সহজ মনে রাখার নিয়ম: **Tool = কাজ, Resource = ডেটা, Prompt = টেমপ্লেট।**

## যোগাযোগ কীভাবে হয়
Client ও Server **JSON-RPC 2.0** মেসেজ আদান-প্রদান করে (stdio বা HTTP-এর ওপর দিয়ে)। বিস্তারিত: [09-protocol.md](09-protocol.md)।
শুরুতে client জিজ্ঞেস করে "তোমার কী কী আছে?" (`tools/list`), তারপর দরকার মতো `tools/call` করে।

![Tool call flow](images/tool-call-flow.svg)

## পরের ধাপ
[02-server-setup.md](02-server-setup.md)
