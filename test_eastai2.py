#!/usr/bin/env python3
"""Test EastAI API with different model name formats."""
import subprocess, json

KEY = "sk-4tk...Ngpa"
BASE = "https://token.eastai.com"

def test(model_name):
    payload = json.dumps({
        "model": model_name,
        "messages": [{"role": "user", "content": "say hello"}],
        "max_tokens": 20
    })
    r = subprocess.run([
        "curl", "-s", "--max-time", "20",
        f"{BASE}/v1/chat/completions",
        "-H", "Content-Type: application/json",
        "-H", f"Authorization: Bearer {KEY}",
        "-d", payload
    ], capture_output=True, text=True, timeout=25)
    try:
        d = json.loads(r.stdout)
        if "error" in d:
            msg = d["error"].get("message", "?")[:120]
            return f"X {msg}"
        content = d.get("choices", [{}])[0].get("message", {}).get("content", "")
        return f"OK [{d.get('model','?')}] {content[:60]}"
    except:
        return f"? {r.stdout[:100]}"

# Try different model name formats
models = [
    "gpt-4o-mini",
    "Default/gpt-4o-mini",
    "Groupable/gpt-4o-mini",
    "Yunzhou/gpt-4o-mini",
    "default:gpt-4o-mini",
    "groupable:gpt-4o-mini",
    "claude-sonnet-4-6",
    "Default/claude-sonnet-4-6",
    "Groupable/claude-sonnet-4-6",
    "claude-haiku-4-5-20251001",
    "gemini-3-flash-preview",
    "DeepSeek-V4-Flash",
    "DeepSeek-V4-Pro",
]

for m in models:
    r = test(m)
    print(f"{r}  | {m}")
