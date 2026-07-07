# Cost Query Patterns for state.db

Hermes stores cost data in the `sessions` table of `/opt/data/state.db`. Query it directly when `daily-report.sh` returns no data.

## Schema (relevant columns)

| Column | Type | Notes |
|--------|------|-------|
| `id` | TEXT | Session UUID |
| `source` | TEXT | `cron`, `telegram`, `subagent` |
| `model` | TEXT | e.g. `deepseek-v4-flash`, `deepseek-v4-pro` |
| `started_at` | REAL | Unix timestamp |
| `ended_at` | REAL | Unix timestamp |
| `title` | TEXT | Session description (nullable) |
| `input_tokens` | INTEGER | |
| `output_tokens` | INTEGER | |
| `cache_read_tokens` | INTEGER | |
| `cache_write_tokens` | INTEGER | |
| `reasoning_tokens` | INTEGER | |
| `tool_call_count` | INTEGER | Function invocations within API requests |
| `api_call_count` | INTEGER | Raw LLM API requests (use for "N вызовов" in report) |
| `estimated_cost_usd` | REAL | Populated for paid models (v4-pro), $0 for flash |
| `actual_cost_usd` | REAL | May be null |

## Workflow

### Get yesterday's sessions with cost data

```python
import sqlite3, datetime
from datetime import timezone

db = '/opt/data/state.db'
now = datetime.datetime.now(timezone.utc)
today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
yesterday_start = today_start - datetime.timedelta(days=1)

conn = sqlite3.connect(db)
c = conn.cursor()
c.execute("""
    SELECT source, model, title, estimated_cost_usd,
           input_tokens + output_tokens + cache_read_tokens + cache_write_tokens AS tokens,
           tool_call_count, api_call_count
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
    ORDER BY estimated_cost_usd DESC
""", (yesterday_start.timestamp(), today_start.timestamp()))
rows = c.fetchall()
conn.close()
```

### Aggregation by source (work channel)

```python
c.execute("""
    SELECT source,
           SUM(estimated_cost_usd) AS total_cost,
           SUM(input_tokens + output_tokens) AS total_tokens,
           SUM(api_call_count) AS total_api_calls,
           SUM(tool_call_count) AS total_tool_calls,
           COUNT(*) AS sessions
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
    GROUP BY source
    ORDER BY total_cost DESC
""", (yesterday_start.timestamp(), today_start.timestamp()))
```

### Aggregation by model

```python
c.execute("""
    SELECT model,
           SUM(estimated_cost_usd) AS total_cost,
           SUM(input_tokens + output_tokens) AS total_tokens,
           SUM(api_call_count) AS total_api_calls,
           SUM(tool_call_count) AS total_calls,
           COUNT(*) AS sessions
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
    GROUP BY model
    ORDER BY total_cost DESC
""", (yesterday_start.timestamp(), today_start.timestamp()))
```

### Get all session details ordered by work volume

```python
c.execute("""
    SELECT id, title, source, started_at, model,
           api_call_count, tool_call_count, message_count,
           input_tokens, output_tokens, cache_read_tokens,
           estimated_cost_usd
    FROM sessions
    WHERE started_at >= ? AND started_at < ? AND archived = 0
    ORDER BY input_tokens + output_tokens DESC
""", (yesterday_start.timestamp(), today_start.timestamp()))
```

### Get session titles for work descriptions

```python
c.execute("""
    SELECT title, source, model, estimated_cost_usd,
           input_tokens + output_tokens AS total_tokens,
           api_call_count, tool_call_count
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
      AND title IS NOT NULL AND title != ''
    ORDER BY estimated_cost_usd DESC
""", (yesterday_start.timestamp(), today_start.timestamp()))
```

## Edge Cases

- **No sessions on a given day**: the DB only contains days with agent activity. Return 0 and report transparently.
- **DeepSeek V4 Flash shows $0 cost**: only `deepseek-v4-pro` gets `estimated_cost_usd` populated. Flash sessions have real token counts but zero cost. Report real numbers, note the limitation.
- **Multiple profile databases**: check `/opt/data/profiles/<name>/state.db` for other profiles' activity — each profile has its own session DB.
- **sqlite3 not in PATH**: use Python stdlib `sqlite3` module instead of the CLI binary.
- **Subagent sessions have no title**: `title` is always NULL for subagent sessions. Group them by time proximity to their parent session (same hour window). The `parent_session_id` column links subagents to parents but may not always be populated.
- **api_call_count vs tool_call_count**: `api_call_count` = raw LLM API requests (what the user pays for). `tool_call_count` = function invocations within those requests. For "N вызовов" in the report, use `api_call_count`. For activity-level context, use `tool_call_count`.
- **Cost emoji when all costs are $0**: Fall back to token-volume share. Compute each topic's token percentage and assign 🔴 (>40%), 🟡 (10-40%), 🔵 (1-10%), ⚪ (<1%). This gives meaningful visual grouping even without dollar costs.

