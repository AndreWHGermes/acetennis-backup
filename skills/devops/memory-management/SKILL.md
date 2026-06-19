---
name: memory-management
description: "Managing Hermes Agent memory: diagnosing full memory, consolidating entries, and planning vector memory upgrades. Use when memory is near capacity, needs restructuring, or when planning ChromaDB/vector memory setup."
version: 1.0.0
author: agent
metadata:
  hermes:
    tags: [memory, chromadb, vector, consolidation, hermes]
---

# Memory Management for Hermes Agent

## The Default Memory Problem

Hermes uses two bounded text files:
- **MEMORY.md**: 2,200 chars (~800 tokens) — agent's notes, environment facts, conventions
- **USER.md**: 1,375 chars (~500 tokens) — user profile, preferences

**Total: ~3,575 chars.** This fills up in 2-3 active sessions. When full, the agent must delete or consolidate entries to add new information — losing context.

## Symptom: Agent loses strategic focus

When memory fills up, the agent silently loses global context like strategic goals, user preferences, and project priorities. This manifests as:
- Getting stuck in technical detail while losing sight of the user's actual goal
- Repeating approaches the user already rejected
- Not knowing when to stop and change strategy

**Fix:** Keep 30-40% of memory free for strategic/global entries (goal statements, user preferences about approach). Never fill past 80%.

## Diagnosing Memory Pressure

Check current state:
```python
# Via memory tool, check usage percentage
# 80%+ = critical, needs action
```

Symptoms of full memory:
- `memory(action='add')` returns error about exceeding limit
- Agent forgets previously saved facts mid-session
- Agent asks for information it was already given

## Immediate Relief: Consolidation

When memory is nearly full:

1. **List entries** — review all current entries
2. **Merge related entries** — combine e.g., 3 TTS-related entries into 1
3. **Replace with summary** — keep the most important facts, discard details
4. **Archive long-term** — save detailed context to files instead of memory

## Long-term Solution: Vector Memory (ChromaDB)

For users with multiple projects/business lines who need persistent,
searchable, expandable memory with namespace separation.

### Why ChromaDB

- **Free & open-source** — no API key, no cost
- **Fully local** — runs on the server, no cloud dependency
- **Collections** — separate namespaces per project (ladders, marketplaces, tennis, etc.)
- **Auto-embeddings** — built-in embedding model, no extra setup
- **Persistent** — stored on disk, survives restarts
- **Scalable** — millions of entries possible
- **Subagent-friendly** — each subagent profile can have its own collection

### Setup

```bash
# On the server (inside container)
uv pip install chromadb
```

### Usage

```python
import chromadb
client = chromadb.PersistentClient(path="/opt/data/chroma-memory")

# Create a collection per business line
ladders = client.get_or_create_collection("ladders")
wb_ozon = client.get_or_create_collection("wb-ozon")
tennis = client.get_or_create_collection("tennis")
sites = client.get_or_create_collection("sites")

# Add entries
ladders.add(
    documents=["Client called about staircase order. Prefers oak wood."],
    ids=["note-001"],
    metadatas={"type": "client-call"}
)

# Search
results = ladders.query(query_texts=["oak staircase"], n_results=5)
```

### Collection Per Business Line

Recommended collections for Andrey's projects:
- `ladders` — staircase sales processes, clients, suppliers
- `wb-ozon` — marketplace integrations, warehouse, API quirks
- `tennis` — CRM, client bookings, coaches
- `sites` — MVP site campaigns, landing pages
- `china` — suppliers, products, partnerships

### Other Options

| Provider | Free | Local | Notes |
|----------|------|-------|-------|
| ChromaDB | ✅ | ✅ | Recommended |
| Qdrant | ✅ | Docker | Best performance, needs Docker |
| Honcho | Free tier | ❌ Cloud | Managed SaaS, needs API key |
| Mem0 | Free tier | ❌ Cloud | Managed SaaS |
| sqlite-vec | ✅ | ✅ | Needs separate embedding model |

### ❌ MySQL is NOT suitable for AI agent memory

MySQL is a **relational database** (tables, rows, joins). AI agent memory needs **vector search** (semantic similarity: find entries by meaning, not exact keyword match). MySQL has no built-in vector capability — it can only do `LIKE` or fulltext search, which finds exact word matches, not similar concepts.

**What you actually want for AI memory:**
- **PostgreSQL + pgvector** — production-grade vector search, best for serious applications. SQL you already know + vector embeddings. Needs setup.
- **ChromaDB** — simpler, already installed, works locally. Good enough for single-server agents.
- **Qdrant** — best performance, needs Docker but worth it for scale.

**Rule of thumb:** If you're thinking "I need a database for my AI agent's memory", reach for a **vector database**, not a relational one. The two serve fundamentally different purposes.

### Current Status (2026-06-05 — updated)

| Metric | Value |
|--------|-------|
| File memory (MEMORY.md) | 36% (3,600/50,000 chars) — ✅ expanded to 50000 |
| File memory (USER.md) | 85% (2,557/3,000 chars) — approaching full |
| `memory_char_limit` | **50,000** (increased from 10,000 via `sed -i` in config.yaml) |
| `memory_backend` | **chroma** (active) |
| ChromaDB | ~1.3MB — active vector backend |
| State DB (SQLite) | ~28MB — session history |

