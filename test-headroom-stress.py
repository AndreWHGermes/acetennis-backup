#!/usr/bin/env python3
"""Stress test Headroom proxy with large context (simulating Hermes agent workload)"""
import subprocess, json, sys

# Get API key
proc = subprocess.run(
    ['bash', '-c', 'source /opt/data/.env 2>/dev/null; printf "%s" "$DEEPSEEK_API_KEY"'],
    capture_output=True, text=True, timeout=10
)
api_key = proc.stdout
if len(api_key) < 10:
    print("ERROR: API key too short")
    sys.exit(1)

import urllib.request

# Build a large context simulating Hermes agent workload
tool_outputs = []
for i in range(30):
    tool_outputs.append(f"[Tool Result #{i}] Searching filesystem... found file_{i}.py with {i*100} lines of code.\n")
    tool_outputs.append(f"[Tool Result #{i+100}] Web search results for query 'microservices kubernetes':\n")
    tool_outputs.append(f"  - Result {i}: https://example.com/article-{i} - {'Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. ' * 10}\n")

large_context = """Previous conversation:
User: Help me deploy a microservices architecture on Kubernetes
Assistant: I'll help you set that up. Let me research best practices.

""" + "".join(tool_outputs) + """

User: Based on all this research, summarize the key findings for Kubernetes microservices deployment.
Give me actionable recommendations.
"""

# Simple test
payload_small = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "system", "content": "You are a senior DevOps engineer."},
        {"role": "user", "content": "Hello"}
    ],
    "max_tokens": 10
}

payload_large = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "system", "content": "You are a senior DevOps engineer."},
        {"role": "user", "content": large_context[:15000]}
    ],
    "max_tokens": 100
}

headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

for name, payload in [("Small (baseline)", payload_small), ("Large (~15K context)", payload_large)]:
    data = json.dumps(payload).encode()
    
    # Direct
    print(f"\n{'='*60}")
    print(f"=== {name} ===")
    req = urllib.request.Request(
        "https://api.deepseek.com/v1/chat/completions", data=data, headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            d = json.loads(resp.read())
            u = d.get("usage", {})
            pt = u.get('prompt_tokens', '?')
            ct = u.get('completion_tokens', '?')
            print(f"  DIRECT:   Prompt={pt}  Completion={ct}  Total={pt+ct if isinstance(pt,int) and isinstance(ct,int) else '?'}")
    except Exception as e:
        print(f"  DIRECT FAILED: {e}")
    
    # Through proxy
    req2 = urllib.request.Request(
        "http://127.0.0.1:8787/v1/chat/completions", data=data, headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req2, timeout=60) as resp:
            d = json.loads(resp.read())
            u = d.get("usage", {})
            pt = u.get('prompt_tokens', '?')
            ct = u.get('completion_tokens', '?')
            print(f"  PROXY:    Prompt={pt}  Completion={ct}  Total={pt+ct if isinstance(pt,int) and isinstance(ct,int) else '?'}")
            if isinstance(pt, int) and isinstance(u.get('prompt_tokens_before', None), int):
                saved = u['prompt_tokens_before'] - pt
                pct = (saved / u['prompt_tokens_before']) * 100
                print(f"  SAVINGS:  {saved} tokens ({pct:.0f}%)")
    except Exception as e:
        print(f"  PROXY FAILED: {e}")
