#!/usr/bin/env python3
"""Проверка FBS — заказы, которые нужно собрать и отгрузить с НАШЕГО склада"""
import json, urllib.request, urllib.error, os
from datetime import date, timedelta
from collections import defaultdict

wb_token = os.environ.get("WB_TOKEN_STATISTICS", "")
wb_ip_token = os.environ.get("WB_ACCOUNT_2_TOKEN", wb_token)

# ========== 1. WB FBS — через suppliers-api ==========
print("=" * 70)
print("1. WB FBS — ЗАКАЗЫ НА ОТГРУЗКУ (suppliers-api)")
print("=" * 70)

def wb_api_suppliers(token, method, url, body=None, ct="application/json"):
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": ct
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            txt = resp.read().decode("utf-8")
            return json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')[:300]
        return {"_error": f"HTTP {e.code}: {body}"}
    except:
        return {"_error": "parse error"}

for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    print(f"\n--- {label} ---")
    
    # Suppliers API v3 orders (FBS)
    suppliers_base = "https://suppliers-api.wildberries.ru"
    for path in ["/api/v3/orders", "/api/v3/orders?limit=100&next=0"]:
        r = wb_api_suppliers(token, "GET", f"{suppliers_base}{path}")
        if "_error" not in r:
            orders = r.get("orders", [])
            print(f"  suppliers{path}: {len(orders)} заказов")
            for o in orders[:10]:
                print(f"    #{o.get('id','?')} | арт: {o.get('article','?')[:15]} | статус: {o.get('status','?')} | sku: {o.get('skus',[])} | дата: {o.get('createdAt','?')[:10] if o.get('createdAt') else o.get('date','?')[:10]}")
        else:
            err = r["_error"]
            if "404" not in err:
                print(f"  suppliers{path}: {err[:100]}")

    # Marketplace API v3 orders (FBS)
    base_mp = "https://marketplace-api.wildberries.ru"
    for path in ["/api/v3/orders?limit=100&next=0", "/api/v3/orders?limit=100&next=0&status=new", "/api/v3/orders?limit=100&next=0&status=confirm"]:
        r = wb_api_suppliers(token, "GET", f"{base_mp}{path}")
        if "_error" not in r:
            orders = r.get("orders", [])
            if orders:
                print(f"  mp{path.split('?')[0]} status={path.split('status=')[-1] if 'status=' in path else 'all'}: {len(orders)} заказов")
                for o in orders[:5]:
                    print(f"    #{o.get('id','?')} | арт: {o.get('article','?')[:15]} | {o.get('skus',[])}")

# ========== 2. WB FBS — поставки со склада ==========
print("\n" + "=" * 70)
print("2. WB FBS — АКТИВНЫЕ ПОСТАВКИ (supplies)")
print("=" * 70)
# Supplies = поставки на склад WB (FBO) 
# Но также supplies используются для FBS — группировка заказов для отправки
for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    r = wb_api_suppliers(token, "GET", "https://marketplace-api.wildberries.ru/api/v3/supplies?limit=100&next=0")
    supplies = r.get("supplies", []) if "_error" not in r else []
    active = [s for s in supplies if not s.get("closedAt") and not s.get("done")]
    if active:
        print(f"\n{label}: {len(active)} активных поставок")
        for s in active:
            print(f"  🟢 {s['id']} | '{s.get('name','')}' | создана: {s['createdAt']}")
    else:
        print(f"\n{label}: активных поставок нет")

# ========== 3. OZON FBS ==========
print("\n" + "=" * 70)
print("3. OZON FBS — ПОСТИНГИ, ОЖИДАЮЩИЕ ОТГРУЗКИ")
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
    "АЙМО (2404214)": {"cid": "2404214", "key": "4d7b1377-3a51-4f08-83ac-2d872976ddb8"},
    "ИП (4413392)": {"cid": "4413392", "key": "1c474686-7675-42bf-bd2e-3c76a2817f02"}
}

for label, creds in ozon_keys.items():
    print(f"\n--- {label} ---")
    
    # FBS постинги — ВСЕ статусы, последние 7 дней
    r = ozon_api(creds["cid"], creds["key"], "/v3/posting/fbs/list", {
        "dir": "ASC",
        "filter": {
            "since": (date.today() - timedelta(days=7)).isoformat() + "T00:00:00.000Z",
            "to": date.today().isoformat() + "T23:59:59.999Z"
        },
        "limit": 100, "offset": 0,
        "with": {"analytics_data": True, "financial_data": True}
    })
    pp = r.get("result", {}).get("postings", [])
    if pp:
        print(f"  FBS за 7 дней: {len(pp)} постингов")
        by_status = defaultdict(list)
        for p in pp:
            by_status[p.get("status","?")].append(p)
        for st, items in sorted(by_status.items()):
            prods = set()
            for p in items:
                for pr in p.get("products",[]):
                    prods.add(pr.get("name","?")[:30])
            print(f"    {st}: {len(items)} шт | {', '.join(list(prods)[:3])}")
            # Show specifics for awaiting action
            if st in ["awaiting_registration", "awaiting_approve", "awaiting_deliver"]:
                for p in items:
                    prods_detail = ", ".join(f"{pr.get('name','?')[:20]} x{pr.get('quantity',1)}" for pr in p.get("products",[])[:2])
                    print(f"      #{p['posting_number']} | {p.get('created_at','?')[:10]} | {prods_detail}")
    else:
        print(f"  FBS за 7 дней: 0")

# ========== 4. WB — СТАТИСТИКА FBS ЗАКАЗОВ ==========
print("\n" + "=" * 70)
print("4. WB — ЗАКАЗЫ В СТАТИСТИКЕ (FBS-кандидаты)")
print("=" * 70)
# Заказы из статистики, которые ещё не в поставках
for label, token in [("АЙМО", wb_token), ("ИП", wb_ip_token)]:
    print(f"\n--- {label} ---")
    r = wb_api_suppliers(token, "GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-01")
    orders = r if isinstance(r, list) else []
    active_orders = [o for o in orders if not o.get("isCancel", False)]
    
    # Check if these are FBS or FBO
    # В статистике orders есть поле isCargoTypeFBS?
    fbs_orders = [o for o in active_orders if o.get("isCargoTypeFBS", False)]
    fbo_orders = [o for o in active_orders if not o.get("isCargoTypeFBS", False)]
    
    print(f"  Всего: {len(active_orders)}")
    print(f"  Явно FBS: {len(fbs_orders)}")
    print(f"  Явно FBO: {len(fbo_orders)}")
    
    # Sample a few orders to see their structure
    if active_orders:
        print(f"  Пример структуры заказа:")
        sample = active_orders[0]
        relevant = {k: v for k, v in sample.items() if k in ['isCargoTypeFBS', 'isCargoTypeFBO', 'warehouseId', 'warehouseName', 'deliveryType', 'status']}
        print(f"    {json.dumps(relevant, ensure_ascii=False)}")

print("\n" + "=" * 70)
print("ИТОГ")
print("=" * 70)
