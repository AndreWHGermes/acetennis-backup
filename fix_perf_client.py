#!/usr/bin/env python3
"""Update OzonApiClient to support perf_client_id"""
import os

# Fix 1: OzonApiClient __init__
path = "/opt/bormostats/collectors/ozon/client.py"
with open(path) as f:
    content = f.read()

old_init = '    def __init__(self, client_id: str, api_key: str, perf_api_key: str = "") -> None:'
new_init = '    def __init__(self, client_id: str, api_key: str, perf_api_key: str = "", perf_client_id: str | None = None) -> None:'

if old_init in content:
    content = content.replace(old_init, new_init, 1)
    # Also add perf_client_id to self
    old_body = '        self.perf_api_key = perf_api_key or api_key'
    new_body = '        self.perf_api_key = perf_api_key or api_key\n        self.perf_client_id = perf_client_id or client_id'
    if old_body in content:
        content = content.replace(old_body, new_body, 1)
    # Update _perf_headers to use perf_client_id
    old_ph = '            "Client-Id": self.client_id,'
    new_ph = '            "Client-Id": self.perf_client_id,'
    if old_ph in content:
        content = content.replace(old_ph, new_ph, 1)
    with open(path, "w") as f:
        f.write(content)
    print("OK: client.py updated")
else:
    print("ERROR: init pattern not found")
    print(content[content.find("class OzonApiClient"):content.find("class OzonApiClient")+250])

# Fix 2: get_ozon_client in api_clients.py
path2 = "/opt/bormostats/common/api_clients.py"
with open(path2) as f:
    content2 = f.read()

old2 = '            return OzonApiClient(\n                client_id=acct["client_id"],\n                api_key=acct["api_key"],\n                perf_api_key=acct.get("perf_api_key", acct["api_key"]),\n            )'
new2 = '            return OzonApiClient(\n                client_id=acct["client_id"],\n                api_key=acct["api_key"],\n                perf_api_key=acct.get("perf_api_key", acct["api_key"]),\n                perf_client_id=acct.get("perf_client_id", acct["client_id"]),\n            )'

if old2 in content2:
    content2 = content2.replace(old2, new2, 1)
    with open(path2, "w") as f:
        f.write(content2)
    print("OK: api_clients.py updated")
else:
    print("ERROR: get_ozon_client pattern not found")