### Topic grouping by session title (for report categorization)

Group sessions by theme using title keywords. This is the most value-dense query for the daily report:

```python
import sqlite3, datetime
from collections import defaultdict

db = '/opt/data/state.db'
now = datetime.datetime.now()
today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
yesterday_start = today_start - datetime.timedelta(days=1)

conn = sqlite3.connect(db)
rows = conn.execute("""
    SELECT title, model, estimated_cost_usd,
           input_tokens, output_tokens, cache_read_tokens, cache_write_tokens,
           tool_call_count
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
    ORDER BY started_at
""", (yesterday_start.timestamp(), today_start.timestamp())).fetchall()
conn.close()

# Manual topic classification by title keywords
def classify(title):
    t = (title or '').lower()
    # Marketplace analytics (BormoStats)
    if any(k in t for k in ['bormo', 'ozon', 'wildberries', 'маркетплейс', 'wb ', 'marketplace', 'продаж', 'магазин', 'аналитик']):
        return 'Маркетплейсы'
    # Web/theme development
    if any(k in t for k in ['теннис', 'школ', 'cms', 'grapes', 'сайт', 'страниц', 'стартов', 'ace', 'визуальн', 'gutenberg', 'wordpress', 'wp']):
        return 'Веб-разработка'
    # Commercial proposals / offers
    if any(k in t for k in ['оффер', 'робот-собак', 'робот собак', 'предложен', 'коммерческ', 'агентств', 'agency', 'offer']):
        return 'Коммерческие предложения'
    # Research / analysis
    if any(k in t for k in ['исследован', 'research', 'анализ', 'аналит', 'обзор']):
        return 'Исследования'
    # Client communication / bot projects
    if any(k in t for k in ['чат-бот', 'bot', 'телеграм', 'telegram', 'клиент', 'client', 'консульта', 'chatwoot', 'business-machine', 'biznes']):
        return 'Клиентские сервисы'
    # System maintenance
    if any(k in t for k in ['ключей', 'keeper', 'бэкап', 'backup', 'хранител', 'мастер ключ']):
        return 'Системное обслуживание'
    if any(k in t for k in ['wiki', 'yonote', 'скаут', 'scout', 'мониторинг', 'monitoring', 'memory-hygiene', 'уборк', 'отчёт', 'daily', 'cron', 'cleanup', 'guard']):
        return 'Системное обслуживание'
    # Communication with Fedor
    if any(k in t for k in ['фёдор', 'fedor', 'андре', 'проверк', 'статус', 'сбой', 'цифр', 'приветств', 'help', 'помощ']):
        return 'Коммуникация'
    return 'Прочее'

# Aggregate
topics = defaultdict(lambda: {'cost': 0, 'tokens': 0, 'calls': 0, 'entries': []})
total_tokens = 0
for s in rows:
    title, model, cost, inp, out, cr, cw, tc = s
    tok = (inp or 0) + (out or 0) + (cr or 0) + (cw or 0)
    topic = classify(title)
    topics[topic]['cost'] += (cost or 0)
    topics[topic]['tokens'] += tok
    topics[topic]['calls'] += (tc or 0)
    topics[topic]['entries'].append(title)
    total_tokens += tok

# Output for report section
for topic, data in sorted(topics.items(), key=lambda x: -x[1]['tokens']):
    pct = (data['tokens'] / total_tokens * 100)
    emoji = '🔴' if pct > 40 else ('🟡' if pct > 10 else ('🔵' if pct > 1 else '⚪'))
    print(f"{emoji} {topic} — {data['cost']*78:.0f}₽ ({pct:.0f}%)")
    print(f"{data['calls']} вызовов · {data['tokens']/1000000:.1f}M токенов")
    print()
```

## Known Limitations

- Cost data is estimated by the provider layer, not billed amounts
- Only sessions that completed get cost entries; interrupted/crashed sessions may be missing
- Cache tokens are counted but may not be costed the same across all providers
- Title keyword classification is heuristic — review names before presenting; adjust keywords if new project names appear
