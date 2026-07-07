# Session recovery from old state.db backups

When Hermes's primary session database is lost (crash, state reset, data loss), check the backup directory:

```
/opt/data/backups/state.db.<YYYYMMDD>_<HHMMSS>
```

These are daily snapshots of the full session DB. The most recent backup contains the most sessions, but the **oldest** backup (closest to the crash date) may contain sessions that were lost during recovery.

## How to query

```python
import sqlite3, shutil

# 1. Copy backup to temp
bp = "/opt/data/backups/state.db.20260629_040331"
local = "/tmp/old_state.db"
shutil.copy2(bp, local)

# 2. Open read-only
conn = sqlite3.connect(local)
cursor = conn.cursor()

# 3. Find sessions by title
cursor.execute("""
SELECT id, title, datetime(started_at, 'unixepoch')
FROM sessions 
WHERE title LIKE '%keyword%'
ORDER BY started_at DESC
""")

# 4. Read messages from a session
cursor.execute("""
SELECT role, substr(content, 1, 300)
FROM messages 
WHERE session_id = 'SESSION_ID'
ORDER BY id
LIMIT 50
""")
```

## Multi-source recovery (beyond state.db)

When sessions are lost, amplify the search by combining FOUR sources:

| Source | Location | What survives |
|--------|----------|---------------|
| **RAG/ChromaDB** | `/opt/data/rag/chroma_db` | Project documents, analysis files, plans, copy |
| **Filesystem** | `/opt/data/sketches/`, `/opt/data/dashboard/` | HTML mockups, code artifacts, configs |
| **Port registry** | `/opt/data/registry/ports.md` | Domain→port mappings, deployment records |
| **Docker remnants** | `docker images`, compose files | Container images even when containers are dead |

### RAG search example

```python
import sys
sys.path.insert(0, '/opt/data/rag/.venv/lib/python3.13/site-packages')
from fastembed import TextEmbedding
import chromadb

client = chromadb.PersistentClient(path="/opt/data/rag/chroma_db")
collection = client.get_collection(name="business_machine")

# List all document sources
all_docs = collection.get(limit=10000)
sources = set(m['source'] for m in all_docs['metadatas'] if m and 'source' in m)
for s in sorted(sources):
    print(s)
```

Look for file names matching the project: `site-plan-*.md`, `*analysis-*.md`, `dashboard-*.md`, brand guides, copywriter texts.

### Filesystem search pattern

```bash
# Sketches directory (surviving HTML mockups)
find /opt/data/sketches -type f | head -30

# Project-specific directories
find /opt/data -maxdepth 4 -type d \( -iname "*stairs*" -o -iname "*lesn*" -o -iname "*crm*" \) 2>/dev/null

# Dashboard code
find /opt/data -maxdepth 4 -type d -iname "*dashboard*" 2>/dev/null
```

### Port registry search

The port registry at `/opt/data/registry/ports.md` records every service deployment:

```
app.spbstairs.info → port 8760 (Docker)
crm-old.spbstairs.info → port 8081 (localhost)
```

Cross-reference with actual listening ports:
```bash
cat /proc/net/tcp | awk '{print $2}' | grep -E ':1F9[0-9a-fA-F]|:1F8[0-9a-fA-F]' | while read line; do
    port=$(echo $line | cut -d: -f2)
    port_dec=$((16#$port))
    echo "Port $port_dec listening"
done
```

## Key findings from actual session recovery (Jul 2026)

- Oldest backup (June 29) had only 26 sessions — most were already lost
- Many sessions from June 28 existed as **stubs** (title + metadata) but had **0 messages** — data was cleaned during crash recovery
- The only surviving session with content was `"Корректировка проекта лестницы"` (322 messages)
- Sessions about `app.spbstairs.info` (dashboard for stairs CRM) were completely lost
- RAG retained: `rlm-analysis-wooden-stairs.md`, `site-plan-lesnitsy.md`, `copywriter-texts.md`, `dashboard-structure-plan.md`
- Filesystem retained: `sketches/lesnitsy-bento/index.html`, `sketches/lesnitsy-mockup/index.html`
- Port registry documented: `app.spbstairs.info → 8760 (Docker)`, `crm-old.spbstairs.info → 8081`

## Limitations

| Issue | Why |
|-------|-----|
| Backup schedule | Daily at ~04:00. Up to 24h of data loss between backup and crash |
| Stub sessions | Sessions with metadata but no messages — partial recovery only |
| Schema drift | Old backups may use different column names (e.g. `started_at` vs `created_at`) — inspect with `PRAGMA table_info(sessions)` |
| Deleted messages | Compaction/cleanup may remove messages even in backups |
| RAG staleness | RAG only contains what was explicitly loaded — may not have code or session context |
| Container code loss | Docker containers that crashed leave no source on host — registry + RAG documents are the only evidence |

## Schema differences

Current vs old state.db — columns may differ. Always inspect first:

```python
cursor.execute("PRAGMA table_info(sessions);")
cols = cursor.fetchall()
for c in cols:
    print(c[1], c[2])  # name, type
```
