---
name: cron-daily-report
description: Build and maintain automated daily cost-and-activity reports via cron. Covers log-parsing scripts for API token tracking, ruble conversion, session-search-based activity summaries, and the cronjob script+no_agent=False pattern for data-collection-then-summarization.
---

# Cron Daily Report

Automated daily digest that combines LLM API cost tracking with a human-readable activity summary. The report arrives every morning with:
- How many API calls were made, how many tokens consumed, the cost in rubles
- What tasks were accomplished, what's blocked, what needs attention

## Architecture

```
┌─ cron every 24h ─────────────────────────────────────┐
│ daily-report.sh (script)                              │
│   → greps agent.log for yesterday's API calls         │
│   → sums tokens per model + per topic                 │
│   → fetches live USD→RUB rate from open.er-api.com    │
│   → calculates cost in USD → RUB                      │
│   → outputs 3 sections: cost markdown, health JSON,   │
│     dashboard JSON                                    │
│                                                       │
│ cronjob tool injects script output → agent            │
│ agent runs session_search for activity                │
│ agent composes final compact UX/UI report             │
│ delivers to origin channel                            │
└───────────────────────────────────────────────────────┘

┌─ cron 04:30 (separate job) ──────────────────────────┐
│ collect-finance.sh → collect-finance.py               │
│   → runs daily-report.sh                              │
│   → extracts JSON block (---JSON_FOR_DASHBOARD---)    │
│   → appends to finance.json (90-day window)           │
│   → computes model_totals                             │
│   → deploys to /var/www/dashboard/finance.json        │
│   → preserves original usd_to_rub per day             │
│                                                       │
│ Dashboard Finance tab reads finance.json              │
│   → stat cards, model bars, daily chart, detail table │
└───────────────────────────────────────────────────────┘
```

### Key Pattern: `script` + `no_agent=False` (default)

The cronjob tool's `script` parameter runs first for data collection. Its stdout is injected into the agent's prompt as context. The agent then uses its LLM reasoning + session_search to compose the final narrative report.

```python
# cron creation
cronjob(
    action="create",
    schedule="15 4 * * *",
    name="Daily report",
    script="daily-report.sh",   # must live in ~/.hermes/scripts/
    prompt="Analyze the data above and compose report...",
    deliver="origin"
)
```

**Script path rule:** scripts MUST be in `~/.hermes/scripts/` and referenced by filename only, not absolute path. Symlinks work: `ln -sf /opt/data/scripts/daily-report.sh ~/.hermes/scripts/daily-report.sh`

### Report Format (UX/UI compact — user-approved 2026-06-21)

User wants ONE compact message that stands out from regular chat, with emoji markers, human commentary, and problem explanations. No bar charts (script still outputs them for dashboard but agent does not repeat them in Telegram).

```
📋 **ОТЧЁТ — 21 июня**
Курс: $1 = XX₽

⚡️ **РАБОТА ЗА ДЕНЬ**

🔴 Тема — X₽ (Y%)
_что делали — 1 строка курсивом_
N вызовов · XM токенов · Модели

🔵 Тема — X₽ (Y%)
_что делали — 1 строка курсивом_
N вызовов · XM токенов · Модели

💊 **ЗДОРОВЬЕ**
✅ Vault · ✅ DeepSeek
⚠️ RAM: свободно XMB (Y%)
⚠️ Диск: свободно XGB из YGB

📊 **ИТОГО:** N вызовов · XM токенов · X₽ ($Y)
V4 Pro: X% · V4 Flash: Y% · Кэш: Z%

💡 **ПРОБЛЕМЫ** (если есть — удалить секцию если нет)
• Проблема — что происходит и как исправили
```

**Formatting rules:**
- Telegram Markdown: `**жирный**` for headers, `_курсив_` for activity commentary
- Section separators: blank line between sections (no ═══ in actual output — those get stripped)
- Status: ✅ normal, ⚠️ attention, ❌ problem
- Cost emoji per topic: 🔴 >40%, 🟡 10-40%, 🔵 1-10%, ⚪ <1%
- Numbers: 141.1M format, spaces for thousands: `3 600`
- ONE line of italic commentary per topic — what was actually done
- Models on same line: `V4 Pro/V4 Flash`
- If no problems — omit 💡 section entirely
- NEVER add sign-offs, "с уважением", "вот отчёт"

**Delivery:** ONE message, no extras. The agent combines script cost data + session_search activity + health JSON into the template above.

