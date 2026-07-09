import urllib.request, json, sys

TOKEN = "WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5"
BASE = "https://expobaza.yonote.ru/api"
COLLECTION = "8c7e6fa0-1d06-4ee4-bd58-aab9a03c312c"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def search_doc(query):
    data = json.dumps({"query": query, "collectionId": COLLECTION, "limit": 5}).encode('utf-8')
    req = urllib.request.Request(f"{BASE}/documents.search", data=data, headers=HEADERS, method="POST")
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        body = ""
        try:
            body = e.read().decode('utf-8')[:500] if hasattr(e, 'read') else str(e)
        except:
            body = str(e)
        return {"error": str(e), "body": body}

def update_doc(doc_id, text):
    payload = json.dumps({"id": doc_id, "text": text}).encode('utf-8')
    req = urllib.request.Request(f"{BASE}/documents.update", data=payload, headers=HEADERS, method="POST")
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        body = ""
        try:
            body = e.read().decode('utf-8')[:500] if hasattr(e, 'read') else str(e)
        except:
            body = str(e)
        return {"error": str(e), "body": body}

# ========== SEARCH ==========
print("=== SEARCH PHASE ===")
doc_map = {}
for name in [
    "База знаний: инструкция по работе с Hermes",
    "Структура системы: что подключено и работает",
    "Проектное пространство: активные проекты",
    "База активных задач Hermes"
]:
    result = search_doc(name)
    print(f"[{name}]")
    if isinstance(result.get('data'), list) and len(result['data']) > 0:
        doc = result['data'][0]
        doc_id = doc.get('id', '?')
        doc_map[name] = doc_id
        print(f"  OK: id={doc_id}, title={doc.get('title','?')}")
    else:
        print(f"  Not found: {json.dumps(result, ensure_ascii=False)[:300]}")
        # Fallback: try fuzzy search
        short_q = name.split(":")[0].split(" ")[0]
        result2 = search_doc(short_q)
        if isinstance(result2.get('data'), list) and len(result2['data']) > 0:
            # Find the closest match
            for d in result2['data']:
                t = d.get('title', '')
                if 'Hermes' in t or 'задач' in t or 'проект' in t or 'систем' in t or 'знаний' in t:
                    doc_map[name] = d['id']
                    print(f"  Fuzzy OK: id={d['id']}, title={t}")
                    break
            else:
                doc_map[name] = result2['data'][0]['id']
                print(f"  First result: id={result2['data'][0]['id']}, title={result2['data'][0].get('title','?')}")

print(f"\n=== Found {len(doc_map)} documents ===")
for n, i in doc_map.items():
    print(f"  {n}: {i}")

sys.exit(0)
