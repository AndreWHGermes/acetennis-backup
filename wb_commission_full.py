import urllib.request, json

with open('/opt/data/bormostats/.env') as f:
    content = f.read()

idx = content.find('WB_STATISTICS_API_KEY=')
token = ''
if idx >= 0:
    end_idx = content.find('\n', idx)
    token = content[idx+len('WB_STATISTICS_API_KEY='):end_idx if end_idx > idx else None].strip()

headers = {"Authorization": f"Bearer {token}"}

# Get full commission report
req = urllib.request.Request(
    "https://common-api.wildberries.ru/api/v1/tariffs/commission",
    headers=headers
)

with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())

report = data.get('report', [])
print(f"Total commission records: {len(report)}")
print()

# Filter for BACHLI-relevant categories
# Keywords to search in subject names
plumbing_kw = ['сантехник', 'смесител', 'душ', 'кран', 'трап', 'слив', 
               'полотенц', 'ниш', 'унитаз', 'биде', 'сифон', 'аксессуар',
               'ванн', 'раковин', 'гигиен', 'ерш', 'мыльн', 'стакан',
               'вешалк', 'держател', 'крючк', 'полк', 'шланг', 'штан',
               'колонк', 'набор', 'лейк', 'пистолет', 'термостат',
               'арматур', 'вентил', 'фитинг', 'труб']

bathroom_cats = []
for item in report:
    name = item.get('subjectName', '').lower()
    parent = item.get('parentName', '').lower()
    full_name = name + ' ' + parent
    for kw in plumbing_kw:
        if kw in full_name:
            bathroom_cats.append(item)
            break

# Sort by commission
bathroom_cats.sort(key=lambda x: x.get('kgvpMarketplace', 0))

print(f"=== WB COMMISSION RATES - BATHROOM CATEGORIES ===")
print(f"{'ID':>6s} | {'SUBJECT NAME':45s} | {'FBO %':>6s} | {'FBS %':>6s} | {'PARENT'}")
print("-"*90)
for item in bathroom_cats:
    sid = item.get('subjectID', 0)
    name = item.get('subjectName', '')
    fbo = item.get('kgvpMarketplace', 0)
    fbs = item.get('kgvpSupplier', 0)
    parent = item.get('parentName', '')
    print(f"  {sid:4d} | {name:45s} | {fbo:5.1f}% | {fbs:5.1f}% | {parent}")

# Also show the parent category groupings
print(f"\n=== GROUPED BY COMMISSION RANGE ===")
from collections import defaultdict
by_commission = defaultdict(list)
for item in bathroom_cats:
    by_commission[item.get('kgvpMarketplace', 0)].append(item.get('subjectName', ''))

for comm in sorted(by_commission.keys()):
    names = by_commission[comm]
    print(f"\n  {comm:.0f}% commission ({len(names)} subjects):")
    for n in names:
        print(f"    - {n}")