## Log Parser Script

Hermes agent.log records API calls in this format:

```
API call #N: model=deepseek-chat provider=deepseek in=67336 out=88 total=67424 latency=4.7s
```

Each API call line also carries the session ID in brackets: `[20260612_065014_114f9bb8]`.

The parser must:
1. Filter lines by date (yesterday)
2. Regex-extract: session_id, model, provider, in_tokens, out_tokens, total_tokens
3. Group by session_id → sum calls, input/output tokens per session
4. Categorize each session into a named topic (CRM, Voice App, DevOps, etc.) by matching first user message against keyword rules
5. Sum tokens per topic → apply provider pricing → convert to local currency
6. Print per-topic breakdown + totals

### Two Regexes for session IDs (with cache field)

Main sessions (human dialog) — group 7 = cache-hit tokens:
```
\[(\d{8}_\d{6}_[a-f0-9]+)\] .*? API call #\d+: model=(\S+) provider=(\S+) in=(\d+) out=(\d+) total=(\d+) latency=[\d.]+s cache=(\d+)/(\d+)
```

Cron sessions — group 7 = cache-hit tokens:
```
\[(cron_[a-f0-9_]+)\] .*? API call #\d+: model=(\S+) provider=(\S+) in=(\d+) out=(\d+) total=(\d+) latency=[\d.]+s cache=(\d+)/(\d+)
```

### Topic Categorization

The parser categorizes each session by scanning its first user message for keywords. The function is a priority-ordered dict:

```python
keywords = {
    'CRM Лестницы / Mini App': ['лестниц', 'crm', 'spbstairs', 'stairs', 'канбан', 'сделк', 'клиент',
                                 'замерщик', 'изготовител', 'index.html', 'core-data'],
    'Подключение Telegram user-аккаунта': ['user-аккаунт', 'telethon', 'api_id', 'api_hash', 'andreStair'],
    'Архитектура и планирование': ['архитектур', 'планировщик', 'roadmap', 'ai office', 'структур'],
    'Голосовое приложение': ['voice', 'vosk', 'wake word', 'flutter', 'apk', 'голосов'],
    'Claude Code / Cloud Code': ['openrouter', 'claude code', 'cloud code'],
    'Чистка сервера': ['cleanup', 'чистк', 'уборк'],
    'Обновление Wiki Yonote': ['wiki', 'yonote', 'документ'],
    # ... more topics
}
```

Sessions that don't match any keyword fall into **'Прочие диалоги'** — the agent should name them manually in the final report.

### Provider Pricing Reference (DeepSeek — USD, June 2026)

All DeepSeek API prices are in **USD** (dollars), not CNY. The script fetches live USD→RUB rate at runtime.

| Model | Input ($/1M) | Cache-hit ($/1M) | Output ($/1M) | Relative cost |
|-------|-------------|-------------------|--------------|---------------|
| deepseek-chat (V3) | 0.014 | 0.014 | 0.028 | ×1 (cheapest) |
| deepseek-v4-flash | 0.14 | 0.0028 | 0.28 | ×10 |
| deepseek-v4-pro | 0.435 | 0.003625 | 0.87 | ×31 |

V4 Flash and V4 Pro have aggressive cache pricing — 50× and 120× cheaper than fresh input respectively. Cron sessions with 98% cache-hit rates are extremely cheap despite using V4 Pro.

**USD → RUB conversion:** fetched live via `open.er-api.com/v6/latest/USD` at each run. Fallback: $1 = 80 ₽. The exchange rate for each day is preserved in finance.json so historical ruble values remain consistent.

**Agent.log location:** The live agent log is at `$HERMES_HOME/logs/agent.log` (typically `/opt/data/logs/agent.log`), NOT `$HERMES_HOME/agent.log`. The script's `LOG_FILE` variable must point to the correct path.

### Script Output Sections (v2 — 2026-06-21)

The script now outputs THREE sections agents parse:

1. **Cost data** (markdown) — per-task breakdown, per-model breakdown, totals, bar chart
2. **---HEALTH---** (JSON) — server vitals: `ram_free_mb`, `ram_pct`, `disk_used`, `disk_total`, `vault` status
3. **---JSON_FOR_DASHBOARD---** (JSON) — structured data for finance.json collector

The cron agent reads sections 1+2, runs session_search for activity, and composes the final compact UX/UI report. The bar chart in section 1 is NOT repeated — it's for the dashboard only.

