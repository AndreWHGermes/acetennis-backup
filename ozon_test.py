import urllib.request, json, re

with open('/opt/data/bormostats/.env') as f:
    content = f.read()

cid = re.search(r'OZON_ACCOUNT_1_CLIENT_ID=(\d+)', content)
key = re.search(r'OZON_ACCOUNT_1_API_KEY=([^\s]+)', content)

if cid and key:
    client_id = cid.group(1)
    api_key = key.group(1).strip()
    headers = {
        "Client-Id": client_id,
        "Api-Key": api_key,
        "Content-Type": "application/json"
    }
    
    # Try Ozon category tree
    endpoints = [
        ("/v2/category/tree", {"language": "RU"}),
        ("/v3/category/tree", {"language": "RU"}),
        ("/v1/category/tree", {"language": "RU"}),
    ]
    
    for endpoint, body in endpoints:
        try:
            url = f"https://api-seller.ozon.ru{endpoint}"
            req = urllib.request.Request(
                url, data=json.dumps(body).encode(), headers=headers
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
                print(f"  {endpoint}: {str(data)[:200]}")
        except Exception as e:
            print(f"  {endpoint}: {e}")
    
    # Try getting our products
    print("\n=== Our Ozon products ===")
    try:
        req = urllib.request.Request(
            "https://api-seller.ozon.ru/v3/product/list",
            data=json.dumps({"filter": {"visibility": "ALL"}, "limit": 5}).encode(),
            headers=headers
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            items = data.get('result', {}).get('items', [])
            print(f"Found {len(items)} products")
            for item in items:
                name = item.get('name', '')
                oid = item.get('offer_id', '')
                pid = item.get('product_id', 0)
                cat_id = item.get('category_id', 0)
                print(f"  offer={oid} | id={pid} | cat={cat_id} | {name[:60]}")
    except Exception as e:
        print(f"Error: {e}")
else:
    print(f"Credentials not found. cid={cid}, key={key}")
