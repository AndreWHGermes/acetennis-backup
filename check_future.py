#!/usr/bin/env python3
"""Check future поставки and orders for next days"""
import json, urllib.request, urllib.error, os
from datetime import date, timedelta
from collections import defaultdict

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
base_mp = "https://marketplace-api.wildberries.ru"

def wb_api(token, method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:300]}"}

# 1. Check ALL supplies from both accounts - look for future/active ones
print("=== WB Аймо — все поставки (включая будущие) ===")
r = wb_api(wb_token, "GET", f"{base_mp}/api/v3/supplies?limit=200&next=0")
all_s = r.get("supplies", [])
print(f"Всего: {len(all_s)}")

# Show supplies by created date
by_date = defaultdict(list)
for s in all_s:
    dt = s.get("createdAt","?")[:10]
    by_date[dt].append(s)

for dt in sorted(by_date.keys(), reverse=True)[:10]:
    items = by_date[dt]
    for s in items:
        closed = s.get("closedAt","")
        scan = s.get("scanDt","")
        done = s.get("done", False)
        status = "✅ Завершена" if closed else ("📦 Сканируется" if scan else "🆕 Активна")
        print(f"  {dt} | {s['id']} | '{s.get('name','')}' | {status} | cargoType: {s.get('cargoType','?')}")

# 2. Check active supplies with details
print("\n=== Активные поставки ===")
active = [s for s in all_s if not s.get("closedAt") and not s.get("done")]
if active:
    for s in active:
        print(f"  {s['id']} | name: '{s.get('name','')}' | created: {s['createdAt']}")
        # Get supply orders
        r2 = wb_api(wb_token, "GET", f"{base_mp}/api/v3/supplies?srid={s['id']}")
        print(f"    details: {json.dumps(r2, ensure_ascii=False)[:200]}")
else:
    print("  Нет активных поставок")

# 3. Check if there's a future supplies or pending schedule 
print("\n=== Поставки, созданные после 01.06.2026 ===")
recent = [s for s in all_s if s.get("createdAt","") >= "2026-06-01"]
for s in sorted(recent, key=lambda x: x.get("createdAt","")):
    status = "закрыта" if s.get("closedAt") else ("активна" if not s.get("done") else "done")
    print(f"  {s['createdAt'][:16]} | {s['id']} | '{s.get('name','')}' | {status}")

# 4. Check WB calendar / scheduling for поставки
print("\n=== WB: проверка календаря поставок ===")
# WB has a delivery schedule API
for path in ["/api/v3/delivery/calendar", "/api/v3/calendar", "/api/v3/supplies/calendar", "/api/v2/calendar"]:
    r = wb_api(wb_token, "GET", f"{base_mp}{path}")
    if "_error" not in r:
        print(f"  ✅ {path}: {json.dumps(r, ensure_ascii=False)[:500]}")
    else:
        err = r["_error"]
        if "404" not in err:
            print(f"  ⚠️ {path}: {err[:80]}")

# 5. Check FBS orders with future dates
print("\n=== WB FBS заказы (future dates) ===")
for days_back in [3, 7, 14]:
    since = (date.today() - timedelta(days=days_back)).isoformat()
    r = wb_api(wb_token, "GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom={since}&flag=1")
    orders = r if isinstance(r, list) else []
    if orders:
        # Check delivery dates
        for o in orders:
            if not o.get("isCancel"):
                order_date = o.get("date","?")[:10]
                if order_date > date.today().isoformat():
                    print(f"  Будущий заказ! {order_date} | {o.get('supplierArticle','?')} | {o.get('quantity',1)}шт")
    # Also check last 2 days
    if days_back == 3:
        print(f"  За {days_back} дней: {len(orders)} заказов")

print("\nDone.")
