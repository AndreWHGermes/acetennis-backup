#!/usr/bin/env python3
"""Check WB IP account for поставки"""
import json, urllib.request, urllib.error, os

# Try WB IP account token
wb_ip_token = os.environ.get("WB_ACCOUNT_2_TOKEN", "")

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

base_mp = "https://marketplace-api.wildberries.ru"

if wb_ip_token:
    print(f"=== WB ИП (IP) — Поставки ===")
    r = wb_api(wb_ip_token, "GET", f"{base_mp}/api/v3/supplies?limit=100&next=0")
    if "_error" not in r:
        supplies = r.get("supplies", [])
        print(f"Всего поставок: {len(supplies)}")
        active = [s for s in supplies if not s.get("closedAt") and not s.get("done")]
        print(f"Активных: {len(active)}")
        for s in active:
            print(f"  {s['id']} | {s.get('name','')} | {s['createdAt']}")
        
        today_supplies = [s for s in supplies if s.get("createdAt","").startswith("2026-07-08")]
        print(f"Созданных сегодня: {len(today_supplies)}")
        for s in today_supplies:
            print(f"  {s['id']} | {s.get('name','')} | {s['createdAt']}")
        
        # Also check recent
        recent = sorted(supplies, key=lambda x: x.get("createdAt",""), reverse=True)[:5]
        print(f"\nПоследние 5 поставок:")
        for s in recent:
            print(f"  {s['id']} | {s.get('name','')} | {s['createdAt'][:16]} | closed: {s.get('closedAt','-')[:16] if s.get('closedAt') else '-'}")
    else:
        print(f"  Ошибка: {r['_error'][:100]}")
    
    # Check orders for IP
    print(f"\n=== WB ИП — Заказы (статистика) ===")
    r = wb_api(wb_ip_token, "GET", f"https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-01")
    orders = r if isinstance(r, list) else []
    print(f"Заказов с 01.07: {len(orders)}")
    by_art = {}
    for o in orders:
        if not o.get("isCancel", False):
            art = o.get("supplierArticle", "?")
            by_art[art] = by_art.get(art, 0) + (o.get("quantity", 1) or 1)
    for art, qty in sorted(by_art.items()):
        print(f"  {art}: {qty} шт")
else:
    print("WB IP token not found in env")

print("\nDone.")
