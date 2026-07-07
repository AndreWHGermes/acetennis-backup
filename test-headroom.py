#!/usr/bin/env python3
"""Test Headroom proxy vs direct DeepSeek"""
import subprocess, json, sys

# Get API key via subprocess 
proc = subprocess.run(
    ['bash', '-c', 'source /opt/data/.env 2>/dev/null; printf "%s" "$DEEPSEEK_API_KEY"'],
    capture_output=True, text=True, timeout=10
)
api_key = proc.stdout
print(f"API key: {api_key[:8]}...{api_key[-4:]} ({len(api_key)} chars)")

if len(api_key) < 10:
    print("ERROR: API key too short - masked!")
    sys.exit(1)

import urllib.request

payload = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "system", "content": "You are a helpful AI assistant."},
        {"role": "user", "content": "Say hello in 2 words."}
    ],
    "max_tokens": 20
}
data = json.dumps(payload).encode()
headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

# Test 1: Direct
print("\n=== TEST 1: Direct to DeepSeek ===")
req = urllib.request.Request(
    "https://api.deepseek.com/v1/chat/completions", data=data, headers=headers, method="POST"
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read())
        u = d.get("usage", {})
        print(f"  Prompt: {u.get('prompt_tokens','?')} | Comp: {u.get('completion_tokens','?')} | Total: {u.get('total_tokens','?')}")
        print(f"  Response: {d['choices'][0]['message']['content'][:60]}")
except Exception as e:
    print(f"  FAILED: {e}")

# Test 2: Through proxy
print("\n=== TEST 2: Through Headroom Proxy ===")
req2 = urllib.request.Request(
    "http://127.0.0.1:8787/v1/chat/completions", data=data, headers=headers, method="POST"
)
try:
    with urllib.request.urlopen(req2, timeout=30) as resp:
        d = json.loads(resp.read())
        u = d.get("usage", {})
        print(f"  Prompt: {u.get('prompt_tokens','?')} | Comp: {u.get('completion_tokens','?')} | Total: {u.get('total_tokens','?')}")
        print(f"  Response: {d['choices'][0]['message']['content'][:60]}")
except Exception as e:
    print(f"  FAILED: {e}")
