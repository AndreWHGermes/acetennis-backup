#!/usr/bin/env python3
"""
Comprehensive data collection for smart toilet competitive analysis.
Gathers data from: Alibaba (prices), Bing (WB/Ozon product listings),
and provides structured output.
"""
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

# === CHINA FACTORY PRICES (1688.com) ===
print("=" * 60)
print("CHINA FACTORY PRICES - 1688.com & Alibaba")
print("=" * 60)

# Alibaba smart toilet showroom
try:
    resp = requests.get(
        "https://www.alibaba.com/showroom/smart-toilet.html",
        headers=headers,
        timeout=15
    )
    soup = BeautifulSoup(resp.text, 'html.parser')
    page_text = soup.get_text()
    
    # Extract prices using regex
    price_patterns = re.findall(r'\$(\d+)\s*[-–]\s*(\d+)', page_text)
    single_prices = re.findall(r'\$(\d+(?:\.\d+)?)(?:\s*[-–])?(?:\s*\d+)?(?:$|[^.\d])', page_text)
    
    print(f"\nAlibaba page loaded: {len(resp.text)} bytes")
    print(f"Price ranges found: {price_patterns}")
    
    # Categorize prices
    basic = []
    mid = []
    high = []
    for lo, hi in price_patterns:
        avg = (int(lo) + int(hi)) / 2
        if avg < 100:
            basic.append((lo, hi))
        elif avg < 200:
            mid.append((lo, hi))
        else:
            high.append((lo, hi))
    
    print(f"\n=== Alibaba Smart Toilet Price Tiers (FOB/EXW) ===")
    print(f"Basic ($60-99): {len(basic)} products")
    if basic:
        print(f"  Range: ${min(int(l) for l,h in basic)} - ${max(int(h) for l,h in basic)}")
    print(f"Mid ($100-199): {len(mid)} products")
    if mid:
        print(f"  Range: ${min(int(l) for l,h in mid)} - ${max(int(h) for l,h in mid)}")
    print(f"High ($200+): {len(high)} products")
    if high:
        print(f"  Range: ${min(int(l) for l,h in high)} - ${max(int(h) for l,h in high)}")
    
except Exception as e:
    print(f"Alibaba error: {e}")

# === BING SEARCH FOR WILDBERRIES/OZON PRODUCTS ===
print("\n" + "=" * 60)
print("BING SEARCH - Wildberries & Ozon Product Listings")
print("=" * 60)

search_queries = [
    "site:wildberries.ru умный унитаз цена",
    "site:wildberries.ru унитаз с биде электронный",
    "site:ozon.ru умный унитаз цена",
    "site:ozon.ru унитаз с биде электронный",
    "site:megamarket.ru умный унитаз",
]

for query in search_queries:
    try:
        url = f"https://www.bing.com/search?q={requests.utils.quote(query)}&cc=ru&setlang=ru&count=20"
        resp = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Extract search result snippets
        snippets = []
        for li in soup.find_all('li', class_=re.compile(r'b_algo')):
            h2 = li.find('h2')
            a = li.find('a')
            if a and h2:
                title = h2.get_text(strip=True)
                link = a.get('href', '')
                # Find price info
                snippet_div = li.find('div', class_=re.compile(r'b_caption|b_snippet'))
                snippet = snippet_div.get_text(strip=True) if snippet_div else ''
                snippets.append({'title': title[:100], 'url': link[:150], 'snippet': snippet[:200]})
        
        # Also try to extract from raw HTML
        if not snippets:
            # Try alternative extraction
            for a in soup.find_all('a', href=True):
                href = a['href']
                if 'wildberries' in href or 'ozon' in href or 'megamarket' in href:
                    if any(kw in href for kw in ['unitaz', 'unitaz', 'toilet', 'bidet']):
                        snippets.append({
                            'title': a.get_text(strip=True)[:100],
                            'url': href[:150]
                        })
        
        print(f"\nQuery: '{query}'")
        print(f"  Found: {len(snippets)} results")
        for s in snippets[:8]:
            print(f"  • {s.get('title','?')[:80]}")
            print(f"    {s['url'][:120]}")
            if 'snippet' in s and s['snippet']:
                print(f"    {s['snippet'][:120]}")
            
            # Try to extract prices from snippet/title
            price_match = re.search(r'(\d[\d\s]*\d?)\s*(?:₽|руб|рублей|р\.)', s.get('title','') + ' ' + s.get('snippet',''))
            if price_match:
                print(f"    💰 Price: {price_match.group(0)}")
    except Exception as e:
        print(f"  Error: {e}")

# === YANDEX WORDSTAT ESTIMATE (via public data) ===
print("\n" + "=" * 60)
print("YANDEX WORDSTAT ESTIMATES (via public sources)")
print("=" * 60)

# Use wordstat.yandex.ru public page if accessible
keywords = [
    "умный унитаз",
    "электронный унитаз", 
    "унитаз с биде",
    "унитаз с подогревом",
    "smart toilet",
    "японский унитаз",
]

for kw in keywords:
    try:
        url = f"https://wordstat.yandex.ru/?text={requests.utils.quote(kw)}"
        resp = requests.get(url, headers={
            **headers,
            'Accept': 'text/html',
        }, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        page_text = soup.get_text()
        
        # Try to find frequency data
        freq_match = re.search(r'(\d[\d\s]*\d{3,})\s*(?:показ|показов|month|мес)', page_text)
        if freq_match:
            print(f"  '{kw}': {freq_match.group(0)}")
        else:
            print(f"  '{kw}': page loaded ({len(resp.text)} bytes) - no frequency data found")
    except Exception as e:
        print(f"  '{kw}': Error - {e}")

print("\n" + "=" * 60)
print("COLLECTION COMPLETE")
print("=" * 60)
