#!/usr/bin/env python3
"""Check WB and Ozon API capabilities for the full marketplace workflow"""
import json, urllib.request, urllib.error, os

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
        body = e.read().decode("utf-8")[:200]
        return {"_error": f"HTTP {e.code}: {body}"}

print("=== WB API =======================")

# 1. Warehouses
r = wb_api("GET", f"{base_mp}/api/v3/warehouses")
if "_error" not in r:
    print(f"[warehouses] {len(r)} складов")
    for w in r[:5]:
        print(f"  {w.get('name','?')} (ID: {w.get('id','?')})")

# 2. Create supply
r = wb_api("POST", f"{base_mp}/api/v3/supplies", {"name": "test", "cargoType": 1})
if "id" in r:
    sid = r["id"]
    print(f"[create_supply] ✅ {sid}")
    # Delete it
    d = wb_api("DELETE", f"{base_mp}/api/v3/supplies/{sid}")
    print(f"[delete_supply] {json.dumps(d, ensure_ascii=False)[:100]}")
else:
    print(f"[create_supply] ❌ {r.get('_error','?')}")

# 3. Get new orders
r = wb_api("GET", f"{base_mp}/api/v3/orders?limit=50&next=0&status=new")
print(f"[orders_new] {json.dumps(r, ensure_ascii=False)[:200]}")

# 4. Get confirmed orders
r = wb_api("GET", f"{base_mp}/api/v3/orders?limit=50&next=0&status=confirm")
print(f"[orders_confirm] {json.dumps(r, ensure_ascii=False)[:200]}")

print()
print("=== Ozon API ====================")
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

# 1. Categories
r = ozon_api("/v1/category/tree", {"language": "RU"})
if "_error" not in r:
    cats = r.get("result", [])
    print(f"[categories] {len(cats)} корневых категорий")
    for c in cats[:5]:
        print(f"  {c.get('category_name','?')} (ID: {c.get('category_id','?')}) - {len(c.get('children',[]))} подкатегорий")

# 2. Products
r = ozon_api("/v3/product/list", {"filter": {"visibility": "ALL"}, "limit": 5})
if "_error" not in r:
    items = r.get("result", {}).get("items", [])
    print(f"[products] {len(items)} товаров")
    for p in items:
        print(f"  {p.get('offer_id','?')} | {p.get('name','?')[:40]} | FBO:{p.get('has_fbo_stocks','?')} FBS:{p.get('has_fbs_stocks','?')}")

# 3. Product attributes (for creating cards)
r = ozon_api("/v1/description-category/attribute", {"category_id": 17028775, "language": "RU"})  # салфетки category
print(f"[attributes] {json.dumps(r, ensure_ascii=False)[:200]}")

print()
print("=== CAPABILITIES SUMMARY ========")
print("""
WB API:
  GET  /api/v3/warehouses              - список складов
  GET  /api/v3/supplies?limit=N        - список поставок
  POST /api/v3/supplies                - СОЗДАТЬ поставку
  DELETE /api/v3/supplies/{id}         - удалить поставку
  POST /api/v3/supplies/{id}/orders    - добавить заказы в поставку
  GET  /api/v3/orders?status=new       - заказы на подтверждение
  GET  /api/v3/orders?status=confirm   - подтверждённые заказы

Ozon API:
  POST /v3/product/list                - список товаров
  POST /v1/category/tree               - дерево категорий
  POST /v1/description-category/attribute - атрибуты для карточки
  POST /v3/product/create              - создать карточку товара
  POST /v2/posting/fbo/list            - FBO постинги
  POST /v3/posting/fbs/list            - FBS постинги
  POST /v2/analytics/stock_on_warehouses - остатки
  POST /v3/finance/transaction/list    - финансы
""")
