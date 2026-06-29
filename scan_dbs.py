import sqlite3, os, subprocess, sys
r = subprocess.run(["find","/opt","-name","*.db"], capture_output=True, text=True, timeout=10).stdout.strip().split("\n")
for db in r:
    if not db: continue
    try:
        conn = sqlite3.connect(db)
        c = conn.cursor()
        c.execute("PRAGMA integrity_check")
        ok = c.fetchone()[0][:15]
        conn.close()
    except Exception as e:
        ok = "ERR:" + str(e)[:20]
    print(f"{os.path.basename(db)} ({os.path.getsize(db)}) -> {ok}")
