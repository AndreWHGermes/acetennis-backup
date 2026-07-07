---
name: rag-memory
category: mlops
description: Set up and manage RAG (Retrieval-Augmented Generation) memory with ChromaDB + fastembed — vector database for semantic search across documents, code, and knowledge. Run as a standalone HTTP API server accessible to all agents.
version: 1.3.0
tags: [rag, memory, chromadb, embeddings, vector-db, semantic-search, multilingual]
---

# RAG Memory Server

Set up local RAG memory for an agent system using ChromaDB (vector database) + fastembed (embedding model, lightweight, no torch). The result is an HTTP API server that agents call to store and semantically search documents.

## When to use

- The agent/agent system needs **long-term semantic memory** beyond simple key-value memory
- You want to search across documents, notes, code, and past conversations by **meaning**, not keywords
- Multiple agents need shared access to a knowledge base
- You have a multilingual codebase (Russian + English + others)

## Installation

### 1. Create venv and install dependencies

Use `uv` (fast pip replacement):

```bash
uv venv /opt/data/rag/.venv --python 3.13
source /opt/data/rag/.venv/bin/activate
uv pip install fastembed chromadb
```

**Do NOT use `sentence-transformers`** — it pulls in PyTorch (2GB+). `fastembed` uses ONNX runtime instead (200-500MB per model, no GPU needed).

### 2. Choose an embedding model

Best options for multilingual (Russian + English), all confirmed working with fastembed:

| Model | Size | Dim | Speed | Notes |
|-------|------|-----|-------|-------|
| `paraphrase-multilingual-MiniLM-L12-v2` | ~220MB | 384 | Fast | **Recommended** — good Russian, lightweight, fastembed native |
| `paraphrase-multilingual-mpnet-base-v2` | ~1GB | 768 | Medium | More accurate, heavier |
| `intfloat/multilingual-e5-large` | ~2.2GB | 1024 | Slow | Most accurate, overkill for most use |

**🚨 CRITICAL:** `intfloat/multilingual-e5-small` is **NOT** supported by fastembed (not in their model registry). Using it will crash the server at startup. Stick to models from `TextEmbedding.list_supported_models()`.

### 3. Create the API server

