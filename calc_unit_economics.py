import sqlite3, re

conn = sqlite3.connect('/opt/data/bachli_products.db')
c = conn.cursor()

# Add cost_price column if missing
c.execute("PRAGMA table_info(products)")
cols = [col[1] for col in c.fetchall()]
for col in ['cost_price_cny', 'cost_price_usd', 'cost_price_rub']:
    if col not in cols:
        c.execute(f"ALTER TABLE products ADD COLUMN {col} REAL DEFAULT 0")
for col in ['logistics_cn_rub', 'logistics_rf_rub', 'packaging_rub', 'total_cost_rub', 
            'target_price_wb', 'target_price_ozon', 'margin_wb_pct', 'margin_ozon_pct']:
    if col not in cols:
        c.execute(f"ALTER TABLE products ADD COLUMN {col} REAL DEFAULT 0")
conn.commit()

# Cost price mapping (CNY) based on scout report + market knowledge
# Format: (category/name contains, subcategory contains, cost_cny_low, cost_cny_high)
cost_map = [
    # 1. FAUCETS
    ('Смесител', 'GLORY', 80, 150, 'Смесители для раковины GLORY'),
    ('Смесител', 'Кухон', 120, 250, 'Кухонные выдвижные'),
    ('Смесител', 'Pull-out', 120, 250, 'Кухонные выдвижные'),
    ('Смесител', 'CURVE', 90, 180, 'Настенные смесители CURVE'),
    ('Смесител', 'настен', 90, 180, 'Настенные смесители'),
    ('Смесител', 'SIMPLE', 80, 150, 'SIMPLE & ELEGANT'),
    ('Смесител', 'FEELING', 80, 200, 'Душевые гарнитуры'),
    ('Смесител', 'скрыт', 150, 350, 'Скрытые души'),
    ('Смесител', '10\"', 150, 350, 'Скрытые души'),
    ('Смесител', '18\"', 200, 450, 'Премиальные души'),
    ('Смесител', '24\"', 250, 500, 'Премиальные души LED'),
    ('Смесител', 'компонент', 50, 150, 'Компоненты душевых'),
    ('Смесител', 'BH-98', 80, 200, 'Душевые комплекты'),
    ('Смесител', 'BH-85', 100, 200, 'Выдвижные смесители'),
    
    # JBH wall faucets
    ('Смесител', 'JBH', 70, 140, 'JBH настенные'),
    
    # 2. SHOWER SYSTEMS (already covered above)
    
    # 3. TOWEL RACKS
    ('Полотенц', 'BH-1002', 100, 180, 'Полотенцесушители 2+1'),
    ('Полотенц', 'BH-2003', 120, 200, 'Полотенцесушители 3+1'),
    ('Полотенц', 'BH-0023', 120, 200, 'Полотенцесушители 3+1'),
    ('Полотенц', 'BH-2004', 140, 250, 'Полотенцесушители 4+1'),
    ('Полотенц', 'BH-0024', 140, 250, 'Полотенцесушители 4+1'),
    ('Полотенц', 'BH-0073', 150, 280, 'Полотенцесушители латунные'),
    ('Полотенц', 'BH-8004', 150, 250, 'Односторонние'),
    ('Полотенц', 'BH-6001', 130, 220, 'Односторонние'),
    ('Полотенц', 'BH-6004', 150, 280, 'Поворотные'),
    ('Полотенц', 'BHLX', 120, 250, 'Поворотные'),
    ('Полотенц', 'BH-6005', 200, 350, 'Smart LED'),
    ('Полотенц', 'BH-6006', 200, 350, 'Smart LED'),
    
    # 4. FLOOR DRAINS
    ('Трап', 'BH-10', 30, 60, 'Линейные трапы 300-600мм'),
    ('Трап', 'BH-20', 30, 80, 'Линейные трапы 300-900мм'),
    ('Трап', 'BH-30', 40, 90, 'Линейные трапы 600-900мм'),
    ('Трап', 'BH-50', 35, 70, 'Гибкие трапы'),
    ('Трап', 'BH-60', 40, 100, 'Гибкие трапы'),
    ('Трап', 'BH-8000', 40, 80, 'Скрытые трапы квадратные'),
    ('Трап', 'BH-8001', 40, 80, 'Скрытые трапы квадратные'),
    ('Трап', 'BH-8002', 45, 90, 'Трапы под стиралку'),
    ('Трап', 'BH-8003', 50, 100, 'Трапы под стиралку'),
    ('Трап', 'BH-8004', 50, 100, 'Трапы с нажатием'),
    ('Трап', 'BH-8005', 40, 80, 'Трапы аксессуары'),
    ('Трап', 'BH-96', 40, 100, 'Скрытые двойные'),
    ('Трап', 'BH-97', 50, 120, 'Барьерные'),
    ('Трап', 'BH-98', 50, 120, 'Барьерные'),
    ('Трап', 'BH-60', 40, 100, 'Гибкие'),
    ('Трап', 'BH-602', 50, 120, 'Двойные скрытые'),
    ('Трап', 'BH-6001-', 50, 120, 'Двойные скрытые'),
    
    # 5. NICHES
    ('Ниш', 'BK-001', 60, 100, 'Ниша 300x460'),
    ('Ниш', 'BK-002', 70, 120, 'Ниша 220x720 с крючками'),
    ('Ниш', 'BK-003', 80, 140, 'Ниша 220x900 с крючками'),
    ('Ниш', 'BK-004', 60, 120, 'Ниша с бумагой'),
    ('Ниш', 'BK-005', 80, 150, 'Ниша многоярусная'),
    ('Ниш', 'BK-006', 100, 180, 'Ниша с LED'),
    ('Ниш', 'BK-007', 150, 250, 'Ниша 2208 LED'),
    ('Ниш', 'BK-008', 80, 150, 'Ниша с ведром'),
    ('Ниш', 'BK-010', 50, 90, 'Ниша навесная'),
    ('Ниш', 'BK-011', 50, 90, 'Ниша навесная'),
    
    # 6. ACCESSORIES
    ('Аксессуар', 'BH-52', 15, 35, 'Аксессуары серия 52'),
    ('Аксессуар', 'BH-53', 15, 40, 'Аксессуары серия 53'),
    ('Аксессуар', 'BH-580', 25, 50, 'Аксессуары латунь 58'),
    ('Аксессуар', 'BH-581', 25, 50, 'Аксессуары латунь 58'),
    ('Аксессуар', 'BH-46', 20, 45, 'Аксессуары чёрные 46'),
    ('Аксессуар', 'BH-006', 10, 30, 'Пистолеты'),
    ('Аксессуар', 'BH-3609', 15, 30, 'Держатели'),
    ('Аксессуар', 'BH-71424', 20, 40, 'Держатели'),
    ('Аксессуар', 'BH-70803', 20, 45, 'Корзины'),
    ('Аксессуар', 'BH-71328', 20, 45, 'Держатели'),
]

