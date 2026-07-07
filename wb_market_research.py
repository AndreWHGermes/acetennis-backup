import urllib.request, json, sys

# Search queries for each BACHLI category
searches = {
    'Смеситель для раковины': '%D1%81%D0%BC%D0%B5%D1%81%D0%B8%D1%82%D0%B5%D0%BB%D1%8C+%D0%B4%D0%BB%D1%8F+%D1%80%D0%B0%D0%BA%D0%BE%D0%B2%D0%B8%D0%BD%D1%8B',
    'Смеситель кухонный выдвижной': '%D1%81%D0%BC%D0%B5%D1%81%D0%B8%D1%82%D0%B5%D0%BB%D1%8C+%D0%BA%D1%83%D1%85%D0%BE%D0%BD%D0%BD%D1%8B%D0%B9+%D0%B2%D1%8B%D0%B4%D0%B2%D0%B8%D0%B6%D0%BD%D0%BE%D0%B9',
    'Душевая система скрытая': '%D0%B4%D1%83%D1%88%D0%B5%D0%B2%D0%B0%D1%8F+%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0+%D1%81%D0%BA%D1%80%D1%8B%D1%82%D0%B0%D1%8F',
    'Лейка для душа': '%D0%BB%D0%B5%D0%B9%D0%BA%D0%B0+%D0%B4%D0%BB%D1%8F+%D0%B4%D1%83%D1%88%D0%B0',
    'Электрополотенцесушитель': '%D1%8D%D0%BB%D0%B5%D0%BA%D1%82%D1%80%D0%BE%D0%BF%D0%BE%D0%BB%D0%BE%D1%82%D0%B5%D0%BD%D1%86%D0%B5%D1%81%D1%83%D1%88%D0%B8%D1%82%D0%B5%D0%BB%D1%8C',
    'Трап для душа линейный': '%D1%82%D1%80%D0%B0%D0%BF+%D0%B4%D0%BB%D1%8F+%D0%B4%D1%83%D1%88%D0%B0+%D0%BB%D0%B8%D0%BD%D0%B5%D0%B9%D0%BD%D1%8B%D0%B9',
    'Трап скрытый': '%D1%82%D1%80%D0%B0%D0%BF+%D1%81%D0%BA%D1%80%D1%8B%D1%82%D1%8B%D0%B9+%D0%B4%D1%83%D1%88%D0%B5%D0%B2%D0%BE%D0%B9',
    'Ниша для ванной': '%D0%BD%D0%B8%D1%88%D0%B0+%D0%B4%D0%BB%D1%8F+%D0%B2%D0%B0%D0%BD%D0%BD%D0%BE%D0%B9',
    'Ниша навесная для ванной': '%D0%BD%D0%B8%D1%88%D0%B0+%D0%BD%D0%B0%D0%B2%D0%B5%D1%81%D0%BD%D0%B0%D1%8F+%D0%B4%D0%BB%D1%8F+%D0%B2%D0%B0%D0%BD%D0%BD%D0%BE%D0%B9',
    'Аксессуары для ванной набор': '%D0%B0%D0%BA%D1%81%D0%B5%D1%81%D1%81%D1%83%D0%B0%D1%80%D1%8B+%D0%B4%D0%BB%D1%8F+%D0%B2%D0%B0%D0%BD%D0%BD%D0%BE%D0%B9+%D0%BD%D0%B0%D0%B1%D0%BE%D1%80',
    'Полотенцедержатель настенный': '%D0%BF%D0%BE%D0%BB%D0%BE%D1%82%D0%B5%D0%BD%D1%86%D0%B5%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D0%B5%D0%BB%D1%8C+%D0%BD%D0%B0%D1%81%D1%82%D0%B5%D0%BD%D0%BD%D1%8B%D0%B9',
    'Крючки для ванной': '%D0%BA%D1%80%D1%8E%D1%87%D0%BA%D0%B8+%D0%B4%D0%BB%D1%8F+%D0%B2%D0%B0%D0%BD%D0%BD%D0%BE%D0%B9',
    'Мыльница настенная': '%D0%BC%D1%8B%D0%BB%D1%8C%D0%BD%D0%B8%D1%86%D0%B0+%D0%BD%D0%B0%D1%81%D1%82%D0%B5%D0%BD%D0%BD%D0%B0%D1%8F',
    'Держатель для туалетной бумаги': '%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D0%B5%D0%BB%D1%8C+%D0%B4%D0%BB%D1%8F+%D1%82%D1%83%D0%B0%D0%BB%D0%B5%D1%82%D0%BD%D0%BE%D0%B9+%D0%B1%D1%83%D0%BC%D0%B0%D0%B3%D0%B8',
    'Настенный смеситель': '%D0%BD%D0%B0%D1%81%D1%82%D0%B5%D0%BD%D0%BD%D1%8B%D0%B9+%D1%81%D0%BC%D0%B5%D1%81%D0%B8%D1%82%D0%B5%D0%BB%D1%8C',
}

headers = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36",
    "Accept": "*/*"
}

print(f"{'КАТЕГОРИЯ':45s} | {'ТОВАРОВ':>8s} | {'ПРОДАВЦЫ':>8s} | {'ЦЕНА ОТ':>8s} | {'ЦЕНА ДО':>8s} | {'СРЕДНЯЯ':>8s}")
print('-'*95)

results = []
for cat_name, query in searches.items():
    url = f"https://search.wb.ru/exactmatch/ru/male/v5/search?ab_instants=1&curr=rub&dest=-1257786&query={query}&resultset=catalog&sort=popular&spp=30&limit=100"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        
        total = data.get('total', 0)
        products = data.get('products', [])
        
        sellers = set()
        price_list = []
        brands = {}
        
        for p in products:
            sid = p.get('supplierId', 0)
            brand = p.get('brand', '')
            sizes = p.get('sizes', [])
            price = 0
            if sizes:
                price = sizes[0].get('price', {}).get('product', 0)
            if sid:
                sellers.add(sid)
            if brand:
                brands[brand] = brands.get(brand, 0) + 1
            if price > 0:
                price_list.append(price)
        
        price_min = min(price_list) // 100 if price_list else 0
        price_max = max(price_list) // 100 if price_list else 0
        price_avg = sum(price_list) // len(price_list) // 100 if price_list else 0
        
        results.append((cat_name, total, len(sellers), price_min, price_max, price_avg))
        
        print(f"  {cat_name:43s} | {total:>8d} | {len(sellers):>8d} | {price_min:>7d} | {price_max:>7d} | {price_avg:>7d}")
        
    except Exception as e:
        print(f"  {cat_name:43s} | ERROR: {e}")

print()
print("=== СОХРАНЯЮ В JSON ===")
with open('/opt/data/wb_market_data.json', 'w') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("Сохранено в /opt/data/wb_market_data.json")
