#!/usr/bin/env python3
"""Check WB поставки (supplies)"""
import json, urllib.request, urllib.error, os

# Get WB token from env
wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
if not wb_token:
    wb_token = os.environ.get("WB_ACCOUNT_1_TOKEN", "")

def wb_api(url, method="GET", body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {wb_token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')[:500]
        return {"error": f"HTTP {e.code}: {body}"}

print(f"Token starts: {wb_token[:20]}...")

# Try WB поставки (supplies) API
print("\n=== WB Supplies ===")
# v3 supplies
r = wb_api("https://marketplace-api.wildberries.ru/api/v3/supplies")
print(f"v3/supplies: {json.dumps(r, ensure_ascii=False)[:500]}")

# v3 supplies active
r = wb_api("https://marketplace-api.wildberries.ru/api/v3/supplies?limit=50&status=ACTIVE")
print(f"v3/supplies?status=ACTIVE: {json.dumps(r, ensure_ascii=False)[:500]}")

# Try older API
r = wb_api("https://suppliers-api.wildberries.ru/api/v2/supplies")
print(f"suppliers-api/v2/supplies: {json.dumps(r, ensure_ascii=False)[:500]}")

# Try WB marketplace API for warehouses
r = wb_api("https://marketplace-api.wildberries.ru/api/v3/warehouses")
print(f"v3/warehouses: {json.dumps(r, ensure_ascii=False)[:500]}")

# Try WB supplies with statistics API base
r = wb_api("https://statistics-api.wildberries.ru/api/v1/supplier/stocks?dateFrom=2026-07-08")
print(f"statistics stocks: {json.dumps(r, ensure_ascii=False)[:200]}")

print("\nDone.")
