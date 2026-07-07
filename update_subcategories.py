import json, sqlite3

# Load subcategory data
with open('/opt/data/bachli_subcategories.json', 'r', encoding='utf-8') as f:
    subcats = json.load(f)

conn = sqlite3.connect('/opt/data/bachli_products.db')
cursor = conn.cursor()

# Add subcategory column
cursor.execute("PRAGMA table_info(products)")
cols = [col[1] for col in cursor.fetchall()]
if 'subcategory' not in cols:
    cursor.execute("ALTER TABLE products ADD COLUMN subcategory TEXT")
if 'is_large_format' not in cols:
    cursor.execute("ALTER TABLE products ADD COLUMN is_large_format INTEGER DEFAULT 0")
conn.commit()

# Mark large format items (smart toilets)
for cat_name, cat_data in subcats.items():
    if cat_data.get('is_large_format'):
        for sub in cat_data['subcategories']:
            for model in sub['models']:
                cursor.execute("UPDATE products SET is_large_format = 1 WHERE model = ?", (model,))

# Map model to subcategory name
model_to_subcat = {}
model_to_marked_large = set()
for cat_name, cat_data in subcats.items():
    for sub in cat_data['subcategories']:
        for model in sub['models']:
            model_to_subcat[model] = sub['name']
    if cat_data.get('is_large_format'):
        for sub in cat_data['subcategories']:
            for model in sub['models']:
                model_to_marked_large.add(model)

# Update subcategories in DB
updated = 0
for model, subcat in model_to_subcat.items():
    cursor.execute("UPDATE products SET subcategory = ? WHERE model = ?", (subcat, model))
    updated += cursor.rowcount

conn.commit()

# Stats
print("=== БАЗА ДАННЫХ С ДЕТАЛЬНОЙ КАТЕГОРИЗАЦИЕЙ ===")
print()

cursor.execute('''
    SELECT category, subcategory, count(*) as cnt
    FROM products 
    WHERE is_large_format = 0
    GROUP BY category, subcategory 
    ORDER BY category, cnt DESC
''')

current_cat = ''
for cat, subcat, cnt in cursor.fetchall():
    if cat != current_cat:
        short = cat.split('(')[0].strip()
        print(f"\n{short}:")
        current_cat = cat
    print(f"  ├─ {subcat[:55]:55s} | {cnt:2d} шт")

large = cursor.execute("SELECT count(*) FROM products WHERE is_large_format = 1").fetchone()[0]
total = cursor.execute("SELECT count(*) FROM products").fetchone()[0]

print(f"\n{'='*50}")
print(f"Крупногабарит (исключены): {large} шт (умные унитазы)")
print(f"К анализу: {total - large} шт")
print(f"Всего в БД: {total} шт")

conn.close()
