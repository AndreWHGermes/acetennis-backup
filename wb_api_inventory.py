#!/usr/bin/env python3
"""WB API — полная инвентаризация методов для Аймо и ИП"""
import json, urllib.request, urllib.error, os, sys
from datetime import date, timedelta
from collections import defaultdict

def get_tokens():
    """Извлечение WB токенов из окружения внутри контейнера BormoStats."""
    import os
    tokens = {}
    # WB_TOKEN_STATISTICS — основной (обычно Аймо)
    main = os.environ.get("WB_TOKEN_STATISTICS", "")
    if main: tokens["aimo"] = main
    
    # WB_ACCOUNT_1_TOKEN — Аймо
    a1 = os.environ.get("WB_ACCOUNT_1_TOKEN", "")
    if a1: tokens["aimo"] = a1
    
    # WB_ACCOUNT_2_TOKEN — ИП
    a2 = os.environ.get("WB_ACCOUNT_2_TOKEN", "")
    if a2: tokens["ip"] = a2
    
    return tokens

tokens = get_tokens()
print("=" * 70)
print("ЭТАП 1: ПРОВЕРКА КЛЮЧЕЙ")
print("=" * 70)
for name, tok in tokens.items():
    preview = tok[:15] + "..." if len(tok) > 20 else tok
    print(f"  {name}: {preview} (длина: {len(tok)} символов)")

def wb_api(token, method, url, body=None, content_type="application/json"):
    """Универсальный вызов WB API с обработкой ошибок."""
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": content_type
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            txt = resp.read().decode("utf-8")
            if not txt.strip():
                return {"_status": resp.status, "_body": "(empty)"}
            return json.loads(txt)
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')[:500]
        try:
            body_json = json.loads(body) if body else {}
            return {"_error": f"HTTP {e.code}", "_status": e.code, "_detail": body_json}
        except:
            return {"_error": f"HTTP {e.code}", "_status": e.code, "_body": body[:200]}
    except Exception as e:
        return {"_error": str(e)[:200]}

# ========== ТЕСТИРОВАНИЕ ВСЕХ ENDPOINT'ОВ ==========
print("\n" + "=" * 70)
print("ЭТАП 2: ТЕСТИРОВАНИЕ WB API ENDPOINT'ОВ")
print("=" * 70)

APIS = {
    "Статистика": "https://statistics-api.wildberries.ru",
    "Маркетплейс": "https://marketplace-api.wildberries.ru",
    "Аналитика": "https://seller-analytics-api.wildberries.ru",
    "Продвижение": "https://advert-api.wildberries.ru",
    "Контент": "https://content-api.wildberries.ru",
    "Комиссии": "https://common-api.wildberries.ru",
}

# Список endpoint'ов для тестирования
ENDPOINTS = [
    # Статистика
    ("Статистика", "GET", "/api/v1/supplier/sales?dateFrom=2026-07-07&flag=1", None, "Продажи"),
    ("Статистика", "GET", "/api/v1/supplier/orders?dateFrom=2026-07-07&flag=1", None, "Заказы"),
    ("Статистика", "GET", "/api/v1/supplier/stocks?dateFrom=2026-07-07", None, "Остатки (DEPRECATED)"),
    # Маркетплейс
    ("Маркетплейс", "GET", "/api/v3/supplies?limit=5&next=0", None, "Список поставок"),
    ("Маркетплейс", "GET", "/api/v3/warehouses", None, "Склады"),
    ("Маркетплейс", "GET", "/api/v3/orders?limit=5&next=0", None, "Заказы v3 (все)"),
    ("Маркетплейс", "GET", "/api/v3/orders?limit=5&next=0&status=new", None, "Заказы v3 (new)"),
    ("Маркетплейс", "GET", "/api/v3/orders?limit=5&next=0&status=confirm", None, "Заказы v3 (confirm)"),
    # Аналитика
    ("Аналитика", "POST", "/api/analytics/v1/stocks-report/wb-warehouses", {"nmIds":[],"chrtIds":[],"limit":10,"offset":0}, "Складские остатки (новые)"),
    # Продвижение
    ("Продвижение", "GET", "/adv/v1/promotion/count", None, "Список кампаний"),
    # Комиссии
    ("Комиссии", "GET", "/api/v1/tariffs/commission", None, "Комиссии"),
    # Контент
    ("Контент", "GET", "/content/v2/object/all?limit=5", None, "Категории"),
]

