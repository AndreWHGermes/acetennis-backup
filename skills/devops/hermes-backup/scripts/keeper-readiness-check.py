#!/usr/bin/env python3
"""Keeper readiness diagnostic — checks if the keeper cron job can process events.

Run this to quickly diagnose blockers before attempting event processing.
Exit code 0 = ready; non-zero = blocked (details on stdout).
"""

import os
import sys
import json
from pathlib import Path

PROFILES_DIR = Path("/opt/data/profiles")
PROFILES_RESTORED_DIR = Path("/opt/data/profiles.restored")
DB_CONFIG_REL = "shared/db_config.sh"

CHECKS = []

def check(name, fn):
    ok, detail = fn()
    CHECKS.append((name, ok, detail))
    return ok

def main():
    # 1. profiles/ is a real directory (not symlink)
    def _check1():
        if PROFILES_DIR.is_symlink():
            return False, f"SYMLINK → {PROFILES_DIR.resolve()} (root-owned targets cause .managed EACCES)"
        if PROFILES_DIR.is_dir():
            return True, "real directory"
        return False, "missing"

    check("profiles/ is real dir", _check1)

    # 2. profiles/keeper/ exists and accessible
    def _check2():
        kdir = PROFILES_DIR / "keeper"
        if not kdir.exists():
            return False, "directory missing — create with mkdir -p"
        if not os.access(kdir, os.R_OK):
            return False, "not readable"
        soul = kdir / "SOUL.md"
        if soul.exists() and os.access(soul, os.R_OK):
            return True, f"initialized (SOUL.md ok)"
        return True, "exists, readable (not yet initialized — will auto-init on first cron run)"

    check("profiles/keeper/ accessible", _check2)

    # 3. db_config.sh exists and readable
    def _check3():
        for base in [PROFILES_DIR, PROFILES_RESTORED_DIR]:
            cfg = base / DB_CONFIG_REL
            if cfg.exists():
                if os.access(cfg, os.R_OK):
                    return True, f"readable at {cfg}"
                else:
                    st = cfg.stat()
                    perm = oct(st.st_mode)[-3:]
                    return False, f"exists at {cfg} but NOT readable (perms {perm}, owner {st.st_uid})"
        return False, "missing from both profiles/ and profiles.restored/"

    check("db_config.sh readable", _check3)

    # 4. PostgreSQL port reachable
    def _check4():
        import socket
        for host, port in [("127.0.0.1", 5432), ("91.132.57.16", 5432)]:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(3)
                s.connect((host, port))
                s.close()
                return True, f"port {port} open on {host}"
            except Exception:
                continue
        return False, "port 5432 not reachable (localhost or remote)"

    check("PostgreSQL reachable", _check4)

    # 5. pg8000 available
    def _check5():
        try:
            import pg8000
            return True, f"pg8000 {pg8000.__version__ if hasattr(pg8000, '__version__') else 'installed'}"
        except ImportError:
            return False, "not installed — run: uv pip install pg8000"

    check("pg8000 available", _check5)

    # 6. Docker container check (informational)
    def _check6():
        try:
            import subprocess
            result = subprocess.run(["docker", "ps", "--filter", "name=postgres", "--format", "{{.Names}}"],
                                    capture_output=True, text=True, timeout=5)
            if result.returncode == 0 and result.stdout.strip():
                return True, f"container running: {result.stdout.strip()}"
            elif "Cannot connect" in result.stderr:
                return False, "Docker daemon not running"
            else:
                return False, "no postgres container found"
        except FileNotFoundError:
            return False, "docker CLI not found"
        except Exception as e:
            return False, str(e)

    check("Docker/Postgres", _check6)

    # Summary
    print("\n" + "=" * 60)
    print("KEEPER READINESS DIAGNOSTIC")
    print("=" * 60)

    blocked = 0
    for name, ok, detail in CHECKS:
        icon = "✓" if ok else "✗"
        print(f"  {icon} {name}: {detail}")
        if not ok:
            blocked += 1

    print("=" * 60)
    if blocked == 0:
        print("READY — all checks passed")
        sys.exit(0)
    else:
        print(f"BLOCKED — {blocked} check(s) failed")
        print("\nRequired root fixes:")
        print("  docker exec -u root <container> chmod 644 /opt/data/profiles.restored/shared/db_config.sh")
        print("  docker exec -u root <container> cp /opt/data/profiles.restored/shared/db_config.sh /opt/data/profiles/shared/")
        print("  docker start acetennis-postgres")
        print("")
        print("Without root:")
        print("  uv pip install pg8000  # if missing")
        sys.exit(1)

if __name__ == "__main__":
    main()
