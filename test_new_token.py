#!/usr/bin/env python3
"""Test new WB token with all endpoints."""
import os, httpx, json, base64
from datetime import date, timedelta

tok = os.environ.get('WB_NEW_TOKEN', '')
print(f"Token: len={len(tok)}, segments={len(tok.split('.'))}")

# Decode JWT payload
parts = tok.split('.')
padded = parts[1] + '=' * (4 - len(parts[1]) % 4)
payload = base64.urlsafe_b64decode(padded)
data = json.loads(payload)
s = data.get('s', 0)
print(f'\nJWT: s={s} (0b{s:016b})')
print(f'  Bit 2 (Аналитика):     {"YES" if s & (1<<2) else "NO"}')
print(f'  Bit 5 (Статистика):    {"YES" if s & (1<<5) else "NO"}')
print(f'  Bit 6 (Продвижение):   {"YES" if s & (1<<6) else "NO"}')
print(f'  oid={data.get("oid")}, uid={data.get("uid")}')

h = {"Content-Type": "application/json"}
from_day = (date.today() - timedelta(days=7)).isoformat()
to_day = date.today().isoformat()
base = "https://advert-api.wildberries.ru"

endpoints = [
    ("POST", f"{base}/adv/v1/stats", json.dumps([{"id": 21778259, "interval": {"begin": from_day, "end": to_day}}]), "Advert stats"),
    ("GET", f"{base}/adv/v3/fullstats?ids=21778259&beginDate={from_day}&endDate={to_day}", None, "Fullstats v3"),
    ("GET", f"{base}/adv/v1/promotion/count", None, "Promotion count"),
    ("GET", f"{base}/adv/v1/adverts", None, "Adverts list"),
    ("GET", f"{base}/adv/v1/advert?advert_id=21778259", None, "Advert detail"),
    ("POST", f"{base}/adv/v1/stat/words", json.dumps({"id": 21778259}), "Stat words"),
    ("POST", f"{base}/adv/v1/normquery/stats", json.dumps({"id": 21778259}), "Normquery stats"),
]

for method, url, body, name in endpoints:
    try:
        if method == "POST":
            r = httpx.post(url, headers={"Authorization": tok, "Content-Type": "application/json"},
                          data=body if body else "{}", timeout=10)
        else:
            r = httpx.get(url, headers={"Authorization": tok}, timeout=10)
        status = r.status_code
        detail = r.text[:120] if status != 200 else "OK"
        print(f'  {name}: {status} {detail}')
    except Exception as e:
        print(f'  {name}: ERROR {str(e)[:60]}')

# Also test statistics
print('\n=== Statistics API ===')
r = httpx.post("https://seller-analytics-api.wildberries.ru/api/analytics/v1/stocks-report/wb-warehouses",
    headers={"Authorization": tok, **h}, json={"nmIds": [288504056], "limit": 100, "offset": 0}, timeout=10)
print(f'  Stocks new: {r.status_code} - {len(r.json().get("data",{}).get("items",[])) if r.status_code==200 else r.text[:80]} items')

r = httpx.post("https://seller-analytics-api.wildberries.ru/api/analytics/v3/sales-funnel/products/history",
    headers={"Authorization": tok, **h},
    json={"nmIds": [288504056], "selectedPeriod": {"start": from_day, "end": to_day}, "aggregationLevel": "day"}, timeout=10)
if r.status_code == 200:
    data = r.json()
    hist = sum(len(p.get("history", [])) for p in (data if isinstance(data, list) else []))
    print(f'  Funnel v3: {r.status_code} - {hist} history entries')
else:
    print(f'  Funnel v3: {r.status_code} - {r.text[:80]}')
