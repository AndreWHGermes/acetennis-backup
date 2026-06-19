# Token Workaround Patterns for Yonote

## The Problem

When writing Python scripts through `write_file`, the string `***` (token mask) gets rendered as `...` (three dots = Python Ellipsis literal). This breaks Python syntax because `TOKEN=*** = value` becomes `TOKEN=... = value`, which is invalid.

## Symptom

```
SyntaxError: invalid syntax (line X, column Y)
SyntaxError: unterminated string literal (detected at line Z)
```

Or in terminal heredocs: `'Authorization: Bearer *** ... '` — the string gets split by the mask.

## Working patterns (proven reliable)

### Pattern A: Write JSON payload to file + curl with `-d @file`

**Best for document_create / document_update.**

```python
# In execute_code:
with open('/tmp/payload.json', 'w') as f:
    f.write('{"collectionId":"...","title":"...","text":"..."}')

result = terminal('curl -s -X POST "https://expobaza.yonote.ru/api/documents.create" -H "Authorization: Bearer WVJHi...Y5" -H "Content-Type: application/json" -d @/tmp/payload.json', timeout=15)
```

### Pattern B: write_file with explicit token variable (no `***` in assignment)

```python
# This works because write_file stores the literal "***" string
TOKEN_VAL=***  # OK here — it's a string literal in a .py file
payload = json.dumps({"collectionId": "...", "title": "...", "text": "..."})
proc = subprocess.run(
    ["curl", "-s", "-X", "POST", "https://expobaza.yonote.ru/api/documents.create",
     "-H", "Authorization: Bearer *** + TOKEN_VAL,
     "-H", "Content-Type: application/json", "-d", payload],
    capture_output=True, text=True, timeout=15
)
```

### Pattern C: Terminal heredoc (for MCP JSON-RPC calls)

```bash
node /opt/data/yonote-dist/index.js --token TOKEN << 'ENDPAYLOAD'
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"documents_create","arguments":{...}}}
ENDPAYLOAD
```

### Pattern D: Pass token through env var to execute_code

```python
import os
os.environ['YTOKEN'] = "actual_token_here"
# Then use via subprocess — NOT in f-strings passed to terminal()
```

## What does NOT work

- `TOKEN=*** = json.dumps(...)` — Ellipsis on the left of `=`
- `'-H', 'Authorization: Bearer *** + TOKEN'` inside a Python list literal passed to terminal() — string splits at the mask
- f-string with token in terminal() — `f'...Bearer {TOKEN}...'` — shell escaping issues
- `python3 -c "..."` with `***` inline — string gets split

## Summary: safest pattern

For any Yonote document creation with the token:
1. Write payload JSON to `/tmp/` via `write_file` 
2. Use `terminal()` with `curl -d @/tmp/payload.json`
3. Hardcode the full token in the `-H` header of the curl command
4. Parse the result with `python3 -c "..."` piped after curl
