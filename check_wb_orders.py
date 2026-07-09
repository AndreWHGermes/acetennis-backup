#!/usr/bin/env python3
"""Check WB orders — scheduled deliveries for today"""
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
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:200]}"}

# Check WB orders via statistics API
print("=== WB Orders — последние 7 дней ===")
# Get orders for the last 7 days
from datetime import date, timedelta
seven_days_ago = (date.today() - timedelta(days=7)).isoformat()
r = wb_api("GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom={seven_days_ago}")
orders = r if isinstance(r, list) else []
print(f"Всего заказов за 7 дней: {len(orders)}")

# Group by status
from collections import Counter
status_count = Counter()
for o in orders:
    status_count[o.get("isCancel", False)] += 1

print(f"Активных: {status_count[False]}, Отменённых: {status_count[True]}")

# Get today's orders
today_orders = [o for o in orders if o.get("date", "").startswith("2026-07-08")]
print(f"\nЗаказы за сегодня (08.07): {len(today_orders)}")
for o in today_orders[:10]:
    print(f"  Заказ #{o.get('srid','?')} | артикул: {o.get('supplierArticle','?')} | кол-во: {o.get('quantity',0)} | цена: {o.get('totalPrice',0)} | отмена: {o.get('isCancel',False)}")

# Also check active supplies via v3 API
base_mp = "https://marketplace-api.wildberries.ru"
print("\n=== WB: проверка активных поставок ===")
r = wb_api("GET", f"{base_mp}/api/v3/supplies?limit=100&next=0")
supplies_list = r.get("supplies", [])
active_supplies = [s for s in supplies_list if not s.get("closedAt") and not s.get("rejectDt")]
print(f"Активных поставок: {len(active_supplies)}")
for s in active_supplies:
    print(f"  {s['id']} | name: '{s.get('name','')}' | created: {s['createdAt']} | scan: {s.get('scanDt','-')} | done: {s.get('done',False)}")

print("\n=== Итог ===")
print("Поставки WB на сегодня (08.07.2026):")
if active_supplies:
    for s in active_supplies:
        if s['createdAt'].startswith("2026-07-08"):
            print(f"  ✅ {s['id']} — активна, создана сегодня")
        else:
            print(f"  ⚠️ {s['id']} — активна, создана {s['createdAt'][:10]} (более старая)")
else:
    print("  ❌ Нет активных поставок")

print("\nDone.")
