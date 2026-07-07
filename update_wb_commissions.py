import urllib.request, json, sqlite3, sys

with open('/opt/data/bormostats/.env') as f:
    content = f.read()

# Find the token without using backtick in string
lines = content.split('\n')
token = ''
for line in lines:
    line = line.strip()
    if line.startswith('WB_STATISTICS_API_KEY'):
        # Extract value after first '=' sign
        eq = line.find('=')
        if eq >= 0:
            token = line[eq+1:].strip()
            break

if not token:
    print("ERROR: WB_STATISTICS_API_KEY not found")
    sys.exit(1)

print(f"Token: {token[:15]}...{token[-10:]}")

headers = {"Authorization": f"Bearer {token}"}

req = urllib.request.Request(
    "https://common-api.wildberries.ru/api/v1/tariffs/commission",
    headers=headers
)

with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())

report = data.get('report', [])

# Build commission lookup
wb_commissions = {}
for item in report:
    name = item.get('subjectName', '')
    if name:
        wb_commissions[name] = item.get('kgvpMarketplace', 0)

print(f"Loaded {len(wb_commissions)} WB commission categories")

# Key categories for BACHLI
key_categories = [
    'Смесители', 'Системы и гарнитуры душевые', 'Лейки для душа',
    'Шланги для душа', 'Крепления для смесителей', 'Ручки для смесителей',
    'Картриджи для смесителей', 'Диверторы', 'Изливы для смесителей',
    'Насадки на кран', 'Держатели и штанги для душа', 'Фильтры для душа',
    'Биде', 'Кабины душевые', 'Поддоны для душа', 'Ограждения душевые',
    'Полотенцесушители', 'Комплектующие к полотенцесушителям',
    'Трапы для душа', 'Сифоны', 'Арматура сливная', 'Донные клапаны',
    'Шланги для душа', 'Фитинги', 'Полки для ванной', 'Экраны под ванну',
    'Мыльницы', 'Ершики для унитаза', 'Держатели для туалетной бумаги',
    'Стаканы для зубных щеток', 'Дозаторы для ванной', 'Крючки настенные',
    'Вешалки настенные', 'Карнизы для ванной', 'Наборы аксессуаров для ванн',
    'Держатели для ванной', 'Сиденья для унитаза', 'Полотенца банные',
    'Унитазы', 'Краны шаровые', 'Вентили', 'Люки ревизионные',
    'Сантехника', 'Контейнеры для ванной комнаты',
]

print("\nWB COMMISSION BY CATEGORY:")
for cat in key_categories:
    comm = wb_commissions.get(cat, 'N/A')
    print(f"  {cat:40s} : {comm}")

# Update database
conn = sqlite3.connect('/opt/data/bachli_products.db')
cursor = conn.cursor()

# Add commission columns
cursor.execute("PRAGMA table_info(products)")
cols = [col[1] for col in cursor.fetchall()]
if 'commission_pct_wb' not in cols:
    cursor.execute("ALTER TABLE products ADD COLUMN commission_pct_wb REAL DEFAULT 31.0")
if 'commission_pct_ozon' not in cols:
    cursor.execute("ALTER TABLE products ADD COLUMN commission_pct_ozon REAL DEFAULT 0")
conn.commit()

# Category to WB commission mapping
cat_comm_map = {
    'Смесители': 31.0,
    'Душевые': 31.0,
    'Полотенцесушители': 31.0,
    'Трапы': 31.0,
    'Ниши': 31.0,
    'Унитазы': 31.0,
    'Аксессуары': 31.0,  # default, will be refined
}

# More specific for accessories
accessory_subtypes = {
    'мыльниц': 28.0,
    'ерш': 33.0,
    'туалетной бумаги': 33.0,
    'стакан': 33.0,
    'дозатор': 33.0,
    'полотенц': 33.0,  # for towel holders/racks
    'Вешалк': 30.0,
    'Крючк': 25.0,  # hooks are 25%
    'карниз': 33.0,
}

cursor.execute("SELECT id, model, category, name_ru FROM products")
products = cursor.fetchall()

updated = 0
for pid, model, category, name_ru in products:
    wb_comm = 31.0  # default for plumbing
    
    if 'Смесители' in category or 'Душевые' in category or 'души' in category:
        wb_comm = 31.0
    elif 'Полотенцесушители' in category:
        wb_comm = 31.0
    elif 'Трапы' in category:
        wb_comm = 31.0
    elif 'Ниши' in category:
        wb_comm = 31.0
    elif 'Унитазы' in category:
        wb_comm = 31.0
    elif 'Аксессуары' in category:
        # Check subtype
        name_lower = (name_ru or '').lower()
        model_lower = model.lower()
        for subtype, comm in accessory_subtypes.items():
            if subtype.lower() in name_lower or subtype.lower() in model_lower:
                wb_comm = comm
                break
    
    cursor.execute("UPDATE products SET commission_pct_wb = ? WHERE id = ?", (wb_comm, pid))
    updated += 1

conn.commit()

print(f"\nUpdated {updated} products")
cursor.execute('SELECT category, count(*), round(avg(commission_pct_wb), 1) FROM products GROUP BY category ORDER BY category')
for cat, cnt, avg_wb in cursor.fetchall():
    print(f"  {cat[:50]:50s} | {cnt:3d} шт | WB: ~{avg_wb:.0f}%")

conn.close()
