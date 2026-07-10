#!/usr/bin/env python3
"""Test various WB API endpoints for stock/competitor data"""
import json, urllib.request, time

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
OUR_NM = [299238616, 288504056]  # Our products

# Test 1: search.wb.ru with parameters that include more data
print("=== 1. SEARCH API (with different params) ===")
queries = [
    ("default", "https://search.wb.ru/exactmatch/ru/male/v5/search?query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8&dest=-1257786&limit=100&resultset=catalog&sort=popular"),
    ("with_spp", "https://search.wb.ru/exactmatch/ru/male/v5/search?query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8&dest=-1257786&limit=5&resultset=catalog&spp=30"),
    ("appType=2", "https://search.wb.ru/exactmatch/ru/male/v5/search?query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8&dest=-1257786&limit=5&appType=2"),
    ("common_v7", "https://search.wb.ru/exactmatch/ru/common/v7/search?query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8&dest=-1257786&limit=5&resultset=catalog"),
]

desc_url_48 = queries[1]  
param_str = desc_url_48[1]
req = urllib.request.Request(param_str, headers=HEADERS)
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read())
        # Show a sample product with ALL fields
        products = data.get('products', [])
        if products:
            p = products[0]
            nm_id = p.get('id')
            print(f"\nSample product nm_id={nm_id}:")
            print(f"  name: {p.get('name','')[:50]}")
            print(f"  brand: {p.get('brand','')}")
            print(f"  supplier: {p.get('supplier','')} (ID: {p.get('supplierId')})")
            print(f"  feedbacks: {p.get('feedbacks')}")
            print(f"  rating: {p.get('rating')} / reviewRating: {p.get('reviewRating')}")
            print(f"  totalQuantity: {p.get('totalQuantity')}")  # Stock!
            sizes = p.get('sizes', [])
            if sizes:
                s = sizes[0]
                print(f"  size optionId: {s.get('optionId')}")
                print(f"  size wh (warehouse): {s.get('wh')}")
                print(f"  price (product): {s.get('price',{}).get('product',0)/100} ₽")
                print(f"  price (basic): {s.get('price',{}).get('basic',0)/100} ₽")
                print(f"  delivery time: {s.get('time1')}-{s.get('time2')} days")
            # All fields
            print(f"\n  ALL KEYS: {list(p.keys())}")
except Exception as e:
    print(f"Error: {e}")

time.sleep(5)

# Test 2: Try card.wb.ru with specific parameters
print("\n=== 2. CARD API (card.wb.ru) ===")
card_urls = [
    ("v1", f"https://card.wb.ru/cards/v1/detail?appType=1&curr=rub&dest=-1257786&spp=30&nm={'%3B'.join(map(str, OUR_NM))}"),
    ("v2", f"https://card.wb.ru/cards/v2/detail?appType=1&curr=rub&dest=-1257786&spp=30&nm={'%3B'.join(map(str, OUR_NM))}"),
    ("v1_different", f"https://card.wb.ru/cards/v1/detail?appType=2&curr=rub&dest=-213123&nm={'%3B'.join(map(str, OUR_NM))}"),
]

for name, url in card_urls:
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode()[:500]
            print(f"\n{name} -> {resp.status} OK")
            print(body[:300])
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:200] if e.fp else str(e)
        print(f"{name} -> {e.code}: {body[:100]}")
    except Exception as e:
        print(f"{name} -> {type(e).__name__}: {e}")
    time.sleep(2)

# Test 3: Try stock.wb.ru
print("\n=== 3. STOCK API ===")
for nm in OUR_NM:
    for url in [f"https://stock.wb.ru/stock/v1/stock?nm={nm}", f"https://stock.wb.ru/stock/v2/stock?nm={nm}"]:
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                body = resp.read().decode()[:500]
                print(f"{url} -> {resp.status}")
                print(body[:300])
        except Exception as e:
            print(f"{url} -> {type(e).__name__}")
    time.sleep(1)
