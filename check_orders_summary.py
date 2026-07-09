#!/usr/bin/env python3
"""WB orders — check what needs to be shipped, find nearest shipment dates"""
import json, urllib.request, urllib.error, os
from datetime import date, timedelta, datetime

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
base_mp = "https://marketplace-api.wildberries.ru"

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

# 1. Get all WB orders for the last 14 days (to find pending ones)
seven_days_ago = (date.today() - timedelta(days=14)).isoformat()
r = wb_api("GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom={seven_days_ago}")
all_orders = r if isinstance(r, list) else []
print(f"Всего заказов за 14 дней: {len(all_orders)}")

# Filter active (not cancelled) orders
active_orders = [o for o in all_orders if not o.get("isCancel", False)]
print(f"Активных (не отменённых): {len(active_orders)}")

# Group by article to see what needs to be collected
from collections import defaultdict
by_article = defaultdict(lambda: {"qty": 0, "total": 0, "orders": []})
for o in active_orders:
    art = o.get("supplierArticle", "?")
    qty = o.get("quantity", 1) or 1
    by_article[art]["qty"] += qty
    by_article[art]["total"] += o.get("totalPrice", 0)
    by_article[art]["orders"].append(o)

print(f"\n=== Что нужно собрать (все активные заказы) ===")
for art, data in sorted(by_article.items()):
    dates = sorted(set(o.get("date","?")[:10] for o in data["orders"]))
    print(f"  {art}: {data['qty']} шт на {data['total']:.0f}₽ | даты заказов: {', '.join(dates)}")

# 2. Check orders by date to see the nearest shipment schedule
print(f"\n=== Заказы по дням ===")
by_date = defaultdict(lambda: {"qty": 0, "items": defaultdict(int)})
for o in active_orders:
    dt = o.get("date","?")[:10]
    art = o.get("supplierArticle", "?")
    qty = o.get("quantity", 1) or 1
    by_date[dt]["qty"] += qty
    by_date[dt]["items"][art] += qty
    by_date[dt]["orders_count"] = by_date[dt].get("orders_count", 0) + 1

for dt in sorted(by_date.keys()):
    d = by_date[dt]
    items_str = ", ".join(f"{art}: {qty}шт" for art, qty in sorted(d["items"].items()))
    print(f"  {dt}: {d['orders_count']} заказов, {d['qty']} шт | {items_str}")

# 3. Check FBS orders that need shipment (via marketplace API)
print("\n=== FBS заказы, ожидающие отгрузки ===")
# Try the FBS orders API
r = wb_api("GET", f"{base_mp}/api/v3/orders?limit=100&next=0")
if "_error" not in r:
    orders_v3 = r.get("orders", [])
    print(f"Total v3 orders: {len(orders_v3)}")
    for o in orders_v3[:20]:
        print(f"  #{o.get('id','?')} | article: {o.get('article','?')} | status: {o.get('status','?')} | warehouse: {o.get('warehouseId','?')}")
else:
    print(f"  v3/orders: {r['_error'][:100]}")

# Try suppliers API for orders awaiting shipment
r = wb_api("GET", f"https://suppliers-api.wildberries.ru/api/v3/orders?limit=100")
if "_error" not in r:
    print(f"  suppliers-api/v3/orders: {json.dumps(r, ensure_ascii=False)[:500]}")
else:
    # Try with different auth
    print(f"  suppliers-api: {r['_error'][:100]}")

# Try statistics API for new orders
r = wb_api("GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom={seven_days_ago}&flag=1")
if isinstance(r, list):
    new_orders = [o for o in r if o.get("isCancel") == False]
    print(f"\n  Статистика orders (flag=1): {len(new_orders)} заказов")
    # Show latest
    recent = sorted(new_orders, key=lambda x: x.get("date", ""), reverse=True)[:5]
    for o in recent:
        print(f"    {o.get('date','?')[:16]} | {o.get('supplierArticle','?')} | {o.get('quantity',1)}шт | {o.get('totalPrice',0)}₽ | nmId: {o.get('nmId','?')}")

# 4. Check Ozon for any scheduled FBS поставки
print("\n=== Ozon FBS заказы на отгрузку ===")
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

# Check FBS postings that are awaiting delivery
print("\nFBS postings awaiting action:")
for status in ["awaiting_registration", "awaiting_approve", "awaiting_deliver"]:
    r = ozon_api("/v3/posting/fbs/list", {
        "dir": "ASC",
        "filter": {"status": status},
        "limit": 50, "offset": 0,
        "with": {"analytics_data": True, "financial_data": True}
    })
    pp = r.get("result", {}).get("postings", [])
    if pp:
        print(f"  Статус '{status}': {len(pp)}")
        for p in pp:
            prods = p.get("products", [])
            items = ", ".join(f"{pr.get('name','?')[:30]} x{pr.get('quantity',1)}" for pr in prods[:3])
            print(f"    #{p['posting_number']} | {p.get('created_at','?')[:10]} | {items}")

print("\n=== ИТОГО ===")
print("Сводка по отгрузкам:")
print()

print("\nDone.")
