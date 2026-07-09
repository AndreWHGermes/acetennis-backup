#!/usr/bin/env python3
"""Check Ozon supplies / поставки for today."""
import json, urllib.request, urllib.error, os, sys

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
        return {"error": f"HTTP {e.code}: {e.read().decode('utf-8')[:300]}"}

# Try поставки endpoints
print("=== Ozon Aimo - Postavki ===")
for path in ["/v1/supply/list", "/v1/warehouse/supply"]:
    r = ozon_api(path, {"limit":10,"offset":0})
    if "error" not in r:
        print(f"OK {path}:", json.dumps(r, ensure_ascii=False)[:500])
    elif "404" not in str(r["error"]):
        print(f"  {path}: {r['error'][:100]}")

# Active FBS
print("\n=== Active FBS ===")
for st in ["awaiting_registration","awaiting_approve","awaiting_deliver","delivering"]:
    r = ozon_api("/v3/posting/fbs/list", {"dir":"ASC","filter":{"status":st},"limit":50,"offset":0,"with":{"analytics_data":True}})
    pp = r.get("result",{}).get("postings",[])
    if pp:
        print(f"Status '{st}': {len(pp)}")
        for p in pp[:5]:
            ana = p.get("analytics_data",{})
            print(f"  #{p['posting_number']} {p.get('created_at','?')[:10]} {ana.get('warehouse','?')} {ana.get('city','?')} city={ana.get('city','')}")

# Also check raw_ozon_postings in ClickHouse for поставки
print("\n=== Postavki iz ClickHouse ===")
r = ozon_api("/v2/posting/fbo/list", {"dir":"ASC","filter":{"since":"2026-07-08T00:00:00.000Z","to":"2026-07-08T23:59:59.999Z"},"limit":50,"offset":0})
pp = r.get("result",[]) if isinstance(r.get("result"),list) else r.get("result",{}).get("postings",[])
if pp: print(f"FBO segodnya: {len(pp)}")

print("\nDone.")
