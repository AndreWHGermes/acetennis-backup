import sqlite3, re

conn = sqlite3.connect('/opt/data/bachli_products.db')
cursor = conn.cursor()

# Add columns if missing
cursor.execute("PRAGMA table_info(products)")
cols = [col[1] for col in cursor.fetchall()]
if 'commission_pct_wb' not in cols:
    cursor.execute("ALTER TABLE products ADD COLUMN commission_pct_wb REAL DEFAULT 31.0")
if 'commission_pct_ozon' not in cols:
    cursor.execute("ALTER TABLE products ADD COLUMN commission_pct_ozon REAL DEFAULT 0")
conn.commit()

# WB commissions based on confirmed API data
# Most plumbing is in "Сантехника" parent category = 31% FBO
# Accessories vary

def get_wb_commission(category, model, name_ru):
    """Determine WB commission based on product category and details"""
    
    # Sanitary/plumbing main categories - all 31%
    if any(cat in category for cat in ['Смесители', 'Душевые', 'души', 'Полотенцесушители', 
                                        'Трапы', 'Ниши', 'Ниши']):
        return 31.0
    
    # Smart toilets
    if 'Унитазы' in category:
        return 31.0
    
    # Accessories - varies by type
    if 'Аксессуары' in category:
        name = (name_ru or '').lower()
        mdl = model.lower()
        
        # Spray guns - "Пистолеты душевые"
        if 'пистолет' in name or 'spray' in name:
            return 31.0
        
        # Hooks
        if 'крючк' in name or 'hook' in name:
            return 25.0
        
        # Towel holders/racks
        if 'вешалк' in name or 'держател' in name or 'holder' in name:
            if 'полотен' in name:
                return 31.0
            if 'туалет' in name or 'бумаг' in name:
                return 33.0
            return 33.0
        
        # Soap dishes
        if 'мыльн' in name or 'soap' in name or 'дозатор' in name:
            return 28.0
        
        # Tumblers/cups
        if 'стакан' in name or 'cup' in name or 'tumbler' in name:
            return 33.0
        
        # Toilet brushes
        if 'ерш' in name or 'brush' in name or 'туалет' in name:
            return 33.0
        
        # Shelves
        if 'полк' in name or 'shelf' in name or 'корзин' in name:
            return 31.0
        
        # Tissue holders  
        if 'tissue' in name or 'paper' in name:
            return 33.0
        
        # Brass series (58 series) - luxury accessories
        if '580' in mdl or 'латунь' in name or 'brass' in name:
            return 31.0
        
        # 46 series (black matte)
        if '460' in mdl or 'black' in name:
            return 31.0
        
        # Default for bathroom accessories
        return 31.0
    
    return 31.0

# Update all products
cursor.execute("SELECT id, model, category, name_ru FROM products")
products = cursor.fetchall()

updated = 0
for pid, model, category, name_ru in products:
    wb_comm = get_wb_commission(category, model, name_ru)
    cursor.execute("UPDATE products SET commission_pct_wb = ? WHERE id = ?", (wb_comm, pid))
    updated += 1

# Set Ozon commissions (standard rates - need scout verification)
# Ozon commissions for similar categories:
# Plumbing fixtures: ~5-10% + logistics
# Let's set default Ozon commissions based on known Ozon tariffs
ozon_defaults = {
    'Смесители': 8.0,
    'Душевые': 8.0,
    'Полотенцесушители': 10.0,
    'Трапы': 10.0,
    'Ниши': 10.0,
    'Унитазы': 8.0,
    'Аксессуары': 5.0,
}

for cat_pattern, ozon_comm in ozon_defaults.items():
    cursor.execute("UPDATE products SET commission_pct_ozon = ? WHERE category LIKE ?", 
                   (ozon_comm, f'%{cat_pattern}%'))

conn.commit()

# Show results
print("=== ОБНОВЛЕНИЕ КОМИССИЙ ===")
print()
cursor.execute('''
    SELECT category, 
           count(*) as cnt, 
           round(avg(commission_pct_wb), 1) as avg_wb, 
           round(avg(commission_pct_ozon), 1) as avg_ozon 
    FROM products 
    GROUP BY category 
    ORDER BY cnt DESC
''')

for cat, cnt, avg_wb, avg_ozon in cursor.fetchall():
    print(f"  {cat[:55]:55s} | {cnt:3d} шт | WB: {avg_wb:4.0f}% | Ozon: ~{avg_ozon:3.0f}%")

# Show details for accessories
print("\n=== WB КОМИССИИ ПО ТИПАМ АКСЕССУАРОВ ===")
cursor.execute('''
    SELECT model, category, name_ru, commission_pct_wb as wb
    FROM products 
    WHERE category LIKE '%Аксессуары%'
    ORDER BY wb, model
''')
for model, cat, name, wb in cursor.fetchall():
    print(f"  {model:20s} | {wb:.0f}% | {name[:50]}")

conn.close()
print("\nDone!")
