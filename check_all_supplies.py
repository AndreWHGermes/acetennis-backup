#!/usr/bin/env python3
"""Check ALL current поставки and what needs to be shipped"""
import json, urllib.request, urllib.error, os
from datetime import datetime, timezone
from collections import defaultdict

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
wb_ip_token = os.environ.get("WB_ACCOUNT_2_TOKEN", wb_token)

base_mp = "https://marketplace-api.wildberries.ru"

def wb_api(token, method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            txt = resp.read().decode("utf-8")
            if not txt:
                return {}
            return json.loads(txt)
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:300]}"}
    except json.JSONDecodeError:
        return {"_error": "empty response"}

# ========== 1. WB Аймо — поставки ==========
print("=" * 60)
print("1. WB АЙМО (ООО) — ПОСТАВКИ")
print("=" * 60)
r = wb_api(wb_token, "GET", f"{base_mp}/api/v3/supplies?limit=100&next=0")
supplies = r.get("supplies", []) if "_error" not in r else []
print(f"Всего поставок в истории: {len(supplies)}")

# Active supplies
active = [s for s in supplies if not s.get("closedAt") and not s.get("done")]
if active:
    for s in active:
        print(f"\n  🟢 {s['id']} | '{s.get('name','')}' | создана: {s['createdAt'][:16]}")
        print(f"     scan: {s.get('scanDt','-')[:16] if s.get('scanDt') else '-'} | cargoType: {s.get('cargoType','?')} | warehouse: {s.get('recommendedWhId','?')}")
        # Try getting orders in this supply
        r2 = wb_api(wb_token, "GET", f"{base_mp}/api/v3/supplies/{s['id']}/orders")
        print(f"     Заказы в поставке: {json.dumps(r2, ensure_ascii=False)[:200]}")
else:
    print("  Нет активных поставок")

# Recent closed supplies (last 3)
recent = sorted(supplies, key=lambda x: x.get("createdAt",""), reverse=True)[:3]
print(f"\nПоследние завершённые:")
for s in recent:
    if s.get("closedAt"):
        print(f"  {s['id']} | '{s.get('name','')}' | {s['createdAt'][:10]} → {s['closedAt'][:10]}")

# ========== 2. WB ИП — поставки ==========
print("\n" + "=" * 60)
print("2. WB ИП — ПОСТАВКИ")
print("=" * 60)
r = wb_api(wb_ip_token, "GET", f"{base_mp}/api/v3/supplies?limit=100&next=0")
supplies_ip = r.get("supplies", []) if "_error" not in r else []
print(f"Всего поставок: {len(supplies_ip)}")
active_ip = [s for s in supplies_ip if not s.get("closedAt") and not s.get("done")]
if active_ip:
    for s in active_ip:
        print(f"  🟢 {s['id']} | '{s.get('name','')}' | {s['createdAt'][:16]}")
else:
    print("  Нет активных поставок")

# ========== 3. WB — заказы, ожидающие отгрузки ==========
print("\n" + "=" * 60)
print("3. WB — ЗАКАЗЫ НА СБОРКУ/ОТГРУЗКУ")
print("=" * 60)

for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    print(f"\n--- {label} ---")
    for status in ["new", "confirm"]:
        r = wb_api(token, "GET", f"{base_mp}/api/v3/orders?limit=100&next=0&status={status}")
        orders = r.get("orders", []) if "_error" not in r else []
        if orders:
            print(f"  Статус '{status}': {len(orders)} заказов")
            by_art = defaultdict(int)
            for o in orders:
                art = o.get("article", "?")
                qty = len(o.get("skus", []))
                by_art[art] += qty
            for art, qty in sorted(by_art.items()):
                print(f"    {art}: {qty} шт")

# ========== 4. WB — статистика: заказы за последние 3 дня ==========
print("\n" + "=" * 60)
print("4. WB — НОВЫЕ ЗАКАЗЫ (СТАТИСТИКА ЗА 3 ДНЯ)")
print("=" * 60)
for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    print(f"\n--- {label} ---")
    r = wb_api(token, "GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-06")
    orders = r if isinstance(r, list) else []
    active_orders = [o for o in orders if not o.get("isCancel", False)]
    print(f"  Всего заказов с 06.07: {len(active_orders)}")
    
    by_date = defaultdict(lambda: defaultdict(int))
    for o in active_orders:
        dt = o.get("date","?")[:10]
        art = o.get("supplierArticle","?")
        qty = o.get("quantity", 1) or 1
        by_date[dt][art] += qty
    
    for dt in sorted(by_date.keys()):
        items = ", ".join(f"{art}: {qty}шт" for art, qty in sorted(by_date[dt].items()))
        print(f"  {dt}: {items}")

# ========== 5. Ozon — FBS awaiting delivery ==========
print("\n" + "=" * 60)
print("5. OZON — FBS ОЖИДАЮЩИЕ ОТГРУЗКИ")
print("=" * 60)

ozon_keys = {
    "АЙМО (2404214)": {"cid": "2404214", "key": "4d7b1377-3a51-4f08-83ac-2d872976ddb8"},
    "ИП (4413392)": {"cid": "4413392", "key": "1c474686-7675-42bf-bd2e-3c76a2817f02"}
}

def ozon_api(cid, key, path, body=None):
    url = f"https://api-seller.ozon.ru{path}"
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, headers={
        "Client-Id": cid,
        "Api-Key": key,
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:200]}"}

for label, creds in ozon_keys.items():
    print(f"\n--- {label} ---")
    # FBS postings awaiting action
    for status in ["awaiting_registration", "awaiting_approve", "awaiting_deliver"]:
        r = ozon_api(creds["cid"], creds["key"], "/v3/posting/fbs/list", {
            "dir": "ASC", "filter": {"status": status},
            "limit": 50, "offset": 0,
            "with": {"analytics_data": True, "financial_data": True}
        })
        pp = r.get("result", {}).get("postings", [])
        if pp:
            print(f"  Статус '{status}': {len(pp)} постингов")
            for p in pp:
                prods = p.get("products", [])
                items = ", ".join(f"{pr.get('name','?')[:25]} x{pr.get('quantity',1)}" for pr in prods[:3])
                print(f"    #{p['posting_number']} | {p.get('created_at','?')[:10]} | {items}")

print("\n" + "=" * 60)
print("ИТОГ")
print("=" * 60)
