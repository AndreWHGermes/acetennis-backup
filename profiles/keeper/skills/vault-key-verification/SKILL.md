---
name: vault-key-verification
description: Daily verification of all API keys in the Business Machine Vault. Tests keys via Vault CLI, records results in PostgreSQL agent_events, reports failures.
category: devops
---

# Vault Key Verification

## Trigger
Daily cron job at 03:00 MSK. Run by the Master Keys agent.

## Steps

### 1. Test Keys via Vault CLI
```bash
cd /opt/data/vault && python3 vault.py test <key_name> 2>&1
```

Vault CLI is at `/opt/data/vault/vault.py`, keys stored in `/opt/data/vault/keys.json`.

### 2. Check each active API key
Active keys with known providers to test:
- `ea01` — EastAI (api_key)
- `ds01` — DeepSeek (api_key)
- `tg_main` — Telegram bot @GermesMCP_bot (bot_token)
- `tg_office` — Telegram bot @GermesVizar_bot (bot_token)
- `gh01` — GitHub PAT (api_key)
- `gh02` — GitHub PAT (api_key, stored at top-level of keys.json, not in "keys" dict)

### 3. Record in PostgreSQL
DB config: `source /opt/data/profiles/shared/db_config.sh`
Table: `public.agent_events`
Columns: event_type, payload (jsonb with key, provider, type, status, message)

SSH access: `sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16`
Container: `docker ps --filter name=acetennis-hasura_acetennis-postgres`

### 4. Report
- If ALL keys OK: "🔑 Мастер Ключей · 🟢 OK — Все ключи активны"
- If ANY key fails: Alert for each broken key: "🔑 Мастер Ключей · 🔴 ОШИБКА — ключ [name] вернул [error]. Требуется действие Андрея."

## Pitfalls

### vault.py bugs (fixed 2026-06-19)
1. `key_info()` crashes on missing `status`/`status_history` fields — fixed with `.get()` defaults
2. `get_key()` doesn't check top-level entries (gh02) — fixed
3. `get_key()` doesn't support `key` field (gh02 uses `key` instead of `value`) — fixed
4. No GitHub provider in `test_key()` — added with `https://api.github.com/user` endpoint
5. `list_keys()` crashes on missing `status` field — fixed

### Key truncation
Keys in `keys.json` may be stored truncated (e.g., `sk-gJK...o4GP`). The actual value must have been provided via Vault API with full key. If values look truncated, they ARE truncated — report as broken.

### Vault Server
Vault HTTP server (`python3 server.py`) runs on localhost:8766. If not running, use CLI directly.
