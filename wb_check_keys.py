#!/usr/bin/env python3
"""Шаг 1: Проверка WB ключей и базовых endpoint'ов"""
import json, urllib.request, urllib.error, os

def get_wb_tokens():
    """Получить WB токены из окружения BormoStats контейнера."""
    tokens = {}
    a1 = os.environ.get("WB_ACCOUNT_1_TOKEN", "")
    a2 = os.environ.get("WB_ACCOUNT_2_TOKEN", "")
    st = os.environ.get("WB_TOKEN_STATISTICS", "")
    if a1: tokens["aimo"] = a1
    elif st: tokens["aimo"] = st
    if a2: tokens["ip"] = a2
    return tokens

tokens = get_wb_tokens()
print(f"Найдено аккаунтов: {len(tokens)}")
for name in tokens:
    print(f"  {name}: {len(tokens[name])} символов")

def test(token, method, url, body=None):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            txt = resp.read().decode()
            return json.loads(txt) if txt.strip() else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:300]
        return {"error": f"HTTP {e.code}", "detail": body[:200]}
    except Exception as e:
        return {"error": str(e)[:200]}

tests = [
    # (label, method, url, body)
    ("sales", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/sales?dateFrom=2026-07-07"),
    ("orders", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-07"),
    ("stocks_old", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/stocks?dateFrom=2026-07-01"),
    ("supplies", "GET", "https://marketplace-api.wildberries.ru/api/v3/supplies?limit=5&next=0"),
    ("warehouses", "GET", "https://marketplace-api.wildberries.ru/api/v3/warehouses"),
    ("orders_v3", "GET", "https://marketplace-api.wildberries.ru/api/v3/orders?limit=5&next=0&status=new"),
    ("adv_campaigns", "GET", "https://advert-api.wildberries.ru/adv/v1/promotion/count"),
]

for acc_name, token in tokens.items():
    print(f"\n===== {acc_name.upper()} =====")
    for label, method, url, body in tests:
        r = test(token, method, url, body)
        err = r.get("error", "")
        if err:
            print(f"  ❌ {label}: {err[:80]}")
        else:
            if isinstance(r, list):
                print(f"  ✅ {label}: {len(r)} записей")
                if r:
                    print(f"     Ключи: {list(r[0].keys())[:15]}")
            elif isinstance(r, dict):
                # Find array data in response
                arrays = [(k, len(v)) for k, v in r.items() if isinstance(v, list) and k != "error"]
                if arrays:
                    for k, v in arrays:
                        print(f"  ✅ {label}: {v} записей в '{k}'")
                else:
                    # Just show keys
                    keys = [k for k in r.keys() if not k.startswith("_")]
                    print(f"  ✅ {label}: ключи: {keys[:10]}")
            else:
                print(f"  ✅ {label}: {str(r)[:80]}")

print("\nDone.")
