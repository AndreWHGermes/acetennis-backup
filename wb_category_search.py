import subprocess, json, re

# Read token from .env
with open('/opt/data/bormostats/.env') as f:
    env = f.read()

# Extract token - the env has WB_STATISTICS_API_KEY=eyJ...
token_match = re.search(r'WB_STATISTICS_API_KEY=(\S+)', env)
token = token_match.group(1) if token_match else ''
print(f"Token: {token[:15]}...{token[-10:] if token else 'NOT FOUND'}")

if not token:
    print("ERROR: No token found")
    exit(1)

# Get categories from WB Content API
import urllib.request
headers = {"Authorization": f"Bearer {token}"}
req = urllib.request.Request(
    "https://content-api.wildberries.ru/content/v2/object/all?limit=1000",
    headers=headers
)

with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())

items = data.get('data', [])
print(f"Total subjects returned: {len(items)}")

# Search for BACHLI-relevant categories
search_terms = ['смесител', 'кран', 'душ', 'трап', 'слив', 'полотенц',
                'ниш', 'полк', 'аксессуар', 'держател', 'крючк',
                'унитаз', 'биде', 'сифон', 'сантех', 'гигиен',
                'вешалк', 'штан', 'полк', 'мыльн', 'стакан',
                'ерш', 'щетк', 'корзин', 'набор', 'комплект',
                'пистолет', 'шланг', 'подводк', 'угол', 'переход',
                'манжет', 'проклад', 'излив', 'гусак', 'лейк',
                'розетк', 'ручк', 'стойк', 'термостат']

seen = set()
for item in items:
    name = item.get('subjectName', '').lower()
    for term in search_terms:
        if term in name and name not in seen:
            seen.add(name)
            print(f"  ID={item['subjectID']:6d} | {item['subjectName']:50s} | parent={item['parentID']}")
            break

print(f"\nTotal matching: {len(seen)}")

# Show parent category names
parent_ids = set()
for item in items:
    name = item.get('subjectName', '').lower()
    if any(term in name for term in search_terms):
        parent_ids.add(item['parentID'])

parent_names = {item['subjectID']: item['subjectName'] for item in items}
print(f"\nParent categories in chain:")
for pid in sorted(parent_ids):
    if pid in parent_names:
        print(f"  parent={pid:6d} | {parent_names[pid]}")
