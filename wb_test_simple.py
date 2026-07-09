#!/usr/bin/env python3
"""Тестирование WB API endpoint'ов — упрощённый вариант"""
import json, urllib.request, urllib.error, os, sys

# Получаем токены
aimo_token = os.environ.get("WB_ACCOUNT_1_TOKEN", os.environ.get("WB_TOKEN_STATISTICS", ""))
ip_token = os.environ.get("WB_ACCOUNT_2_TOKEN", "")

def test(token, label, method, url, body=None):
    try:
        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            txt = resp.read().decode()
            result = json.loads(txt) if txt.strip() else {}
            
        if isinstance(result, list):
            fields = list(result[0].keys()) if result else []
            return f"OK ({len(result)} зап.) Поля: {fields[:12]}"
        elif isinstance(result, dict):
            arrays = [(k, len(v)) for k, v in result.items() if isinstance(v, list)]
            if arrays:
                return f"OK. {arrays}"
            # Non-list response
            keys = [k for k in result.keys() if not k.startswith("_")]
            return f"OK. Ключи: {keys[:8]}"
        else:
            return f"OK: {str(result)[:100]}"
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:200]
        return f"HTTP {e.code}: {body[:100]}"
    except Exception as e:
        return f"ERR: {str(e)[:100]}"

# Тестируем
tests = [
    # Статистика
    ("Sales", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/sales?dateFrom=2026-07-07"),
    ("Sales flag=1", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/sales?dateFrom=2026-07-07&flag=1"),
    ("Orders", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-07"),
    ("Orders flag=1", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/orders?dateFrom=2026-07-07&flag=1"),
    ("Stocks old", "GET", "https://statistics-api.wildberries.ru/api/v1/supplier/stocks?dateFrom=2026-07-01"),
    # Маркетплейс
    ("Supplies", "GET", "https://marketplace-api.wildberries.ru/api/v3/supplies?limit=10&next=0"),
    ("Warehouses", "GET", "https://marketplace-api.wildberries.ru/api/v3/warehouses"),
    ("Orders new", "GET", "https://marketplace-api.wildberries.ru/api/v3/orders?limit=5&next=0&status=new"),
    ("Orders confirm", "GET", "https://marketplace-api.wildberries.ru/api/v3/orders?limit=5&next=0&status=confirm"),
    ("Orders all", "GET", "https://marketplace-api.wildberries.ru/api/v3/orders?limit=5&next=0"),
    # Продвижение
    ("Adv campaigns", "GET", "https://advert-api.wildberries.ru/adv/v1/promotion/count"),
    # Комиссии
    ("Commission", "GET", "https://common-api.wildberries.ru/api/v1/tariffs/commission"),
    # Контент
    ("Categories", "GET", "https://content-api.wildberries.ru/content/v2/object/all?limit=5"),
]

for acc_name, token in [("АЙМО", aimo_token), ("ИП", ip_token)]:
    print(f"\n{'='*60}")
    print(f"  {acc_name} (токен: {len(token)} символов)")
    print(f"{'='*60}")
    
    for label, method, url in tests:
        res = test(token, label, method, url)
        status = "✅" if res.startswith("OK") else "❌"
        # Truncate long responses
        if len(res) > 150:
            res = res[:147] + "..."
        print(f"  {status} {label}: {res}")

print("\nDone.")
