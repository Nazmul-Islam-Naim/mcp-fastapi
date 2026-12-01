# 04 — Resources

**Resource** হলো read-only ডেটা, যা একটি **URI** দিয়ে পড়া যায়। ফাইলের মতো ভাবুন: AI/অ্যাপ এটা পড়ে context হিসেবে ব্যবহার করে, কিছু বদলায় না।

## ১) স্ট্যাটিক resource (ফিক্সড URI)
```python
@mcp.resource("study-version://")
def mcp_study_version() -> str:
    """স্টাডি ভার্সন পড়ে"""
    return "Study version: v1.0.0"
```
URI সবসময় একই, ডেটাও (সাধারণত) একই।

## ২) Resource template (প্যারামিটারসহ URI)
```python
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    return f"Hello Mr. {name}"
```
- `{name}` URI-এর অংশ, ফাংশনের প্যারামিটারের নামের সাথে **হুবহু মিলতে হবে**।
- `greeting://Rahim` পড়লে `Hello Mr. Rahim` পাবেন।

## Tool বনাম Resource

| | Tool | Resource |
|--|------|----------|
| উদ্দেশ্য | কাজ করা | ডেটা পড়া |
| কে কল করে | AI মডেল | অ্যাপ / ইউজার |
| side effect | থাকতে পারে | থাকা উচিত না |
| ঠিকানা | নাম | URI |

উদাহরণ ফাইল: [examples/ex04_resources.py](examples/ex04_resources.py) (এতে ফাইল পড়ার resource-ও আছে)।

পরের ধাপ: [05-prompts.md](05-prompts.md)
