import sqlite3, datetime, json

db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()

# Session details
print("=== SESSION 20260623_220852 ===")
c.execute("SELECT count(*), min(timestamp), max(timestamp) FROM messages WHERE session_id='20260623_220852_80541aab'")
r = c.fetchone()
print(f"  Messages: {r[0]}, From: {r[1]} -> To: {r[2]}")

# Most recent sessions with titles
print("\n=== LAST 10 SESSIONS ===")
c.execute("SELECT id, title, started_at, message_count FROM sessions ORDER BY started_at DESC LIMIT 10")
for r in c.fetchall():
    t = datetime.datetime.fromtimestamp(r[2]).strftime("%m-%d %H:%M")
    print(f"  {r[0][:24]:24s} | {t:12s} | msgs={r[3]:4d} | {str(r[1] or '?')[:40]}")

# Messages per day
print("\n=== MESSAGES PER DAY ===")
c.execute("SELECT strftime('%Y-%m-%d', datetime(timestamp, 'unixepoch')) as d, count(*) as n FROM messages GROUP BY d ORDER BY d DESC LIMIT 10")
for r in c.fetchall():
    print(f"  {r[0]}: {r[1]} msgs")

# FTS status
print("\n=== FTS5 STATUS ===")
for tbl in ['messages_fts_data', 'messages_fts_content', 'messages_fts_idx']:
    try:
        c.execute(f"SELECT count(*) FROM {tbl}")
        print(f"  {tbl}: {c.fetchone()[0]} rows")
    except:
        print(f"  {tbl}: NOT ACCESSIBLE")

# Filter out session_search errors
print("\n=== FTS5 DIAG ===")
c.execute("SELECT count(*) FROM messages_fts_data")
print(f"  FTS5 data table: {c.fetchone()[0]} entries")

db.close()

# Vault check
print("\n=== VAULT ===")
try:
    d = json.load(open('/opt/data/vault/keys.json'))
    keys = d.get('keys', {})
    print(f"  Keys in vault: {len(keys)}")
    for k, v in keys.items():
        print(f"    {k}: {v.get('name', v.get('username', '?'))}")
except Exception as e:
    print(f"  Error: {e}")
