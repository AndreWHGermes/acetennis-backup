---
name: yonote-api-operations
description: "Interact with Yonote REST API from agent context — authenticate, search documents, read content, update documents, and create new ones. Covers both direct curl calls and Python subprocess patterns, with token extraction from Hermes config.yaml."
category: devops
tags: [yonote, wiki, api, rest, documentation, knowledge-base]
triggers:
  - user asks to update/create/search Yonote documents
  - cron job needs to sync data to Yonote Wiki
  - Yonote API token/auth issues arise
---

# Yonote API Operations

Interact with Yonote via its REST API (`https://expobaza.yonote.ru/api/`). Use this when you need to manage wiki documents programmatically — especially relevant for cron-driven knowledge base maintenance.

## Tool Preference: curl over MCP

Always use **curl directly via terminal or subprocess** for Yonote API calls. Do NOT use the MCP Yonote tools (mcp_yonote_*) — the REST API via curl is more reliable for bulk operations, provides full control over headers and payloads, and avoids MCP process overhead. Token authentication with `Authorization: Bearer <token>` is the standard approach.

## Authentication

The Yonote API token is stored in Hermes config.yaml under `mcp_servers.yonote.args`. Extract it programmatically to avoid shell quoting issues:

```python
import re
with open('/opt/data/config.yaml') as f:
    cfg = f.read()
match = re.search(r'--token\s*\n\s*-\s*([^\s"]+)', cfg)
token = match.group(1)
auth_header = f"Authorization: Bearer {token}"
```

**Why this pattern**: The token contains mixed alphanumeric characters that can break shell quoting (env vars, inline strings). Extracting from config.yaml via regex is the robust approach — avoids shell interpretation entirely.

## Key Endpoints

All endpoints at `https://expobaza.yonote.ru/api/`.

### Search Documents

```python
# POST /api/documents.search
# Returns full document text in the `document.text` field
# text field is available here but NOT in documents.info
payload = json.dumps({"query": "document title", "collectionId": "<collection-uuid>"})
result = subprocess.run(["curl", "-s", "-X", "POST",
    "https://expobaza.yonote.ru/api/documents.search",
    "-H", auth_header, "-H", "Content-Type: application/json",
    "-d", payload], capture_output=True, text=True)
data = json.loads(result.stdout)
doc = data['data'][0]['document']
```

### Get Document Info (method-dependent)

- `GET /api/documents.info?id=<uuid>` returns minimal metadata (title, revision, timestamps) but **NOT** the full document `text` field.
- `POST /api/documents.info` with `{"id": "<uuid>"}` in the body **DOES** return the full document including the `text` field — the response is nested under `data` key, not `document`.
- For full text, `documents.search` (POST) is the most reliable option for both GET and POST contexts.

### Update Document

```python
# POST /api/documents.update
payload = json.dumps({"id": "<document-uuid>", "text": "new markdown content"}, ensure_ascii=False)
result = subprocess.run(["curl", "-s", "-X", "POST",
    "https://expobaza.yonote.ru/api/documents.update",
    "-H", auth_header, "-H", "Content-Type: application/json",
    "-d", payload], capture_output=True, text=True)
resp = json.loads(result.stdout)
# resp.ok == True on success
```

### Create Document

```python
# POST /api/documents.create
payload = json.dumps({"title": "Doc Title", "text": "content", "collectionId": "<uuid>"})
```

## Content Formatting Rules

- Use **plain markdown** — no emoji in headings (Yonote's parser breaks on emoji in `# ` headings)
- Emoji is fine in body text and bullet points
- UTF-8 works with `ensure_ascii=False` in json.dumps

## Common Pitfalls

- **Token quoting**: Never pass the token via shell env vars or inline bash strings — the character mix causes silent truncation. Always extract from config.yaml via Python regex.
- **documents.info vs search**: `documents.info` returns NO text content on GET. Use POST with body to get text back — the response nests content under a `data` key, not `document`.
- **Response key varies by endpoint**: `documents.info` (POST) returns data under `data`, while `documents.update` and `documents.search` return under `document`. Always check the actual response structure.
- **Emoji in headings**: Yonote server-side parser chokes on emoji like `# 📖 Title` — use plain text headings instead.
- **Collection ID required**: Always filter searches by `collectionId` to avoid cross-collection noise.
- **Revision tracking**: Each successful update increments the document's `revision` counter — visible in both info and search responses.

## References

See `references/yonote-endpoints.md` for detailed endpoint reference with request/response examples.
