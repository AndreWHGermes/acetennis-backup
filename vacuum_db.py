import sqlite3, os, shutil

db = "/opt/data/state.db"
bak = "/opt/data/state.db.vacuum_bak"

# Backup
shutil.copy2(db, bak)
print(f"BACKUP: {os.path.getsize(bak)}")

# Vacuum to rebuild DB cleanly
conn = sqlite3.connect(db)
conn.execute("VACUUM")
conn.close()

# Check size
new_size = os.path.getsize(db)
print(f"VACUUM_DONE: {new_size} bytes (was {os.path.getsize(bak)})")

# Verify
conn = sqlite3.connect(db)
c = conn.cursor()
c.execute("PRAGMA integrity_check")
print(f"INTEGRITY: {c.fetchone()[0]}")
conn.close()
