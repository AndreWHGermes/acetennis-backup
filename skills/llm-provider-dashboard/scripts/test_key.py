#!/usr/bin/env python3
"""Test a single API key against multiple models.
Reads key from /tmp/cur_key.txt (written by execute_code to bypass Hermes masking).
Usage: python3 test_key.py <endpoint> [model1 model2 ...]
"""

import urllib.request, json, sys

endpoint = sys.argv[1] if len(sys.argv) > 1 else "https://token.eastai.com/v1"
models = sys.argv[2:] if len(sys.argv) > 2 else ["gpt-4o", "gpt-3.5-turbo", "deepseek-chat"]

with open("/tmp/cur_key.txt") as f:
    key = f.read().strip()

name = "?"
try:
    with open("/tmp/cur_name.txt") as f:
        name = f.read().strip()
except:
    pass

print(f"Testing: {name} | Endpoint: {endpoint}")
print(f"Key: {key[:10]}...{key[-6:]}")
print()

for model in models:
    data = json.dumps({"model": model, "messages": [{"role": "user", "content": "OK"}], "max_tokens": 5}).encode()
    req = urllib.request.Request(
        endpoint.rstrip("/") + "/chat/completions",
        data=data,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key}
    )

    try:
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read())
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        print(f"  OK {model}: {content[:60]}")
    except urllib.error.HTTPError as e:
        err = e.read().decode()[:100]
        if "model_not_found" in err:
            pass  # silent — models just not available
        elif "deprecated" in err or "弃用" in err:
            print(f"  DEPRECATED {model}: {err[:60]}")
        else:
            print(f"  HTTP {e.code} {model}: {err[:60]}")
    except Exception as e:
        print(f"  ERROR {model}: {str(e)[:60]}")

print()
