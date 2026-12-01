# 05 — Prompts

**Prompt** হলো সার্ভারে সংরক্ষিত পুনঃব্যবহারযোগ্য মেসেজ টেমপ্লেট। ইউজার বেছে নেয় (যেমন slash command), প্যারামিটার দেয়, আর সার্ভার পূর্ণ প্রম্পট তৈরি করে AI-কে পাঠায়।

```python
@mcp.prompt()
def review_code(code: str) -> str:
    """কোড রিভিউ করার প্রম্পট"""
    return f"Please review this code:\n\n{code}"
```

- নাম (`review_code`) = প্রম্পটের নাম
- প্যারামিটার (`code`) = ইউজারের কাছ থেকে নেওয়া ইনপুট
- রিটার্ন করা স্ট্রিং = AI-কে যাওয়া মেসেজ

## কেন কাজের?
একই ভালো প্রম্পট বারবার হাতে লিখতে হয় না। টিমের সবাই একই মানের প্রম্পট পায়।

## একাধিক প্যারামিটার
[examples/ex05_prompts.py](examples/ex05_prompts.py)-এ `translate(text, language)` ও `explain_error(error, language)` আছে।

## তিন ধরনের তুলনা (সারাংশ)

![Tool, Resource, Prompt](images/primitives.svg)

| | কে বেছে নেয় | রিটার্ন |
|--|-------------|---------|
| Tool | AI | কাজের ফলাফল |
| Resource | অ্যাপ | ডেটা |
| Prompt | ইউজার | প্রম্পট টেক্সট |

পরের ধাপ: [06-inspector.md](06-inspector.md)