Health section example:
```json
{"ram_free_mb": 1664, "ram_total_mb": 3873, "ram_pct": 57.0, 
 "disk_used": "54G", "disk_total": "79G", "disk_pct": "72", 
 "vault": "ok"}
```

The agent maps these into human-readable status lines with ✅/⚠️/❌ markers.

### Emoji Cost Markers

Each topic gets an emoji based on its share of total daily cost:
| Share | Emoji |
|---|---|
| >40% (main task) | 🔴 |
| 10-40% (significant) | 🟡 |
| 1-10% (minor) | 🔵 |
| <1% (tiny) | ⚪ |

### Script Output

The script outputs everything in markdown: per-task breakdown → totals → bar chart. The cron agent never needs to duplicate cost data — just enrich with activity summary via session_search.

### Per-Task Cost Breakdown (User Requirement)

The user explicitly wants to see **how much money (RUB) was spent on EACH specific task**, not just the total. The report must show:

```
🔴 **Архитектура и планирование**
   Вызовов: 702 | Токенов: 141,110,206 | 831 ₽ (94.5%)

🔵 **CRM Лестницы / Mini App**
   Вызовов: 88 | Токенов: 3,602,228 | 22 ₽ (2.4%)
```

This lets the user evaluate cost-effectiveness per task. The script groups API calls by session → categorizes sessions into named topics → sums cost per topic.

### Complete Keyword Categorization Table

This is the full keyword table used in the daily-report.sh script for categorizing sessions. Each topic has multiple trigger words checked against the first message of the session (case-insensitive). The first match wins — order matters:

```python
keywords = {
    'CRM Лестницы / Mini App': ['лестниц', 'crm', 'spbstairs', 'stairs', 'mini app', 'app.spb',
                                  'stair-бизнес', 'amo', 'bitrix', 'index.html', 'core-data',
                                  'канбан', 'статус', 'сделк', 'клиент', 'замерщик', 'изготовител',
                                  'админ', 'рол', 'калькулятор', 'drag-and-drop'],
    'Подключение Telegram user-аккаунта': ['user-аккаунт', 'telethon', 'api_id', 'api_hash',
                                            'andreStair', 'sim-карт', 'номер телефона', '+7',
                                            'my.telegram.org', 'код подтвержден'],
    'Настройка ежедневного отчёта / расписания': ['отчёт', 'report', 'расписани', 'cron job',
                                                   'сколько обращений', 'чистку делаешь',
                                                   'напиши отчёт', 'продумай', 'расписание'],
    'Теннис / ACE / Миша': ['теннис', 'misha', 'миша', 'ace', 'tennis', 'скидк', 'fetch_discounts'],
    'Архитектура и планирование': ['архитектур', 'планировщик', 'roadmap', 'план работ',
                                    'спланируй', 'структур', 'ai office', 'agentes.md',
                                    'бизнес-машин', 'бизнес машин', 'конституци'],
    'Claude Code / OpenRouter / Cloud Code': ['openrouter', 'claude code', 'cloud code',
                                               'claude_deepseek'],
    'Домены / Reg.ru / Timeweb': ['reg.ru', 'regru', 'timeweb', 'домен', 'spbstairs.info',
                                   'beget', 'регистраци', 'dns', 'regru-domain'],
    'TokenDance / Китайские API': ['tokendance', 'китай', 'лин', '灵娟', 'eastai', 'sk-'],
    'VPN / Безопасность': ['vpn', 'туннель', 'прокси', 'безопасност'],
    'Figma / Дизайн': ['figma', 'дизайн', 'макет', 'прототип'],
    'Инфраструктура сервера': ['сервер', 'vault', 'port manager', 'caddy', 'docker', 'контейнер',
                                'nginx', 'демон', 'памят', 'диск', 'root'],
    'Голосовое приложение (Voice App)': ['voice', 'vosk', 'wake word', 'гермес', 'flutter',
                                          'apk', 'голосов', 'piper', 'stt', 'tts'],
    'Боты и токены': ['stair bot', 'stairsmaster', 'botfather', 'токен бот', 'telegram бот',
                       '@Germes', '@Stairsmaster'],
}
```

Sessions that don't match any keyword fall into **'Прочие диалоги'** — the agent should name them manually in the final report.

