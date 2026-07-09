#!/usr/bin/env python3
"""Get WB supply details"""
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

# Get details of the supply created today
print("=== Детали поставки WB-GI-253162860 ===")
r = wb_api("GET", f"{base}/api/v3/supplies/WB-GI-253162860")
print(json.dumps(r, ensure_ascii=False, indent=2))

# Also get supplies with names to see if any others are for today
print("\n=== Все поставки за последние 30 дней ===")
r = wb_api("GET", f"{base}/api/v3/supplies?limit=100&next=0")
supplies = r.get("supplies", [])
today_supplies = [s for s in supplies if s.get("createdAt","").startswith("2026-07-08")]
print(f"Сегодня (08.07): {len(today_supplies)} поставок")
for s in today_supplies:
    print(f"  {s['id']} | name: '{s.get('name','')}' | created: {s['createdAt']}")

# Get the actual supply before my accidental creation — check yesterday/tomorrow
print("\n=== Поставки за 07.07 ===")
yesterday = [s for s in supplies if s.get("createdAt","").startswith("2026-07-07")]
print(f"07.07: {len(yesterday)}")
for s in yesterday:
    print(f"  {s['id']} | '{s.get('name','')}' | scan: {s.get('scanDt','-')[:10]} | closed: {s.get('closedAt','-')[:10]}")

# Active supplies (not closed, not rejected)
print("\n=== Все активные поставки (не закрытые) ===")
active = [s for s in supplies if not s.get("closedAt") and not s.get("rejectDt")]
print(f"Активных (не закрытых): {len(active)}")
for s in active:
    print(f"  {s['id']} | '{s.get('name','')}' | created: {s['createdAt']} | scan: {s.get('scanDt','-')}")

print("\nDone.")
