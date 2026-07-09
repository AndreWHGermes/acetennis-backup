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

Group sessions by theme, handling both named sessions AND untitled subagent sessions (which have NULL title). The key insight: subagents run within minutes of their parent session. Use a time-window to classify them by proximity to known parent sessions.

```python
import sqlite3, datetime
from collections import defaultdict

db = '/opt/data/state.db'
now = datetime.datetime.now(datetime.timezone.utc)
today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
yesterday_start = today_start - datetime.timedelta(days=1)

conn = sqlite3.connect(db)
rows = conn.execute("""
    SELECT id, title, source, model,
           input_tokens, output_tokens, cache_read_tokens, cache_write_tokens,
           tool_call_count, api_call_count,
           estimated_cost_usd, started_at
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
    ORDER BY started_at
""", (yesterday_start.timestamp(), today_start.timestamp())).fetchall()
conn.close()

def classify(row):
    sid, title, source, model, inp, out, cr, cw, tcc, apic, cost, started = row
    t = (title or '').lower()
    ts = datetime.datetime.fromtimestamp(started, tz=datetime.timezone.utc)
    h = ts.hour
    m = ts.minute

    # Named sessions — keyword match takes priority
    if any(k in t for k in ['теннис', 'школ', 'ace', 'cms', 'grapes',
                            'проверк присутств', 'редактор', 'сохран',
                            'gutenberg', 'wordpress', 'сайт', 'страниц']):
        return 'Веб-разработка'
    if any(k in t for k in ['bormo', 'ozon', 'wildberries', 'маркетплейс',
                            'marketplace', 'analyst', 'продаж', 'магазин',
                            'business_machine', 'категорий', 'цен', 'аналитик']):
        return 'Маркетплейсы'
    if any(k in t for k in ['тело', 'баланс', 'booking', 'документац']):
        return 'Бронирование'
    if any(k in t for k in ['договор', 'шаблон', 'оффер', 'предложен']):
        return 'Коммерческие предложения'
    if any(k in t for k in ['memory-hygiene', 'ключей', 'мастер ключ',
                            'master', 'keeper', 'хранитель', 'бэкап', 'backup',
                            'уборк', 'cleanup', 'wiki', 'yonote', 'скаут',
                            'scout', 'мониторинг', 'отчёт', 'daily', 'guard']):
        return 'Системное обслуживание'

    # Subagent time-window grouping — infer topic from temporal proximity
    # to a known parent session. Tune hour/minute ranges per observed patterns.
    # Example patterns from one day (adjust for your own):
    #   11:02 "договор" → subagents at 11:07-11:09
    #   12:11 "категории" → subagents at 13:31-13:41
    #   14:23 "теннис" → subagents at 14:31
    #   16:32-16:56 "теннис редактор" → heavy work
    #   19:55 "Тело в балансе" → subagents at 20:03
    #   23:00 "Wiki Yonote" → subagents at 23:38-23:46
    if (h == 11 and m <= 10) or (h == 10):
        return 'Коммерческие предложения'
    if (h == 12) or (h == 13):
        return 'Маркетплейсы'
    if (h == 14) or (h == 15):
        return 'Веб-разработка'
    if (h == 16) or (h == 17):
        return 'Веб-разработка'
    if (h == 19) or (h == 20):
        return 'Бронирование'
    if h == 23:
        return 'Системное обслуживание'

    return 'Прочее'

# Aggregate
topics = defaultdict(lambda: {'cost': 0.0, 'tokens': 0, 'api_calls': 0,
                              'tool_calls': 0, 'models': set(), 'count': 0})
total_tokens = 0
total_cost = 0.0
total_api = 0

for r in rows:
    _, _, _, model, inp, out, cr, cw, tcc, apic, cost, _ = r
    tok = (inp or 0) + (out or 0) + (cr or 0) + (cw or 0)
    cost_val = cost or 0.0
    topic = classify(r)

    topics[topic]['cost'] += cost_val
    topics[topic]['tokens'] += tok
    topics[topic]['api_calls'] += (apic or 0)
    topics[topic]['tool_calls'] += (tcc or 0)
    topics[topic]['models'].add(model)
    topics[topic]['count'] += 1

    total_tokens += tok
    total_cost += cost_val
    total_api += (apic or 0)

# Output for report section
for topic, data in sorted(topics.items(), key=lambda x: -x[1]['tokens']):
    pct = (data['tokens'] / total_tokens * 100) if total_tokens > 0 else 0
    emoji = '🔴' if pct > 40 else ('🟡' if pct > 10 else ('🔵' if pct > 1 else '⚪'))
    cost_rub = data['cost'] * 76.1258
    models_str = ', '.join(sorted(data['models']))
    print(f"{emoji} {topic} — {cost_rub:.0f}₽ ({pct:.0f}%)")
    print(f"  {data['count']} сессий · {data['api_calls']} API · {data['tokens']:,} токенов")
    print(f"  Модели: {models_str}")

# Model breakdown
print(f"\n=== MODEL BREAKDOWN ===")
model_tokens = defaultdict(int)
for r in rows:
    _, _, _, model, inp, out, cr, cw, _, _, _, _ = r
    tok = (inp or 0) + (out or 0) + (cr or 0) + (cw or 0)
    model_tokens[model] += tok
for m, tok in sorted(model_tokens.items(), key=lambda x: -x[1]):
    mname = m.split('-')[-1]
    pct = tok / total_tokens * 100 if total_tokens > 0 else 0
    print(f"{mname}: {tok:,} токенов ({pct:.0f}%)")
```

## Known Limitations

- Cost data is estimated by the provider layer, not billed amounts
- Only sessions that completed get cost entries; interrupted/crashed sessions may be missing
- Cache tokens are counted but may not be costed the same across all providers
- Title keyword classification is heuristic — review names before presenting; adjust keywords if new project names appear
- Time-window grouping for subagents is an approximation. If a subagent runs far from its parent (>2h gap), it may misclassify. Adjust hour windows when project patterns shift
- Only `api_call_count` is reliable for "N вызовов" in reports; `tool_call_count` includes internal function invocations and inflates the count
