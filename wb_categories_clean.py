import urllib.request, json, re

with open('/opt/data/bormostats/.env') as f:
    env = f.read()

m = re.search(r'WB_STATISTICS_API_KEY=(.*)', env)
token = m.group(1).strip() if m else ''
print(f"Token: {token[:15]}...{token[-10:]}")

if not token:
    print("NO TOKEN FOUND")
    exit(1)

headers = {"Authorization": f"Bearer {token}"}
req = urllib.request.Request(
    "https://content-api.wildberries.ru/content/v2/object/all?limit=1000",
    headers=headers
)

with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())

items = data.get('data', [])

# Find specific BACHLI-relevant categories
target_terms = {
    'смеситель': 'Смесители',
    'кран': 'Краны ванна/кухня',
    'душ': 'Душевые системы',
    'трап': 'Трапы для душа',
    'полотенцесушител': 'Электрополотенцесушители',
    'ниш': 'Ниши для ванной',
    'держател': 'Держатели',
    'крючк': 'Крючки для ванной',
    'аксессуар для ванной': 'Аксессуары для ванной',
    'ерш': 'Ёршики',
    'мыльн': 'Мыльницы',
    'стакан': 'Стаканы',
    'вешалк': 'Вешалки',
    'полк': 'Полки для ванной',
    'унитаз': 'Унитазы/биде',
    'биде': 'Биде',
    'сифон': 'Сифоны',
    'шланг для душ': 'Шланги для душа',
    'стойк для душ': 'Стойки для душа',
    'лейка': 'Лейки для душа',
    'термостат': 'Термостаты',
    'пистолет': 'Душевые пистолеты',
}

print("=== WB CATEGORIES RELEVANT TO BACHLI ===")
print(f"{'ID':>6s} | {'SUBJECT NAME':55s} | {'PARENT':>6s} | MAPPING")
print("-" * 100)

for item in items:
    name = item.get('subjectName', '')
    name_lower = name.lower()
    for term, mapping in target_terms.items():
        if term in name_lower:
            print(f"  {item['subjectID']:4d} | {name:55s} | {item['parentID']:6d} | -> {mapping}")
            break

# Also count by mapping
from collections import Counter
mapping_counts = Counter()
for item in items:
    name = item.get('subjectName', '').lower()
    for term, mapping in target_terms.items():
        if term in name:
            mapping_counts[mapping] += 1
            break

print(f"\n=== SUMMARY BY MAPPING ===")
for m, c in mapping_counts.most_common():
    print(f"  {m:35s}: {c} subjects")
