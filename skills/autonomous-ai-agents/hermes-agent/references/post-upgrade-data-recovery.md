# Post-Upgrade Data Recovery (Memory Loss)

## Problem

After updating Hermes Agent (pulling a new Docker image and restarting), the agent reports "day zero" — no memory, no user profile, no past sessions — even though `~/.hermes` (mounted as `HERMES_HOME`) is intact.

## Root Cause

Hermes stores sessions, memory, and user profile data in an **SQLite state database** (`state.db`) located at `HERMES_HOME/state.db`, inside the Docker volume. The SQLite WAL files (`state.db-wal`, `state.db-shm`) may hold pending writes.

When Hermes updates across **major schema versions**, the database schema may have changed. New versions can drop or rename internal tables like `memory` and `user_profile`. If the WAL gets checkpointed into the new schema, the old records become inaccessible even though the WAL was intact.

## Diagnosis

### Step 1: Check if old data exists in state.db

```bash
# From inside the container (Hermes has Python with sqlite3)
python3 -c "
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
tables = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;\").fetchall()
print('Tables:', [t[0] for t in tables])
for t in tables:
    count = conn.execute(f'SELECT COUNT(*) FROM \"{t[0]}\"').fetchone()[0]
    print(f'  {t[0]}: {count} rows')
conn.close()
"
```

### Step 2: Check schema version

```python
conn.execute('SELECT * FROM schema_version').fetchall()
```

If version is > what produced the old data, schema may have changed.

### Step 3: Check if `memory` or `user_profile` tables ever existed

Look at the database schema — if these tables are absent and the schema version is new, they were dropped during migration.

### Step 4: Check the WAL file size

Large WAL (`state.db-wal`) may indicate uncheckpointed writes from a previous session:

```bash
ls -la /opt/data/state.db-wal
```

Force a full checkpoint:

```python
conn.execute('PRAGMA wal_checkpoint(TRUNCATE);')
```

If WAL shrinks but no old sessions appear, the data was from the current session, not prior ones.

### Step 5: Check sessions.json (gateway routing index)

```bash
python3 -c "
import json
with open('/opt/data/sessions/sessions.json') as f:
    data = json.load(f)
print(f'{len(data)} session entries')
for k, v in data.items():
    print(f'  {k}: session_id={v.get(\"session_id\")}, created={v.get(\"created_at\")}')
"
```

If this only contains the current session, old data is truly gone.

## Recovery

### What CAN be recovered:
- Session transcripts still in SQLite (if old schema tables are still present and readable)
- Curator backups (if curator was enabled before upgrade) — check `~/.hermes/logs/curator/` for backup archives
- Memory stored via external providers (Honcho, Mem0, etc.) — reconnect the provider

### What CANNOT be recovered (in this scenario):
- Memory from the built-in SQLite-backed store if the schema migrated and the old tables were dropped
- User profile data stored in the same way

## Prevention

1. **Enable curator backups** before major upgrades:
   ```bash
   hermes config set curator.enabled true
   hermes config set curator.backup.enabled true
   ```

2. **Use an external memory provider** for durable cross-version memory:
   ```bash
   hermes config set memory.provider honcho  # or mem0, holographic, etc.
   hermes memory setup
   ```

3. **Manual backup before upgrade**:
   ```bash
   cp ~/.hermes/state.db ~/.hermes/state.db.pre-upgrade-backup
   cp -r ~/.hermes/sessions ~/.hermes/sessions.pre-upgrade-backup
   ```

4. **Pin Docker image version** instead of using `:latest`:
   ```bash
   docker pull nousresearch/hermes-agent:v0.15.0
   # Update docker-compose.yml to reference the tag
   ```

## Session-Specific Example

This diagnosis was performed on a Hermes v0.15.1 Docker container where the user reported memory loss after `docker pull nousresearch/hermes-agent:latest`. Key findings:
- `schema_version` was 14
- No `memory` or `user_profile` tables existed
- Only current session (99 messages) in the database
- WAL was 4MB but contained only current-session data after checkpoint
- All files in `/opt/data/` showed creation time ≈ upgrade time, indicating the volume was re-initialized or the old directory was replaced
