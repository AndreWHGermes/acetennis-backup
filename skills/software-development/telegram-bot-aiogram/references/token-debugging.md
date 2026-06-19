# Telegram Bot Token Diagnostics

## How to check if a bot token is alive

```bash
python3 -c "
import urllib.request, json
token = 'BOT_TOKEN_HERE'
# Or read from config:
# import config; token = config.BOT_TOKEN
req = urllib.request.Request(f'https://api.telegram.org/bot{token}/getMe')
try:
    resp = urllib.request.urlopen(req, timeout=10)
    data = json.loads(resp.read())
    print(f'✅ Bot @{data[\"result\"][\"username\"]} token valid')
except urllib.error.HTTPError as e:
    print(f'HTTP {e.code}: {e.reason}')
    body = e.read().decode()
    print(f'Body: {body}')
except Exception as e:
    print(f'Connection error: {e}')
"
```

## Error codes and meanings

| Code | Response | Meaning | Action |
|------|----------|---------|--------|
| 200 | `{"ok":true,"result":{...}}` | Token works | Bot is fine |
| 400 | `Bad Request: ...` | Token malformed | Check for copy-paste errors |
| 401 | `Unauthorized` | Wrong token | User entered wrong token |
| **404** | **`Not Found`** | **Token is DEAD** | BotFather revoked it → user must create new |
| ConnectionError / timeout | N/A | Network can't reach api.telegram.org | Server-side issue (VPN, DNS, firewall) |

## 404 = Dead token (irreversible)

When `getMe` returns 404, the token has been **revoked by BotFather**. This happens when:
- User created a new token via BotFather (old one invalidated)
- Token was reset via `/revoke` command
- Bot deleted and recreated

**No way to recover a 404 token.** User must:
1. Open @BotFather
2. `/mybots` → select the bot → `API Token` → copy new token
3. Send you the new token
4. You update config.py and restart

## Common pitfalls

- **curl mask**: If you use `curl -s "https://api.telegram.org/bot$TOKEN/getMe"` and the shell has `set -x` or logs commands, the token is visible in process table. Use Python instead for reading from config files.
- **Network-level blocking**: Some servers (Russia, China) cannot reach api.telegram.org at all. In that case, the token is fine but you'll get ConnectionError. The bot still works from user's phone — Telegram servers talk directly to each other.
- **Conflict hides token problems**: If `pkill -f "main.py"` left a stale process, `getMe` will return 200 but the bot won't poll. Always kill all instances first, *then* verify the new bot starts clean.
