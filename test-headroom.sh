#!/bin/bash
cd /opt/data
set -a; source .env 2>/dev/null; set +a

echo "=== TEST 1: Direct to DeepSeek ==="
curl -s https://api.deepseek.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer *** \
  -d '{"model":"deepseek-chat","messages":[{"role":"system","content":"You are helpful."},{"role":"user","content":"Say hello in 2 words."}],"max_tokens":20}' > /tmp/test_direct.json 2>&1

python3 -c "
import json
with open('/tmp/test_direct.json') as f:
    d = json.load(f)
u = d.get('usage', {})
print(f\"Prompt: {u.get('prompt_tokens','?')} | Comp: {u.get('completion_tokens','?')} | Total: {u.get('total_tokens','?')}\")
print(f\"Response: {d['choices'][0]['message']['content'][:60]}\")
"

echo ""
echo "=== TEST 2: Through Headroom Proxy ==="
curl -s http://127.0.0.1:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer *** \
  -d '{"model":"deepseek-chat","messages":[{"role":"system","content":"You are helpful."},{"role":"user","content":"Say hello in 2 words."}],"max_tokens":20}' > /tmp/test_proxy.json 2>&1

python3 -c "
import json
with open('/tmp/test_proxy.json') as f:
    d = json.load(f)
u = d.get('usage', {})
print(f\"Prompt: {u.get('prompt_tokens','?')} | Comp: {u.get('completion_tokens','?')} | Total: {u.get('total_tokens','?')}\")
print(f\"Response: {d['choices'][0]['message']['content'][:60]}\")
"
