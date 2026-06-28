# Yonote API usage patterns

## Pattern: Update multiple Wiki documents from cron job

This cron job (every 23:00) updates 4 Wiki documents with fresh system state.

### Data sources for content generation:
1. MEMORY.md (`/opt/data/memories/MEMORY.md`) — system facts, config, known issues
2. USER.md (`/opt/data/memories/USER.md`) — user preferences, team members
3. System metrics (loadavg, free, df) — live health state
4. Hermes config.yaml — model config, integrations, cron jobs
5. Skills directory listing — available agent skills

### Step-by-step:
1. Extract Yonote token from config.yaml via regex
2. Search for each document by title + collectionId via `documents.search`
3. Locate the document with exact title match (no emoji prefix)
4. Compose fresh markdown content from current data sources
5. Update via `documents.update` with `id` + `text`
6. Verify by re-searching and checking revision increment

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
