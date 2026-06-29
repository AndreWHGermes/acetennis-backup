#!/usr/bin/env python3
"""
Hermes Auto-Cleanup — чистит мусор, который копится на сервере.
Запускать раз в сутки через cron.
"""
import os, shutil, subprocess, json, time
from pathlib import Path

HOME = Path("/opt/data")
LOGS = HOME / "logs"
CACHE = HOME / "cache"
BACKUPS = HOME / "backups"
STATE_DB = HOME / "state.db"
NOW = time.time()
DAY = 86400

def log(msg):
    print(f"[cleanup] {msg}")

def rm_f(glob_pattern):
    """Remove files matching a glob, return freed bytes."""
    freed = 0
    import glob
    for p in glob.glob(str(glob_pattern)):
        try:
            sz = os.path.getsize(p)
            os.remove(p)
            freed += sz
            log(f"  rm {p} ({sz//1024//1024}MB)")
        except Exception as e:
            log(f"  skip {p}: {e}")
    return freed

def rm_tree(path):
    """Remove a directory tree."""
    p = Path(path)
    if not p.exists():
        return 0
    try:
        sz = sum(f.stat().st_size for f in p.rglob('*') if f.is_file())
        shutil.rmtree(str(p))
        log(f"  rmdir {p} ({sz//1024//1024}MB)")
        return sz
    except Exception as e:
        log(f"  skip {p}: {e}")
        return 0

def clean_state_db_garbage():
    """Удаляем мусорные копии state.db (corrupt, repair_bak, vac_bak)."""
    total = 0
    for f in HOME.glob("state.db.corrupt*"):
        total += os.path.getsize(f)
        os.remove(f)
    for f in HOME.glob("state.db.repair_bak*"):
        total += os.path.getsize(f)
        os.remove(f)
    for f in HOME.glob("state.db.vac_bak*"):
        total += os.path.getsize(f)
        os.remove(f)
    for f in HOME.glob("state.db.recovered*"):
        total += os.path.getsize(f)
        os.remove(f)
    if total:
        log(f"  state.db garbage: {total//1024//1024}MB freed")
    return total

def clean_old_backups(keep_days=3):
    """Оставляем бэкапы только за последние N дней."""
    total = 0
    for f in BACKUPS.iterdir():
        if f.is_file() and f.stat().st_mtime < NOW - keep_days * DAY:
            sz = f.stat().st_size
            f.unlink()
            total += sz
    if total:
        log(f"  old backups: {total//1024//1024}MB freed")
    return total

def clean_screenshots():
    """Чистим кэш скриншотов браузера."""
    ss_dir = CACHE / "screenshots"
    return rm_tree(ss_dir)

def clean_pip_cache():
    """Чистим pip кэш."""
    pip_dir = HOME / "home" / ".cache" / "pip"
    return rm_tree(pip_dir)

def clean_uv_cache():
    """Чистим uv кэш."""
    uv_dir = HOME / "home" / ".cache" / "uv"
    return rm_tree(uv_dir)

def clean_huggingface_cache():
    """Чистим huggingface кэш."""
    hf_dir = HOME / "home" / ".cache" / "huggingface"
    return rm_tree(hf_dir)

def clean_fastembed_tmp():
    """Чистим fastembed временные файлы."""
    fe_dir = Path("/tmp/fastembed_cache")
    return rm_tree(fe_dir)

def clean_tmp_agent_browser():
    """Чистим временные папки browser-агентов."""
    total = 0
    for d in Path("/tmp").glob("agent-browser-*"):
        total += rm_tree(d)
    return total

def clean_host_docker():
    """Чистим Docker мусор на хосте (через SSH)."""
    ssh_key = HOME / "home" / ".ssh" / "id_ed25519"
    cmd = [
        "ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=5",
        "-i", str(ssh_key), "root@172.17.0.1",
        "docker image prune -f 2>/dev/null; docker builder prune -f 2>/dev/null; echo DONE"
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        if "DONE" in r.stdout:
            log("  host docker: OK")
        else:
            log(f"  host docker: {r.stderr[:200]}")
    except Exception as e:
        log(f"  host docker: {e}")

def main():
    log("Starting cleanup...")
    total = 0

    total += clean_state_db_garbage()
    total += clean_old_backups(keep_days=3)
    total += clean_screenshots()
    total += clean_pip_cache()
    total += clean_uv_cache()
    total += clean_huggingface_cache()
    total += clean_fastembed_tmp()
    total += clean_tmp_agent_browser()

    # Docker на хосте — без подсчёта, просто информируем
    clean_host_docker()

    log(f"Total freed: {total//1024//1024} MB")
    log("Cleanup done.")

if __name__ == "__main__":
    main()
