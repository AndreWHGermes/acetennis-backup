# Yonote REST API Endpoint Reference

Base URL: `https://expobaza.yonote.ru/api/` (workspace-specific — adjust per workspace)

## Authentication

Header: `Authorization: Bearer <token>`

Token source in Hermes: `/opt/data/config.yaml` → `mcp_servers.yonote.args[2]` (the `--token` argument value)

## Endpoints

### POST /api/documents.search

Search documents by title/query text.

**Request:**
```json
{
  "query": "search term",
  "collectionId": "uuid-of-collection",
  "limit": 15
}
```

**Response:** `data[].document` contains full `id`, `title`, `text`, `revision`, `createdAt`, `updatedAt`, `publishedAt`, `collectionId`, `urlId`, `url`.

Key fields in document:
- `text` — full markdown content of the document
- `revision` — version counter (increments on each update)
- `id` — UUID for use in other endpoints
- `urlId` — short slug for share URLs
- `collection` — nested collection info

### POST /api/documents.info (GET also works)

Get document metadata and content.

**GET** `?id=<uuid>` — returns metadata only (title, revision, timestamps). **No `text` field.**

**POST** with `{"id": "<uuid>"}` in body — returns the FULL document including the `text` field. The response nests under a top-level `data` key (NOT `document`).

```python
# POST returns full text — use for verification after updates
payload = json.dumps({"id": doc_id}).encode()
req = urllib.request.Request(f"{API}/documents.info", data=payload, ...)
resp = json.loads(urllib.request.urlopen(req).read())
doc = resp["data"]  # top-level data key, not data[].document
full_text = doc["text"]
has_marker = "06.07.2026" in full_text  # verify update took effect
```

Returns: id, title, text, revision, updatedAt, createdAt, publishedAt, collectionId, urlId, url, and all other document fields.

### POST /api/documents.update

Update document content.

**Request:**
```json
{
  "id": "document-uuid",
  "text": "new markdown content"
}
```

The `text` field REPLACES the entire document content — it's not a partial update.

**Response:**
```json
{
  "data": {
    "id": "f1f44f44-...",
    "title": "Title...",
    "revision": 33,
    "updatedAt": "2026-07-02T23:08:02.176Z",
    "urlId": "J6l9Gk5Jcg",
    "url": "/doc/slug-here",
    ...
  }
}
```
NOTE: Response wraps under `data` key (not `document` like search does).
Or on error:
```json
{"ok": false, "status": 401, "error": "authentication_required", "message": "Unable to decode JWT token"}
```

### POST /api/documents.create

Create a new document.

**Request:**
```json
{
  "title": "Document Title",
  "text": "markdown content",
  "collectionId": "collection-uuid",
  "parentDocumentId": null,
  "publish": true
}
```

## Error Codes

| Status | Error | Meaning |
|--------|-------|---------|
| 401 | authentication_required | Token is missing, truncated, or invalid (JWT decode failure) |
| 403 | authorization_required | Token valid but no access to this resource |
| 404 | not_found | Document/collection doesn't exist |
| 400 | validation_error | Missing or invalid fields in request body |

## Known Quirks

1. **documents.info GET vs POST** — GET `?id=<uuid>` returns NO text content. POST with `{"id": "<uuid>"}` in body DOES return the full text including the `text` field. Use POST when you need content.
2. **documents.search returns ALL matching docs** — results include documents from other collections too. Always filter by `collectionId`.
3. **Token auth is JWT-based** — 401 with "Unable to decode JWT token" means the Authorization header value was truncated or corrupted during transmission.
4. **Text is a full replacement** — there's no append/patch mode. You must send the complete desired content each time.
5. **publish flag** — `documents.update` with `"publish": true` immediately publishes changes. Without it, updates may create a draft that isn't visible until manually published.
