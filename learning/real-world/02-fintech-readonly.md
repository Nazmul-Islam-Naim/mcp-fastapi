# Real-life ২: ব্যাংক/ফিনটেক ডেটা অ্যাসিস্ট্যান্ট (read-only)

## সমস্যা
গ্রাহক বা অ্যাকাউন্ট ম্যানেজার "গত মাসে কত খরচ হয়েছে?" জানতে চায়। কিন্তু AI-কে টাকা সরানোর ক্ষমতা দেওয়া যাবে না।

## সমাধান
শুধু পড়ার tools: `get_balance`, `list_transactions`। `transfer_money` ইচ্ছা করেই **নেই**।

![ফিনটেক read-only ফ্লো](../images/rw-fintech-flow.svg)

## মূল নকশা-সিদ্ধান্ত
| সিদ্ধান্ত | কেন |
|---|---|
| Read-only DB user / replica | tool-এ ভুল থাকলেও ডেটা বদলাতে পারবে না |
| প্রতি কলে "এই user-এর নিজের অ্যাকাউন্ট কি?" যাচাই | অন্যের ডেটা দেখা (IDOR) ঠেকায় |
| ফলাফলে সীমা (যেমন সর্বোচ্চ ৫০ লেনদেন) | বড় ডেটা ফাঁস ও খরচ কমায় |
| অ্যাকাউন্ট নম্বর mask (`****1234`) | PII সুরক্ষা |
| Write দরকার হলে আলাদা tool + human confirmation | ঝুঁকি আলাদা রাখা |

## সুবিধা
- নিরাপদ ডিফল্ট: সবচেয়ে খারাপ ক্ষেত্রেও শুধু পড়া যায়।
- Compliance সহজ: audit log থেকে প্রমাণ দেওয়া যায়।
- AI যেকোনো হোক (Claude/OpenAI/Gemini), নিয়ম একই, [12](../12-mcp-client.md) দেখুন।

## নিরাপত্তার ছোট নমুনা
```python
@mcp.tool()
def list_transactions(account_id: int, limit: int = 20) -> list[dict]:
    """নিজের অ্যাকাউন্টের সাম্প্রতিক লেনদেন (read-only)"""
    limit = min(limit, 50)                     # সীমা
    require_owner(current_user(), account_id)  # অন্যের অ্যাকাউন্ট হলে error
    return db.recent(account_id, limit)        # parameterized query
```
(নমুনা কোড; `require_owner`/`current_user`/`db` আপনার সিস্টেমে বানাতে হবে।)
