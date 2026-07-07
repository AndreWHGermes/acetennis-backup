import urllib.request, json, re

with open('/opt/data/bormostats/.env') as f:
    env = f.read()

cid = re.search(r'OZON_ACCOUNT_1_CLIENT_ID=(\d+)', env)
key = re.search(r'OZON_ACCOUNT_1_API_KEY=([^\s]+)', env)

if cid and key:
    client_id = cid.group(1)
    api_key = key.group(1).strip()
    print(f"Ozon: Client-ID={client_id}, Key={api_key[:10]}...")
    
    headers = {
        "Client-Id": client_id,
        "Api-Key": api_key,
        "Content-Type": "application/json"
    }
    
    # Get category tree
    body_data = json.dumps({"language": "RU"}).encode()
    req = urllib.request.Request(
        "https://api-seller.ozon.ru/v1/category/tree",
        data=body_data,
        headers=headers
    )
    
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
            cats = data.get('result', [])
            print(f"\nTop categories: {len(cats)}")
            
            # Find plumbing categories
            def find_cat(node, depth=0, path=""):
                name = node.get('title', '')
                cid_str = str(node.get('category_id', ''))
                children = node.get('children', [])
                full_path = f"{path}/{name}" if path else name
                
                plumbing_kw = ['сантехник', 'смесител', 'душ', 'ванн', 'раковин',
                               'унитаз', 'трап', 'полотенц', 'аксессуар', 'кран',
                               'труб', 'сифон', 'биде']
                
                show = False
                for kw in plumbing_kw:
                    if kw in name.lower():
                        show = True
                        break
                
                if show:
                    indent = "  " * depth
                    print(f"{indent}ID={cid_str:8s} | {full_path[:80]}")
                
                for child in children:
                    find_cat(child, depth+1, full_path)
            
            for cat in cats:
                find_cat(cat)
                
    except Exception as e:
        print(f"Error: {e}")
else:
    print("Ozon credentials not found in local .env")
    print(f"cid: {cid}, key: {key}")
