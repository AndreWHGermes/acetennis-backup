#!/usr/bin/env python3
"""Ищем активные поставки на пополнение складов + остатки"""
import json, urllib.request, urllib.error, os
from datetime import date, timedelta
from collections import defaultdict

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
wb_ip_token = os.environ.get("WB_ACCOUNT_2_TOKEN", wb_token)

def wb_api(token, method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            txt = resp.read().decode("utf-8")
            return json.loads(txt) if txt.strip() else {}
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:300]}"}
    except:
        return {"_error": "parse"}

base = "https://marketplace-api.wildberries.ru"

print("=" * 70)
print("1. WB — ВСЕ ПОСТАВКИ (supplies) ДЕТАЛЬНО")
print("=" * 70)

for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    print(f"\n--- {label} ---")
    r = wb_api(token, "GET", f"{base}/api/v3/supplies?limit=200&next=0")
    supplies = r.get("supplies", []) if "_error" not in r else []
    print(f"  Всего в истории: {len(supplies)}")
    
    # Активные: не закрытые и не done
    active = [s for s in supplies if not s.get("closedAt") and not s.get("done")]
    if active:
        print(f"\n  🟢 АКТИВНЫЕ ПОСТАВКИ: {len(active)}")
        for s in active:
            print(f"    ID: {s['id']}")
            print(f"    Название: '{s.get('name','')}'")
            print(f"    Создана: {s['createdAt']}")
            print(f"    Сканирование: {s.get('scanDt','-')}")
            print(f"    Склад (ID): {s.get('recommendedWhId','?')}")
            print(f"    Тип груза: {s.get('cargoType','?')}")
            print(f"    Done: {s.get('done',False)}")
            print(f"    Закрыта: {s.get('closedAt','-')}")
            print()
    else:
        print(f"  ❌ Активных поставок нет")
    
    # Все поставки за 2026 год
    year2026 = [s for s in supplies if s.get("createdAt","").startswith("2026")]
    print(f"  За 2026 год: {len(year2026)} поставок")
    for s in year2026:
        closed = "🟢" if not s.get("closedAt") else "✅"
        print(f"    {closed} {s['id']} | '{s.get('name','')}' | {s['createdAt'][:16]} | scan: {s.get('scanDt','-')[:10] if s.get('scanDt') else '-'}")
    
    # Последняя поставка по дате создания
    if supplies:
        last = max(supplies, key=lambda x: x.get("createdAt",""))
        print(f"  Последняя поставка: {last['id']} | '{last.get('name','')}' | {last['createdAt']} | закрыта: {last.get('closedAt','нет')}")

print("\n" + "=" * 70)
print("2. WB — ОСТАТКИ НА СКЛАДАХ (stocks)")
print("=" * 70)
# Новый API stocks
for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    print(f"\n--- {label} ---")
    # Сначала получим nmIds из статистики
    r_st = wb_api(token, "GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/stocks?dateFrom=2026-07-01")
    stocks = r_st if isinstance(r_st, list) else []
    print(f"  Всего записей на складах: {len(stocks)}")
    
    # Группировка по артикулам и складам
    by_warehouse = defaultdict(lambda: defaultdict(int))
    for s in stocks:
        wh = s.get("warehouseName", "?")
        art = s.get("supplierArticle", "?")
        qty = s.get("quantity", 0)
        if qty > 0:
            by_warehouse[wh][art] += qty
    
    for wh, arts in sorted(by_warehouse.items()):
        print(f"  📍 Склад: {wh}")
        for art, qty in sorted(arts.items()):
            print(f"      {art}: {qty} шт")

print("\n" + "=" * 70)
print("3. OZON — ОСТАТКИ НА СКЛАДАХ")
print("=" * 70)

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

ozon_keys = {
    "АЙМО": {"cid": "2404214", "key": "4d7b1377-3a51-4f08-83ac-2d872976ddb8"},
    "ИП": {"cid": "4413392", "key": "1c474686-7675-42bf-bd2e-3c76a2817f02"}
}

for label, creds in ozon_keys.items():
    print(f"\n--- {label} ---")
    r = ozon_api(creds["cid"], creds["key"], "/v2/analytics/stock_on_warehouses", {
        "limit": 1000, "offset": 0, "warehouse_type": "ALL"
    })
    if "_error" not in r:
        rows = r.get("result", {}).get("rows", [])
        print(f"  Всего записей: {len(rows)}")
        
        by_wh = defaultdict(list)
        for row in rows:
            wh = row.get("warehouse_name", "?")
            by_wh[wh].append(row)
        
        for wh, items in sorted(by_wh.items()):
            print(f"  📍 Склад: {wh}")
            for it in items:
                free = it.get("free_to_sell_amount", 0)
                reserved = it.get("reserved_amount", 0)
                promised = it.get("promised_amount", 0)
                art = it.get("item_code", "?")
                name = it.get("item_name", "?")[:40]
                status = "✅" if free > 0 else "🟡" if promised > 0 else "🔴"
                print(f"    {status} {art} | {name}")
                print(f"       свободно: {free} | резерв: {reserved} | обещано: {promised}")
    else:
        print(f"  ❌ {r['_error'][:100]}")
        # Try legacy endpoint
        r2 = ozon_api(creds["cid"], creds["key"], "/v4/product/info/stocks", {
            "cursor": "", "filter": {"visibility": "ALL"}, "limit": 100
        })
        if "_error" not in r2:
            items = r2.get("items", [])
            print(f"  v4 stocks: {len(items)} товаров")
            for it in items:
                print(f"    {it.get('offer_id','?')}: {it.get('stocks',[])}")

print("\n" + "=" * 70)
print("ИТОГ ПО ПОСТАВКАМ")
print("=" * 70)
