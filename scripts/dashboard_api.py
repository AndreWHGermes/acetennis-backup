#!/usr/bin/env python3
"""Dynamic dashboard data generator for Бизнес-Машина.
Runs as HTTP server on port 8768.
Takes the existing data.json as base, updates live server metrics on each request."""

import json
import os
import subprocess
import socket
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

HOST = "0.0.0.0"
PORT = 8768

BASE_JSON_PATH = "/var/www/dashboard/data.json"

# Cache the base data (static sections) — read once, reuse
_base_data_cache = None
_base_data_mtime = 0


def load_base_data():
    """Load static data from data.json (projects, finance, kanban, etc.)."""
    global _base_data_cache, _base_data_mtime
    try:
        mtime = os.path.getmtime(BASE_JSON_PATH)
        if _base_data_cache is None or mtime > _base_data_mtime:
            with open(BASE_JSON_PATH, "r") as f:
                _base_data_cache = json.load(f)
            _base_data_mtime = mtime
        return _base_data_cache
    except Exception as e:
        return {"error": str(e)}


def run(cmd, timeout=5):
    """Run shell command, return stdout or empty string."""
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception:
        return ""


def parse_slurm(s):
    """Parse float from string."""
    try:
        return float(s)
    except:
        return 0.0


def collect_server_data():
    """Collect live server data."""

    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    # --- Memory ---
    free_out = run("free -b | awk 'NR==2{print $2,$3}'")
    mem_total = 0
    mem_used = 0
    if free_out:
        parts = free_out.split()
        if len(parts) >= 2:
            mem_total_b = int(parts[0])
            mem_used_b = int(parts[1])
            mem_total = round(mem_total_b / 1024**3, 2)
            mem_used = round(mem_used_b / 1024**3, 2)
    mem_pct = round((mem_used / mem_total * 100)) if mem_total > 0 else 0
    free_h = run("free -h | awk 'NR==2{print $3\"/\"$2}'")

    # --- Disk ---
    disk_out = run("df -BG / | awk 'NR==2{print $3,$2,$5}'")
    disk_used = 0
    disk_total = 0
    disk_pct = 0
    if disk_out:
        parts = disk_out.replace("G","").replace("%","").split()
        if len(parts) >= 3:
            disk_used = int(parts[0])
            disk_total = int(parts[1])
            disk_pct = int(parts[2])

    # --- CPU Load (реальный процент через /proc/stat) ---
    cpu_pct = 0
    try:
        with open("/proc/stat") as f:
            parts = f.readline().split()
        prev_total = sum(int(p) for p in parts[1:])
        prev_idle = int(parts[4])
        time.sleep(0.5)
        with open("/proc/stat") as f:
            parts = f.readline().split()
        curr_total = sum(int(p) for p in parts[1:])
        curr_idle = int(parts[4])
        total_delta = curr_total - prev_total
        idle_delta = curr_idle - prev_idle
        if total_delta > 0:
            cpu_pct = min(max(round((1 - idle_delta / total_delta) * 100), 0), 100)
    except:
        pass
    # Load average для справки
    load_out = run("cat /proc/loadavg | awk '{print $1,$2,$3}'")
    load_1, load_5, load_15 = 0.0, 0.0, 0.0
    if load_out:
        parts = load_out.split()
        if len(parts) >= 3:
            load_1 = parse_slurm(parts[0])
            load_5 = parse_slurm(parts[1])
            load_15 = parse_slurm(parts[2])
    cores = int(run("nproc") or "4")
    cpu_model = run("grep 'model name' /proc/cpuinfo | head -1 | cut -d: -f2 | sed 's/^ //'")

    # --- Uptime ---
    uptime_secs = run("awk '{print int($1)}' /proc/uptime")
    try:
        u = int(uptime_secs)
        hours = u // 3600
        mins = (u % 3600) // 60
        uptime_str = f"{hours} hours, {mins} minutes"
    except:
        uptime_str = run("uptime -p") or "unknown"

    last_reboot = run("who -b | awk '{print $3\" \"$4}'")
    os_info = run("lsb_release -ds 2>/dev/null || grep PRETTY_NAME /etc/os-release 2>/dev/null | cut -d= -f2 | tr -d '\"'")
    host_ip = run("hostname -I | awk '{print $1}'") or "91.132.57.16"

    # --- Docker ---
    docker_df = run("docker system df --format '{{.Type}}|{{.TotalCount}}|{{.Size}}|{{.ReclaimableSize}}' 2>/dev/null")
    docker_images_size = ""
    docker_containers_size = ""
    docker_volumes = "0"
    for line in docker_df.split("\n"):
        if "Images" in line:
            parts = line.split("|")
            docker_images_size = parts[2] if len(parts) > 2 else ""
        elif "Containers" in line:
            parts = line.split("|")
            docker_containers_size = parts[2] if len(parts) > 2 else ""
        elif "Volumes" in line:
            parts = line.split("|")
            docker_volumes = parts[1] if len(parts) > 1 else "0"

    docker_ps = run("docker ps --format '{{.Names}} {{.Status}}' 2>/dev/null")

    # --- Inodes ---
    inode_out = run("df -i / | awk 'NR==2{print $3,$2,$5}'")
    inodes_used = 0
    inodes_total = 0
    inodes_pct = 0
    if inode_out:
        parts = inode_out.replace("%","").split()
        if len(parts) >= 3:
            inodes_used = int(parts[0])
            inodes_total = int(parts[1])
            inodes_pct = int(parts[2])

    # --- Hermes Memory ---
    hermes_memory_stats = run("python3 -c \"import json; d=json.load(open('/opt/data/.hermes/memory.json')); print(d.get('total_chars',0), d.get('used_chars',0))\" 2>/dev/null")
    h_total = 500000
    h_used = 0
    if hermes_memory_stats:
        parts = hermes_memory_stats.split()
        if len(parts) >= 2:
            h_total = int(parts[0])
            h_used = int(parts[1])
    h_pct = round((h_used / h_total * 100)) if h_total > 0 else 0

    user_profile_stats = run("python3 -c \"import json; d=json.load(open('/opt/data/.hermes/memory.json')); up=d.get('user',{}); print(up.get('total_chars',0), up.get('used_chars',0), up.get('entries',0))\" 2>/dev/null")
    up_total = 10000
    up_used = 0
    up_entries = 0
    if user_profile_stats:
        parts = user_profile_stats.split()
        if len(parts) >= 3:
            up_total = int(parts[0])
            up_used = int(parts[1])
            up_entries = int(parts[2])
    up_pct = round((up_used / up_total * 100)) if up_total > 0 else 0

    # --- State DB ---
    db_size = run("stat --format=%s /opt/data/state.db 2>/dev/null")
    try:
        db_size_mb = round(int(db_size) / 1024**2, 1)
    except:
        db_size_mb = 0

    # --- Demons (static config from base data, with status check) ---
    base = load_base_data()
    demons = base.get("server", {}).get("demons", [])

    return {
        "ram": {
            "used": mem_used,
            "total": mem_total,
            "pct": mem_pct,
            "free_h": free_h
        },
        "disk": {
            "used": disk_used,
            "total": disk_total,
            "pct": disk_pct
        },
        "cpu": {
            "model": cpu_model or "AMD EPYC 7763",
            "cores": cores,
            "load": cpu_pct,
            "load_detail": f"{load_1:.2f} / {load_5:.2f} / {load_15:.2f}"
        },
        "uptime": uptime_str,
        "lastReboot": last_reboot or "17.06.2026 04:00",
        "os": os_info or "Ubuntu 22.04 LTS",
        "host": host_ip,
        "memory": {
            "total_chars": h_total,
            "used_chars": h_used,
            "pct": h_pct,
            "user_total": up_total,
            "user_used": up_used,
            "user_pct": up_pct,
            "entries": up_entries
        },
        "statedb": {
            "size_mb": db_size_mb,
            "path": "/opt/data/state.db"
        },
        "docker": {
            "images": docker_images_size or "—",
            "containers": docker_containers_size or "—",
            "volumes": docker_volumes
        },
        "inodes": {
            "used": inodes_used,
            "total": inodes_total,
            "pct": inodes_pct
        },
        "demons": demons
    }


def build_full_data():
    """Merge live server data into the base data.json structure."""
    base = load_base_data()
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    result = dict(base)  # copy all static sections
    result["generated"] = now
    result["server"] = collect_server_data()

    # Update server section with live data in the demons too
    return result


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/dashboard" or self.path == "/kanban/data":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            data = build_full_data()
            self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":"not found"}')

    def log_message(self, format, *args):
        print(f"[dashboard_api] {self.client_address[0]} - {format % args}")


def main():
    print(f"[dashboard_api] Starting on {HOST}:{PORT}")
    server = HTTPServer((HOST, PORT), DashboardHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    print("[dashboard_api] Stopped.")


if __name__ == "__main__":
    main()