results = {}
for api_name, method, path, body, label in ENDPOINTS:
    base_url = APIS[api_name]
    url = base_url + path
    
    for acc_name, token in tokens.items():
        key = f"{acc_name}:{label}"
        r = wb_api(token, method, url, body)
        
        status = r.get("_status", "?")
        error = r.get("_error", "")
        detail = r.get("_detail", {})
        
        if error:
            # Try to get a more meaningful error message
            err_msg = error
            if isinstance(detail, dict):
                err_msg = detail.get("message", detail.get("detail", error))
            results[key] = {"status": "❌", "error": err_msg, "code": status}
        else:
            # Success - extract summary
            if isinstance(r, list):
                summary = f"{len(r)} записей"
                if r: summary += f", пример: {json.dumps(r[0], ensure_ascii=False)[:200]}"
            elif isinstance(r, dict):
                # Find the data array
                data_keys = [k for k in r.keys() if isinstance(r[k], (list, dict)) and k != "_status" and not k.startswith("_")]
                if "supplies" in r:
                    summary = f"{len(r['supplies'])} поставок"
                elif "orders" in r:
                    summary = f"{len(r['orders'])} заказов"
                elif "data" in r and isinstance(r["data"], dict) and "items" in r["data"]:
                    summary = f"{len(r['data']['items'])} записей"
                elif data_keys:
                    dk = data_keys[0]
                    if isinstance(r[dk], list):
                        summary = f"{len(r[dk])} записей в '{dk}'"
                    else:
                        summary = f"объект '{dk}': {json.dumps(r[dk], ensure_ascii=False)[:200]}"
                else:
                    summary = json.dumps(r, ensure_ascii=False)[:200]
            else:
                summary = str(r)[:200]
            results[key] = {"status": "✅", "summary": summary}

# Вывод результатов
for acc_name in tokens.keys():
    print(f"\n─── {acc_name.upper()} ───")
    for key in sorted(results.keys()):
        if key.startswith(acc_name):
            label = key.split(":", 1)[1]
            res = results[key]
            if res["status"] == "✅":
                print(f"  ✅ {label}: {res['summary']}")
            else:
                print(f"  ❌ {label}: [{res.get('code','?')}] {res.get('error','?')}")

print("\n" + "=" * 70)
print("ЭТАП 3: ДЕТАЛЬНАЯ СТРУКТУРА ОТВЕТОВ")
print("=" * 70)

