#!/usr/bin/env python3
"""Save marketplace tokens from .env to vault. Silent — no token output."""
import os, json, urllib.request

VAULT_URL = "http://127.0.0.1:8760"
ENV_PATH = "/opt/data/bormostats/.env"

def vault_save(name, value, desc, type_name="api_key", provider=""):
    payload = json.dumps({
        "name": name,
        "value": value,
        "meta": {
            "description": desc,
            "type": type_name,
            "provider": provider,
            "projects": ["bormostats"],
        },
        "status": "active",
    }).encode()
    req = urllib.request.Request(
        f"{VAULT_URL}/save",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read())

# Read tokens
env_data = {}
with open(ENV_PATH) as f:
    for line in f:
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            env_data[k.strip()] = v.strip().strip('"\' ')

results = []

# WB tokens
if "WB_ACCOUNT_1_TOKEN" in env_data:
    r = vault_save("wb_account_1", env_data["WB_ACCOUNT_1_TOKEN"],
                   "Wildberries — Аймо (ООО)", "api_key", "wildberries")
    results.append(f"wb_account_1: {r['status']}")

if "WB_ACCOUNT_2_TOKEN" in env_data:
    r = vault_save("wb_account_2", env_data["WB_ACCOUNT_2_TOKEN"],
                   "Wildberries — ИП Вишня", "api_key", "wildberries")
    results.append(f"wb_account_2: {r['status']}")

# Ozon tokens
if "OZON_ACCOUNT_1_CLIENT_ID" in env_data:
    r = vault_save("ozon_account_1_cid", env_data["OZON_ACCOUNT_1_CLIENT_ID"],
                   "Ozon — Аймо (ООО) Client ID", "client_id", "ozon")
    results.append(f"ozon_account_1_cid: {r['status']}")

if "OZON_ACCOUNT_1_API_KEY" in env_data:
    r = vault_save("ozon_account_1_key", env_data["OZON_ACCOUNT_1_API_KEY"],
                   "Ozon — Аймо (ООО) API Key", "api_key", "ozon")
    results.append(f"ozon_account_1_key: {r['status']}")

if "OZON_ACCOUNT_2_CLIENT_ID" in env_data:
    r = vault_save("ozon_account_2_cid", env_data["OZON_ACCOUNT_2_CLIENT_ID"],
                   "Ozon — ИП Вишня Client ID", "client_id", "ozon")
    results.append(f"ozon_account_2_cid: {r['status']}")

if "OZON_ACCOUNT_2_API_KEY" in env_data:
    r = vault_save("ozon_account_2_key", env_data["OZON_ACCOUNT_2_API_KEY"],
                   "Ozon — ИП Вишня API Key", "api_key", "ozon")
    results.append(f"ozon_account_2_key: {r['status']}")

# Check for Ozon Performance API keys
for ek in ["OZON_PERFORMANCE_AIMO_CLIENT_ID", "OZON_PERFORMANCE_AIMO_SECRET",
           "OZON_PERFORMANCE_IP_CLIENT_ID", "OZON_PERFORMANCE_IP_SECRET",
           "OZON_PERFORMANCE_1_CLIENT_ID", "OZON_PERFORMANCE_1_SECRET",
           "OZON_PERFORMANCE_2_CLIENT_ID", "OZON_PERFORMANCE_2_SECRET"]:
    if ek in env_data:
        clean_name = ek.lower().replace("__", "_").replace("__", "_")
        r = vault_save(f"ozon_perf_{clean_name}", env_data[ek],
                       f"Ozon Performance API — {ek}", "api_key", "ozon")
        results.append(f"ozon_perf_{clean_name}: {r['status']}")

print("SAVED KEYS:")
for r in results:
    print(f"  ✅ {r}")

# Verify
req = urllib.request.Request(f"{VAULT_URL}/list_all")
resp = urllib.request.urlopen(req)
all_keys = json.loads(resp.read())
print(f"\nTOTAL KEYS IN VAULT: {len(all_keys.get('keys', {}))}")
