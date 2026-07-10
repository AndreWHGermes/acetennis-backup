#!/usr/bin/env python3
"""Test WB basket/cart API to get stock data"""
import json, urllib.request

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "*/*",
    "Content-Type": "application/json",
}

# WB Basket API endpoints
tests = [
    # Cart/basket info
    ("GET", "https://cart.wildberries.ru/api/v2/basket/card?nm=299238616;288504056"),
    ("GET", "https://cart.wb.ru/api/v2/basket/card?nm=299238616"),
    # Stock availability
    ("POST", "https://cart.wildberries.ru/api/v2/basket/check", json.dumps({"nm": 299238616, "chrt": 0, "qty": 1, "wh": 0}).encode()),
    # Another stock API
    ("GET", "https://card.wb.ru/cards/v2/detail?appType=1&curr=rub&dest=-1257786&nm=299238616"),
    # Try different dest parameters
    ("GET", "https://card.wb.ru/cards/v2/detail?appType=1&curr=rub&dest=-1029256,-1022697,-1278704,-1254908&nm=299238616"),
]

for method, url, *body in tests:
    data = body[0] if body else None
    req = urllib.request.Request(url, data=data, method=method)
    for k, v in HEADERS.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = resp.read().decode()[:500]
            print(f"✅ {method} {url.split('?')[0][:50]} -> {resp.status}")
            print(f"   {result[:300]}\n")
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:200] if e.fp else str(e)
        print(f"❌ {method} {url.split('?')[0][:50]} -> {e.code}: {body[:100]}\n")
    except Exception as e:
        print(f"⚠️ {method} {url.split('?')[0][:50]} -> {type(e).__name__}\n")
