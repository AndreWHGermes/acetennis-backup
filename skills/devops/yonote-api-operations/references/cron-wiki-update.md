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

### Step-by-step:
1. Extract Yonote token from config.yaml via regex
2. Search for each document by title + collectionId via `documents.search`
3. Locate the document with exact title match (no emoji prefix)
4. Compose fresh markdown content from current data sources
5. Update via `documents.update` with `id` + `text`
6. Verify by calling `documents.info` (POST): check revision incremented, updatedAt timestamp, and special marker string in returned `text` field (e.g. `"Обновлено: 28.06.2026 23:00"`)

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
