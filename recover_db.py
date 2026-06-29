import sqlite3, os

db = "/opt/data/state.db"
bak = "/opt/data/state.db.unrecoverable"
newdb = "/opt/data/state.db"

# First backup the corrupted file
os.rename(db, bak)
print(f"BACKUP:{os.path.getsize(bak)}")

# Try to recover using SQLite's recovery mode
try:
    # Create new empty database
    conn = sqlite3.connect(newdb)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    
    # Try to attach old DB in recovery mode and copy what we can
    conn.execute(f"ATTACH DATABASE ? AS old", (bak,))
    
    # Try to get tables from old DB
    try:
        tables = conn.execute("SELECT name, sql FROM old.sqlite_master WHERE type='table'").fetchall()
        print(f"TABLES_FOUND:{len(tables)}")
        for name, sql in tables:
            try:
                conn.execute(sql)
                conn.execute(f"INSERT INTO {name} SELECT * FROM old.{name}")
                print(f"  RESTORED:{name}")
            except Exception as e:
                print(f"  SKIP:{name} - {str(e)[:50]}")
    except Exception as e:
        print(f"CANT_READ_SCHEMA:{str(e)[:50]}")
    
    conn.execute("DETACH old")
    conn.close()
    
except Exception as e:
    print(f"ERR:{str(e)[:80]}")
    # Restore backup if all failed
    os.rename(bak, newdb)
    print("RESTORED_BACKUP")

# Final check
fsize = os.path.getsize(newdb) if os.path.exists(newdb) else 0
print(f"FINAL_SIZE:{fsize}")
