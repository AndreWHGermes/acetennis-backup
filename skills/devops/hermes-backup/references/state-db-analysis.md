# SQLite state.db Analysis & Data Extraction

After recovering an old `state.db` (e.g., from a host filesystem after Docker upgrade), extract session information to understand what was being worked on.

## 1. Quick size check

The primary indicator of whether state.db has historical data:

| Size | Meaning |
|------|---------|
| < 5 MB | Fresh install or reset — only current session |
| 5-50 MB | Moderate usage — days/weeks of work |
| 50+ MB | Heavy usage — weeks of sessions + cron jobs |
| 300+ MB | Extensive usage — thousands of sessions |

## 2. Check schema version

```python
import sqlite3
conn = sqlite3.connect('/path/to/state.db')

# Schema version
cur = conn.execute("SELECT * FROM schema_version")
print(f"Schema version: {cur.fetchone()}")
```

## 3. List tables and row counts

```python
cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [row[0] for row in cur.fetchall()]
print(f"Tables: {tables}")

for t in tables:
    try:
        count = conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        print(f"  {t}: {count} rows")
    except Exception as e:
        print(f"  {t}: ERROR - {e}")
```

**Key tables:**
- `sessions` — conversation sessions
- `messages` — individual messages
- `messages_fts*` — full-text search index (auto-managed)

**Absent tables (old schema):** `memory`, `user_profile` — these were dropped in schema v14.

## 4. List all sessions

```python
from datetime import datetime
cur = conn.execute("""
    SELECT id, source, user_id, model, title, started_at, ended_at, message_count
    FROM sessions ORDER BY started_at DESC LIMIT 30
""")
for row in cur.fetchall():
    sid, source, uid, model, title, start, end, msg_count = row
    start_dt = datetime.fromtimestamp(start)
    end_str = datetime.fromtimestamp(end) if end else "активна"
    print(f"  [{start_dt}] {source} | user={uid} | model={model}")
    print(f"    Title: {title or 'без названия'}")
    print(f"    Msgs: {msg_count}")
```

## 5. Filter by user

```python
# By user_id (Telegram user ID)
cur = conn.execute("""
    SELECT id, title, model, started_at, message_count
    FROM sessions
    WHERE user_id='USER_ID'
    ORDER BY started_at DESC
""")
```

## 6. Session statistics

```python
# Total sessions
cur = conn.execute("SELECT COUNT(*) FROM sessions")
total = cur.fetchone()[0]

# By source
cur = conn.execute("SELECT source, COUNT(*) FROM sessions GROUP BY source ORDER BY COUNT(*) DESC")
for row in cur.fetchall():
    print(f"  {row[0]}: {row[1]}")

# By user
cur = conn.execute("""
    SELECT user_id, COUNT(*) FROM sessions
    WHERE user_id IS NOT NULL AND user_id != ''
    GROUP BY user_id ORDER BY COUNT(*) DESC
""")

# By day
cur = conn.execute("""
    SELECT DATE(started_at, 'unixepoch') as d, COUNT(*)
    FROM sessions GROUP BY d ORDER BY d DESC LIMIT 14
""")

# Models used
cur = conn.execute("""
    SELECT model, COUNT(*) FROM sessions
    WHERE model IS NOT NULL
    GROUP BY model ORDER BY COUNT(*) DESC
""")
```

## 7. Extract session previews (first messages)

```python
cur = conn.execute("""
    SELECT m.session_id, m.role, m.content, m.timestamp
    FROM messages m
    JOIN sessions s ON m.session_id = s.id
    WHERE s.user_id='USER_ID' AND m.role IN ('user', 'assistant')
    ORDER BY m.session_id, m.timestamp
""")
session_msgs = {}
for row in cur.fetchall():
    sid = row[0]
    if sid not in session_msgs:
        session_msgs[sid] = []
    if len(session_msgs[sid]) < 6:  # first 6 messages
        content = (row[2] or "")[:300]
        session_msgs[sid].append({
            "role": row[1],
            "content": content,
            "ts": str(datetime.fromtimestamp(row[3]))
        })
```

## 8. Full data export script

Use this pattern when you need to extract all user session data from an old state.db:

```python
#!/usr/bin/env python3
import sqlite3, json
from datetime import datetime

conn = sqlite3.connect('/root/.hermes/state.db')

data = {
    "sessions": [],
    "messages_count": 0,
    "sessions_per_user": {}
}

# Sessions
cur = conn.execute("""
    SELECT id, title, model, started_at, message_count, source
    FROM sessions WHERE user_id='USER_ID'
    ORDER BY started_at
""")
for row in cur.fetchall():
    data["sessions"].append({
        "id": row[0], "title": row[1], "model": row[2],
        "started_at": row[3], "message_count": row[4],
        "source": row[5],
        "started_dt": str(datetime.fromtimestamp(row[3]))
    })

# Totals
cur = conn.execute("SELECT COUNT(*) FROM messages")
data["messages_count"] = cur.fetchone()[0]

cur = conn.execute("""
    SELECT user_id, COUNT(*) FROM sessions
    WHERE user_id IS NOT NULL AND user_id != ''
    GROUP BY user_id ORDER BY COUNT(*) DESC
""")
for row in cur.fetchall():
    data["sessions_per_user"][row[0]] = row[1]

print(json.dumps(data, ensure_ascii=False, indent=2))
conn.close()
```
