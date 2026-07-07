#!/usr/bin/env python3
"""Port Manager — реестр и мониторинг портов."""
import json, os, shutil, time, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timezone

LOCAL_DIR = os.path.dirname(os.path.abspath(__file__))
PORTS_PATH = os.path.join(LOCAL_DIR, "ports.json")
VAULT_PORTS_PATH = "/opt/data/vault/ports.json"
HOST = "127.0.0.1"
PORT = 8767

def load_ports():
    local = {}
    if os.path.exists(PORTS_PATH):
        with open(PORTS_PATH) as f:
            local = json.load(f)
    original = {}
    try:
        if os.path.exists(VAULT_PORTS_PATH):
            with open(VAULT_PORTS_PATH) as f:
                original = json.load(f)
    except (PermissionError, OSError):
        pass
    result = {
        "_pm": original.get("_pm", {"version": "1.0", "created": datetime.now(timezone.utc).isoformat()}),
        "ports": {},
    }
    # Merge: original first, then local overlay
    result["ports"].update(original.get("ports", {}))
    result["ports"].update(local.get("ports", {}))
    return result

def save_ports(data):
    tmp = PORTS_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    shutil.move(tmp, PORTS_PATH)
    try:
        with open(VAULT_PORTS_PATH, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except (PermissionError, OSError):
        pass

def find_free_port(preferred, exclude=set()):
    """Find a free port, preferring the given number."""
    import socket
    for p in [preferred] + [p for p in range(8000, 9000) if p != preferred]:
        if p in exclude:
            continue
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.bind(("127.0.0.1", p))
            s.close()
            return p
        except OSError:
            continue
    return None

def audit(msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"
    with open(os.path.join(LOCAL_DIR, "pm_audit.log"), "a") as f:
        f.write(f"[{ts}] {msg}\n")

class PMHandler(BaseHTTPRequestHandler):
    def _json(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"status": "ok", "service": "port-manager"})
        elif self.path == "/ports":
            pm = load_ports()
            self._json(200, pm.get("ports", {}))
        elif self.path == "/list":
            pm = load_ports()
            result = {p: v.get("service", "?") for p, v in pm.get("ports", {}).items()}
            self._json(200, result)
        elif self.path == "/free":
            pm = load_ports()
            used = set(int(p) for p in pm.get("ports", {}).keys())
            free = find_free_port(8100, used)
            self._json(200, {"free_ports": [free] if free else []})
        else:
            self._json(404, {"error": "not_found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self._json(400, {"error": "invalid_json"})
            return

        if self.path == "/allocate":
            service = data.get("service", "")
            preferred = data.get("preferred", 8100)
            pm = load_ports()
            used = set(int(p) for p in pm.get("ports", {}).keys())
            port = find_free_port(preferred, used)
            if port is None:
                self._json(409, {"error": "no_free_ports"})
                return

            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"
            pm["ports"][str(port)] = {
                "port": port,
                "service": service,
                "type": data.get("type", "http_server"),
                "priority": data.get("priority", "medium"),
                "state": "allocated",
                "owner": data.get("owner", "andrey"),
                "allocated_at": now,
                "notes": data.get("notes", ""),
            }
            save_ports(pm)
            audit(f"📍 Порт {port} выделен для {service}")
            self._json(200, {"port": port, "service": service})

        elif self.path == "/release":
            port = str(data.get("port", ""))
            pm = load_ports()
            if port in pm["ports"]:
                pm["ports"][port]["state"] = "free"
                pm["ports"][port]["pid"] = None
                save_ports(pm)
                audit(f"📭 Порт {port} освобождён ({pm['ports'][port].get('service','?')})")
                self._json(200, {"status": "released", "port": int(port)})
            else:
                self._json(404, {"error": f"port {port} not found"})

        elif self.path == "/update":
            port = str(data.get("port", ""))
            pm = load_ports()
            if port in pm["ports"]:
                for k, v in data.get("updates", {}).items():
                    pm["ports"][port][k] = v
                save_ports(pm)
                audit(f"📝 Порт {port} обновлён ({pm['ports'][port].get('service','?')})")
                self._json(200, {"status": "updated", "port": int(port)})
            else:
                self._json(404, {"error": f"port {port} not found"})

        else:
            self._json(404, {"error": "not_found"})

    def log_message(self, fmt, *args):
        pass

def health_check_loop():
    """Periodically check ports are alive."""
    import subprocess
    while True:
        time.sleep(60)
        pm = load_ports()
        for port, info in list(pm["ports"].items()):
            if info.get("state") == "active" and info.get("health_url"):
                try:
                    import urllib.request
                    urllib.request.urlopen(info["health_url"], timeout=5)
                    pm["ports"][port]["last_check"] = datetime.now(timezone.utc).isoformat()
                    pm["ports"][port]["last_ok"] = pm["ports"][port]["last_check"]
                    pm["ports"][port]["state"] = "active"
                except Exception:
                    pm["ports"][port]["state"] = "error"
                    pm["ports"][port]["last_check"] = datetime.now(timezone.utc).isoformat()
                    audit(f"⚠️ Порт {port} ({info.get('service','?')}) — НЕ ОТВЕЧАЕТ")
        save_ports(pm)

def main():
    t = threading.Thread(target=health_check_loop, daemon=True)
    t.start()
    server = HTTPServer((HOST, PORT), PMHandler)
    audit(f"🔌 Port Manager запущен на http://{HOST}:{PORT}")
    print(f"🔌 Port Manager запущен на http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
        audit("Port Manager остановлен")

if __name__ == "__main__":
    main()
