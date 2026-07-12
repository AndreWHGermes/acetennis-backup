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

Group sessions by theme, handling both named sessions AND untitled subagent sessions.

**Approach**: Two-pass classification.
1. **First pass** — match by known full/partial title patterns (`big_sessions` dict). Catches sessions with recognizable names regardless of keyword gaps.
2. **Second pass** — keyword matching on lowercase title with Unicode normalization (see note below).
3. **Fallback** — `Прочее`.

**⚠️ Unicode pitfall**: Session titles may contain visually-identical Cyrillic and Latin characters
(e.g. Cyrillic `о` U+043E vs Latin `o` U+006F, Cyrillic `е` U+0435 vs Latin `e` U+0065 in
"Воркер FitClub Server Watcher"). Python `str.lower()` does NOT normalize these — keyword
`'fitclub'` will NOT match a title with mixed-script characters. Always add both the keyword AND
a `big_sessions` entry for known problematic titles. Use `unicodedata.normalize('NFKC', t)` for
aggressive normalization when keywords keep failing.

```python
import sqlite3, datetime, unicodedata
from collections import defaultdict

db = '/opt/data/state.db'
now = datetime.datetime.now(datetime.timezone.utc)
today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
yesterday_start = today_start - datetime.timedelta(days=1)

conn = sqlite3.connect(db)
rows = conn.execute("""
    SELECT id, title, source, model,
           input_tokens, output_tokens, cache_read_tokens, cache_write_tokens,
           reasoning_tokens, tool_call_count, api_call_count,
           estimated_cost_usd, started_at
    FROM sessions
    WHERE started_at >= ? AND started_at < ?
    ORDER BY started_at
""", (yesterday_start.timestamp(), today_start.timestamp())).fetchall()
conn.close()

# ── First pass: known title patterns ──────────────────────────────────
BIG_SESSIONS = {
    # (partial title keyword, topic)
    'Воркер FitClub':       'Бронирование (FitClub CRM)',
    'FitClub Server Watcher':'Бронирование (FitClub CRM)',
    'Проверка отгрузок':    'Маркетплейсы',
    'marketplace-analyst':  'Маркетплейсы',
    'Собственная система':  'Веб-разработка',
    'Мастер Ключей':        'Системное обслуживание',
    'Хранитель':            'Системное обслуживание',
    'Ежедневная уборка':    'Системное обслуживание',
    'memory-hygiene':       'Системное обслуживание',
    'Скаут':                'Системное обслуживание',
    'Ежедневный отчёт':     'Системное обслуживание',
    'Проверка и очистка':   'Системное обслуживание',
    'FitClub Server':       'Бронирование (FitClub CRM)',
}

def classify(title, source, started_at):
    """Two-pass: BIG_SESSIONS → keyword → Прочее."""
    t_raw = title or ''
    t = t_raw.lower()

    # 1st pass: BIG_SESSIONS dict (case-insensitive)
    for kw, topic in BIG_SESSIONS.items():
        if kw.lower() in t:
            return topic

    # 2nd pass: keyword matching (with NFKC normalization for mixed-script)
    t_norm = unicodedata.normalize('NFKC', t)

    if any(k in t or k in t_norm for k in [
        'теннис', 'школ', 'ace', 'cms', 'grapesjs', 'grapes',
        'редактор', 'сохран', 'gutenberg', 'wordpress',
        'сайт', 'страниц', 'визуальн', 'editor', 'builder',
        'elementor', 'page-builder', 'custom-visual',
    ]):
        return 'Веб-разработка'

    if any(k in t or k in t_norm for k in [
        'bormo', 'ozon', 'wildberries', 'маркетплейс',
        'marketplace', 'analyst', 'продаж', 'магазин',
        'business_machine', 'категорий', 'цен', 'аналитик',
        'отгрузк', 'заказ', 'склад', 'остатк',
    ]):
        return 'Маркетплейсы'

    if any(k in t or k in t_norm for k in [
        'fitclub', 'воркер', 'тело', 'баланс', 'booking',
        'crm', 'документац', 'сервер watcher', 'watcher',
    ]):
        return 'Бронирование (FitClub CRM)'

    if any(k in t or k in t_norm for k in [
        'договор', 'шаблон', 'оффер', 'предложен',
        'commercial', 'proposal', 'кп', 'спецификаци',
        'gbm', 'увеличени', 'позици',  # "Увеличение каждой позиции на 30%", "Работа с шаблоном gbm"
    ]):
        return 'Коммерческие предложения'

    if any(k in t or k in t_norm for k in [
        'memory-hygiene', 'ключей', 'мастер ключ', 'мастер-ключ',
        'master', 'keeper', 'хранитель', 'бэкап', 'backup',
        'уборк', 'cleanup', 'wiki', 'yonote', 'скаут',
        'scout', 'мониторинг', 'отчёт', 'daily', 'guard',
        'fixic', 'сервер', 'диагност', 'health', 'watcher',
        'ponytail',  # "Создан скилл Ponytail"
    ]):
        return 'Системное обслуживание'

    return 'Прочее'

# ── Aggregate ──────────────────────────────────────────────────────────
topics = defaultdict(lambda: {'cost': 0.0, 'tokens': 0, 'api_calls': 0,
                               'tool_calls': 0, 'models': set(), 'count': 0})
model_tokens = defaultdict(int)
model_api = defaultdict(int)
total_tokens = 0
total_cost = 0.0
total_api = 0
total_cache = 0

for r in rows:
    sid, title, source, model, inp, out, cr, cw, rt, tcc, apic, cost, started = r
    tok = (inp or 0) + (out or 0) + (cr or 0) + (cw or 0) + (rt or 0)
    total_cache += (cr or 0) + (cw or 0)
    cost_val = cost or 0.0
    topic = classify(title, source, started)

    topics[topic]['cost'] += cost_val
    topics[topic]['tokens'] += tok
    topics[topic]['api_calls'] += (apic or 0)
    topics[topic]['tool_calls'] += (tcc or 0)
    topics[topic]['models'].add(model)
    topics[topic]['count'] += 1

    model_tokens[model] += tok
    model_api[model] += (apic or 0)
    total_tokens += tok
    total_cost += cost_val
    total_api += (apic or 0)

# ── Print report breakdown ─────────────────────────────────────────────
for topic, data in sorted(topics.items(), key=lambda x: -x[1]['tokens']):
    pct = (data['tokens'] / total_tokens * 100) if total_tokens > 0 else 0
    emoji = '🔴' if pct > 40 else ('🟡' if pct > 10 else ('🔵' if pct > 1 else '⚪'))
    cost_rub = data['cost'] * 76.40  # will need live rate
    models_str = ', '.join(sorted(set(m.split('-')[-1] for m in data['models'])))
    print(f"{emoji} {topic} — {cost_rub:.0f}₽ ({pct:.0f}%)")
    print(f"  {data['count']} сессий · {data['api_calls']} API · {data['tokens']:,} токенов")
    print(f"  Модели: {models_str}")

# ── Model breakdown ────────────────────────────────────────────────────
print(f"\n=== MODEL BREAKDOWN ===")
for m, tok in sorted(model_tokens.items(), key=lambda x: -x[1]):
    pct = tok / total_tokens * 100 if total_tokens > 0 else 0
    mname = m.split('-')[-1]
    print(f"{mname}: {tok:,} токенов ({pct:.0f}%), {model_api.get(m,0)} API")

# ── Totals ─────────────────────────────────────────────────────────────
print(f"\n=== TOTALS ===")
print(f"Сессий: {len(rows)}")
print(f"API вызовов: {total_api}")
print(f"Токенов: {total_tokens:,}")
print(f"Затраты: ${total_cost:.4f} (только Pro)")
print(f"Кэш-токены: {total_cache:,} ({total_cache/total_tokens*100:.0f}%)")

# ── Estimated Flash cost ───────────────────────────────────────────────
flash_in = sum((r[4] or 0) for r in rows if 'flash' in r[3])
flash_out = sum((r[5] or 0) for r in rows if 'flash' in r[3])
flash_est = flash_in * 0.15/1e6 + flash_out * 0.60/1e6
print(f"Flash (оценка): ${flash_est:.4f} ({flash_in:,} in + {flash_out:,} out)")
```

## Known Limitations

- Cost data is estimated by the provider layer, not billed amounts
- Only sessions that completed get cost entries; interrupted/crashed sessions may be missing
- Cache tokens are counted but may not be costed the same across all providers
- Title keyword classification is heuristic — review names before presenting; adjust keywords if new project names appear
- **Unicode mixed-script titles**: session titles may contain Cyrillic-looking Latin characters (e.g. 'о' U+043E vs 'o' U+006F). The NFKC normalization in the classify function handles most cases, but visually-confusable characters may still cause misclassification. The `BIG_SESSIONS` dict (first pass) is the most reliable — add new recognizable titles there rather than relying on keyword matching alone.
- Only `api_call_count` is reliable for "N вызовов" in reports; `tool_call_count` includes internal function invocations and inflates the count
- **Subagent session grouping**: time-window approaches are fragile and day-specific. The two-pass (BIG_SESSIONS → keyword) approach avoids time-window grouping entirely. If subagent sessions without titles remain unclassified, accept `Прочее` rather than inventing time-based heuristics.
