import sqlite3, os
db = "/opt/data/state.db"
print("DB size:", os.path.getsize(db))
try:
    conn = sqlite3.connect(db)
    c = conn.cursor()
    c.execute("PRAGMA integrity_check")
    r = c.fetchone()[0]
    print("CHECK:", r)
    conn.close()
except Exception as e:
    print("ERR:", e)
    print("Type:", type(e).__name__)
