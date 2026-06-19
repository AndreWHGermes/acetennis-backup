# Yonote MCP — Working API Call Examples

## Base: echo JSON-RPC to the MCP server's stdin

All commands follow this pattern:
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"<tool>","arguments":{...}}}' | timeout 5 node /opt/data/yonote-dist/index.js --token <TOKEN>
```

Replace `<TOKEN>` with the active token or use a shell variable.

---

## 1. Authentication & Info

### Get current auth info
```json
{"name":"auth_info","arguments":{}}
```

### Get auth config
```json
{"name":"auth_config","arguments":{}}
```

**Expected response structure:**
```json
{
  "result": {
    "content": [{"type": "text", "text": "{\"user\": {...}, \"workspace\": {...}}"}]
  }
}
```

The actual response is nested JSON inside `content[0].text`.

---

## 2. Collections

### List all collections
```json
{"name":"collections_list","arguments":{}}
```

### Create a new collection
```json
{"name":"collections_create","arguments":{
  "name":"CRM Tennis",
  "description":"Client database and booking system"
}}
```

### Get collection document hierarchy (BROKEN — returns 404)
```json
{"name":"collections_documents","arguments":{"id":"29b108f0-fb38-432a-8946-38e941379c5d"}}
```
→ Use `documents_list(collectionId=...)` instead.

---

## 3. Documents

### List documents (with collection filter)
```json
{"name":"documents_list","arguments":{"collectionId":"29b108f0-fb38-432a-8946-38e941379c5d"}}
```

### Create a document
```json
{"name":"documents_create","arguments":{
  "collectionId":"29b108f0-fb38-432a-8946-38e941379c5d",
  "title":"New Page Title",
  "text":"# Heading\n\nContent in **Markdown**."
}}
```

### Search documents
```json
{"name":"documents_search","arguments":{"query":"client"}}
```

### Search by title only (faster)
```json
{"name":"documents_search_titles","arguments":{"query":"WF"}}
```

### Get document info
```json
{"name":"documents_info","arguments":{"id":"739a86b1-..."}}
```

### Update document
```json
{"name":"documents_update","arguments":{
  "id":"739a86b1-...",
  "title":"Updated Title",
  "text":"Updated content"
}}
```

**⚠️ Update quirk:** After calling `documents_update`, the exposed `text` in
`documents_info` may still show old content (revision increments but cache lags).
Call update twice with the same payload, or verify via browser/export.

**🖼️ Visual formatting:** Yonote converts markdown `text` to block format.
HTML tags (`<details>`, `<div>`) are stripped. For best practices on visual
document structure, see `references/visual-document-formatting.md` in this skill.

### Get child documents (tree)
```json
{"name":"documents_children","arguments":{"id":"739a86b1-..."}}
```

### Star / Unstar
```json
{"name":"documents_star","arguments":{"id":"739a86b1-..."}}
{"name":"documents_unstar","arguments":{"id":"739a86b1-..."}}
```

### Pin / Unpin in collection
```json
{"name":"documents_pin","arguments":{"id":"739a86b1-..."}}
{"name":"documents_unpin","arguments":{"id":"739a86b1-..."}}
```

---

## 4. Users

### List workspace members
```json
{"name":"users_list","arguments":{}}
```

### Invite new user
```json
{"name":"users_create","arguments":{
  "email":"user@example.com",
  "name":"User Name",
  "role":"admin"
}}
```

---

## 5. Database (for structured data)

### List rows in a database document
```json
{"name":"database_rows_list","arguments":{"documentId":"doc-id-here"}}
```

### Execute database transaction
```json
{"name":"database_transaction","arguments":{
  "changes": [
    {"action":"addRow", "documentId":"doc-id", "rowValues":{"field1":"value1","field2":"value2"}}
  ]
}}
```

---

## 6. Attachments

### List all attachments
```json
{"name":"attachments_list","arguments":{}}
```

### Create upload URL
```json
{"name":"attachments_create","arguments":{"expirationInMinutes":60}}
```

---

## 7. Auth & Provisioning

### Enable/disable auth provider
```json
{"name":"provider_enable","arguments":{"providerId":"google","enabled":true}}
```

Provider types: `google`, `github`, `gitlab`, `microsoft`, `ldap`, `email`.

---

## 8. Integrations

### Post to Telegram
```json
{"name":"telegram_post","arguments":{
  "collectionId":"29b108f0-...",
  "message":"New update available!",
  "parseMode":"Markdown"
}}
```

### Post to Loop
```json
{"name":"loop_post","arguments":{
  "collectionId":"29b108f0-...",
  "teamId":"...",
  "channelId":"...",
  "message":"..."
}}
```

---

## Workspace Data (Expobaza)

**Existing collections:**
| Name | ID |
|------|-----|
| Система и инфраструктура | `3faa3abd-4df9-4c86-98a1-516adc0de7f1` |
| Лестницы | `29b108f0-fb38-432a-8946-38e941379c5d` |
| Привет! 👋 | `663d86e0-79a3-4a6b-9750-5469697b0d70` |

**Documents in Система и инфраструктура:**
1. 🏗️ Система и инфраструктура Hermes — Панель управления

**Documents in Лестницы collection:**
1. Тестовые клиенты
2. *(untitled)*
3. WF Для партнеров
4. ЦА "Василий"
5. WF "Марина"
6. WF "Loft Bro"
7. *(untitled)*
8. Входящий трафик клиентов
9. База партнеров

---

## JSON Response Parsing

The MCP response wraps data in `result.content[0].text`:

```python
import json, sys
d = json.load(sys.stdin)                          # raw MCP response
inner = json.loads(d['result']['content'][0]['text'])  # actual data
print(json.dumps(inner, indent=2, ensure_ascii=False))
```

Always double-parse: first the MCP envelope, then the inner text payload.

---

## Known MCP Quirks

### file_operations_redirect returns raw content (not JSON)
This tool returns the actual exported file content (e.g. markdown text). The MCP
framework tries to parse it as JSON and fails with:
```
Unexpected token '#', ... is not valid JSON
```
This is **not an error** — the export completed. Verify via `file_operations_info`
(state: complete), then read the document through `documents_info` or the browser.

### documents_update read-path cache
See quirks note in the Documents section above.