Server code lives at `/opt/data/rag/rag_server.py`. Minimal HTTP API:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/status` | GET | Collection stats, model, dimension, chunk count |
| `/search?q=...` | GET | Semantic search, returns top-5 with relevance scores |
| `/add` | POST | `{"file":"path"}`, `{"directory":"path"}`, or `{"text":"...","name":"doc.txt"}` |
| `/delete` | POST | `{"source":"filename"}` — removes a document's chunks |

Key implementation decisions:
- **Embedder:** fastembed (ONNX-based, no torch dependency)
- **Storage:** ChromaDB persistent client (SQLite-backed, survives restarts)
- **Chunking:** 512 words per chunk, 64-word overlap
- **Collection:** single shared `business_machine` (or per-namespace for multi-agent, see below)
- **Port:** 8769

### 4. Warm up the model FIRST

Before starting the server, download and cache the model in foreground. Otherwise the first startup blocks for 2-5 minutes with no visible progress (stdout is buffered).

```bash
cd /opt/data/rag
PYTHONUNBUFFERED=1 .venv/bin/python -c "
from fastembed import TextEmbedding
print('Downloading model...')
embedder = TextEmbedding(model_name='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
print('Model loaded!')
# Quick test
emb = list(embedder.embed(['тестовый запрос']))
print(f'OK: {len(emb[0])} dims')
"
```

### 5. Start the server

**On a full OS with systemd** — create a service file:

```ini
[Unit]
Description=RAG Memory Server
After=network.target

[Service]
Type=simple
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/data/rag/.venv/bin/python /opt/data/rag/rag_server.py
WorkingDirectory=/opt/data/rag
Restart=always
RestartSec=5
User=hermes

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now rag-server.service
```

**In a container (s6-overlay)** — create an s6-rc service at `/etc/s6-overlay/s6-rc.d/rag-server/`:

```
#!/command/with-contenv sh
exec s6-setuidgid hermes /opt/data/rag/.venv/bin/python /opt/data/rag/rag_server.py
```

Then add to the user bundle: `touch /etc/s6-overlay/s6-rc.d/user/contents.d/rag-server`.

**In a container without root (hermes user)** — use a watchdog cron instead:

```bash
# ~/.hermes/scripts/rag-watchdog.sh
#!/bin/bash
if curl -sf http://localhost:8769/status >/dev/null 2>&1; then
    exit 0  # already running
fi
cd /opt/data/rag
nohup .venv/bin/python rag_server.py > /opt/data/logs/rag-server.log 2>&1 &
```

Then create a no_agent cron job: `every 5 min`, script=`rag-watchdog.sh`.

### 6. Load documents

```bash
# Single file
curl -X POST http://localhost:8769/add -d '{"file":"/path/to/doc.md"}'

# Whole directory
curl -X POST http://localhost:8769/add -d '{"directory":"/path/to/dir"}'

# Inline text
curl -X POST http://localhost:8769/add -d '{"text":"Some important info", "name":"note.txt"}'
```

### 7. Connect to reverse proxy (Caddy)

```caddy
handle_path /api/rag/* {
    reverse_proxy localhost:8769
}
```

`handle_path` strips the prefix so the backend sees `/status`, not `/api/rag/status`.

## How agents use it

### Via rag-query.py (convenience wrapper)

The project includes a ready-to-use wrapper at `/opt/data/tools/rag-query.py`:

```bash
# Search with formatted output
python3 /opt/data/tools/rag-query.py "как проверять дизайн сайта"
python3 /opt/data/tools/rag-query.py "Golden Library Stripe линейный градиент"

# Raw JSON
python3 /opt/data/tools/rag-query.py "стандарты качества" --json

# Top 3 results only
python3 /opt/data/tools/rag-query.py "правила оценки дизайна" --top 3
```

### Via curl (from any agent with terminal access)

```bash
curl "http://localhost:8769/search?q=как проверять дизайн сайта"
```

### Integration into agent SOUL.mds

Add this block at the top of each agent's `ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА` section:

```markdown
### 🧠 ШАГ RAG: ПОИСК ЗНАНИЙ ПЕРЕД РАБОТОЙ

**Перед началом работы — найди в RAG релевантные знания:**

```bash
python3 /opt/data/tools/rag-query.py "ваш вопрос про $ТЕМА_ЗАДАЧИ"
```

RAG содержит: Golden Library (эталоны Stripe/Linear/Apple/Vercel), стандарты качества, прошлые уроки агентов. Используй перед началом.
```

Agents patched with RAG integration: Critic, Designer, Chief Programmer, Scout, RLM Analyst. Add the same block to any new agent SOUL.md.

## Using RAG as fallback retrieval tier (рак памяти)

### When session_search (FTS5) fails

The Hermes session DB (SQLite FTS5) only holds recent conversations. When a user asks about historical project info — especially multi-step work from days/weeks ago — and `session_search()` returns empty, **fall through to RAG (ChromaDB) as the next tier** before checking the filesystem or giving up.

**Fallback chain:**
```
1. session_search(query) — FTS5 over recent transcripts
2. memory tool — durable key-value notes
3. RAG (ChromaDB / «рак памяти») — semantic vector search ← HERE
4. Filesystem search (search_files) — project state, SOUL.mds
```

### User-recognized term: «рак памяти»

This user calls RAG memory **«рак памяти»** (RAG = рак, a portmanteau joke). When they say this, they mean: query the ChromaDB vector store for semantic matches. Do not ask "what is рак памяти" — treat it as synonymous with RAG memory.

### Direct ChromaDB query when HTTP server is down

The RAG HTTP server (`rag_server.py` on :8769) may not be running. Instead of starting it, query ChromaDB directly via `execute_code`:

```python
import sys
sys.path.insert(0, '/opt/data/rag/.venv/lib/python3.13/site-packages')

from fastembed import TextEmbedding
import chromadb

# Init embedder (cached model, fast load)
embedder = TextEmbedding(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# Open persistent DB
client = chromadb.PersistentClient(path="/opt/data/rag/chroma_db")
collection = client.get_collection(name="business_machine")

# Semantic search
emb = list(embedder.embed(["ваш запрос на русском"]))
results = collection.query(query_embeddings=emb, n_results=5)

# Iterate results
for doc, meta, dist in zip(
    results['documents'][0],
    results['metadatas'][0],
    results['distances'][0]
):
    source = meta.get('source', 'unknown')
    chunk = meta.get('chunk', '?')
    print(f"[{source}:{chunk}] (dist={dist:.4f})")
    print(doc[:300])
```

To see all available source documents without embedding:

```python
client = chromadb.PersistentClient(path="/opt/data/rag/chroma_db")
collection = client.get_collection(name="business_machine")
all_docs = collection.get(limit=collection.count())
sources = sorted(set(m['source'] for m in all_docs.get('metadatas', []) if m))
```

### Pitfall: RAG server may be down

| Situation | What to do |
|-----------|------------|
| `curl :8769/status` fails | Query ChromaDB directly via execute_code (pattern above) |
| RAG venv exists but server dead | Direct query works without starting the server |
| RAG data exists (chroma_db/chroma.sqlite3) | The data is queryable — embedder loads in ~5s |

## Multi-query search pattern

A single embedding query may miss relevant chunks if the target document uses different vocabulary. **Run 4-5 related queries with varied phrasing** to maximize recall, especially for multilingual content (Russian/English):

```python
queries = [
    "межэтажные лестницы деревянные",
    "stairs wooden landing page project",
    "сайт лестниц структура порт",
    "статус проекта лестницы на заказ",
]
for q in queries:
    emb = list(embedder.embed([q]))
    results = collection.query(query_embeddings=emb, n_results=5)
    for doc, meta, dist in zip(...):
        if dist < 0.5:  # relevance threshold
            ...
```

Filter by `dist < 0.5` (cosine distance, lower = more relevant) to discard noise.

## Reconstructing full documents from ChromaDB chunks

ChromaDB stores documents as chunks. To see the complete original document, collect all chunks for a source and sort by chunk number:

```python
all_meta = collection.get(limit=3000)
doc_chunks = []
for i, m in enumerate(all_meta.get('metadatas', [])):
    if m and m.get('source') == 'target-doc.md':
        doc = all_meta['documents'][i]
        chunk_num = int(m.get('chunk', 0))
        doc_chunks.append((chunk_num, doc))
doc_chunks.sort()
for chunk_id, text in doc_chunks:
    print(f"--- CHUNK {chunk_id} ---")
    print(text)
```

To inventory all available source documents without running an embedding query:

```python
all_meta = collection.get(limit=3000)
sources = sorted(set(
    m['source'] for m in all_meta.get('metadatas', []) if m
))
for s in sources:
    print(f"  - {s}")
```

## Loading knowledge into RAG

### What was loaded (reference set)

After standing up the server, load the project's core knowledge:

```bash
# Golden Library design references
for f in /opt/data/golden-library/sites/*.md; do
  curl -s -X POST http://localhost:8769/add -d "{\"file\":\"$f\"}"
done

# Quality standards
for f in /opt/data/standards/*.md; do
  curl -s -X POST http://localhost:8769/add -d "{\"file\":\"$f\"}"
done

# Agent profiles (SOUL.mds)
for f in /opt/data/profiles/*/SOUL.md; do
  curl -s -X POST http://localhost:8769/add -d "{\"file\":\"$f\"}"
done
```

Typical document count: ~30-40 chunks from ~15-20 files. For a full load of all project files, skills, and Yonote documents, expect ~1200-1300 chunks.

### Loading from Yonote

See `references/yonote-rag-loading.md` for the procedure to extract documents from Yonote MCP collections and load them into RAG. Key points:

- Use `mcp_yonote_documents_list(collectionId, limit)` to get full document text
- Save each document as a `.md` file under `/opt/data/rag/documents/yonote/`
- Load via `curl -X POST /add`
- Skip the `collections.export` endpoint (may 500) — `documents.list` returns text directly
- Review vault documents for sensitive data before loading

## Per-Agent Namespaces (Multi-Agent Architecture)

Each agent can have its **own ChromaDB collection** for isolated memory:

```python
AGENTS = {
    "chief-programmer": None,  # coding preferences, stack decisions
    "keeper":           None,  # state, history, metrics
    "master-keys":      None,  # keys, vault status
    "scout":            None,  # research findings, opportunities
    "rlm-analyst":      None,  # analysis methods, risk formulas
    "critic":           None,  # past reviews, quality standards
    "synthesizer":      None,  # synthesis results
    "copywriter":       None,  # writing style, voice, tone
    "designer":         None,  # design systems, color palettes
    "business_machine": None,  # shared cross-agent knowledge
}

import chromadb
client = chromadb.PersistentClient(path="/opt/data/rag/chroma_db")
for name in AGENTS:
    AGENTS[name] = client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"}
    )