# Apply cost prices
updated = 0
c.execute("SELECT id, model, category, subcategory, name_ru FROM products WHERE is_large_format = 0")
products = c.fetchall()

for pid, model, cat, sub, name in products:
    sub = sub or ''
    name = name or ''
    cost_cny_low = None
    cost_cny_high = None
    group = ''
    
    # Try to match
    for cat_pat, sub_pat, low, high, grp in cost_map:
        if cat_pat.lower() in cat.lower() or cat_pat in name:
            if sub_pat.lower() in sub.lower() or sub_pat.lower() in model.lower():
                cost_cny_low = low
                cost_cny_high = high
                group = grp
                break
    
    if cost_cny_low is None:
        # Fallback by category
        if 'Смесител' in cat:
            cost_cny_low, cost_cny_high = 80, 200
            group = 'Смесители (среднее)'
        elif 'Полотенц' in cat:
            cost_cny_low, cost_cny_high = 130, 280
            group = 'Полотенцесушители (среднее)'
        elif 'Трап' in cat:
            cost_cny_low, cost_cny_high = 40, 100
            group = 'Трапы (среднее)'
        elif 'Ниш' in cat:
            cost_cny_low, cost_cny_high = 60, 150
            group = 'Ниши (среднее)'
        elif 'Аксессуар' in cat:
            cost_cny_low, cost_cny_high = 20, 45
            group = 'Аксессуары (среднее)'
        elif 'Умные' in cat:
            cost_cny_low, cost_cny_high = 500, 1200
            group = 'Умные унитазы'
        else:
            cost_cny_low, cost_cny_high = 50, 150
            group = 'Прочее'
    
    # Calculate costs
    avg_cny = (cost_cny_low + cost_cny_high) / 2
    cost_usd = avg_cny / 7.0  # CNY to USD
    cost_rub = cost_usd * 85  # USD to RUB (approximate)
    
    # Logistics from China to Russia (sea + customs + last mile)
    # Small items (traps, accessories): ~$2-5/kg, larger items (faucets, towel racks): ~$3-8/kg
    # Rough estimate based on product category
    if 'Трап' in cat:
        logistics_china_rub = 100  # small, light
    elif 'Аксессуар' in cat:
        logistics_china_rub = 80
    elif 'Ниш' in cat:
        logistics_china_rub = 250  # medium, 304SS heavy
    elif 'Смесител' in cat:
        logistics_china_rub = 200  # 1-3kg
    elif 'Полотенц' in cat:
        logistics_china_rub = 350  # heavy, electrical
    elif 'Душев' in cat:
        logistics_china_rub = 400  # large boxes
    else:
        logistics_china_rub = 200
    
    # Packaging
    packaging_rub = 50  # average box + filler + tape
    
    # Total cost to Russia (before marketplace commissions)
    total_cost = cost_rub + logistics_china_rub + packaging_rub
    
    # Target prices (from WB market research data)
    # We'll use the WB avg price from our research
    target_wb = (cost_usd * 85) * 3.5  # typical 3.5x markup on cost
    target_ozon = target_wb * 1.1  # Ozon prices slightly higher
    
    # Margin after WB commission (31%)
    margin_wb = target_wb * (1 - 0.31) - total_cost
    margin_wb_pct = (margin_wb / target_wb) * 100 if target_wb > 0 else 0
    
    margin_ozon = target_ozon * (1 - 0.10) - total_cost
    margin_ozon_pct = (margin_ozon / target_ozon) * 100 if target_ozon > 0 else 0
    
    # Update DB
    c.execute('''UPDATE products SET 
        cost_price_cny = ?, cost_price_usd = ?, cost_price_rub = ?,
        logistics_cn_rub = ?, packaging_rub = ?,
        total_cost_rub = ?,
        target_price_wb = ?, target_price_ozon = ?,
        margin_wb_pct = ?, margin_ozon_pct = ?
        WHERE id = ?''',
        (round(avg_cny, 1), round(cost_usd, 2), round(cost_rub),
         logistics_china_rub, packaging_rub, round(total_cost),
         round(target_wb), round(target_ozon),
         round(margin_wb_pct, 1), round(margin_ozon_pct, 1),
         pid))
    updated += 1