**Expansion chain:**
- 2026-06-03: 2,200→5,000 (memory) and 1,375→3,000 (user)
- 2026-06-04: 5,000→10,000 (memory) + set memory_backend=chroma
- 2026-06-05: 10,000→50,000 (memory) via sed in config.yaml

**Strategy for long-term memory health:**
1. Keep entries short (2-3 lines per project) — use `references/` in skills for detail
2. Reserve 30-40% for strategic/global rules (survival strategy, computer use goals)
3. Store technical detail (ports, IPs, commands) in skills, not memory
2. ChromaDB will handle semantic search for deeper context
3. User profile (USER.md) should contain only user preferences, not project state

**Note:** Memory limit/config changes take effect only after gateway restart.

## Уплотнение памяти (Memory Compaction)

Процедура периодического пересмотра и сжатия текстовых блоков памяти (memory + user). Выполняется агентом или при достижении порога заполнения.

### Алгоритм

1. **Прочитать все записи** — `memory(action='add'...?)` через чтение текущего состояния
2. **Сгруппировать по проектам/темам** — Voice App, Лестницы, Бизнес-Машина, etc.
3. **Для каждой группы:**
   - Слить разрозненные записи об одном проекте в компактный блок
   - Удалить устаревшие PID-ы, временные состояния («сейчас делаем X»)
   - Удалить записи о закрытых проектах (если проект завершён и не вернётся)
   - Оставить только факты которые пригодятся в будущих сессиях
4. **Приоритет сохранения:** user preferences > environment facts > procedural knowledge
5. **Не хранить:** task progress, session outcomes, commit SHAs, PR numbers — это истекает за неделю

### Пример: до и после

**До (разрозненные записи):**
- «Voice App: Vosk не работает на Android 14, JNA ошибка»
- «Voice App: перешли на Google SpeechRecognizer»
- «Voice App: APK собран на GitHub Actions»
- «Voice App v7.0: PHP бэкенд на gptconnect.tw1.ru»

**После (компактный блок):**
- «Voice App: Flutter-приложение, Google SpeechRecognizer, сборка на GitHub Actions. Проект закрыт 18.06.2026.»

### Когда выполнять

- Раз в неделю (проактивно — через Хранителя)
- При достижении 80% заполнения памяти
- При закрытии крупного проекта

ChromaDB is installed and fully configured. See **Operational Usage** below.

### What's Set Up

- **Database path**: `/opt/data/chroma_db` (persistent on disk)
- **Python**: `/opt/data/silero-env/bin/python3` (NOT system python — chromadb is in silero-env)
- **Manager script**: `/opt/data/memory_manager.py`
- **Collections**: `general`, `ladders`, `marketplace`, `tennis`, `websites`, `china`

### Operational Usage

**Search memory:**
```bash
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py search [collection] <query>
```

**Save memory:**
```bash
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py save <collection> "<text>"
```

**List memories:**
```bash
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py list [collection]
```

**Direct Python usage (in execute_code):**
```python
import chromadb
client = chromadb.PersistentClient(path="/opt/data/chroma_db")
col = client.get_or_create_collection("tennis")
col.add(documents=["New fact"], ids=["tennis_001"])
results = col.query(query_texts=["search query"], n_results=5)
```

### Key Pitfall: Wrong Python

ChromaDB is installed in `/opt/data/silero-env/`, NOT the system Python.
Always use `/opt/data/silero-env/bin/python3` for memory operations,
or import directly in `execute_code` (which uses the right environment).

### Key Pitfall: Cron `sudoers_mod` Threat Pattern

Cron prompts containing `/etc/sudoers.d/` modifications are **blocked** by the
`sudoers_mod` security pattern. This is intentional — it prevents cron from
modifying sudoers without user awareness.

**Workaround**: Instead of creating a cron job for sudo-related reminders,
save the reminder to memory or a file, and surface it in conversation.

### Yonote MCP Limitations

### Yonote MCP — see standalone `yonote-mcp` skill

The Yonote MCP server is connected with 110 tools. The full reference (collections, API call examples, path fix history) now lives in the **`yonote-mcp`** tool skill.

Key facts for memory management:
- Tool count: 110
- Workspace: Expobaza (expobaza.yonote.ru), admin access
- Broken endpoint: `collections_documents` returns 404 — use `documents_list(collectionId=...)` instead
- Path on disk: `/opt/data/yonote-dist/index.js`



### Collection Strategy

| Collection | Purpose |
|-----------|---------|
| `general` | User profile, server info, API keys, cross-cutting facts |
| `ladders` | Staircase business: clients, processes, suppliers |
| `marketplace` | WB/Ozon: API, warehouse, clerks |
| `tennis` | Tennis CRM: bookings, clients, coaches |
| `websites` | MVP sites: campaigns, landing pages |
| `china` | Chinese suppliers: partners, products |

### Migrating from MEMORY.md

When MEMORY.md fills up, move entries to ChromaDB:
1. Identify the right collection for each entry
2. Use `memory_manager.py save` or direct Python
3. Delete the old entry from MEMORY.md to free space
