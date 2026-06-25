# state.db Recovery Procedure

## Symptoms

Gateway logs show one or both of:
```
SQLite session store not available: database disk image is malformed
UNIQUE constraint failed: sessions.title
```

Or `hermes sessions list`/`hermes sessions stats` shows unexpectedly few sessions.

## Step-by-step recovery

### 1. Stop gateway

```bash
/opt/hermes/.venv/bin/hermes gateway stop
```

### 2. Backup current state.db

```bash
cp /opt/data/state.db /opt/data/state.db.bak.$(date +%Y%m%d_%H%M%S)
```

### 3. Check integrity

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
try:
    result = conn.execute('PRAGMA integrity_check;').fetchone()[0]
    print('Integrity:', result)
except Exception as e:
    print('Error:', e)
conn.close()
"
```

### 4. Repair: WAL mode + VACUUM

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
# Switch to WAL mode (crash-safe)
cur = conn.execute('PRAGMA journal_mode=WAL;')
print('Journal mode:', cur.fetchone()[0])
# VACUUM rebuilds the DB file
conn.execute('VACUUM;')
print('VACUUM done')
# Final integrity check
cur = conn.execute('PRAGMA integrity_check;')
print('Integrity:', cur.fetchone()[0])
conn.close()
"
```

### 5. Set permissions

```bash
chown hermes:hermes /opt/data/state.db
chmod 644 /opt/data/state.db
```

### 6. Restart gateway

```bash
/opt/hermes/.venv/bin/hermes gateway restart
```

### 7. Verify recovery

```bash
/opt/hermes/.venv/bin/hermes sessions stats
# Expected: "Total sessions: N  Total messages: M"
```

## When VACUUM fails

If VACUUM itself fails, the database is too damaged for in-place repair:

```bash
# Dump all readable data
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
with open('/tmp/sessions_dump.sql', 'w') as f:
    for line in conn.iterdump():
        f.write(line + '\n')
conn.close()
"
```

Then recreate:
```bash
cp /opt/data/state.db /opt/data/state.db.corrupt
rm /opt/data/state.db
# Gateway will recreate it fresh on next start
```

## Prevention

- **WAL mode** (`PRAGMA journal_mode=WAL`) — prevents corruption on crash
- **Regular backup** — include state.db in backup routine
- **Clean shutdown** — always use `hermes gateway stop`, never kill -9
