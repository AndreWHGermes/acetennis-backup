#!/usr/bin/env python3
"""
Production template for server dashboard live API.
Collects: RAM, disk, CPU/load, uptime, Docker, inodes, Hermes memory, state DB.
Merges live data into static data.json base so all sections (projects, finance, etc.) survive.
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess, json, os
from datetime import datetime

HOST, PORT = "0.0.0.0", 8768
BASE_JSON_PATH = "/var/www/dashboard/data.json"


def run(cmd, timeout=5):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception:
        return ""


def collect_server():
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    # --- RAM ---
    free_b = run("free -b | awk 'NR==2{print $2,$3}'").split()
    ram_total = round(int(free_b[0]) / 1024**3, 2) if len(free_b) >= 2 else 0
    ram_used = round(int(free_b[1]) / 1024**3, 2) if len(free_b) >= 2 else 0
    ram_pct = round(ram_used / ram_total * 100) if ram_total else 0
    free_h = run("free -h | awk 'NR==2{print $3\"/\"$2}'")

    # --- Disk ---
    disk_raw = run("df -BG / | awk 'NR==2{print $3,$2,$5}'").replace("G", "").replace("%", "").split()
    disk_used = int(disk_raw[0]) if len(disk_raw) >= 3 else 0
    disk_total = int(disk_raw[1]) if len(disk_raw) >= 3 else 0
    disk_pct = int(disk_raw[2]) if len(disk_raw) >= 3 else 0

    # --- CPU / Load ---
    load = run("cat /proc/loadavg | awk '{print $1,$2,$3}'").split()
    cores = int(run("nproc") or 4)
    load_1 = float(load[0]) if len(load) >= 1 else 0
    cpu_pct = min(round(load_1 / cores * 100), 100) if cores else 0
    cpu_model = run("grep 'model name' /proc/cpuinfo | head -1 | cut -d: -f2 | sed 's/^ //'")

    # --- Uptime ---
    uptime_sec = run("awk '{print int($1)}' /proc/uptime")
    try:
        u = int(uptime_sec)
        uptime_str = f"{u // 3600} hours, {(u % 3600) // 60} minutes"
    except:
        uptime_str = run("uptime -p") or "unknown"

    # --- Docker ---
    docker_df = run("docker system df --format '{{.Type}}|{{.TotalCount}}|{{.Size}}|{{.ReclaimableSize}}' 2>/dev/null")
    di, dc, dv = "—", "—", "0"
    for line in docker_df.split("\n"):
        parts = line.split("|")
        if "Images" in line and len(parts) > 2: di = parts[2]
        elif "Containers" in line and len(parts) > 2: dc = parts[2]
        elif "Volumes" in line and len(parts) > 1: dv = parts[1]

    # --- Inodes ---
    inode_raw = run("df -i / | awk 'NR==2{print $3,$2,$5}'").replace("%", "").split()
    inodes_used = int(inode_raw[0]) if len(inode_raw) >= 3 else 0
    inodes_total = int(inode_raw[1]) if len(inode_raw) >= 3 else 0
    inodes_pct = int(inode_raw[2]) if len(inode_raw) >= 3 else 0

    # --- Hermes Memory ---
    h_total, h_used, up_total, up_used, up_entries = 500000, 0, 10000, 0, 0
    try:
        with open("/opt/data/.hermes/memory.json") as f:
            md = json.load(f)
            h_total = md.get("total_chars", 500000)
            h_used = md.get("used_chars", 0)
            up = md.get("user", {})
            up_total = up.get("total_chars", 10000)
            up_used = up.get("used_chars", 0)
            up_entries = up.get("entries", 0)
    except:
        pass

    # --- State DB ---
    db_size = 0
    try:
        db_size = round(os.path.getsize("/opt/data/state.db") / 1024**2, 1)
    except:
        pass

    # --- OS & Host ---
    os_name = run("lsb_release -ds") or "Ubuntu 22.04 LTS"
    host_ip = run("hostname -I | awk '{print $1}'") or "0.0.0.0"
    last_reboot = run("who -b | awk '{print $3\" \"$4}'")

    return {
        "ram":       {"used": ram_used, "total": ram_total, "pct": ram_pct, "free_h": free_h},
        "disk":      {"used": disk_used, "total": disk_total, "pct": disk_pct},
        "cpu":       {"model": cpu_model, "cores": cores, "load": cpu_pct,
                      "load_detail": f"{load_1:.2f} / {float(load[1]):.2f} / {float(load[2]):.2f}" if len(load) >= 3 else "—"},
        "uptime":    uptime_str,
        "lastReboot": last_reboot or "—",
        "os":        os_name,
        "host":      host_ip,
        "memory":    {"total_chars": h_total, "used_chars": h_used,
                      "pct": round(h_used / h_total * 100) if h_total else 0,
                      "user_total": up_total, "user_used": up_used,
                      "user_pct": round(up_used / up_total * 100) if up_total else 0,
                      "entries": up_entries},
        "statedb":   {"size_mb": db_size, "path": "/opt/data/state.db"},
        "docker":    {"images": di, "containers": dc, "volumes": dv},
        "inodes":    {"used": inodes_used, "total": inodes_total, "pct": inodes_pct},
        "demons":    [],  # filled from base data.json
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/api/dashboard", "/kanban/data"):
            self.send_response(404); self.end_headers(); return

        try:
            with open(BASE_JSON_PATH) as f:
                base = json.load(f)
        except:
            base = {"server": {}, "stats": [], "projects": []}

        result = dict(base)
        result["generated"] = datetime.now().strftime("%d.%m.%Y %H:%M")
        live = collect_server()
        live["demons"] = base.get("server", {}).get("demons", [])
        result["server"] = live

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False, indent=2).encode())

    def log_message(self, fmt, *args):
        print(f"[dashboard_api] {self.client_address[0]} - {fmt % args}")


if __name__ == "__main__":
    print(f"[dashboard_api] Starting on {HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()
