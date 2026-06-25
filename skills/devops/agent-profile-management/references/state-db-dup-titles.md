# state.db Repair: Duplicate Session Titles

## Symptom

`session_search()` fails with:
```
IntegrityError: UNIQUE constraint failed: sessions.title
```

Even though `PRAGMA integrity_check` returns `ok`. The DB is physically intact but has a logical constraint violation — duplicate `title` values in the `sessions` table.

## Root Cause

Multiple session entries with the same `title` string (e.g., 4 sessions all titled `"Бизнес-Машина Germes"`). The FTS5/unique index on `sessions.title` rejects this.

## Detection

```python
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
cur = conn.cursor()
cur.execute('SELECT title, COUNT(*) FROM sessions GROUP BY title HAVING COUNT(*) > 1')
print(cur.fetchall())
```

## Fix

Keep the first occurrence (lowest rowid), delete the rest:

```python
import sqlite3
conn = sqlite3.connect('/opt/data/state.db')
cur = conn.cursor()

# Find duplicates
cur.execute('SELECT rowid, title FROM sessions WHERE title = ?', ('Бизнес-Машина Germes',))
rows = cur.fetchall()
keep_rowid = rows[0][0]

# Delete all but the first
for r in rows[1:]:
    cur.execute('DELETE FROM sessions WHERE rowid = ?', (r[0],))

conn.commit()

# Verify
cur.execute('SELECT title, COUNT(*) FROM sessions GROUP BY title HAVING COUNT(*) > 1')
assert len(cur.fetchall()) == 0, "Duplicate titles still exist"
conn.close()
```

## Verification

```python
conn = sqlite3.connect('/opt/data/state.db')
cur = conn.cursor()
cur.execute('PRAGMA integrity_check;')
print(cur.fetchone()[0])  # Should be 'ok'
cur.execute('SELECT COUNT(*) FROM sessions')
print(f'{cur.fetchone()[0]} sessions')
conn.close()
```

Then test `session_search()` — if it works, the DB is repaired.

## Prevention

This usually happens after a crash during session creation or an interrupted migration. Regular `PRAGMA integrity_check` won't catch it — the violation is in the application-level unique constraint, not the physical B-tree integrity. Periodically check for duplicate titles after any migration or restore.
