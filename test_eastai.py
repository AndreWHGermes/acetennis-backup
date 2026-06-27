#!/usr/bin/env python3
import subprocess, json

KEY = "sk-4tkg3r3wuqvNMhCts5tqOck2IvsW81jUKEl5GltZpQjKNgpa"
BASE = "https://token.eastai.com"

def test(group, model):
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": "say hello in 3 words"}],
        "max_tokens": 20
    })
    headers = [
        "curl", "-s", "--max-time", "20",
        f"{BASE}/v1/chat/completions",
        "-H", "Content-Type: application/json",
        "-H", f"Authorization: Bearer {KEY}",
    ]
    if group:
        headers.extend(["-H", f"X-Group: {group}"])
    headers.extend(["-d", payload])

    r = subprocess.run(headers, capture_output=True, text=True, timeout=25)
    try:
        d = json.loads(r.stdout)
        if "error" in d:
            msg = d["error"].get("message", "unknown")[:100]
            return f"❌ {msg}"
        content = d.get("choices", [{}])[0].get("message", {}).get("content", "")
        model_used = d.get("model", "?")
        return f"✅ [{model_used}] {content[:60]}"
    except Exception as e:
        return f"⚠️ {r.stdout[:120]}"

# Test combinations
# Try with group prefix in model name
models2 = [
    "gpt-4o-mini",
    "Default/gpt-4o-mini",
    "Groupable/gpt-4o-mini",
    "Yunzhou/gpt-4o-mini",
    "default:gpt-4o-mini",
    "groupable:gpt-4o-mini",
    "claude-sonnet-4-6",
    "Groupable/claude-sonnet-4-6",
    "claude-haiku-4-5-20251001",
    "gemini-3-flash-preview",
    "DeepSeek-V4-Flash",
    "DeepSeek-V4-Pro",
    "GLM-5-Turbo",
    "doubao-seedance-2-0-260128",
    "dreamina-seedance-2-0-260128",
]

print("=== TESTS WITH GROUP PREFIX IN MODEL NAME ===")
for m in models2:
    result = test(None, m)
    print(f"  {m:40s} | {result}")
    print()

print("=== TESTS WITH X-Group HEADER ===")
groups = ["default", "groupable", "yunzhou"]
for g in groups:
    for m in ["gpt-4o-mini", "claude-sonnet-4-6", "DeepSeek-V4-Flash"]:
        result = test(g, m)
        print(f"  {g:12s} | {m:30s} | {result}")
    print()