conn.commit()

# Show results by category
print("=== ПЕРВЫЙ РАСЧЁТ ЮНИТ-ЭКОНОМИКИ BACHLI ===")
print()
print(f"{'ГРУППА':48s} | {'CEBECTOI\M':>9s} | {'ЛОГИСТ':>7s} | {'УПАК':>5s} | {'ИТОГО':>7s} | {'ЦЕНА WB':>8s} | {'МАРЖА WB':>8s} | {'МАРЖА OZON':>9s}")
print('-'*110)

c.execute('''
    SELECT 
        CASE 
            WHEN category LIKE '%Смесител%' AND subcategory LIKE '%GLORY%' THEN '1.1 Смесители GLORY'
            WHEN category LIKE '%Смесител%' AND subcategory LIKE '%Pull%' THEN '1.2 Кухонные выдвижные'
            WHEN category LIKE '%Смесител%' AND subcategory LIKE '%CURVE%' THEN '1.3 Настенные CURVE'
            WHEN category LIKE '%Смесител%' AND (subcategory LIKE '%Скр%' OR subcategory LIKE '%Conceal%' OR subcategory LIKE '%FEELING%' OR subcategory LIKE '%10\"%' OR subcategory LIKE '%18\"%' OR subcategory LIKE '%24\"%') THEN '1.4 Душевые системы'
            WHEN category LIKE '%Смесител%' THEN '1.5 Смесители прочие'
            WHEN category LIKE '%Полотенц%' THEN '2. Полотенцесушители'
            WHEN category LIKE '%Трап%' AND subcategory LIKE '%Скрыт%' THEN '3.0 Трапы скрытые'
            WHEN category LIKE '%Трап%' AND subcategory LIKE '%линейн%' THEN '3.1 Трапы линейные'
            WHEN category LIKE '%Трап%' THEN '3.2 Трапы прочие'
            WHEN category LIKE '%Ниш%' THEN '4. Ниши/полки'
            WHEN category LIKE '%Аксесс%' THEN '5. Аксессуары'
            ELSE 'Другое'
        END as grp,
        count(*) as cnt,
        round(avg(cost_price_rub),0) as cost,
        round(avg(logistics_cn_rub),0) as log,
        round(avg(packaging_rub),0) as pack,
        round(avg(total_cost_rub),0) as tots,
        round(avg(target_price_wb),0) as twb,
        round(avg(margin_wb_pct),1) as mwb,
        round(avg(margin_ozon_pct),1) as moz
    FROM products WHERE is_large_format = 0
    GROUP BY grp ORDER BY mwb DESC
''')

for g, cnt, cost, log, pack, tots, twb, mwb, moz in c.fetchall():
    if g is None: continue
    print(f"  {g:46s} | {cost:>7.0f} | {log:>5.0f} | {pack:>3.0f} | {tots:>5.0f} | {twb:>6.0f} | {mwb:>6.1f}% | {moz:>7.1f}%")

print()
print("УСЛОВИЯ РАСЧЁТА:")
print("  - Курс: 1 USD = 85 RUB")
print("  - Логистика Китай→РФ: оценка по весу/габаритам")
print("  - Целевая цена: ~3.5x от себестоимости (рыночная наценка)")
print("  - WB комиссия: 31%, Ozon комиссия: 5-10%")
print()
print("⚠️ Цены себестоимости — ОРИЕНТИРОВОЧНЫЕ на основе аналогов.")
print("Точные данные только от поставщика.")

conn.close()
