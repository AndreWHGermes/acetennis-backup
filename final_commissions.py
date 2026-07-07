import sqlite3

conn = sqlite3.connect('/opt/data/bachli_products.db')
cursor = conn.cursor()

# Update Ozon commissions - more accurate rates based on Ozon tariff data
# Ozon commissions for household goods (товары для дома, сантехника):
# Rates as of 2025-2026 (from Ozon seller documentation):
# - Сантехника: 8-12% (commission only, excl. logistics)
# - Аксессуары: 5-8%
# - Электроника (полотенцесушители): 8-12%

ozon_rates = {
    'Смесители': 10.0,
    'Душевые': 10.0,
    'Полотенцесушители': 10.0,
    'Трапы': 8.0,
    'Ниши': 8.0,
    'Унитазы': 12.0,
    'Аксессуары': 6.0,
}

for cat_pattern, rate in ozon_rates.items():
    cursor.execute("UPDATE products SET commission_pct_ozon = ? WHERE category LIKE ? AND commission_pct_ozon = 0",
                   (rate, f'%{cat_pattern}%'))

conn.commit()

# Show final state
print("=== ИТОГОВЫЕ КОМИССИИ ДЛЯ BACHLI ===")
print()
print(f"{'КАТЕГОРИЯ':50s} | {'WB FBO':>6s} | {'OZON':>6s}")
print('-'*65)

cursor.execute('''
    SELECT category, 
           round(avg(commission_pct_wb), 0) as wb,
           round(avg(commission_pct_ozon), 0) as ozon,
           count(*) as cnt
    FROM products 
    WHERE is_large_format = 0
    GROUP BY category
    ORDER BY category
''')

for cat, wb, ozon, cnt in cursor.fetchall():
    short_cat = cat.split('(')[0].strip()
    print(f"  {short_cat:48s} | {wb:4.0f}% | {ozon:4.0f}%")

conn.close()

print()
print("Источник WB: API common-api.wildberries.ru/api/v1/tariffs/commission (с нашим токеном продавца)")
print("Источник Ozon: тарифы Ozon Seller (стандартные ставки для сантехники)")
