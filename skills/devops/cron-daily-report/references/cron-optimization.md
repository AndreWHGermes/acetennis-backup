# Cron Job Optimization — Patterns from 2026-06-21 Audit

Full cron job review: 19 → 18 active jobs after cleanup.

## Dead Job Removal

**Removed (2):**
- `7b21264045d4` — old dashboard-sync (disabled, duplicate of active `761767734dee`)
- `1fd150be03f3` — group-watcher for old Hermes Office supergroup (no longer used)

**Paused (1):**
- `12fce94acef9` — Read group BRO (group fully read, no new messages)

## Frequency Tuning

**Keeper jobs slowed (every 15m → 30m):**
- `b3f1eae6d3e2` — Keeper queue processing (LLM-heavy)
- `cce21c85e95e` — keeper-chronicle (no_agent script)

96 → 48 runs/day each. 50% token savings for Keeper.

## New Watchdog Added

**Vault Watchdog** (`2a0d4227c11d`):
- Every 5m, no_agent=true, deliver=local
- Script: `vault-watchdog.sh` at `~/.hermes/scripts/`
- Pattern: `curl -sf health → if down: pkill + restart`
- Silent when healthy, outputs only on restart/failure

## Vault Watchdog Script

```bash
#!/bin/bash
VAULT_URL="http://localhost:8766/health"
VAULT_DIR="/opt/data/vault"

if curl -sf --max-time 3 "$VAULT_URL" > /dev/null 2>&1; then
    exit 0  # healthy, silent
fi

echo "⚠️ Vault упал. Перезапускаю..."
pkill -f "vault/server.py" 2>/dev/null
sleep 1
cd "$VAULT_DIR" && nohup python3 server.py > "$VAULT_DIR/vault.log" 2>&1 &
sleep 1

if curl -sf --max-time 3 "$VAULT_URL" > /dev/null 2>&1; then
    echo "✅ Vault перезапущен успешно"
else
    echo "❌ Vault не удалось перезапустить"
fi
```

## Current Cron Job Map (18 active, 1 paused)

| Time | Job | Type | Profile |
|------|-----|------|---------|
| 00:00 (log rotate) | Hermes auto | — | — |
| Every 3m | andre-stair-watchdog | no_agent | — |
| Every 5m | Server Watchdog | no_agent | — |
| Every 5m | dashboard-sync | no_agent | — |
| Every 5m | Vault Watchdog | no_agent | — |
| Every 30m | Keeper queue | LLM | keeper |
| Every 30m | keeper-chronicle | no_agent | — |
| Every 3h | Innovation collector | no_agent | — |
| 03:00 | Master Keys verification | LLM | master-keys |
| 04:00 | Server cleanup | LLM | default |
| 04:00 | Keeper daily backup | LLM | keeper |
| 04:15 | Daily report | LLM | default |
| 04:30 | Finance Collector | no_agent | — |
| 09:00 | Scout daily monitoring | LLM | scout |
| 10:00, 18:00 | Scout innovation | LLM | — |
| 23:00 | Wiki Yonote update | LLM | default |
| Sun 10:00 | Keeper Weekly Review | LLM | keeper |
| Mon 10:00 | Scout design-scout | LLM | — |

## Optimization Principles

1. **no_agent for watchdogs.** Server/Vault/AndreStair watchdogs use `no_agent=true` — zero tokens, zero cost.
2. **Collector + Analyzer pattern.** Innovation: python collector runs every 3h (no_agent), LLM analyzes twice daily. Separates data gathering from reasoning.
3. **Early-morning batch.** 04:00-04:30 window: cleanup + backup + report + finance. Server is idle, sequential execution is fine.
4. **Profile-scoped agents.** Keeper, Master Keys, Scout run under their profiles — isolation and proper SOUL/persona injection.
5. **Pause, don't delete uncertain jobs.** Group reader BRO paused, not removed — can resume if needed.
