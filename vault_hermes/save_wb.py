#!/usr/bin/env python3
"""Save marketplace tokens from .env to vault in a single batch."""
import json, urllib.request

VAULT_URL = "http://127.0.0.1:8760"
ENV_PATH = "/opt/data/bormostats/.env"

def vault_save(name, value, desc, type_name="api_key", provider=""):
    payload = json.dumps({
        "name": name,
        "value": value,
        "meta": {"description": desc, "type": type_name, "provider": provider, "projects": ["bormostats"]},
        "status": "active",
    }).encode()
    req = urllib.request.Request(f"{VAULT_URL}/save", data=payload, headers={"Content-Type": "application/json"})
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read())["status"]

# Parse .env
env = {}
with open(ENV_PATH) as f:
    for line in f:
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"\' ')

results = []

# WB Account 1 (Aimo)
if "WB_ACCOUNT_1_TOKEN" in env:
    s = vault_save("wb_account_1", env["WB_ACCOUNT_1_TOKEN"],
                   "Wildberries — Аймо (ООО)", "api_key", "wildberries")
    results.append(f"wb_account_1: {s}")

# WB Account 2 (IP)
if "WB_ACCOUNT_2_TOKEN" in env:
    s = vault_save("wb_account_2", env["WB_ACCOUNT_2_TOKEN"],
                   "Wildberries — ИП Вишня", "api_key", "wildberries")
    results.append(f"wb_account_2: {s}")

# Now also write both WB tokens to .env from vault (safemaker pattern)
write_payload = json.dumps({
    "mappings": [
        {"key_name": "wb_account_1", "env_var": "WB_ACCOUNT_1_TOKEN", "env_file": ENV_PATH},
        {"key_name": "wb_account_2", "env_var": "WB_ACCOUNT_2_TOKEN", "env_file": ENV_PATH},
    ]
}).encode()
req = urllib.request.Request(f"{VAULT_URL}/write_env", data=write_payload, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
write_results = json.loads(resp.read())["results"]
for r in write_results:
    results.append(f"env:{r['env_var']} -> {r['status']}")

print("RESULTS:")
for r in results:
    print(f"  ✅ {r}")
