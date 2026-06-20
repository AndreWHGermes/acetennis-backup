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

## Current Limits (19.06.2026)

| Limit | Value | Config key |
|-------|-------|-----------|
| Memory (agent notes) | 500,000 chars | `memory_char_limit` |
| User profile | 10,000 chars | `user_char_limit` |
| State DB | ~262 MB (grows with sessions) | SQLite, not configurable |

Dashboard tracking: http://hermes.91.132.57.16.nip.io:8085/office/ → Сервер → Ресурсы.

**To increase limits:**
```bash
sed -i 's/memory_char_limit: OLD/memory_char_limit: NEW/' /opt/data/config.yaml
sed -i 's/user_char_limit: OLD/user_char_limit: NEW/' /opt/data/config.yaml
```
Gateway restart required. See `references/dashboard-memory-metrics.md`.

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

## Memory Limit Expansion History

| Date | memory_char_limit | user_char_limit |
|------|------------------|-----------------|
| 03.06 | 5,000 | 3,000 |
| 04.06 | 10,000 | — |
| 05.06 | 50,000 | — |
| 19.06 | **500,000** | **10,000** |

Gateway restart required after each change.

**Strategy for long-term memory health:**
1. Keep entries short (2-3 lines per project) — use `references/` in skills for detail
2. Reserve 30-40% for strategic/global rules (survival strategy, computer use goals)
3. Store technical detail (ports, IPs, commands) in skills, not memory
2. ChromaDB will handle semantic search for deeper context
3. User profile (USER.md) should contain only user preferences, not project state

**Note:** Memory limit/config changes take effect only after gateway restart.

## Memory Limit Expansion (June 2026)

**How to increase limits:**
```bash
sed -i 's/memory_char_limit: OLD/memory_char_limit: 500000/' /opt/data/config.yaml
sed -i 's/user_char_limit: OLD/user_char_limit: 10000/' /opt/data/config.yaml
```
Gateway restart required. Limits: `memory_char_limit: 500000` (~180K tokens), `user_char_limit: 10000`.

**Dashboard monitoring** — memory stats visible at Сервер → Ресурсы → Память Hermes (%). State.db, Docker, Inodes also tracked.

## Critical Server Metrics

Beyond RAM/Disk/CPU, track to avoid limits:

| Metric | Danger Zone | Check |
|--------|------------|-------|
| State.db | >1 GB | `ls -lh /opt/data/state.db` |
| Docker overlay2 | >40 GB | `docker system df` on host |
| Inodes | >80% | `df -i /` |
| Gateway log | >100 MB | `ls -lh /opt/data/gateway.log` |

Auto-collected by `collect-metrics.py` (cron 5min), displayed on dashboard.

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

## Серверные метрики и дашборд

Паттерн мониторинга 7 ключевых метрик сервера, JS-тултипы с (i), и безопасный SSH из cron. См. `references/dashboard-server-metrics.md`.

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

ChromaDB is installed but currently inactive (`memory_backend: memory` in config.yaml). To re-enable, set `memory_backend: chroma` and restart gateway.

### Key Pitfall: Cron `sudoers_mod` Threat Pattern

Cron prompts containing `/etc/sudoers.d/` modifications are **blocked** by the
`sudoers_mod` security pattern. This is intentional — it prevents cron from
modifying sudoers without user awareness.

**Workaround**: Instead of creating a cron job for sudo-related reminders,
save the reminder to memory or a file, and surface it in conversation.

### Yonote MCP Limitations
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
