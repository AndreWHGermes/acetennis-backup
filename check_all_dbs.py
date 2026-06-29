import sqlite3, os

dbs = [
    "/opt/data/state.db",
    "/opt/data/profiles/rlm-analyst/state.db",
    "/opt/data/profiles/growth-agent/state.db",
    "/opt/data/profiles/keeper/state.db",
    "/opt/data/profiles/business-assistant/state.db",
    "/opt/data/profiles/chief-programmer/state.db",
    "/opt/data/kanban.db",
    "/opt/data/verification_evidence.db",
]
for db in dbs:
    if not os.path.exists(db):
        print(f"MISS: {db}")
        continue
    size = os.path.getsize(db)
    try:
        conn = sqlite3.connect(db, timeout=1)
        c = conn.cursor()
        c.execute("PRAGMA integrity_check")
        r = c.fetchone()[0][:15]
        conn.close()
    except Exception as e:
        r = f"ERR:{str(e)[:30]}"
    print(f"{os.path.basename(os.path.dirname(db))}/{os.path.basename(db)} ({size}) -> {r}")
