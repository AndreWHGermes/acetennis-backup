# Полный рабочий скрипт dashboard_api.py из сессии 23.06.2026
# Использовался для "Бизнес-Машина" дашборда на сервере acetennis.ru
# Запущен как systemd-сервис: dashboard-api.service
# Caddy reverse_proxy: /api/dashboard → localhost:8768
# Лицензия: рабочий пример, можно адаптировать под любой сервер

#!/usr/bin/env python3
import json, os, subprocess, time
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

HOST, PORT = "0.0.0.0", 8768

def run(cmd, timeout=5):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception:
        return ""

def collect():
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    # RAM (bytes → GB)
    free_out = run("free -b | awk 'NR==2{print $2,$3}'")
    mem_total = mem_used = mem_pct = 0
    if free_out:
        parts = free_out.split()
        if len(parts) >= 2:
            mem_total = round(int(parts[0]) / 1073741824, 2)
            mem_used = round(int(parts[1]) / 1073741824, 2)
            mem_pct = round(mem_used / mem_total * 100) if mem_total else 0

    # Disk
    disk_out = run("df -BG / | awk 'NR==2{printf \"%d %d %d\", $3+0, $2+0, $5+0}'")
    disk_used = disk_total = disk_pct = 0
    if disk_out:
        parts = disk_out.replace("%","").split()
        if len(parts) >= 3:
            disk_used, disk_total, disk_pct = int(parts[0]), int(parts[1]), int(parts[2])

    # CPU load
    load = run("cat /proc/loadavg | awk '{print $1,$2,$3}'")
    cores = int(run("nproc") or 4)
    ld = [0.0, 0.0, 0.0]
    if load:
        parts = load.split()
        for i in range(min(3, len(parts))):
            try: ld[i] = float(parts[i])
            except: pass

    # Uptime
    ut = run("awk '{print int($1)}' /proc/uptime")
    try:
        u = int(ut); uptime_str = f"{u//3600}h, {(u%3600)//60}m"
    except:
        uptime_str = run("uptime -p") or "?"

    # Docker
    images = run("docker system df --format '{{.Size}}' | head -1")

    # Demons (static) + live port checks
    demons = [
        {"name": "🤖 Main Agent", "port": 8642, "status": "unknown"},
        # ... add yours
    ]
    for d in demons:
        if d["port"]:
            ok = run(f"ss -tlnp | grep -q ':{d['port']} ' && echo ok")
            d["status"] = "active" if ok else "inactive"

    return {
        "generated": now,
        "server": {
            "ram": {"used": mem_used, "total": mem_total, "pct": mem_pct},
            "disk": {"used": disk_used, "total": disk_total, "pct": disk_pct},
            "cpu": {"cores": cores, "load_detail": f"{ld[0]:.2f}/{ld[1]:.2f}/{ld[2]:.2f}"},
            "uptime": uptime_str,
            "docker": {"images": images},
            "demons": demons,
        }
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/dashboard":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(collect(), ensure_ascii=False).encode())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":"not found"}')

    def log_message(self, fmt, *args):
        print(f"[dashboard] {self.client_address[0]} - {fmt % args}")

if __name__ == "__main__":
    print(f"[dashboard] Starting on {HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()
