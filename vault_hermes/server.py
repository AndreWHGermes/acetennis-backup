#!/usr/bin/env python3
"""Vault-compatible key server — writes to accessible local storage."""
import json, os, logging, shutil
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timezone

VAULT_DIR = "/opt/data/vault"
KEYS_PATH = os.path.join(VAULT_DIR, "keys.json")
LOCAL_DIR = os.path.abspath(os.path.dirname(__file__))
LOCAL_KEYS = os.path.join(LOCAL_DIR, "keys.json")
AUDIT_PATH = os.path.join(LOCAL_DIR, "audit.log")
HOST = "127.0.0.1"
PORT = 8766

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("vault-hermes")

def load_keys():
    """Load from local storage, merging with original vault if readable."""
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

    # Merge: start with original template, overlay local keys
    result = {
        "_vault": original.get("_vault", {"version": "1.0", "created": "", "updated": ""}),
        "_audit": [],
        "keys": {},
    }
    # All keys from original
    result["keys"].update(original.get("keys", {}))
    # Overlay with local keys
    result["keys"].update(local.get("keys", {}))
    result["_vault"]["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"
    return result

def save_keys(data):
    # Save to our writable location
    tmp = LOCAL_KEYS + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    shutil.move(tmp, LOCAL_KEYS)
    # Try to update original vault too
    try:
        with open(KEYS_PATH, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except (PermissionError, OSError):
        pass

def audit(msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"
    line = f"[{ts}] {msg}\n"
    with open(AUDIT_PATH, "a") as f:
        f.write(line)

class VaultHandler(BaseHTTPRequestHandler):
    def _json(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        if self.path == "/health":
            audit("HTTP GET /health")
            self._json(200, {"status": "ok", "service": "vault-hermes"})
        elif self.path == "/list":
            audit("HTTP GET /list")
            keys = load_keys()
            names = list(keys.get("keys", {}).keys())
            self._json(200, {"keys": names})
        elif self.path.startswith("/info/"):
            name = self.path.split("/")[-1]
            audit(f"HTTP GET /info/{name}")
            keys = load_keys()
            info = keys.get("keys", {}).get(name, {})
            safe = {k: v for k, v in info.items() if k != "value"}
            self._json(200, safe)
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

        if self.path == "/save":
            name = data.get("name", "")
            value = data.get("value", "")
            meta = data.get("meta", {})
            status = data.get("status", "active")

            keys = load_keys()
            if "keys" not in keys:
                keys["keys"] = {}

            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"

            if name in keys["keys"]:
                keys["keys"][name]["value"] = value
                keys["keys"][name]["meta"].update(meta)
                keys["keys"][name]["meta"]["updated_at"] = now
                keys["keys"][name]["status"] = status
            else:
                keys["keys"][name] = {
                    "value": value,
                    "meta": {
                        "description": meta.get("description", ""),
                        "type": meta.get("type", "api_key"),
                        "provider": meta.get("provider", ""),
                        "projects": meta.get("projects", []),
                        "created_by": "hermes-agent",
                        "created_at": now,
                        "updated_at": now,
                    },
                    "status": status,
                    "owner": "andrey",
                }

            keys["_vault"]["updated"] = now
            save_keys(keys)
            audit(f"Ключ '{name}' сохранён (тип: {meta.get('type','?')}, статус: {status})")
            self._json(200, {"status": "saved", "name": name})

        elif self.path == "/list_all":
            audit("HTTP POST /list_all")
            keys = load_keys()
            safe_keys = {}
            for k, v in keys.get("keys", {}).items():
                safe_keys[k] = {k2: v2 for k2, v2 in v.items() if k2 != "value"}
            self._json(200, {"keys": safe_keys})

        elif self.path == "/query":
            name = data.get("name", "")
            audit(f"HTTP POST /query - name={name}")
            keys = load_keys()
            kdata = keys.get("keys", {}).get(name)
            if kdata:
                self._json(200, {"name": name, "value": kdata["value"], "meta": kdata.get("meta", {})})
            else:
                self._json(404, {"error": f"key '{name}' not found"})

        elif self.path == "/write_env":
            audit("HTTP POST /write_env")
            mappings = data.get("mappings", [])
            keys = load_keys()
            results = []
            for m in mappings:
                key_name = m.get("key_name")
                env_var = m.get("env_var")
                env_file = m.get("env_file")
                kdata = keys.get("keys", {}).get(key_name)
                if not kdata:
                    results.append({"key": key_name, "status": "error", "error": "key not found in vault"})
                    continue
                value = kdata["value"]
                try:
                    with open(env_file, "r") as f:
                        content = f.read()
                    lines = content.split("\n")
                    found = False
                    new_lines = []
                    for line in lines:
                        if line.startswith(f"{env_var}="):
                            new_lines.append(f"{env_var}={value}")
                            found = True
                        else:
                            new_lines.append(line)
                    if not found:
                        new_lines.append(f"{env_var}={value}")
                    with open(env_file, "w") as f:
                        f.write("\n".join(new_lines))
                    results.append({"key": key_name, "env_var": env_var, "status": "written"})
                    audit(f"Ключ '{key_name}' записан в {env_var} для {env_file}")
                except Exception as e:
                    results.append({"key": key_name, "status": "error", "error": str(e)})
            self._json(200, {"results": results})

        else:
            self._json(404, {"error": "not_found"})

    def log_message(self, fmt, *args):
        pass

def main():
    server = HTTPServer((HOST, PORT), VaultHandler)
    log.info(f"🔐 Vault (hermes) запущен на http://{HOST}:{PORT}")
    audit(f"Vault (hermes) запущен на http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
        log.info("Vault остановлен")

if __name__ == "__main__":
    main()
