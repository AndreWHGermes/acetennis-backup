#!/usr/bin/env python3
import httpx, json
from datetime import date, timedelta

tokens = {
    "IP": None,   # Will be set via env
    "AIMO": None, # Will be set via env
}

import os
tokens["IP"] = os.environ.get("IP_TOKEN", "")
tokens["AIMO"] = os.environ.get("AIMO_TOKEN", "")

from_day = (date.today() - timedelta(days=3)).isoformat()
headers = {"Content-Type": "application/json"}
results = {}

for name, token in tokens.items():
    results[name] = {}
    if not token:
        results[name]["error"] = "token not provided"
        continue
    
    try:
        r = httpx.get("https://statistics-api.wildberries.ru/api/v1/supplier/stocks",
                      headers={"Authorization": token}, params={"dateFrom": from_day}, timeout=15)
        data = r.json() if r.status_code == 200 else None
        results[name]["stocks"] = {"status": r.status_code, "count": len(data) if isinstance(data, list) else 0}
    except Exception as e:
        results[name]["stocks"] = {"status": "error", "error": str(e)[:80]}
    
    try:
        r = httpx.post("https://seller-analytics-api.wildberries.ru/api/analytics/v3/sales-funnel/products/history",
                       headers={"Authorization": token, **headers}, json={"nmIds": [966861763], "aggregationLevel": "day"}, timeout=15)
        results[name]["funnel_v3"] = {"status": r.status_code, "body": r.text[:150]}
    except Exception as e:
        results[name]["funnel_v3"] = {"status": "error", "error": str(e)[:80]}
    
    try:
        r = httpx.get("https://advert-api.wildberries.ru/adv/v1/adverts",
                      headers={"Authorization": token}, timeout=15)
        results[name]["advert"] = {"status": r.status_code, "body": r.text[:150]}
    except Exception as e:
        results[name]["advert"] = {"status": "error", "error": str(e)[:80]}

print(json.dumps(results, indent=2, ensure_ascii=False))
