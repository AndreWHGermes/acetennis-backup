import urllib.request, json, re

with open('/opt/data/bormostats/.env') as f:
    content = f.read()

# Extract token without raw string issues
idx = content.find('WB_STATISTICS_API_KEY=')
token = ''
if idx >= 0:
    end_idx = content.find('\n', idx)
    if end_idx > idx:
        token = content[idx+len('WB_STATISTICS_API_KEY='):end_idx].strip()
    else:
        token = content[idx+len('WB_STATISTICS_API_KEY='):].strip()

print(f"Token found: {token[:15]}...{token[-10:]}")
headers = {"Authorization": f"Bearer {token}"}

# Try various WB API endpoints for commission info
urls = [
    "https://content-api.wildberries.ru/content/v2/object/all?limit=1000",
    "https://common-api.wildberries.ru/api/v1/tariffs/commission",
]

for url in urls:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read())
            print(f"\nURL: {url[:70]}")
            print(f"Response keys: {list(body.keys()) if isinstance(body, dict) else type(body).__name__}")
            if isinstance(body, dict):
                print(f"Sample: {str(body)[:400]}")
            elif isinstance(body, list):
                print(f"Count: {len(body)}")
                if body:
                    print(f"First: {str(body[0])[:200]}")
    except Exception as e:
        print(f"\n{url[:70]} -> {e}")
