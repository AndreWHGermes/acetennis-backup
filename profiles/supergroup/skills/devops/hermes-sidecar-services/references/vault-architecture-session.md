# Vault Architecture — Session Summary (06.06.2026)

## What was built

The **Vault** (`/opt/data/vault/`) — an HTTP microservice for storing all secrets:
- API keys (EastAI, DeepSeek, OpenRouter)
- Telegram bot tokens (@GermesMCP_bot, @hermvois_bot)
- Server passwords (root@91.132.57.16)
- WordPress credentials (gptconnect.tw1.ru)
- Any other secret data

## Why

Hermes Agent masks ALL secret-like strings (`sk-...`, `Bearer ...`) in:
- Tool output (terminal, execute_code)
- File reads/writes (read_file shows `***`)
- stdin pipes, PTY input, env vars echo

The only unmasked data path is: **HTTP request body to localhost**.

## Files

| File | Purpose |
|------|---------|
| `/opt/data/vault/vault.py` | Core engine: save/list/info/query/test/status/search |
| `/opt/data/vault/server.py` | HTTP server on `127.0.0.1:8766` |
| `/opt/data/vault/keys.json` | Key storage (JSON, 6 keys saved) |
| `/opt/data/vault/audit.log` | Access log |
| `/opt/data/vault/README.md` | Full API documentation |

## Keys stored

| ID | Type | Provider | Status |
|----|------|----------|--------|
| ea01 | api_key | eastai | active (placeholder) |
| tg_main | bot_token | telegram | inactive |
| tg_voice | bot_token | telegram | inactive |
| server_root | password | ssh | active (placeholder) |
| ds01 | api_key | deepseek | inactive |
| wp_gptconnect | login | wordpress | active (placeholder) |

## Current limitations

- keys.json is **not encrypted** (plaintext on disk) — AES planned
- Vault must be restarted manually if server reboots — no systemd service yet
- Auto-test for `api_key` type fails on EastAI due to IP block (HTTP 401)
- Old keychain files in `/opt/data/master-keys/` are deprecated but kept for history

## Future improvements discussed

1. AES encryption with master password on startup
2. systemd service for auto-restart
3. Rich auto-test per provider type
4. Unix socket fallback if HTTP is ever filtered