Cron sessions are identified by the `cron_` prefix in their session ID and matched by job ID substring:
- `4df` or `cleanup` → Чистка сервера
- `4c8` or `wiki` or `yonote` → Обновление Wiki Yonote
- `1fd` → Мониторинг супергруппы
- `c8c` → Ежедневный отчёт
- Everything else → Cron-задачи
```

Only store the first occurrence per session ID. The message text is then keyword-matched against topic names.

### Session API Call Regex (Actual Log Format — June 2026)

The agent.log API call lines have this format (timestamp + INFO + session_id in brackets):
```
2026-06-18 04:00:51,949 INFO [cron_4df896fc9c39_20260618_040049] agent.conversation_loop: API call #1: model=deepseek-v4-pro provider=deepseek in=23275 out=80 total=23355 latency=2.6s cache=23168/23275 (99%)
```

**Main sessions** (human Telegram dialogs):
```
\[(\d{8}_\d{6}_[a-f0-9]+)\]\s+agent\.conversation_loop:\s+API\s+call\s+#\d+:\s+model=(\S+)\s+provider=(\S+)\s+in=(\d+)\s+out=(\d+)\s+total=(\d+)\s+latency=[\d.]+s\s+cache=(\d+)/(\d+)
```

**Cron sessions** (scheduled jobs):
```
\[(cron_[a-f0-9_]+)\]\s+agent\.conversation_loop:\s+API\s+call\s+#\d+:\s+model=(\S+)\s+provider=(\S+)\s+in=(\d+)\s+out=(\d+)\s+total=(\d+)\s+latency=[\d.]+s\s+cache=(\d+)/(\d+)
```

Key differences from earlier versions: (1) `agent\.conversation_loop:` separator between session_id and "API call" — explicit match instead of `.*?`; (2) `\s+` between all fields — the log uses single spaces but `\s+` is more robust; (3) cache field is always present (no `?` optional) — all API calls since mid-June 2026 include `cache=M/N`.

Both must be matched separately — they use different ID formats.

Group captures:
- Group 1: session ID
- Group 2: model name
- Group 3: provider
- Group 4: input tokens (total, including cached)
- Group 5: output tokens
- Group 6: total tokens (in+out)
- Group 7: cache-hit tokens
- Group 8: cache-hit denominator (same as input when all are cached)

**Cost formula with cache-aware pricing:**
```python
non_cache_in = total_in - cache_hits
cost = (non_cache_in / 1_000_000 * INPUT_PRICE) + (cache_hits / 1_000_000 * CACHE_PRICE) + (total_out / 1_000_000 * OUTPUT_PRICE)
```

### UX/UI формат отчёта (v3 — 21.06.2026)

Отчёт теперь выводится в компактном человеко-читаемом формате с секциями:

```
📋 **ОТЧЁТ — ДД Месяц**
Курс: $1 = XX₽

⚡️ **РАБОТА ЗА ДЕНЬ**
🔴 Тема — X₽ (Y%)
_что делали (1 строка)_
N вызовов · XM токенов · Модели

🔵 Тема — X₽ (Y%)
_что делали (1 строка)_
N вызовов · XM токенов · Модели

💊 **ЗДОРОВЬЕ**
✅ Vault · ✅ DeepSeek
⚠️ RAM: XMB свободно / Диск: YGB

📊 **ИТОГО:** N вызовов · XM токенов · X₽
V4 Pro: X% · V4 Flash: Y% · Кэш: Z%

