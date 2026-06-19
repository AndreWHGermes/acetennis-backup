# Yonote Token Management

## Current token (admin)
`WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5`

Stored in config.yaml under `mcp_servers.yonote.args.2`

## Token lifecycle
- Tokens expire — old token `MsOHpd1L0hXUqmZxV6MUnyPK2yR1PFy8z0drYD` stopped working
- User can generate new ones at Yonote → Settings → API Tokens
- Update via `/opt/hermes/bin/hermes config set mcp_servers.yonote.args.2 NEW_TOKEN`

## How tokens break in Python (critical)

**Problem:** When writing `TOKEN=*** = value` in a Python script:
- The `***` mask is replaced by the Hermes display layer with `...` (three dots = Python Ellipsis literal)
- `TOKEN=... = ...` is invalid syntax in Python

**Working patterns:**

✓ **Heredoc in terminal:**
```bash
node /opt/data/yonote-dist/index.js --token WVJHiUzT...Y5 << 'ENDPAYLOAD'
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"auth_info","arguments":{}}}
ENDPAYLOAD
```

✓ **Python subprocess.run (in execute_code):**
```python
import subprocess, json
TOKEN=***  # Still use the masked variable name
payload = json.dumps({"collectionId": "...", "title": "...", "text": "..."})
proc = subprocess.run(
    ["curl", "-s", "-X", "POST", "https://expobaza.yonote.ru/api/documents.create",
     "-H", "Authorization: Bearer *** + TOKEN,  # This works — TOKEN variable expansion
     "-H", "Content-Type: application/json", "-d", payload],
    capture_output=True, text=True, timeout=15
)
```

✓ **Write to file + pipe:**
1. Write token directly in a .py file via write_file
2. `python3 /tmp/script.py`
3. The variable `TOKEN=***` in write_file gets masked properly because write_file stores the literal `***`

✗ **DO NOT use:**
- `TOKEN=*** = json.dumps(...)` — breaks
- `'-H', 'Authorization: Bearer *** ... '` in a tuple — `***` with quotes gets masked to `...`
- `f'Authorization: Bearer {TOKEN}'` in f-strings inside terminal() — shell escaping issues
