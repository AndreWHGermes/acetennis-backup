#!/usr/bin/env python3
"""Verify daily backup artifacts: SQLite, PostgreSQL dump, Git commit, GitHub SSH.

Writes to /opt/data/tmp/ (NOT /tmp/ — protected in cron mode).
Delete after use. Exit code 0 = all checks pass (warnings allowed).
Exit code 1 = at least one hard failure.
"""
import sqlite3, os, subprocess, gzip, sys

FAIL = 0
OK = 0
WARN = 0

def check(label, condition, detail=""):
    global FAIL, OK, WARN
    if condition is True:
        OK += 1
        print(f"  [OK]  {label}")
    elif condition == "WARN":
        WARN += 1
        print(f"  [WARN] {label} — {detail}")
    else:
        FAIL += 1
        print(f"  [FAIL] {label} — {detail}")

def find_latest(prefix):
    """Find the most recent file matching prefix in /opt/data/backups/."""
    import glob
    files = sorted(glob.glob(f"/opt/data/backups/{prefix}*"))
    return files[-1] if files else None

print("=== BACKUP VERIFICATION ===")
print()

# --- 1. SQLite ---
print("[SQLite state.db]")
state_bk = find_latest("state.db.")
if state_bk and os.path.exists(state_bk):
    try:
        conn = sqlite3.connect(state_bk)
        tables = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        conn.close()
        sz_mb = os.path.getsize(state_bk) / (1024 * 1024)
        check("File exists", True)
        check(f"Size: {sz_mb:.0f} MB", sz_mb > 1, f"too small ({sz_mb:.1f} MB)")
        check(f"Tables: {tables}", tables >= 5, f"only {tables}")
        check(f"Sessions: {sessions}", sessions > 0, "no sessions")
    except Exception as e:
        check("Integrity", False, str(e))
else:
    check("File found", False, f"not found: {state_bk or 'no backups'}")

# --- 2. PostgreSQL ---
print()
print("[PostgreSQL business_machine]")
pg_bk = find_latest("business_machine_")
if pg_bk and os.path.exists(pg_bk):
    try:
        sz = os.path.getsize(pg_bk)
        content = gzip.open(pg_bk).read().decode(errors='replace')
        has_header = "PostgreSQL database dump" in content
        create_tables = content.count("CREATE TABLE")

        check("File exists", True)
        check(f"Size: {sz} bytes", True)
        check("Valid header", has_header, "missing 'PostgreSQL database dump'")
        if create_tables > 0:
            check(f"User tables: {create_tables}", True)
        else:
            check("User tables: 0", "WARN", "database is empty — no user tables")
    except Exception as e:
        check("Readable", False, str(e))
else:
    check("File found", False, f"not found: {pg_bk or 'no backups'}")

# --- 3. Git ---
print()
print("[Git commit]")
try:
    r = subprocess.run(
        ["git", "log", "--oneline", "-1"],
        capture_output=True, text=True, cwd="/opt/data"
    )
    commit = r.stdout.strip()
    has_backup = "Daily backup" in commit and "Keeper cron" in commit
    check(f"Latest commit: {commit[:60]}", has_backup, commit[:60])

    # Check commit is from today
    import datetime
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    is_today = today in commit
    check(f"Today's date ({today})", is_today, f"date not in commit msg")
except Exception as e:
    check("Git available", False, str(e))

# --- 4. GitHub SSH ---
print()
print("[GitHub push]")
try:
    r = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        capture_output=True, text=True, cwd="/opt/data"
    )
    remote = r.stdout.strip()
    check(f"Remote: {remote.split('@')[-1] if '@' in remote else remote[:50]}", bool(remote))

    r = subprocess.run(
        ["ssh", "-o", "ConnectTimeout=5", "-o", "StrictHostKeyChecking=no",
         "-o", "BatchMode=yes", "-T", "git@github.com"],
        capture_output=True, text=True
    )
    stderr = r.stderr.lower()
    if "successfully authenticated" in stderr:
        check("SSH auth", True)
    elif "permission denied" in stderr:
        check("SSH auth", "WARN", "key not registered on GitHub — push will fail")
    else:
        check("SSH auth", "WARN", stderr.strip()[:80])
except Exception as e:
    check("SSH check", False, str(e))

# --- Summary ---
print()
print(f"=== VERDICT: {OK} OK, {WARN} warnings, {FAIL} failures ===")
sys.exit(0 if FAIL == 0 else 1)
