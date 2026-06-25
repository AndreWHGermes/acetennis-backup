# Session / Memory Diagnostic Reference

Diagnose "agent doesn't remember context" or "session keeps resetting" in Hermes Agent.

## Quick triage (5 min)

```bash
# 1. Gateway idle-TTL (most common cause)
grep 'AGENT_CACHE_IDLE_TTL_SECS' /opt/hermes/gateway/run.py
# Expected: 86400.0 (24h). Default: 3600.0 (1h).

# 2. state.db integrity
python3 -c "
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
print('Integrity:', c.execute('PRAGMA integrity_check').fetchone()[0])
print('Journal:', c.execute('PRAGMA journal_mode').fetchone()[0])
c.close()
"
# Integrity must be "ok". Journal should be "wal".

# 3. Gateway restart history
grep 'signal=SIGTERM' /opt/data/logs/gateway.log | wc -l
# >3 in 24h = instability

# 4. Server reboot cron
grep -i 'shutdown\|reboot' /var/spool/cron/crontabs/* 2>/dev/null
# Automatic reboots destroy session continuity
```

## Fix procedures

### 0. Rebuild FTS5 index (session_search returns no results)

When `session_search()` returns empty results even though sessions exist in the DB, the FTS5 virtual table indexes are empty. This can happen after a crash or when the gateway starts while another instance is already rebuilding the index.

**Diagnose:**
```bash
python3 -c "
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
try:
    r = c.execute('SELECT count(*) FROM messages_fts_data').fetchone()
    print('FTS5 data rows:', r[0])
    print('Messages total:', c.execute('SELECT count(*) FROM messages').fetchone()[0])
except: print('FTS5 table missing')
c.close()
"
```
If FTS5 rows = 0 but messages > 0, the index needs rebuilding.

**Fix — drop and recreate FTS5 virtual tables:**
```python
import sqlite3
db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()
for t in ['messages_fts', 'messages_fts_data', 'messages_fts_idx',
          'messages_fts_content', 'messages_fts_docsize', 'messages_fts_config']:
    c.execute(f"DROP TABLE IF EXISTS {t}")
c.execute("""
    CREATE VIRTUAL TABLE messages_fts USING fts5(
        content, content=messages, content_rowid=id, tokenize='trigram'
    )
""")
db.commit()
c.execute("INSERT INTO messages_fts(rowid, content) SELECT id, content FROM messages")
db.commit()
print(f"Rebuilt: {c.execute('SELECT count(*) FROM messages_fts_data').fetchone()[0]} rows")
db.close()
```

Restart gateway after rebuilding: `hermes gateway restart`

### 1. Increase idle-TTL

Gateway evicts cached agent sessions after 1h idle by default:

```bash
# Edit /opt/hermes/gateway/run.py, line ~65:
# _AGENT_CACHE_IDLE_TTL_SECS = 3600.0  →  86400.0  (24 hours)
# Then restart gateway:
hermes gateway restart
```

### 2. Repair state.db corruption

```bash
# Stop gateway first
python3 -c "
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
c.execute('PRAGMA journal_mode=WAL')  # Prevents future corruption
c.execute('VACUUM')                    # Rebuilds DB, recovers space
print(c.execute('PRAGMA integrity_check').fetchone()[0])
c.close()
"
# Start gateway
chown hermes:hermes /opt/data/state.db
hermes gateway start
```

### 3. Docker OOM protection

When gateway leaks memory (RSS grows 77MB→400MB+ in 1.5h), Docker OOM kills the container:

```bash
# From host:
docker update --memory=1g --memory-swap=2g hermes
docker inspect --format='{{.HostConfig.Memory}}' hermes  # Verify: 1073741824 = 1G

# Persist via @reboot cron:
echo '@reboot /bin/bash /path/to/apply-memory-limit.sh' | crontab -
```

### 4. Remove destructive server reboot cron

```bash
# Check:
crontab -l | grep -E 'shutdown|reboot|poweroff'
# Remove:
(crontab -l | grep -v 'shutdown\|reboot\|poweroff') | crontab -
```

## Common root causes

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| Bot seems fresh/new each time you message | idle-TTL (default 1h) | Increase to 86400 |
| "Final stream delivery not confirmed" in logs | Gateway crash/restart mid-session | Check OOM, remove reboot cron |
| SQLite "database disk image is malformed" | Corrupted state.db | VACUUM + WAL mode |
| "UNIQUE constraint failed: sessions.title" | DB schema constraint error | VACUUM |
| Gateway crashes after hours of uptime | Memory leak → OOM kill | Docker --memory=1g |
| All context lost after server restart | Cron auto-reboot | Remove shutdown cron |
| Session has user_id=NULL in state.db | Gateway restart created orphan session | Resume existing session via /resume |
