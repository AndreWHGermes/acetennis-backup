#!/usr/bin/env python3
"""Repair corrupted state.db"""
import sqlite3, os, shutil, sys

db = "/opt/data/state.db"
bak = db + ".repair_bak"

# Backup
shutil.copy2(db, bak)
print(f"BACKUP: {os.path.getsize(bak)} bytes")

try:
    conn = sqlite3.connect(db)
    c = conn.cursor()
    c.execute("PRAGMA integrity_check")
    result = c.fetchone()[0]
    print(f"INTEGRITY: {result}")
    
    if "ok" in result.lower():
        print("DB is OK, no repair needed")
        sys.exit(0)
    
    # Try repair - dump to memory and restore
    print("Attempting repair via .dump + restore...")
    conn.close()
    
    # Close connections and import
    conn = sqlite3.connect(db)
    # Try to get all table names
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in c.fetchall()]
    print(f"Tables found: {tables}")
    conn.close()
    
except Exception as e:
    print(f"ERR: {e}")
    sys.exit(1)
