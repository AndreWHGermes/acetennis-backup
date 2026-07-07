import urllib.request, json, re
from collections import defaultdict

# Load existing products from the database
import sqlite3
conn = sqlite3.connect('/opt/data/bachli_products.db')
cursor = conn.cursor()
cursor.execute('SELECT category, model, name_ru, name_cn FROM products ORDER BY category')
rows = cursor.fetchall()
conn.close()

# Organize by category
cats = defaultdict(list)
for cat, model, name_ru, name_cn in rows:
    cats[cat].append({'model': model, 'name_ru': name_ru, 'name_cn': name_cn})

print("=== BACHLI: ФИНАЛЬНАЯ КАТЕГОРИЗАЦИЯ (319 моделей) ===\n")

for cat, items in cats.items():
    short_cat = cat.split('(')[0].strip()
    print(f"{'#'*60}")
    print(f"## {cat}")
    print(f"   Всего: {len(items)} моделей")
    print()
    
    # Group by product name pattern
    type_groups = defaultdict(list)
    for item in items:
        # Classify by model prefix and name
        name = item['name_ru'] or item['name_cn'] or ''
        model = item['model']
        
        if 'Смесители' in cat:
            if 'Кухонный' in name:
                type_groups['Кухонные смесители (Kitchen Faucets)'].append(model)
            elif 'Настенный' in name:
                type_groups['Настенные смесители (Wall-mounted)'].append(model)
            elif 'Simple' in name:
                type_groups['Simple & Elegant серия'].append(model)
            elif 'Basin' in name or 'раковины' in name:
                type_groups['Смесители для раковины (Basin Faucets)'].append(model)
            elif 'Душевая лейка' in name or 'Shower Head' in name:
                type_groups['Душевые лейки (Shower Heads)'].append(model)
            elif 'Душевая система' in name:
                type_groups['Душевые системы (Shower Systems)'].append(model)
            elif 'Pull-out' in name or 'выдвиж' in name:
                type_groups['Кухонные выдвижные (Pull-out)'].append(model)
            elif 'Ceiling' in name or 'потолоч' in name:
                type_groups['Потолочные души (Ceiling Showers)'].append(model)
            elif 'BH-04' in model:
                type_groups['Смесители BH-04 (Basin)'].append(model)
            elif 'BH-05' in model:
                type_groups['Душевые системы BH-05'].append(model)
            elif 'BH-08' in model:
                type_groups['Душевые системы BH-08'].append(model)
            elif 'BH-09' in model:
                type_groups['Душевые комплекты BH-09'].append(model)
            elif 'BH-94' in model:
                type_groups['Смесители BH-94 (Wall)'].append(model)
            elif 'BH-95' in model:
                type_groups['Смесители BH-95'].append(model)
            elif 'BH-85' in model:
                type_groups['Выдвижные смесители BH-85'].append(model)
            elif 'BH-98' in model:
                type_groups['Душевые комплекты BH-98'].append(model)
            elif 'JBH' in model:
                type_groups['Настенные смесители JBH'].append(model)
            else:
                type_groups['Прочие смесители'].append(model)
        
        elif 'Трапы' in cat:
            if '300мм' in name or 'BH-10' in model:
                type_groups['Линейные трапы 300мм'].append(model)
            elif '600мм' in name or 'BH-20' in model:
                type_groups['Линейные трапы 300-600мм'].append(model)
            elif '900мм' in name or 'BH-30' in model:
                type_groups['Линейные трапы 600-900мм'].append(model)
            elif 'Гибкий' in name or 'Flexible' in name or 'BH-50' in model:
                type_groups['Гибкие линейные трапы'].append(model)
            elif 'Скрытый' in name or 'Invisible' in name or 'BH-96' in model:
                type_groups['Скрытые трапы'].append(model)
            elif 'Безбарьер' in name or 'Barrier' in name or 'BH-97' in model or 'BH-98' in model or 'BH-60' in model:
                type_groups['Безбарьерные трапы'].append(model)
            elif 'Square' in name or 'BH-800' in model or 'BH-8000' in model or 'BH-8001' in model or 'BH-8002' in model or 'BH-8003' in model or 'BH-8004' in model or 'BH-8005' in model:
                type_groups['Квадратные трапы (100x100мм)'].append(model)
            else:
                type_groups['Трапы прочие'].append(model)
        
        elif 'Полотенцесушители' in cat:
            if 'BHLX' in model:
                type_groups['Поворотные (Rotating)'].append(model)
            elif 'BH-6004' in model:
                type_groups['Поворотные (Rotating)'].append(model)
            elif 'BH-6005' in model or 'BH-6006' in model:
                type_groups['Крупные (500-630мм)'].append(model)
            elif 'BH-6001' in model:
                type_groups['Односторонние (Single-sided)'].append(model)
            elif '2+1' in name or 'BH-1002' in model:
                type_groups['Полотенцесушители 2+1'].append(model)
            elif '3+1' in name or 'BH-0073' in model:
                type_groups['Полотенцесушители 3+1'].append(model)
            elif '4+1' in name or 'BH-2004' in model or 'BH-0024' in model or 'BH-2003' in model or 'BH-0023' in model:
                type_groups['Полотенцесушители 4+1'].append(model)
            elif 'Односторон' in name or 'Single' in name:
                type_groups['Односторонние'].append(model)
            else:
                type_groups['Полотенцесушители прочие'].append(model)
        
        elif 'Ниши' in cat:
            if 'LED' in model or 'LED' in name:
                type_groups['Ниши с LED подсветкой'].append(model)
            elif 'BK-008' in model:
                type_groups['Ниши 600x230мм (BK-008)'].append(model)
            elif 'BK-006' in model:
                type_groups['Ниши 1210x296мм (BK-006)'].append(model)
            elif 'BK-007' in model:
                type_groups['Ниши 2208x250мм (BK-007) многоуровневые'].append(model)
            elif 'BK-001' in model:
                type_groups['Ниши 300x460мм (BK-001)'].append(model)
            elif 'BK-002' in model:
                type_groups['Ниши 220x720мм (BK-002)'].append(model)
            elif 'BK-003' in model:
                type_groups['Ниши 220x900мм (BK-003)'].append(model)
            elif 'BK-004' in model:
                type_groups['Ниши 170x600мм с бумагодержателем (BK-004)'].append(model)
            elif 'BK-005' in model:
                type_groups['Ниши (BK-005)'].append(model)
            elif 'BK-010' in model or 'BK-011' in model:
                type_groups['Наружные ниши 600x100мм (навесные)'].append(model)
            else:
                type_groups['Ниши прочие'].append(model)
        
        elif 'Аксессуары' in cat:
            if '52' in model[:6]:
                type_groups['Серия 52 (Pendant 52)'].append(model)
            elif '53' in model[:6] and '5309S' not in model:
                type_groups['Серия 53 (Pendant 53)'].append(model)
            elif '58' in model[:6]:
                type_groups['Серия 58 (Pendant 58, латунь)'].append(model)
            elif '46' in model[:6]:
                type_groups['Серия 46 (чёрный матовый)'].append(model)
            elif '36' in model[:6] or '71' in model[:6]:
                type_groups['Держатели/полки'].append(model)
            elif 'BH-006' in model:
                type_groups['Пистолеты душевые (Spray Guns)'].append(model)
            else:
                type_groups['Аксессуары прочие'].append(model)
        
        elif 'Умные унитазы' in cat:
            type_groups['Умные унитазы (Smart Toilets)'].append(model)
    
    # Print subcategories
    for subcat, models in sorted(type_groups.items()):
        print(f"  📌 {subcat}: {len(models)} моделей")
        # Show first 3 model examples
        examples = models[:3]
        print(f"     Примеры: {', '.join(examples)}")
        if len(models) > 3:
            print(f"     ... и ещё {len(models)-3}")
    print()

# Summary
print("\n=== ИТОГО ===")
total = sum(len(items) for items in cats.values())
print(f"Всего моделей: {total}")

# Note on large items
print("\n=== КРУПНОГАБАРИТ (исключены) ===")
print("В каталогах BACHLI нет ванн, раковин, душевых кабин.")
print("Умные унитазы (3 шт) — исключаем как крупногабарит:")
print("  TBH-765, TBH-761ZD, TBH-572ZD")
print()
print("После исключения унитазов: 319 - 3 = 316 моделей к анализу")
