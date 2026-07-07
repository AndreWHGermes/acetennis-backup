#!/usr/bin/env python3
"""Test WB tokens — tokens injected via sed."""
import httpx, json
from datetime import date, timedelta

# Read tokens from env file
import os
for k in ['IP_TOKEN', 'AIMO_TOKEN']:
    v = os.environ.get(k, '')
    if v:
        print(f"{k}: len={len(v)}, segments={v.count('.')+1}")

IP_TOKEN = os.environ.get('IP_TOKEN', '')
AIMO_TOKEN = os.environ.get('AIMO_TOKEN', '')

def test(name, token):
    if not token:
        return {"error": "no token"}
    r = {}
    from_day = (date.today() - timedelta(days=3)).isoformat()
    h = {"Content-Type": "application/json"}
    
    try:
        resp = httpx.get("https://statistics-api.wildberries.ru/api/v1/supplier/stocks",
                         headers={"Authorization": token}, params={"dateFrom": from_day}, timeout=15)
        data = resp.json() if resp.status_code == 200 else None
        r["stocks"] = {"status": resp.status_code, "count": len(data) if isinstance(data, list) else 0}
        if resp.status_code == 401:
            r["stocks"]["error"] = resp.text[:100]
    except Exception as e:
        r["stocks"] = {"error": str(e)[:80]}
    
    try:
        resp = httpx.post("https://seller-analytics-api.wildberries.ru/api/analytics/v3/sales-funnel/products/history",
                          headers={"Authorization": token, **h}, json={"nmIds": [966861763], "aggregationLevel": "day"}, timeout=15)
        r["funnel"] = {"status": resp.status_code, "body": resp.text[:150]}
    except Exception as e:
        r["funnel"] = {"error": str(e)[:80]}
    
    try:
        resp = httpx.get("https://advert-api.wildberries.ru/adv/v1/adverts",
                         headers={"Authorization": token}, timeout=15)
        r["advert"] = {"status": resp.status_code, "body": resp.text[:150]}
    except Exception as e:
        r["advert"] = {"error": str(e)[:80]}
    
    return r

results = {"IP": test("IP", IP_TOKEN), "AIMO": test("AIMO", AIMO_TOKEN)}
print(json.dumps(results, indent=2, ensure_ascii=False))
