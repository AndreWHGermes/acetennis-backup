# Yonote API usage patterns

## Pattern: Update multiple Wiki documents from cron job

This cron job (every 23:00) updates 4 Wiki documents with fresh system state.

### Data sources for content generation:
1. **Architecture docs**: `/opt/data/ARCHITECTURE.md` — system overview, agent list, resource usage, file layout
2. **Shared memory**: `/opt/data/.hermes/shared_memory.md` — HDSP node registry, active tasks
3. **State files**: `/opt/data/state/project_state.json` — active projects with full metrics (CAC, LTV, ROMI)
4. **State files**: `/opt/data/state/agent_performance.json` — agent task counts and success scores
5. **State files**: `/opt/data/state/opportunities.json` — business opportunities found by Scout
6. **System metrics**: live via `free -h`, `df -h /`, `uptime`, `nproc`
7. **Hermes config**: `/opt/data/.hermes/config.yaml` — model config, integrations
8. **Skills list**: `skills_list()` output — available agent capabilities (72 skills)
9. **Profile directories**: `ls /opt/data/profiles/` — active agent profiles

Note: MEMORY.md and USER.md may not exist as separate files in cron context. Use ARCHITECTURE.md and state/ directory as fallback sources.

### Handling duplicate search results

`documents.search` often returns multiple documents with the SAME or similar title (one with emoji prefix like `📖 Title` and one without). The actively-maintained version is the one **without emoji in the title** — it also has the higher `revision` count and more recent `updatedAt` timestamp.

Selection logic:
```python
# Among search results for the same title, pick the one:
# 1. Without emoji in title (primary signal)
# 2. Highest revision number (tiebreaker)
# 3. Most recent updatedAt (final tiebreaker)
candidates = [d['document'] for d in data['data']]
clean = [c for c in candidates if not any(e in c['title'] for e in '🔴🟢🟡📖📋📌🎯⚙️📂📄📝📅📆📎🔗🔒🔓🛠️💡🚀🔍⭐🗂️🧩🖥️🌐🔔✅❌📊📈📉👤👥🔧💻🤖')]
doc = max(clean, key=lambda d: d['revision'])
```

### Step-by-step:
1. Extract Yonote token from config.yaml via regex
2. Search for each document by exact title via `documents.search` (limit=3, collectionId filters help)
3. From results, pick the document without emoji in title (highest revision as tiebreaker)
4. Compose fresh markdown content from current data sources
5. Update via `documents.update` with `id` + `text`
6. Verify: check `data.get('document',{}).get('revision')` was incremented, or use `documents.info` (POST) to check `updatedAt` and marker string (e.g. `"Обновлено: 01.07.2026 23:07"`)

### Batch update via execute_code (recommended)

For updating 3+ documents, use a single `execute_code` call that loops through documents and calls `terminal()` internally. This is more efficient than 4 separate terminal calls:

```python
from hermes_tools import terminal
import json

token = "W...5"  # extracted from config.yaml
H = f"Authorization: Bearer {token}"
CT = "Content-Type: application/json"
BASE = "https://expobaza.yonote.ru/api"

for doc_id, name, text in [
    ("uuid-1", "Doc 1", "markdown..."),
    ("uuid-2", "Doc 2", "markdown..."),
]:
    payload = json.dumps({"id": doc_id, "text": text})
    cmd = f"curl -s -X POST '{BASE}/documents.update' -H '{H}' -H '{CT}' -d '{payload}'"
    r = terminal(cmd)
    # parse and report
```

### The 4 Wiki documents updated by this cron job

1. **База знаний: инструкция по работе с Hermes** — user-facing guide: who is Hermes, models, communication channels, memory system, systems status table, team, roadmap
2. **Структура системы: что подключено и работает** — technical architecture: hardware specs, running services, agent profiles, integrations, data structure layout
3. **Проектное пространство: активные проекты** — project tracking: active business projects with metrics, WordPress/system development, multi-agent system, upcoming projects
4. **База активных задач Hermes** — operations: cron tasks table, open problems, priorities, learning tasks, completed tasks log

### Shell quoting pitfall:
The Yonote token contains mixed alphanumeric characters. Do NOT pass it through:
```bash
# DON'T — shell may mangle it
YONOTE_TOKEN="*** python3 script.py

# DO — extract from config.yaml in Python
import re
with open('/opt/data/config.yaml') as f:
    cfg = f.read()
token = re.search(r'--token\s*\n\s*-\s*([^\s"]+)', cfg).group(1)
```