💡 **ПРОБЛЕМЫ** (если есть — коротко словами)
```

Правила:
- Telegram Markdown: **жирный**, _курсив_, `моноширинный`
- Разделители секций: ═══
- Статусы: ✅ норма, ⚠️ внимание, ❌ проблема
- Доллар-эмодзи затрат: 🔴 >40%, 🟡 10-40%, 🔵 1-10%, ⚪ <1%
- Числа сокращать: 141.1M, 3 600 (разряды через пробел)
- Если проблем нет — секцию ПРОБЛЕМЫ не выводить
- ОДНО сообщение, без дополнительных
- БЕЗ подписей «вот отчёт», «с уважением»

Скрипт daily-report.sh выводит три секции:
1. MARKDOWN — стоимость по задачам + моделям + итоги
2. ---HEALTH--- (JSON: vault, ram, disk)
3. ---JSON_FOR_DASHBOARD--- (для finance collector)

### Bash Heredoc Trap: F-Strings with Slice Notation

When embedding Python in a bash heredoc, f-strings containing slice notation like `{sid[:25]}` cause bash errors because bash interprets `[:25]` as an array expansion. 

**ALWAYS use single-quoted heredoc delimiters** to prevent bash interpolation:

```bash
python3 << 'PYEOF'
# Python code here — bash won't touch f-strings or braces
print(f"Session: {sid[:25]}...")   # works with 'PYEOF'
PYEOF
```

Without the single quotes (`python3 << PYEOF`), this line errors with `{sid[:25]}...: command not found`.

## Reference Script

The complete daily report script lives at:
- Canonical: `/opt/data/skills/devops/cron-daily-report/scripts/daily-report.sh` (skill copy)
- Runtime: `/opt/data/scripts/daily-report.sh` (active copy)
- Cron symlink: `~/.hermes/scripts/daily-report.sh` → runtime copy

Supporting references:
- [UX/UI Report Template](references/report-template-ux-ui.md) — approved compact format
- [Cron Optimization](references/cron-optimization.md) — frequency tuning, dead job cleanup, Vault watchdog pattern
- [Cron Job ID Reference](references/cron-job-ids.md) — gateway mappings
- [Finding Sessions by Date](references/finding-sessions-by-date.md) — grep-based fallback
- [Finance Dashboard Integration](references/finance-dashboard-integration.md) — dashboard wiring

Key capabilities:

- Parses agent.log for yesterday's API calls grouped by session
- Extracts first message per session via regex on `conversation turn: msg='...'` lines
- Categorizes into named topics using keyword matching
- Calculates cost per topic (USD → RUB via live exchange rate)
- Outputs THREE sections: cost markdown, ---HEALTH--- JSON, ---JSON_FOR_DASHBOARD---
- Health section checks: Vault (curl localhost:8766), RAM (free -m), disk (df -h)
- Handles BOTH main dialogs and cron session formats
- The cron agent composes final compact UX/UI report from script data + session_search

### Required Post-Processing by Cron Agent

The script ONLY outputs the **cost/stats section**. The cron agent must then:

1. Read the script output from context
2. Call `session_search()` to find what sessions were active yesterday
3. From those sessions, extract what the user said and produce the **activity summary** section:

```
**Чем занимались:**
• CRM Лестницы — ✅ доработали редизайн
• Telegram user-аккаунт — ✅ подключили @AndreStair
• Архитектура — ✅ составили регламент пре-ворк
• Голосовое приложение — ⏸ на паузе
```

4. Combine both sections into the final message and deliver

### Critical implementation detail: bash heredoc with Python

Because bash interprets `{sid[:25]}` as an array expansion, all f-strings containing slice operations MUST use the `'PYEOF'` (quoted) heredoc delimiter to prevent bash interpolation:

```bash
python3 << 'PYEOF'
# Python code here — bash won't touch f-strings or braces
print(f"Session: {sid[:25]}...")
PYEOF
```

Without the single quotes around PYEOF, bash will error on any f-string containing `[:N]` syntax.

## Setup Steps

1. Create the parser script at `~/.hermes/scripts/daily-report.sh` (or symlink from `/opt/data/scripts/`)
2. Create the cron job:
   ```
   cronjob(
       action="create",
       schedule="15 4 * * *",  # 04:15 daily (after cleanup at 04:00)
       name="Ежедневный отчёт за день",
       script="daily-report.sh",
       prompt="[prompt with format instructions + instructions to enrich with session_search]",
       deliver="origin"
   )
   ```
3. First run happens at next scheduled time — test immediately with `cronjob(action="run", job_id="...")`

## Cron Prompt Pattern (UX/UI format — user-approved 2026-06-21)

```text
Составь ежедневный отчёт за ВЧЕРАШНИЙ день в компактном UX/UI-формате.

ШАГ 1. Запусти скрипт: bash ~/.hermes/scripts/daily-report.sh
Он выдаст три секции:
— Стоимость по задачам + моделям + итоги + график (MARKDOWN)
— ---HEALTH--- (JSON: vault, ram, disk, ports)
— ---JSON_FOR_DASHBOARD--- (игнорируй)

ШАГ 2. Вызови session_search() чтобы найти чем занимались вчера (ключевые слова по темам из отчёта). Добавь ОДНУ короткую строку-комментарий к каждой задаче — что именно делали.

ШАГ 3. Скомпонуй ОДНО сообщение строго по шаблону ниже.

═══ ШАБЛОН (жёстко) ═══

