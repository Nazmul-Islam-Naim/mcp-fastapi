# 03 — Tools

**Tool** হলো এমন ফাংশন যা AI মডেল নিজে সিদ্ধান্ত নিয়ে কল করতে পারে। কাজ করার জন্য (গণনা, API কল, DB আপডেট)।

## লেখার নিয়ম
`@mcp.tool()` ডেকোরেটর + টাইপ হিন্ট + docstring।

```python
@mcp.tool()
def add(a: int, b: int) -> int:
    """দুটি সংখ্যা যোগ করে"""
    return a + b
```

তিনটি জিনিস MCP নিজে কাজে লাগায়:
1. **ফাংশনের নাম** → tool-এর নাম (`add`)
2. **টাইপ হিন্ট** → ইনপুট স্কিমা তৈরি (`a`, `b` অবশ্যই integer; ভুল দিলে error)
3. **docstring** → AI-কে বোঝায় tool-টা কখন ব্যবহার করবে

> docstring স্পষ্ট না হলে AI ভুল tool বেছে নেবে। এটা সবচেয়ে গুরুত্বপূর্ণ অংশ।

## কল হওয়ার ধাপ

![Tool call flow](images/tool-call-flow.svg)

## আরও উদাহরণ
[examples/ex03_tools.py](examples/ex03_tools.py)-তে আছে: ডিফল্ট মান, একাধিক ধরনের আর্গুমেন্ট, এবং error হ্যান্ডলিং।

```python
@mcp.tool()
def divide(a: float, b: float) -> float:
    """a কে b দিয়ে ভাগ করে"""
    if b == 0:
        raise ValueError("শূন্য দিয়ে ভাগ করা যায় না")
    return a / b
```
`raise` করা exception client-এ error হিসেবে যায়, AI সেটা পড়ে নিজেকে সংশোধন করতে পারে।

## কখন Tool ব্যবহার করবেন
- কিছু **করতে** হলে (side effect আছে: ফাইল লেখা, ইমেইল পাঠানো)
- গণনা বা API কল দরকার হলে

পরের ধাপ: [04-resources.md](04-resources.md)
