import urllib.request, json, sys

with open('/opt/data/bormostats/.env') as f:
    content = f.read()

# Find token - the line starts with WB_STATISTICS_API_KEY=
idx = content.find('WB_STATISTICS_API_KEY=')
if idx < 0:
    print("ERROR: WB_STATISTICS_API_KEY not found")
    sys.exit(1)

# Extract value after = sign
start = idx + len('WB_STATISTICS_API_KEY=')
end = content.find('\n', start)
token = content[start:end].strip()
print(f"Token found: {token[:15]}...{token[-10:]}")

headers = {"Authorization": f"Bearer {token}"}

req = urllib.request.Request(
    "https://common-api.wildberries.ru/api/v1/tariffs/commission",
    headers=headers
)

with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())

report = data.get('report', [])

# BACHLI-relevant subject names
target_subjects = [
    'Смесители', 'Душевые', 'Полотенцесушители', 'Трапы для душа',
    'Лейки для душа', 'Шланги для душа', 'Сифоны', 'Изливы',
    'Арматура сливная', 'Полки для ванной', 'Держатели для ванной',
    'Крючки', 'Мыльницы', 'Стаканы', 'Ершики для унитаза',
    'Вешалки настенные', 'Биде', 'Насадки на кран', 'Фильтры для душа',
    'Полотенца банные', 'Аксессуары', 'Ниши', 'Карнизы для ванной',
    'Комплектующие к полотенцесушителям', 'Дозаторы для ванной',
    'Держатели', 'Очистители', 'Сиденья для унитаза', 'Унитазы',
    'Раковины', 'Кабины душевые', 'Поддоны для душа',
    'Системы и гарнитуры душевые', 'Крепления для смесителей',
    'Ручки для смесителей', 'Картриджи для смесителей',
    'Термостаты', 'Диверторы', 'Донные клапаны', 'Краны шаровые',
    'Вентили', 'Переходники', 'Фитинги', 'Штанги',
    'Держатели и штанги для душа', 'Полотенца', 'Коврики для ванной',
    'Шторки для ванной', 'Поручни для ванной', 'Контейнеры для ванной',
    'Гигиенические', 'Наборы аксессуаров для ванн',
    'Крючки настенные', 'Сантехника', 'Краны',
]

print("=== WB COMMISSION: TARGET BACHLI CATEGORIES ===")
print(f"{'SUBJECT NAME':50s} | FBO% | FBS% | PARENT")
print('-'*85)

found_cats = {}
for item in report:
    name = item.get('subjectName', '')
    parent = item.get('parentName', '')
    for target in target_subjects:
        if target.lower() in name.lower():
            sid = item.get('subjectID')
            if sid not in found_cats:
                found_cats[sid] = item
                fbo = item.get('kgvpMarketplace', 0)
                fbs = item.get('kgvpSupplier', 0)
                print(f"  {name:48s} | {fbo:4.1f} | {fbs:4.1f} | {parent}")
            break

print(f"\nTotal: {len(found_cats)} categories")

# Group by commission
from collections import defaultdict
by_comm = defaultdict(list)
for item in found_cats.values():
    by_comm[item['kgvpMarketplace']].append(item['subjectName'])

print("\n=== BY FBO COMMISSION ===")
for comm in sorted(by_comm.keys()):
    names = by_comm[comm]
    print(f"\n  {comm:.0f}% ({len(names)} categories):")
    for n in sorted(names):
        print(f"    - {n}")