```

### Namespace-aware search API

```python
# GET /search?q=...&namespace=<agent>
def search_documents(query, n_results=5, namespace="business_machine"):
    coll = AGENTS.get(namespace, AGENTS["business_machine"])
    query_emb = list(embedder.embed([query]))
    results = coll.query(query_embeddings=query_emb, n_results=n_results)
    return {"results": [...], "total": collection.count()}
```

### Project-tagged memory

Each chunk carries a `tags` metadata field for cross-project filtering:

```python
metadatas = [{"source": doc_name, "chunk": i, "tags": "project:stairs,project:tennis"}]
```

When an agent is invoked in a project topic, the gateway passes both personal namespace + project tag filter.

## Verification

```bash
curl http://localhost:8769/status
curl "http://localhost:8769/search?q=test"
```

См. также: `references/hermes-production-setup.md` — параметры продакшен-установки RAG для Бизнес-Машины (порт, модель, автозапуск, структура, загруженные данные).
# Search
curl "http://localhost:8769/search?q=дизайн"

# Add a doc
curl -X POST http://localhost:8769/add -d '{"file":"/opt/data/golden-library/sites/stripe-reference.md"}'
```

## Pitfalls

| Pitfall | Workaround |
|---------|------------|
| **Model not supported by fastembed** | Always check `TextEmbedding.list_supported_models()` before picking a model. `intfloat/multilingual-e5-small` is NOT supported. |
| **Stdout buffered, no startup output** | Set `PYTHONUNBUFFERED=1` env var, or use `-u` flag: `python -u rag_server.py`. Otherwise the process tool sees no output. |
| **Model download timeout on first start** | First load downloads ~220MB from HuggingFace (2-5 min). Warm up in foreground BEFORE starting the server. |
| **No systemd in container** | Use s6-rc service (if root) or no_agent cron watchdog (if non-root). |
| **sentence-transformers vs fastembed** | `sentence-transformers` requires PyTorch (2GB+). `fastembed` uses ONNX (~500MB model). Prefer fastembed in containers. |
| **fastembed pooling change warning** | `paraphrase-multilingual-MiniLM-L12-v2` now uses mean pooling instead of CLS. The warning is harmless — ignore it. |
| **Recreating an existing .venv** | `uv venv /opt/data/rag/.venv` fails if .venv already exists. Use `uv venv --clear .venv` (from inside /opt/data/rag) to replace it. |
| **uv resolves to system venv, not local .venv** | When `uv pip install` says "Using Python environment at: /opt/hermes/.venv" instead of the local one, use `--python` flag: `uv pip install --python /opt/data/rag/.venv/bin/python chromadb fastembed`. This happens if a parent pyproject.toml or UV_PROJECT_ENVIRONMENT pins a different environment. |
| **Old RAG venv contains GPU bloat (nvidia/triton, up to 3.4 GB)** | If `torch.cuda.is_available() = False` and the old venv has `nvidia/` (2.7 GB) + `triton/` (689 MB) + `cuda/` (27 MB), recreate the venv from scratch with `uv venv --clear .venv && uv pip install --python .venv/bin/python chromadb fastembed`. The fresh install will NOT pull GPU deps. Don't just `rm -rf` site-packages — recreate fully for clean dep tree. |
| **Russian text in GET URLs** | URL-encode the query with `urllib.parse.quote()` for GET requests, or use POST with JSON body. |
| **High memory usage** | Model takes ~460MB RAM + ChromaDB overhead (~200MB). Total ~600-700MB — plan container memory accordingly. |
| **Namespace confusion in delegate_task** | When invoking an agent via delegate_task, pass the correct namespace in context so the subagent queries the right collection. Don't default to the shared one. |
