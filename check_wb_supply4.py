#!/usr/bin/env python3
"""Check WB поставки — detailed"""
import json, urllib.request, urllib.error, os
from datetime import datetime, timezone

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

# 1. Get all WB supplies  
print("=== WB Поставки ===")
r = wb_api("GET", f"{base}/api/v3/supplies?limit=100&next=0")
supplies = r.get("supplies", [])
print(f"Всего поставок: {len(supplies)}")

today = "2026-07-08"
# Filter for recent and active ones
active = []
for s in supplies:
    sid = s.get("id", "?")
    name = s.get("name", "?")
    created = s.get("createdAt", "?")[:10]
    closed = s.get("closedAt", "")
    scan = s.get("scanDt", "")
    reject = s.get("rejectDt", "")
    status = "closed" if closed else ("scanned" if scan else "active")
    
    if created == today or (not closed and not reject):
        active.append(s)
    
    # Print recent ones
    if created >= "2026-06-01" or "2026" not in closed:
        print(f"  ID: {sid} | {name} | created: {created} | scan: {scan[:10] if scan else '-'} | closed: {closed[:10] if closed else '-'}")

print(f"\nАктивные/сегодняшние: {len(active)}")
for s in active:
    print(f"  #{s['id']} | {s.get('name','?')} | created: {s['createdAt'][:16]} | scan: {s.get('scanDt','?')[:16] if s.get('scanDt') else '-'} | warehouse: {s.get('recommendedWhId','?')}")

# 2. Check warehouses
print("\n=== Склады WB ===")
r = wb_api("GET", f"{base}/api/v3/warehouses")
for w in r if isinstance(r, list) else []:
    print(f"  {w.get('name','?')} (ID: {w.get('id','?')}, office: {w.get('officeId','?')})")

print("\nDone.")
