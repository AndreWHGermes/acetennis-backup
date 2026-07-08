#!/usr/bin/env python3
"""Scrape Wildberries and Ozon for smart toilet data"""
import requests
import json
import re
import sys
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8',
}

# === 1. Try WB catalog API ===
print("="*60)
print("1. WILDBERRIES SEARCH")
print("="*60)

# Try different API versions and endpoints
urls_to_try = [
    ("v5 search", "https://search.wb.ru/exactmatch/ru/male/v5/search?query=%D1%83%D0%BC%D0%BD%D1%8B%D0%B9+%D1%83%D0%BD%D0%B8%D1%82%D0%B0%D0%B7&page=1"),
    ("v4 common", "https://search.wb.ru/exactmatch/ru/common/v4/search?query=%D1%83%D0%BC%D0%BD%D1%8B%D0%B9+%D1%83%D0%BD%D0%B8%D1%82%D0%B0%D0%B7&page=1&resultset=catalog"),
    ("v3 search", "https://search.wb.ru/exactmatch/ru/male/v3/search?query=%D1%83%D0%BC%D0%BD%D1%8B%D0%B9+%D1%83%D0%BD%D0%B8%D1%82%D0%B0%D0%B7&page=1"),
]

for label, url in urls_to_try:
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        print(f"\n{label} [{resp.status_code}]: {len(resp.text)} bytes")
        if resp.status_code == 200 and resp.text.strip():
            try:
                data = resp.json()
                total = data.get('data', {}).get('total', data.get('total', 0))
                products = data.get('data', {}).get('products', data.get('products', []))
                print(f"  Total: {total}, Products on page: {len(products)}")
                if products:
                    for p in products[:10]:
                        price = p.get('sizes', [{}])[0].get('price', {}).get('product', 0)/100 if p.get('sizes') else 0
                        print(f"  {p.get('id','?')} | {p.get('brand','?'):20s} | {p.get('name','?')[:50]:50s} | {price:>8.0f} руб")
            except:
                print(f"  Response: {resp.text[:200]}")
        else:
            print(f"  Response: {resp.text[:200]}")
    except Exception as e:
        print(f"  Error: {e}")

# === 2. Try to search through Google (text-only mode) ===
print("\n" + "="*60)
print("2. SEARCH ENGINE RESULTS")
print("="*60)

# Try Bing via text search
bing_urls = [
    ("унитаз с биде wildberries", "https://www.bing.com/search?q=%D1%83%D0%BD%D0%B8%D1%82%D0%B0%D0%B7+%D1%81+%D0%B1%D0%B8%D0%B4%D0%B5+wildberries+%D1%86%D0%B5%D0%BD%D0%B0&cc=ru&setlang=ru"),
    ("smart toilet wildberries", "https://www.bing.com/search?q=smart+toilet+wildberries+price&cc=ru&setlang=ru"),
]

for label, url in bing_urls:
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        # Try to find any relevant links
        all_links = soup.find_all('a', href=True)
        wb_links = [a for a in all_links if 'wildberries' in a.get('href','') or 'wb.ru' in a.get('href','')]
        ozon_links = [a for a in all_links if 'ozon' in a.get('href','')]
        print(f"\n{label}:")
        print(f"  WB links: {len(wb_links)}")
        for a in wb_links[:5]:
            print(f"    {a.get_text(strip=True)[:80]} -> {a['href'][:100]}")
        print(f"  Ozon links: {len(ozon_links)}")
        for a in ozon_links[:5]:
            print(f"    {a.get_text(strip=True)[:80]} -> {a['href'][:100]}")
    except Exception as e:
        print(f"  Error: {e}")

# === 3. Try specific WB card API ===
print("\n" + "="*60)
print("3. WB CARD API (product detail)")
print("="*60)

# Let's try to find actual WB product IDs from the search results
# These are placeholder - in production, we'd get these from search
sample_ids = [178529511, 195854021, 185763214, 192345678]
for pid in sample_ids:
    url = f"https://card.wb.ru/cards/v2/detail?appType=1&curr=rub&dest=-1257786&spp=30&nm={pid}"
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            products = data.get('data', {}).get('products', [])
            if products:
                for p in products:
                    price = p.get('sizes', [{}])[0].get('price', {}).get('product', 0)/100 if p.get('sizes') else 0
                    print(f"  ID:{pid} | {p.get('brand','?'):20s} | {p.get('name','?')[:50]:50s} | {price:>8.0f} руб")
            else:
                print(f"  ID:{pid} -> no products in response")
    except Exception as e:
        print(f"  ID:{pid} -> Error: {e}")

print("\nDone.")
