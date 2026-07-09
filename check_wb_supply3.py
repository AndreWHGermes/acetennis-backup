#!/usr/bin/env python3
"""Check WB поставки — correct API format"""
import json, urllib.request, urllib.error, os

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")

def wb_api(method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {wb_token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        return {"error": f"HTTP {e.code}: {body[:400]}"}

print("=== WB Supplies API ===")
base = "https://marketplace-api.wildberries.ru"

# Try GET supplies with date range
r = wb_api("GET", f"{base}/api/v3/supplies?limit=10&next=0")
print(f"  GET /api/v3/supplies?limit=10&next=0: {json.dumps(r, ensure_ascii=False)[:300]}")

# Try GET with just limit
r = wb_api("GET", f"{base}/api/v3/supplies?limit=10")
print(f"  GET /api/v3/supplies?limit=10: {json.dumps(r, ensure_ascii=False)[:300]}")

# Try WB warehouse list
r = wb_api("GET", f"{base}/api/v3/warehouses")
print(f"  GET /api/v3/warehouses: {json.dumps(r, ensure_ascii=False)[:300]}")

# Try WB warehouse list v2
r = wb_api("GET", f"{base}/api/v2/warehouses")
print(f"  GET /api/v2/warehouses: {json.dumps(r, ensure_ascii=False)[:300]}")

# Try WB warehouse list v1
r = wb_api("GET", f"{base}/api/v1/warehouses")
print(f"  GET /api/v1/warehouses: {json.dumps(r, ensure_ascii=False)[:300]}")

# Try statistics-api for supplies
r = wb_api("GET", "https://statistics-api.wildberries.ru/api/v1/supplier/stocks?dateFrom=2026-07-07")
stocks = r if isinstance(r, list) else r.get("stocks", r) if isinstance(r, dict) else []
scount = len(stocks) if isinstance(stocks, list) else 0
print(f"  Statistics stocks (dateFrom=2026-07-07): {scount} items")

# Also check WB content API for supplies / warehouses
r = wb_api("GET", "https://content-api.wildberries.ru/api/v3/warehouses")
print(f"  content-api/v3/warehouses: {json.dumps(r, ensure_ascii=False)[:300]}")

r = wb_api("GET", "https://suppliers-api.wildberries.ru/api/v1/warehouses")
print(f"  suppliers-api/v1/warehouses: {json.dumps(r, ensure_ascii=False)[:300]}")

print("\nDone.")