📋 **ОТЧЁТ — ДД Месяц**
Курс: $1 = XX₽

⚡️ **РАБОТА ЗА ДЕНЬ**

🔴 Тема — X₽ (Y%)
_что делали — 1 строка_
N вызовов · XM токенов · Модели

🔵 Тема — X₽ (Y%)
_что делали — 1 строка_
N вызовов · XM токенов · Модели

💊 **ЗДОРОВЬЕ**
✅ Vault · ✅ Порты
⚠️ RAM: свободно XMB (Y%)
⚠️ Диск: свободно XGB из YGB

📊 **ИТОГО:** N вызовов · XM токенов · X₽ ($Y)
V4 Pro: X% · V4 Flash: Y% · Кэш: Z%

💡 **ПРОБЛЕМЫ** (если есть — коротко словами)
• Проблема — что происходит и как исправили/планируем

ПРАВИЛА ФОРМАТИРОВАНИЯ:
— Telegram Markdown: **жирный**, _курсив_, `моноширинный`
— Разделители секций: ═══ (три знака равно)
— Статусы: ✅ норма, ⚠️ внимание, ❌ проблема
— Доллар-эмодзи затрат: 🔴 >40%, 🟡 10-40%, 🔵 1-10%, ⚪ <1%
— Для каждой темы — ОДНА строка курсивом с сутью работы
— Числа сокращай: 141.1M, 3 600 (разряды через пробел)
— Если проблем нет — секцию ПРОБЛЕМЫ не выводи
— ВСЕГДА 1 сообщение, без дополнительных
— НИКАКИХ "вот отчёт", "с уважением", подписей

