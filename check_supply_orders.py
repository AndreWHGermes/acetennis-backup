#!/usr/bin/env python3
"""Check WB supply orders and details"""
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
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:300]}"}

base = "https://marketplace-api.wildberries.ru"
sid = "WB-GI-253162860"

# Get supply orders
print("=== Заказы в поставке ===")
r = wb_api("GET", f"{base}/api/v3/supplies/{sid}/orders?limit=50&next=0")
print(json.dumps(r, ensure_ascii=False, indent=2)[:2000])

# Get supply barcodes (for shipping labels)
print("\n=== Баркоды поставки ===")
r = wb_api("GET", f"{base}/api/v3/supplies/{sid}/barcodes?limit=10")
print(json.dumps(r, ensure_ascii=False, indent=2)[:500])

print("\nDone.")
