# State.db Corruption — Recovery Case Study

## Error Signature

```
Session database not available: DatabaseError: database disk image is malformed.
```

## Tool Impact

- `session_search()` fails across all shapes (discovery, scroll, browse)
- Memory files (`MEMORY.md`, `USER.md`) are **unaffected** — they live in `/opt/data/memories/`
- Config, cron, skills, kanban are **unaffected** — they are separate files
- `sqlite3 state.db "PRAGMA integrity_check;"` also fails (or returns corruption)

## Detection

```bash
# Try to open the DB
python3 -c "
import sqlite3
try:
    conn = sqlite3.connect('/opt/data/state.db')
    conn.execute('SELECT COUNT(*) FROM sessions').fetchone()
    print('OK')
except Exception as e:
    print(f'CORRUPT: {e}')
"
```

## Root Causes Observed

1. **Post-upgrade schema mismatch** — Hermes v0.14 → v0.15.1 changed SQLite schema
2. **Backup-after-corruption trap** — If the daily backup ran *after* corruption, the backup is also corrupted. Size comparison doesn't help — backup may look the same size as original.

## Recovery Steps (used in this session)

```
Environment: Hermes v0.15.1, Docker, HERMES_HOME=/opt/data
State.db: 5.5 MB, corrupted
Backup state.db: 2.6 MB, also corrupted (backup happened after corruption)
```

1. **Verified memories survived** — checked `/opt/data/memories/MEMORY.md` and `USER.md`
2. **Verified config** — checked `/opt/data/config.yaml` for key settings (model, telegram, yonote, approvals)
3. **Verified cron** — read `/opt/data/cron/jobs.json` (18 jobs, all intact)
4. **Verified skills** — listed `/opt/data/skills/` (all categories present)
5. **Verified kanban** — confirmed `/opt/data/kanban.db` exists
6. **Verified MCP** — checked `/opt/data/yonote-dist/index.js`
7. **Reported status to user** — listed what survived vs what was lost

## What NOT to do

- Do NOT delete the corrupted state.db — the system may not recreate it correctly
- Do NOT assume backup is clean — verify integrity before restoring
- Do NOT treat memory loss as total loss — memories/ survives independently

## Prevention

- Add pre-backup integrity check to cron backup script
- Pin Hermes version instead of using `:latest`
- Keep separate backup of config, cron, skills independent of state.db
