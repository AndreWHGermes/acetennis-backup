# Loading Yonote documents into RAG

When the RAG server is running but doesn't yet contain knowledge that exists in Yonote collections, use this procedure to pull it in.

## Overview

Yonote's MCP API exposes `documents.list` which returns full document text. Each document can be saved as a `.md` file and then added to RAG via the `/add` endpoint.

## Procedure

### 1. List all accessible collections

```python
# Via MCP
mcp_yonote_collections_list()
# → returns collection IDs, names, descriptions
```

### 2. List documents in a collection

```python
# Via MCP — returns full text + metadata
mcp_yonote_documents_list(collectionId="<uuid>", limit=25)
# → returns `data[]` with `title`, `text`, `url`, `createdAt`
```

The response includes the full `text` field. Each document is typically 1-20KB of markdown-formatted content.

### 3. Save documents as files

```python
import json, os, re

docs_dir = "/opt/data/rag/documents/yonote/"
os.makedirs(docs_dir, exist_ok=True)

for doc in mcp_response["data"]:
    title = doc["title"]
    text = doc["text"]
    safe_name = re.sub(r'[^a-zA-Zа-яА-Я0-9]', '_', title)[:60]
    path = f"{docs_dir}/{safe_name}.md"
    with open(path, "w") as f:
        f.write(f"# {title}\n\n{text}\n")
```

### 4. Load files into RAG

```bash
# One by one
curl -X POST http://localhost:8769/add \
  -d '{"file":"/opt/data/rag/documents/yonote/wiki_tasks.md"}'

# Or batch via a loop
for f in /opt/data/rag/documents/yonote/*.md; do
  curl -s -X POST http://localhost:8769/add \
    -d "{\"file\":\"$f\"}"
done
```

### 5. Verify

```bash
curl http://localhost:8769/status
# → total_chunks should have increased
```

## What to load

| Priority | Collection | Why |
|----------|------------|-----|
| High | Wiki Hermes | Task lists, system docs, protocols |
| High | Система и инфраструктура | Vault, skills, hierarchy, research |
| Medium | Project collections (KITAS, Padel, Unitree) | Project context |
| Low | General / Welcome | Skip — onboarding boilerplate |

## Pitfalls

- **Export endpoint (collections.export) may 500** — the Yonote MCP `collections.export` tool can fail with internal server error. Use `documents.list` directly instead — it returns full text already.
- **Duplicate chunks** — if a document was already loaded via its source file AND via Yonote, it will have duplicate chunks. To fix, delete by source name and reload once.
- **Large documents** — documents over 50KB generate many chunks. The MCP response may be truncated in preview but the full text is available in the persisted output file at `/tmp/hermes-results/`.
- **Sensitive data** — Yonote vault documents may contain API keys and passwords. Review before loading into shared RAG.
