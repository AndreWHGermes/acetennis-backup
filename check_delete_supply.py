#!/usr/bin/env python3
"""Check Ozon FBO поставки and also check if we can delete the accidental WB supply"""
import json, urllib.request, urllib.error, os

# === Ozon ===
ozon_cid = os.environ.get("OZON_ACCOUNT_1_CLIENT_ID", "2404214")
ozon_key = os.environ.get("OZON_ACCOUNT_1_API_KEY", "")

def ozon_api(path, body=None):
    url = f"https://api-seller.ozon.ru{path}"
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, headers={
        "Client-Id": ozon_cid,
        "Api-Key": ozon_key,
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:200]}"}

# Try various Ozon поставки endpoints 
print("=== Ozon Поставки ===")
for path in ["/v1/supply/list", "/v2/supply/list"]:
    r = ozon_api(path, {"filter": {}, "limit": 10, "offset": 0})
    if "_error" not in r:
        print(f"✅ {path}: {json.dumps(r, ensure_ascii=False)[:500]}")
    else:
        err = r["_error"]
        if "404" not in err:
            print(f"⚠️ {path}: {err[:80]}")

# Check if Ozon has any FBO supply-related endpoint
# Try stock-related endpoints
for path in ["/v1/stock/supply", "/v2/stock/supply", "/v1/stock/list"]:
    r = ozon_api(path, {"limit": 10, "offset": 0})
    if "_error" not in r:
        print(f"✅ {path}: {json.dumps(r, ensure_ascii=False)[:500]}")
    else:
        err = r["_error"]

# Try FBS supply
for path in ["/v2/supply/list", "/v3/supply/list"]:
    r = ozon_api(path, {"limit": 10, "offset": 0})
    if "_error" not in r:
        print(f"✅ {path}: {json.dumps(r, ensure_ascii=False)[:500]}")

# === WB === 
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
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:200]}"}

# Delete the accidentally created supply
print("\n=== WB: удалить случайно созданную поставку ===")
r = wb_api("DELETE", "https://marketplace-api.wildberries.ru/api/v3/supplies/WB-GI-253162860")
print(f"DELETE supply: {json.dumps(r, ensure_ascii=False)[:200]}")

# Also try PATCH to close it
r = wb_api("PATCH", "https://marketplace-api.wildberries.ru/api/v3/supplies/WB-GI-253162860", {"name": "DELETE_ME"})
print(f"PATCH supply: {json.dumps(r, ensure_ascii=False)[:200]}")

print("\nDone.")
