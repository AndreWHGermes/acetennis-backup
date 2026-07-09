#!/usr/bin/env python3
"""Check WB orders with different statuses for pending shipments"""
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
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8')[:300]}"}

# Try different order status endpoints
print("=== WB orders by status ===")

# v3 orders with status filter
for status in ["new", "confirm", "complete"]:
    r = wb_api("GET", f"{base_mp}/api/v3/orders?limit=100&next=0&status={status}")
    err = r.get("_error")
    if err:
        print(f"  orders?status={status}: {err[:100]}")
    else:
        orders = r.get("orders", [])
        print(f"  orders?status={status}: {len(orders)} заказов")
        for o in orders[:5]:
            print(f"    #{o.get('id','?')} | art: {o.get('article','?')[:20]} | qty: {o.get('skus',['?'])} | warehouse: {o.get('warehouseId','?')}")

# Try POST for orders
print("\n=== try POST orders ===")
r = wb_api("POST", f"{base_mp}/api/v3/orders", {"limit": 100, "next": 0})
if "_error" not in r:
    print(f"  OK: {json.dumps(r, ensure_ascii=False)[:500]}")
else:
    print(f"  {r['_error'][:100]}")

# Check FBS supplies - pending shipment
print("\n=== Проверка FBS поставок ===")
# WB has a concept of "orders with assembly task"
# Let's check the supply orders for the created supply
r = wb_api("GET", f"{base_mp}/api/v3/supplies?limit=100&next=0")
all_supplies = r.get("supplies", [])
print(f"Всего поставок (включая закрытые): {len(all_supplies)}")

# Get the most recent one
recent = sorted(all_supplies, key=lambda s: s.get("createdAt",""), reverse=True)[:3]
for s in recent:
    print(f"  {s['id']} | {s.get('name','')} | создана: {s['createdAt'][:16]} | scan: {s.get('scanDt','-')[:16] if s.get('scanDt') else '-'} | closed: {s.get('closedAt','-')[:16] if s.get('closedAt') else '-'}")

# Check if there are any supplies that are not done
not_done = [s for s in all_supplies if not s.get("done")]
print(f"\nНе завершённые (done=false): {len(not_done)}")
for s in not_done:
    print(f"  {s['id']} | {s.get('name','')} | {s['createdAt']}")

# Check WB warehouse orders (FBS)  
print("\n=== WB FBS складские остатки / заказы на сборку ===")
# Try getting list of FBS orders needing assembly
r = wb_api("GET", f"{base_mp}/api/v3/orders?limit=100&next=0")
print(f"  v3/orders (без статуса): {json.dumps(r, ensure_ascii=False)[:300]}")

# Try suppliers API completely
r = wb_api("GET", f"https://suppliers-api.wildberries.ru/api/v3/orders?limit=100&next=0")
print(f"  suppliers-api/v3/orders: {json.dumps(r, ensure_ascii=False)[:300]}")

print("\nDone.")
