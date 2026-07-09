#!/usr/bin/env python3
"""Check Ozon FBO postings details and try поставки endpoints."""
import json, urllib.request, urllib.error, os, sys

ozon_cid = os.environ.get("OZON_ACCOUNT_1_CLIENT_ID", "2404214")
ozon_key = os.environ.get("OZON_ACCOUNT_1_API_KEY", "")

def ozon_api(path, body=None, method="POST"):
    url = f"https://api-seller.ozon.ru{path}"
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Client-Id": ozon_cid,
        "Api-Key": ozon_key,
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')[:300]
        return {"error": f"HTTP {e.code}: {body}"}

# 1. Get FBO postings details for today
print("=== FBO postings 08.07 ===")
r = ozon_api("/v2/posting/fbo/list", {
    "dir": "ASC",
    "filter": {"since": "2026-07-08T00:00:00.000Z", "to": "2026-07-08T23:59:59.999Z"},
    "limit": 50, "offset": 0,
    "with": {"analytics_data": True, "financial_data": True}
})
postings = r.get("result", []) if isinstance(r.get("result"), list) else r.get("result", {}).get("postings", [])
print(f"Count: {len(postings)}")
for p in postings[:15]:
    prod_names = ", ".join(pr.get("name","?") for pr in p.get("products",[]))
    print(f"  #{p.get('posting_number','?')} | status: {p.get('status','?')} | products: {prod_names[:80]}")

# 2. Try Ozon поставки (supplies) endpoints - various paths
print("\n=== Ozon Supplies endpoints ===")
supply_paths = [
    ("GET", "/v1/supply/list"),
    ("POST", "/v1/supply/list"),
    ("GET", "/v1/supply"),
    ("POST", "/v1/supply"),
    ("GET", "/v2/stock/supply"),
    ("POST", "/v2/stock/supply"),
]
for method, path in supply_paths:
    body = {} if method == "POST" else None
    if "list" in path: body = {"limit":10,"offset":0}
    r = ozon_api(path, body, method)
    if "error" not in r:
        print(f"✅ {method} {path} -> OK")
        print(f"   {json.dumps(r, ensure_ascii=False)[:500]}")
    elif "404" not in r["error"]:
        print(f"⚠️ {method} {path} -> {r['error'][:80]}")

# 3. Try getting FBS postings without filtering for delivery-related
print("\n=== FBS postings (last 30 days) ===")
r = ozon_api("/v3/posting/fbs/list", {
    "dir": "ASC",
    "filter": {"since": "2026-06-08T00:00:00.000Z", "to": "2026-07-08T23:59:59.999Z"},
    "limit": 50, "offset": 0,
    "with": {"analytics_data": True}
})
postings = r.get("result", {}).get("postings", [])
print(f"Total FBS: {len(postings)}")
for p in postings[:10]:
    a = p.get("analytics_data", {})
    print(f"  #{p['posting_number']} | created: {p.get('created_at','?')[:10]} | status: {p.get('status','?')} | warehouse: {a.get('warehouse','?')}")

print("\nDone.")
