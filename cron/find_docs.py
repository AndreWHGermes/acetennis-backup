import subprocess, json

TOKEN = "WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5"
COLLECTION_ID = "8c7e6fa0-1d06-4ee4-bd58-aab9a03c312c"

queries = [
    "База знаний: инструкция по работе с Hermes",
    "Структура системы: что подключено и работает",
    "Проектное пространство: активные проекты",
    "База активных задач Hermes",
]

def search(query):
    payload = json.dumps({"query": query, "collectionId": COLLECTION_ID})
    cmd = [
        "curl", "-s", "-X", "POST",
        "https://expobaza.yonote.ru/api/documents.search",
        "-H", f"Authorization: Bearer {TOKEN}",
        "-H", "Content-Type: application/json",
        "-d", payload,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    data = json.loads(r.stdout)
    for item in data.get("data", []):
        doc = item["document"]
        print(f"ID: {doc['id']}\nTitle: {doc['title']}\nURL: {doc['url']}\n---")

for q in queries:
    print(f"\n### Searching: {q}")
    search(q)
