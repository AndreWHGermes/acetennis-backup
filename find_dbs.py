import sqlite3, os, subprocess

result = subprocess.run(["find", "/opt", "-name", "*.sqlite", "-o", "-name", "*.db"],
                       capture_output=True, text=True, timeout=10)
dbs = result.stdout.strip().split("\n")
for db in dbs:
    if not db: continue
    size = os.path.getsize(db)
    try:
        conn = sqlite3.connect(db)
        c = conn.cursor()
        c.execute("PRAGMA integrity_check")
        integrity = c.fetchone()[0]
        conn.close()
    except:
        integrity = "ERROR"
    print(f"{db} ({size} bytes) integrity={integrity}")