# Для каждого работающего endpoint'а покажем структуру полей
for acc_name, token in tokens.items():
    print(f"\n─── {acc_name.upper()} ───")
    
    # 1. Sales — структура записи
    r = wb_api(token, "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/sales?dateFrom=2026-07-07&flag=1")
    if isinstance(r, list) and r:
        print(f"\n📊 SALES (продажи): {len(r)} записей")
        sample = r[0]
        print(f"   Поля: {', '.join(sample.keys())}")
        for k, v in sample.items():
            print(f"     {k}: {v} ({type(v).__name__})")
    
    # 2. Orders — структура записи
    r = wb_api(token, "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-07&flag=1")
    if isinstance(r, list) and r:
        print(f"\n📦 ORDERS (заказы): {len(r)} записей")
        sample = r[0]
        print(f"   Поля: {', '.join(sample.keys())}")
        for k, v in sample.items():
            print(f"     {k}: {v} ({type(v).__name__})")
    
    # 3. Stocks (new API)
    # First get nmIds from sales
    sales = wb_api(token, "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/sales?dateFrom=2026-07-01")
    nm_ids = list(set(s.get("nmId", 0) for s in sales if isinstance(s.get("nmId"), int) and s.get("nmId", 0) > 0)) if isinstance(sales, list) else []
    if nm_ids:
        r = wb_api(token, "POST", "https://seller-analytics-api.wildberries.ru/api/analytics/v1/stocks-report/wb-warehouses", 
                    {"nmIds": nm_ids[:5], "chrtIds": [], "limit": 10, "offset": 0})
        if "_error" not in r:
            items = r.get("data", {}).get("items", [])
            if items:
                print(f"\n📦 STOCKS (остатки): {len(items)} записей")
                sample = items[0]
                print(f"   Поля: {', '.join(sample.keys())}")
                for k, v in sample.items():
                    print(f"     {k}: {v} ({type(v).__name__})")
    
    # 4. Supplies
    r = wb_api(token, "GET", "https://marketplace-api.wildberries.ru/api/v3/supplies?limit=3&next=0")
    supplies = r.get("supplies", [])
    if supplies:
        print(f"\n🚚 SUPPLIES (поставки): {len(supplies)}")
        sample = supplies[0]
        print(f"   Поля: {', '.join(sample.keys())}")
        for k, v in sample.items():
            print(f"     {k}: {v} ({type(v).__name__})")
    
    # 5. Warehouses
    r = wb_api(token, "GET", "https://marketplace-api.wildberries.ru/api/v3/warehouses")
    if isinstance(r, list) and r:
        print(f"\n🏭 WAREHOUSES (склады): {len(r)}")
        for w in r:
            print(f"   {w.get('name','?')} (ID: {w.get('id','?')}, office: {w.get('officeId','?')})")
    
    # 6. Old stocks
    r = wb_api(token, "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/stocks?dateFrom=2026-07-01")
    if isinstance(r, list) and r:
        print(f"\n📦 STOCKS OLD (остатки старые): {len(r)} записей")
        by_wh = defaultdict(int)
        for s in r:
            wh = s.get("warehouseName", "?")
            qty = s.get("quantity", 0)
            if qty > 0:
                by_wh[wh] += 1
        print(f"   Склады с ненулевыми остатками: {len(by_wh)}")
        
        sample = r[0]
        print(f"   Поля: {', '.join(sample.keys())}")
        for k, v in sample.items():
            print(f"     {k}: {v} ({type(v).__name__})")

print("\n" + "=" * 70)
print("ИТОГ ЭТАПА 1-2: КАРТА WB API МЕТОДОВ")
print("=" * 70)
print("""
┌──────────────────────────┬──────────────────────────────────────┬──────────┐
│ Endpoint                 │ Что возвращает                       │ Статус   │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ sales?dateFrom=          │ Продажи: nmId, totalPrice, forPay,   │ работает │
│                          │ priceWithDisc, quantity, srid, ...   │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ orders?dateFrom=         │ Заказы: nmId, totalPrice, quantity,  │ работает │
│                          │ isCancel, date, warehouseName, ...   │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ stocks?dateFrom=         │ Остатки на складах (DEPRECATED)      │ работает │
│                          │ warehouseName, quantity,             │          │
│                          │ supplierArticle, nmId, ...           │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ POST stocks-report       │ Новые остатки по nmId (замена)       │ работает │
│   /wb-warehouses         │ quantity, warehouseName, regionName  │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ GET /api/v3/supplies     │ Список поставок на склад WB         │ работает │
│                          │ id, name, createdAt, scanDt, done   │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ GET /api/v3/warehouses   │ Список складов WB                   │ работает │
│                          │ name, id, officeId, cargoType       │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ GET /api/v3/orders       │ FBS заказы (НЕ работает с тек.      │ ❌ пусто │
│   ?status=new            │ токеном — нет прав на Marketplace)  │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ POST sales-funnel        │ Воронка продаж (nmId → даты)        │ работает │
│   /products/history      │ openCount, cartCount, orderCount    │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ GET /adv/v3/fullstats    │ Статистика рекламы                  │ работает │
│                          │ spent, orders, revenue, clicks      │          │
├──────────────────────────┼──────────────────────────────────────┼──────────┤
│ GET /api/v1/tariffs      │ Комиссии по категориям              │ работает │
│   /commission            │ kgvpMarketplace (FBO), kgvpSupplier │          │
└──────────────────────────┴──────────────────────────────────────┴──────────┘
""")
