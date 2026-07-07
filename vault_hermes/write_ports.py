#!/usr/bin/env python3
"""Write the correct port allocations directly."""
import json, os, shutil

PORTS_DIR = "/opt/data/vault_hermes"
PORTS_FILE = os.path.join(PORTS_DIR, "ports.json")
VAULT_PORTS = "/opt/data/vault/ports.json"

data = {
    "_pm": {
        "version": "1.0",
        "created": "2026-06-06T20:54:18.791026+00:00",
        "updated": "2026-07-05T20:00:00+00:00",
        "note": "Port Manager — актуальный реестр портов сервера 91.132.57.16",
    },
    "ports": {
        # Системные сервисы
        "8766": {"port": 8766, "service": "vault", "type": "http_server", "priority": "high", "state": "active"},
        "8767": {"port": 8767, "service": "port-manager", "type": "http_server", "priority": "high", "state": "active"},
        "8642": {"port": 8642, "service": "hermes-gateway", "type": "http_server", "priority": "high", "state": "error"},
        
        # BormoStats стек
        "8101": {"port": 8101, "service": "bormostats-dashboard", "type": "web_app", "priority": "high", "state": "active", "notes": "BormoStats — аналитика маркетплейсов Ozon + WB. НЕ ОТКЛЮЧАТЬ"},
        "18443": {"port": 18443, "service": "bormostats-https", "type": "proxy", "priority": "high", "state": "active"},
        "13000": {"port": 13000, "service": "bormostats-metabase", "type": "web_app", "priority": "medium", "state": "active"},
        "18123": {"port": 18123, "service": "bormostats-clickhouse", "type": "database", "priority": "high", "state": "active"},
        
        # Другие проекты
        "8081": {"port": 8081, "service": "stairs-php", "type": "web_app", "priority": "medium", "state": "active"},
        "8093": {"port": 8093, "service": "cms-php", "type": "web_app", "priority": "medium", "state": "active"},
        "8094": {"port": 8094, "service": "builder", "type": "web_app", "priority": "medium", "state": "active"},
        "8095": {"port": 8095, "service": "wp-demo", "type": "web_app", "priority": "medium", "state": "active"},
        "8100": {"port": 8100, "service": "cloude-test-wp", "type": "web_app", "priority": "medium", "state": "active"},
        "8760": {"port": 8760, "service": "stairs-frontend", "type": "web_app", "priority": "medium", "state": "active"},
    }
}

tmp = PORTS_FILE + ".tmp"
with open(tmp, "w") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
shutil.move(tmp, PORTS_FILE)
print(f"Written to {PORTS_FILE}")

# Try original vault
try:
    with open(VAULT_PORTS, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Also written to {VAULT_PORTS}")
except (PermissionError, OSError):
    print(f"Cannot write to {VAULT_PORTS} (root-owned)")

# Verify
with open(PORTS_FILE) as f:
    ports = json.load(f)
    for p, info in sorted(ports["ports"].items(), key=lambda x: int(x[0])):
        state = "✅" if info["state"] == "active" else "❌" if info["state"] == "error" else "⏸"
        print(f"  {state} {p}: {info['service']}")
