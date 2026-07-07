#!/usr/bin/env python3
"""Add perf_client_id to accounts.py"""
path = "/opt/bormostats/common/accounts.py"
with open(path) as f:
    content = f.read()

old = '            "perf_api_key": os.getenv(f"{prefix}_PERF_API_KEY", api_key),\n        })'
new = '            "perf_api_key": os.getenv(f"{prefix}_PERF_API_KEY", api_key),\n            "perf_client_id": os.getenv(f"{prefix}_PERF_CLIENT_ID", client_id),\n        })'

if old in content:
    content = content.replace(old, new, 1)
    with open(path, "w") as f:
        f.write(content)
    print("OK: accounts.py updated")
else:
    print("ERROR: pattern not found")
