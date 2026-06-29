import sqlite3, os

db = "/opt/data/state.db"
clean = "/opt/data/state_clean.db"

try:
    conn = sqlite3.connect(db, timeout=5)
    conn.execute('VACUUM INTO "/opt/data/state_clean.db"')
    conn.close()
    print("VACUUM_INTO_DONE")

    os.replace(clean, db)
    print("REPLACED:" + str(os.path.getsize(db)))

    conn = sqlite3.connect(db)
    c = conn.cursor()
    c.execute("PRAGMA integrity_check")
    print("CHECK:" + c.fetchone()[0])
    conn.close()
except Exception as e:
    print("ERR:" + str(e))
