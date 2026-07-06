#!/usr/bin/env python3
"""
Vault-compatible key server — hermes-user runnable copy of the original vault.
Reads from /opt/data/vault/keys.json (if readable) + /opt/data/vault_hermes/keys.json (local),
writes to both (original write silently fails if Permission denied).
API: /save, /query, /list_all, /write_env, /health
"""
import json, os, shutil
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timezone

VAULT_DIR = "/opt/data/vault"
KEYS_PATH = os.path.join(VAULT_DIR, "keys.json")
LOCAL_DIR = os.path.abspath(os.path.dirname(__file__))
LOCAL_KEYS = os.path.join(LOCAL_DIR, "keys.json")
AUDIT_PATH = os.path.join(LOCAL_DIR, "audit.log")
HOST = "127.0.0.1"
PORT = 8766

def load_keys():
    local = {}
    if os.path.exists(LOCAL_KEYS):
        with open(LOCAL_KEYS) as f:
            local = json.load(f)
    original = {}
    try:
        if os.path.exists(KEYS_PATH):
            with open(KEYS_PATH) as f:
                original = json.load(f)
    except (PermissionError, OSError):
        pass
    result = {"_vault": original.get("_vault", {"version": "1.0"}), "_audit": [], "keys": {}}
    result["keys"].update(original.get("keys", {}))
    result["keys"].update(local.get("keys", {}))
    return result

def save_keys(data):
    tmp = LOCAL_KEYS + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    shutil.move(tmp, LOCAL_KEYS)
    try:
        with open(KEYS_PATH, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except (PermissionError, OSError):
        pass

def audit(msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"
    with open(AUDIT_PATH, "a") as f:
        f.write(f"[{ts}] {msg}\n")

class Handler(BaseHTTPRequestHandler):
    def _json(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        if self.path == "/health":
            audit("GET /health")
            self._json(200, {"status": "ok", "service": "vault-hermes"})
        elif self.path == "/list":
            self._json(200, {"keys": list(load_keys().get("keys", {}).keys())})
        else:
            self._json(404, {"error": "not_found"})

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}"
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return self._json(400, {"error": "invalid_json"})
        if self.path == "/save":
            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"
            keys = load_keys()
            keys.setdefault("keys", {})
            meta = data.get("meta", {})
            keys["keys"][data["name"]] = {
                "value": data["value"],
                "meta": {"description": meta.get("description",""), "type": meta.get("type","api_key"),
                         "provider": meta.get("provider",""), "projects": meta.get("projects",[]),
                         "created_by": "hermes-agent", "created_at": now, "updated_at": now},
                "status": data.get("status", "active"), "owner": "andrey",
            }
            save_keys(keys)
            audit(f"Ключ '{data['name']}' сохранён")
            self._json(200, {"status": "saved", "name": data["name"]})
        elif self.path == "/list_all":
            safe = {k: {kk:vv for kk,vv in v.items() if kk != "value"}
                    for k,v in load_keys().get("keys",{}).items()}
            self._json(200, {"keys": safe})
        elif self.path == "/query":
            kdata = load_keys().get("keys", {}).get(data.get("name",""))
            if kdata:
                self._json(200, {"name": data["name"], "value": kdata["value"], "meta": kdata.get("meta",{})})
            else:
                self._json(404, {"error": f"key '{data.get('name')}' not found"})
        elif self.path == "/write_env":
            results = []
            for m in data.get("mappings", []):
                kdata = load_keys().get("keys", {}).get(m["key_name"])
                if not kdata:
                    results.append({"key": m["key_name"], "status":"error","error":"key not found"})
                    continue
                with open(m["env_file"]) as f:
                    lines = f.read().split("\n")
                found = False
                for i, l in enumerate(lines):
                    if l.startswith(f"{m['env_var']}="):
                        lines[i] = f"{m['env_var']}={kdata['value']}"
                        found = True
                        break
                if not found:
                    lines.append(f"{m['env_var']}={kdata['value']}")
                with open(m["env_file"], "w") as f:
                    f.write("\n".join(lines))
                results.append({"key": m["key_name"], "env_var": m["env_var"], "status": "written"})
                audit(f"Ключ '{m['key_name']}' записан в {m['env_var']} для {m['env_file']}")
            self._json(200, {"results": results})
        else:
            self._json(404, {"error": "not_found"})

if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), Handler)
    audit(f"Vault запущен на порту {PORT}")
    print(f"🔐 Vault на http://{HOST}:{PORT}")
    server.serve_forever()