Доставь сюда.
```

## Pitfalls

- **Memory tool is UNAVAILABLE in cron sessions.** The `memory` tool returns `{"error": "Memory is not available..."}` when called from a cron context. Do not rely on it for report generation — use file reads and session_search instead.
- **Port checks invisible from inside containers.** `ss -tln` inside the Hermes container cannot see host-level ports (8642, 8085, 8760). The health section of the script only checks Vault (localhost:8766), RAM, and disk. Do not include port status in the 💊 ЗДОРОВЬЕ section of the Telegram report — use only what the ---HEALTH--- JSON provides.
- **Vault health is the key infrastructure signal.** If `vault: "down"` in the health JSON, flag it as ❌ and mention the watchdog should recover it. The Vault watchdog cron (every 5m, no_agent) auto-restarts it.
- **FTS5 cannot search raw date strings.** `session_search(query="20260615")` returns zero results because FTS5 tokenizes the date as a number, not a string. Use topic keywords (e.g. `crm OR stairs OR замер OR yonote`) to find sessions instead of date patterns. See [references/finding-sessions-by-date.md](references/finding-sessions-by-date.md) for grep-based fallback techniques when the activity is heavily in «Прочие диалоги» and topic keywords alone don't surface the right sessions.
- **Multi-gateway session fragmentation.** `session_search` only indexes sessions from the MAIN gateway (`default` profile). Sessions from secondary gateways (e.g. `gateway-office`) are stored in separate session DBs at `/opt/data/gateway-office/sessions/sessions.json` and are NOT discoverable via `session_search`. This affects cron jobs that run on secondary gateways — notably Yonote wiki updates (`4c88b5c5d6d2`) and server cleanup (`4df896fc9c39`). When the activity summary comes up empty for these jobs, fall back to `grep` on `/opt/data/logs/agent.log` to find their outcomes. The agent.log records completion status and errors for ALL gateways in a unified stream. See [Cron Job ID Reference](references/cron-job-ids.md) for the full mapping of ID prefixes → gateways → recovery commands.
- **Script path is RELATIVE ONLY.** The `script` parameter accepts ONLY a bare filename — no paths, no `../`, no `~`. Files MUST be in `~/.hermes/scripts/`. If your script lives elsewhere, symlink it: `ln -sf /opt/data/scripts/daily-report.sh ~/.hermes/scripts/daily-report.sh`. Absolute paths in the script field cause an immediate error at cron creation time.
- **Runtime script may be a STALE STUB.** The canonical copy lives at `/opt/data/skills/devops/cron-daily-report/scripts/daily-report.sh`. The runtime symlink `~/.hermes/scripts/daily-report.sh` may point to an older placeholder. Verify with `diff` and update the symlink if the runtime copy is outdated. **Deploy command:** `cp /opt/data/skills/devops/cron-daily-report/scripts/daily-report.sh /opt/data/scripts/daily-report.sh && ln -sf /opt/data/scripts/daily-report.sh ~/.hermes/scripts/daily-report.sh`. Run this after every canonical script update.
- **Agent.log location** — the real path is `/opt/data/logs/agent.log` (HERMES_HOME/logs/agent.log), NOT `HERMES_HOME/agent.log`. The script stub at `~/.hermes/scripts/daily-report.sh` references the wrong path — ensure the canonical copy is deployed to the runtime location.
- **Cache tokens dominate cost in cron sessions.** DeepSeek caches the system prompt aggressively — typical cron sessions see 95-99% cache-hit rates. The cost formula MUST separate cache-hit tokens (billed at ~¥0.25/M) from fresh input tokens (billed at ¥1/M) or the cost will be overestimated by 3-4x.
- **Pricing changes over time** — update the PRICES dict when providers change rates.
- **Currency conversion is approximate** — CNY-to-RUB rate fluctuates. Store the rate in the script and update periodically.
- **The script runs BEFORE the agent prompt.** Its stdout is injected as context. The script now outputs the FULL cost section (per-task breakdown + totals + bar chart) so the agent only needs to add activity info via session_search. If the script has no output (no API calls yesterday), the agent runs with empty cost context — handle gracefully in the prompt.
- **User-confirmed report format:** Cost breakdown with per-task RUB values FIRST (from script), then activity summary (from agent's session_search). The agent must NOT duplicate or overwrite the cost data the script already produced.
- **Two separate regex patterns are needed** for API call extraction: one for main sessions (`\d{8}_\d{6}_[a-f0-9]+`) and one for cron sessions (`cron_[a-f0-9_]+`). These have different ID formats and appear in different line contexts.
- **Bash heredoc trap** — f-strings with slice notation (`{sid[:25]}`) break under unquoted heredoc delimiters. Always use `python3 << 'PYEOF'` (single-quoted delimiter) to suppress bash expansion.
- **CRITICAL: Shell variables must be EXPORTED for Python subprocess.** The script sets `YESTERDAY=$(date ...)` and `LOG_FILE=...` as bash variables, but the embedded Python reads them via `os.environ.get()`. Bash variables are NOT inherited by the Python subprocess without `export`. This causes `os.environ.get('YESTERDAY')` to return `None` (defaulting to `'2026-06-12'`) and the script always reports 0 API calls. Always use `export YESTERDAY=...` and `export LOG_FILE=...` BEFORE the `python3 << 'PYEOF'` heredoc.
- **Agent log rotates daily.** Hermes rotates `agent.log` → `agent.log.1` at midnight. When the daily report runs at 04:15, the current `agent.log` only has today's data — yesterday's is in `agent.log.1`. The script must check rotated logs. Pass all candidate files: `LOG_FILES="/opt/data/logs/agent.log /opt/data/logs/agent.log.1"` and iterate in Python. Use `fileinput.input(log_files.split())` for transparent multi-file reading.
- **Cron first-message regex mismatch.** The `cron_msg_pattern` expects `msg='...'` on the same line, but cron session first messages may appear in a different format. The `first_msg_pattern` (`conversation turn: .*? msg=`) works for human sessions; cron sessions need the pattern tested against actual log format. If first-message extraction fails, categorization falls back to session ID only.
- **API call regex: prefer explicit agent.conversation_loop separator.**
- **Live exchange rate preserves per-day history.** The script fetches USD to RUB via open.er-api.com on every run. The rate is stored in finance.json alongside the day's data. When the finance collector re-runs for an existing day, it preserves the original usd_to_rub rate and recalculates ruble values with that rate.
- **JSON output block for dashboard.** The script appends a JSON block after the markdown report (delimited by `---JSON_FOR_DASHBOARD---`). The collect-finance.py collector parses this block to feed the dashboard Finance tab. Do not remove or reformat this block.
- **Finance collector cron job.** A separate cron at 04:30 (db5af26b5efa) runs collect-finance.sh which calls daily-report.sh, extracts the JSON block, and appends to finance.json. Scripts: /opt/data/scripts/collect-finance.py + collect-finance.sh. Symlink: ~/.hermes/scripts/collect-finance.sh.
- **Dashboard Finance tab** — reads finance.json. Full integration details: [references/finance-dashboard-integration.md](references/finance-dashboard-integration.md).
