# Provider Auth Failed — Debug Reference

## Symptom
Gateway starts, connects to Telegram, receives messages, but responds with:
```
⚠️ Provider authentication failed. Check the configured credentials; raw provider details are in the gateway logs.
```

## Root Cause
The gateway's `HERMES_HOME` directory has no LLM provider configured. Gateway checks:
1. `.env` in `$HERMES_HOME` for `*_API_KEY` vars
2. `config.yaml` for provider/model settings
3. Fallback to env vars from parent process

When none found → `Primary provider auth failed: No inference provider configured. — trying fallback`

The fallback generates a generic 199-char error message instead of a real answer.

## Triple-Check Checklist

### 1. Is the key present?
```bash
grep -i "api_key" /opt/data/gateway-office/.env
# Should show: DEEPSEEK_API_KEY=sk-...
# If empty: key is missing
```

### 2. Is the key complete?
```bash
# Byte count the key value
python3 -c "
import re
with open('/opt/data/gateway-office/.env') as f:
    content = f.read()
match = re.search(r'DEEPSEEK_API_KEY=(.+)', content)
if match:
    key = match.group(1).strip()
    print(f'Length: {len(key)} chars')
    print(f'Starts with: {key[:10]}...')
    print(f'Ends with: ...{key[-4:]}')
"
```

### 3. Did gateway restart after key was added?
```bash
# Check gateway uptime
ps aux | grep 'gateway.*--replace' | grep -v grep
# Get start time (column before PID)
# If gateway started before key was added → restart needed

# Check for provider errors since last gateway start
T=$(ps -o lstart= -p $(ps aux | grep 'gateway.*--replace' | grep -v grep | awk '{print $2}' | tail -1) 2>/dev/null)
echo "Gateway started: $T"
```

## Log Pattern

```
WARNING gateway.run: Primary provider auth failed:
  No inference provider configured.
  Run 'hermes model' to choose a provider and model,
  or set an API key (OPENROUTER_API_KEY, OPENAI_API_KEY, etc.) in ~/.hermes/.env.
  — trying fallback
```

Key indicators:
- `api_calls=0` in the response line — no LLM was called
- `response=199 chars` — the canned error message
- Every inbound message gets this response (8-16s processing time)

## Successful Log Pattern (after fix)

```
INFO gateway.run: inbound message: platform=telegram user=Федор chat=-1003989022466 msg='Раз'
INFO gateway.run: response ready: platform=telegram chat=-1003989022466 time=XXs api_calls=1 response=N chars
```

Key indicators:
- `api_calls=1` — LLM was called successfully
- Response is content-dependent, not a fixed 199 chars
