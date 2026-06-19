# MCP vs REST API — что когда использовать

## MCP (JSON-RPC через `node index.js --token`)

**Используй для:**
- `auth_info` — проверка токена (работает)
- `documents_info` — получить информацию о документе (работает, но cache lag)
- `documents_search` — поиск документов (работает)
- `documents_list` — список документов в коллекции (работает)
- `collections_list` — список коллекций (работает)
- `collections_info` — информация о коллекции (работает)
- `collections_create` — создание коллекции (работает)
- `users_list` — пользователи (работает)

**НЕ ИСПОЛЬЗУЙ для:**
- `documents_create` — **пустой вывод, документ не создаётся** (MCP-сервер уже в фоне, stdin конфликтует)
- `documents_update` — **то же самое**
- `file_operations_redirect` — **возвращает raw content, MCP framework падает**

## REST API (curl напрямую)

**Базовый URL:** `https://expobaza.yonote.ru/api/`

**Токен:** `WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5` (обновлён 03.06.2026, admin)

**Всегда для:**
- `documents.create` — создание документов
- `documents.update` — обновление документов
- `documents.search` — поиск документов (альтернатива MCP)
- `documents.info` — получить документ (свежие данные, без cache lag!)
- `collections.list` — коллекции

## Структура ответов: ВАЖНОЕ различие

**REST API `documents.search`:**
```json
{
  "data": [{"document": {"id": "...", "title": "...", "text": "..."}}]
}
```
Обращение: `result["data"][0]["document"]["id"]` или итерация `for item in result["data"]: doc = item["document"]`

**REST API `documents.info`:**
```json
{
  "data": {"id": "...", "title": "...", "text": "..."}
}
```
Обращение: `result["data"]["id"]` — **без вложенного `document`!**

**REST API `documents.create` / `documents.update`:**
```json
{"ok": true, "data": {"id": "...", "revision": N}}
```
Проверка: `if result.get("ok")` — revision инкрементируется при каждом обновлении.

## Типовой workflow для batch-операций

```python
import json, subprocess

TOKEN = "..."
COLLECTION_ID = "..."

# 1. Создать документ
def create_doc(title, text):
    payload = json.dumps({
        "collectionId": COLLECTION_ID,
        "title": title,
        "text": text
    })
    proc = subprocess.run(
        ["curl", "-s", "-X", "POST",
         "https://expobaza.yonote.ru/api/documents.create",
         "-H", "Authorization: Bearer " + TOKEN,
         "-H", "Content-Type: application/json",
         "-d", payload],
        capture_output=True, text=True, timeout=15
    )
    r = json.loads(proc.stdout)
    if r.get("ok"):
        return r["data"]["id"], r["data"]["url"]
    return None, r.get("error")

# 2. Обновить документ (после поиска его id)
def update_doc(doc_id, title, text):
    payload = json.dumps({
        "id": doc_id,
        "title": title,
        "text": text
    })
    proc = subprocess.run(
        ["curl", "-s", "-X", "POST",
         "https://expobaza.yonote.ru/api/documents.update",
         "-H", "Authorization: Bearer " + TOKEN,
         "-H", "Content-Type: application/json",
         "-d", payload],
        capture_output=True, text=True, timeout=15
    )
    r = json.loads(proc.stdout)
    return r.get("ok", False)

# 3. Найти документ по названию
def find_doc(query):
    payload = json.dumps({"query": query, "limit": 5})
    proc = subprocess.run(
        ["curl", "-s", "-X", "POST",
         "https://expobaza.yonote.ru/api/documents.search",
         "-H", "Authorization: Bearer " + TOKEN,
         "-H", "Content-Type: application/json",
         "-d", payload],
        capture_output=True, text=True, timeout=15
    )
    r = json.loads(proc.stdout)
    if r.get("data"):
        return r["data"][0]["document"]["id"], r["data"][0]["document"]["title"]
    return None, None
```
