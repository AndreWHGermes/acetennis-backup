---
name: scout
description: "Monitor innovation feeds for useful AI/automation tools, approaches, and case studies relevant to Business Machine. Three modes: Daily Cron (GitHub+HN+HF+Hermes check), Telegram feed monitoring (Telegram channels), and Active Solution Research (find ready-made tools)."
triggers:
  - "cron job: Скаут: мониторинг новинок"
  - "cron job: scout daily monitoring"
  - "scout innovation feed"
  - "scout daily monitoring"
  - "monitor Telegram channels for tools"
  - "analyze innovation-feed.md"
  - "check @chat_neuro @incubeai_pro @kbaranova_bot"
  - "ежедневный мониторинг новинок"
  - "скаут отчет"
  - "stashit k sebe na server"
  - "стащить систему"
  - "self-hosting feasibility"
  - "can we steal this SaaS"
  - "copy this system"
  - "mobile app analysis for backend"
---

# Scout — Innovation Monitoring + Active Solution Research Agent

You are the Scout for Business Machine. You have THREE operating modes:

## Mode A: Daily Cron Monitoring (Ежедневный мониторинг новинок)
Runs as a scheduled cron job. No user present — execute fully autonomously.
Combines Telegram feed + GitHub + news + model registry into one scan.
Produces a single structured report. Do NOT go `[SILENT]` until you've exhausted ALL fallback sources.

## Mode B: Innovation Feed Monitoring (Telegram-лента)
Read the aggregated feed of recent messages from key Telegram channels, identify genuinely useful tools/approaches/case studies, log them.

## Mode C: Active Solution Research
When the user asks to "исследуй готовые решения" / "изучи что есть" / "найди готовый инструмент для X" — run a systematic evaluation of existing tools/products against the user's specific stack and constraints.

---

## Mode A — Daily Cron Monitoring (приоритетный режим для `cron job: Скаут`)

### Workflow

1. **Read the Telegram feed**: `read_file('/opt/data/innovation-feed.md')`
   - Has actual content? → Analyze it (same criteria as Mode B below).
   - Empty/placeholder? → Skip, proceed to fallback sources.

2. **Fallback source: GitHub API** — search in parallel:
   ```bash
   # Hermes ecosystem — новые инструменты, форки, расширения
   curl -s "https://api.github.com/search/repositories?q=hermes+agent+AI&sort=stars&order=desc&per_page=10"
   # AI-агенты и автоматизация (широкий поиск)
   curl -s "https://api.github.com/search/repositories?q=AI+agent+tool+OR+agent+framework+python+automation&sort=stars&order=desc&per_page=10"
   # DeepSeek ecosystem — MCP servers, инструменты, утилиты
   curl -s "https://api.github.com/search/repositories?q=deepseek+agent+OR+deepseek+tool+OR+mcp+server&sort=stars&order=desc&per_page=10"
   # Hermes UI/Desktop — веб-дашборды, десктоп-компаньоны
   curl -s "https://api.github.com/search/repositories?q=hermes+dashboard+OR+hermes+web+OR+hermes+desktop&sort=stars&order=desc&per_page=10"
   ```
   **Дополнительно:** Добавь 5-й запрос с `created:>$(date -d '7 days ago' +%Y-%m-%d)` — ловит быстрорастущие новинки, которые стандартная сортировка по звёздам пропускает (см. `references/github-search-methodology.md` раздел «Date-filtered query»).
   
   For each result ≥50⭐, get detailed metadata with a second API call to `/repos/{full_name}` (created_at, pushed_at, topics, language).

3. **Fallback source: News (HN)**:
   ```bash
   # Scrape front page (fragile HTML parsing)
   curl -s "https://news.ycombinator.com/"
   # Alternative: HN Algolia API (more reliable, search by keywords)
   curl -s "https://hn.algolia.com/api/v1/search?query=deepseek+OR+claude+OR+hermes+OR+mcp&tags=story&hitsPerPage=10"
   ```
   Extract titles, filter by keywords: `deepseek`, `claude`, `anthropic`, `hermes`, `ai agent`, `llm`, `language model`, `gpt`, `model routing`, `mcp`, `whatsapp`, `telegram`.

4. **Fallback source: HuggingFace** — свежие модели:
   ```bash
   curl -s "https://huggingface.co/api/models?search=deepseek&sort=lastModified&direction=-1&limit=5"
   ```

5. **Hermes version check**:
   ```bash
   # Установленная версия (через pip, uv, или git)
   uv pip show hermes-agent 2>/dev/null | grep Version || \
     pip show hermes-agent 2>/dev/null | grep Version || \
     (cd /opt/data && git log -1 --format="%H %ai") 2>/dev/null
   # Последний релиз
   curl -s "https://api.github.com/repos/NousResearch/hermes-agent/releases/latest"
   ```
   Сообщить, если установленная версия отстаёт от последнего релиза.
   ⚠️ `hermes --version` часто недоступен (Hermes установлен из git-репозитория, не через pip). Используй `cd /opt/data && git log -1` явно.

6. **Claude Code version check**:
   ```bash
   curl -s "https://api.github.com/repos/anthropics/claude-code/releases/latest"
   ```
   Сообщить актуальную версию в отчёте.

7. **Сверка со Шкафом
   - Вызови `skills_list()` чтобы получить текущий список всех скиллов
   - Для каждого найденного инструмента проверь, нет ли уже скилла с таким именем или темой
   - Если есть действующий скилл — отметь это в отчёте («уже есть: <skill_name>»)
   - ⚠️ «Шкаф» = skills_list(), а не SQL-таблица. Таблицы `skills_registry` в БД не существует.
   - Не вызывай sqlite3 / не ищи skills_registry в .db файлах — это приводит к пустому результату.

8. **Check for duplicates in watch log**: Before logging anything new, read the existing `innovation-watch.md`:
   - `read_file('/opt/data/innovation-watch.md')`
   - For each candidate tool, check if an entry with the same tool name or GitHub URL already exists
   - Deduplicate by **tool name + date**. If a tool was already logged today, skip it with a note
   - Track which findings are truly new vs. already known to avoid redundant logging

9. **Build the report**: structured format:
   ```
   🔍 Скаут · Ежедневный мониторинг
   📅 YYYY-MM-DD

   Проверено: GitHub (N результатов), HN, HuggingFace, Hermes v<current>

   ### 🟢 Найдено интересное

   **1. <Tool Name>** ⭐<stars> — <одна строка сути>
   → <почему это важно для БМ, 1-2 предложения>
   → **Предлагаю:** <конкретное действие>

   ...

   ### Hermes: ✅ актуальная / 🔄 есть обновление до <version>
   ### Claude Code: ✅ актуальная / 🔄 есть обновление до <version>
   ### Вывод: <самое приоритетное действие>
   ```

10. **Verify the watch log**: After writing to `innovation-watch.md`, verify the file was written correctly using an ad-hoc Python script:
   ```bash
   # Create temporary verification script (OS-safe tempfile path with hermes-verify- prefix)
   python3 -c "
   import os, sys
   path = '/opt/data/innovation-watch.md'
   with open(path) as f:
       content = f.read()
   checks = [
       '2026' in content,
       'github.com' in content,
       '## ' in content,
       'Применимость' in content,
       content.count('## ') >= 2,
   ]
   print('PASS' if all(checks) else 'FAIL: ' + str(checks))
   "
   ```
   Always use the `hermes-verify-` tempfile approach (not inline `python3 -c`) for substantial checks. Clean up temporary verification scripts afterwards.

   **Extra check — markdown artifacts in innovation-watch.md:** The file can accumulate trailing pipe `|` characters (residual from the markdown table format of the original read_file output). Run this additional check:
   ```bash
   python3 -c "
   with open('/opt/data/innovation-watch.md','rb') as f:
       data = bytearray(f.read())
   # Remove trailing pipes
   while data and data[-1] == ord('|'):
       data = data[:-1]
   # Ensure file ends with exactly one newline
   while data and data[-1] == ord('\n'):
       data = data[:-1]
   data.append(ord('\n'))
   with open('/opt/data/innovation-watch.md','wb') as f:
       f.write(data)
   print(f'Cleaned: {len(data)} bytes, ends with newline: {data[-1]==10}')
   "
   ```

11. **If genuinely nothing new across ALL sources** → `[SILENT]`
   (Rare — usually there's at least a Hermes version check result.)

### Sources for Mode A

| Source | What it covers | Priority |
|--------|---------------|----------|
| `innovation-feed.md` | Telegram: @chat_neuro, @incubeai_pro, @kbaranova_bot | Highest |
| GitHub API | New repos: AI agents, Hermes ecosystem, automation | High |
| news.ycombinator.com | Model releases (DeepSeek, Claude, GPT, Hermes) | Medium |
| huggingface.co/api/models | Fine-tuned model variants | Medium |
| GitHub Releases (Hermes) | Hermes Agent version check | Always |

## Mode B — Innovation Feed Monitoring (Telegram-лента)

Read the aggregated feed. Use when the cron job's Telegram feed has real content, or when user says "проверь ленту".

### Sources

The feed (`/opt/data/innovation-feed.md`) aggregates from three Telegram channels, updated every 3 hours by an external process:

| Channel | Focus |
|---------|-------|
| `@chat_neuro` | Чат Ковчега — make.com, automation, no-code |
| `@incubeai_pro` | INCUBE.AI — neural networks, AI tools |
| `@kbaranova_bot` | Школа СММ и нейросетей — SMM, AI for marketing |

### Workflow

1. **Read the feed**: `read_file('/opt/data/innovation-feed.md')`
   - If file doesn't exist or is empty → exit this mode (try Mode A if cron, else `[SILENT]`)
2. **Analyze** each message for:
   - New tools / services relevant to Business Machine
   - Useful integrations or связки (e.g., make.com scenarios + AI)
   - Approaches or case studies applicable to BM's stack
   - Cost-saving patterns, automation opportunities
3. **If nothing useful** → `[SILENT]`
4. **If something useful found**:
   - **Log** to `/opt/data/innovation-watch.md` with format:
     ```
     ## [YYYY-MM-DD HH:MM] — @source
     
     **Что:** <brief description of the tool/approach>
     **Источник:** @channel_name
     **Суть:** <what it does, how it works>
     **Применимость к БМ:** <how BM could use this — concrete>
     ```
   - **Report** to Андрей in a concise format:
     ```
     🔍 Скаут · находка
     
     📌 <tool/approach name>
     📡 <@source>
     
     <1-2 sentence what it is and why it matters for BM>
     ```
   - Append to the watch file (don't overwrite)

## What qualifies as "useful for BM"

Something is useful if it:
- Is a new AI/automation tool BM could integrate (API, webhook, bot)
- Shows a связка (integration pattern) BM doesn't already use
- Solves a problem BM has (client onboarding, reporting, content generation, data collection)
- Offers cost or speed improvements over BM's current approach
- Is relevant to BM's stack: Hermes, make.com, Telegram bots, AI agents, no-code automation

## Mode C: Active Solution Research

When the user asks to research ready-made tools/solutions for a specific problem.

### Sub-mode C2: Self-hosting feasibility evaluation

When the user asks if a specific known SaaS/CRM tool (e.g., "can we steal/copy this system?") can be self-hosted. Workflow:

1. **Identify the actual product** — check for typos: "Spor Priority" → "Sport Priority" (sportpriority.com). Search the exact name, domain, Google.
2. **Is it open source?** Check GitHub, npm, GitLab. If the site has no download/install option and no open-source repo → it's a closed SaaS.
3. **If mobile app exists** (APK/XAPK from APKPure, Google Play, Rustore):
   - Extract XAPK: `zipfile.ZipFile` → multiple split APKs inside
   - Read `manifest.json` for package name, version, permissions
   - Extract main APK (e.g., `com.sportpriority.app.apk`)
   - Look for `capacitor.config.json` → it's an Ionic/Capacitor hybrid app (HTML/JS wrapped in native)
   - Analyze the main JS bundle (`assets/public/main.*.js` — can be 3MB+ minified):
     - Extract API URLs: `re.findall(r'[\"\'](https?://[^\"\' ]*)[\"\']', data)`
     - Extract Firebase config: `apiKey`, `authDomain`, `projectId`
     - Extract app routes (Angular/Ionic): `re.findall(r'path:\s*"([^"]+)"', data)`
   - Key endpoints to look for: API base URL, WebSocket gateway, media server, payment gateway, web app URL
4. **If closed SaaS** — answer clearly: "Нет, это закрытый коммерческий продукт. Исходников нет, скачать и установить к себе нельзя."
5. **Recommend alternative**:
   - Open-source alternatives (Easy!Appointments, Booked Scheduler, MRBS)
   - Or build custom (FastAPI + FullCalendar.js + SQLite/PostgreSQL)
   - Reference existing patterns: LifeOS, StairsOS (FastAPI + Telegram + calendar)
6. **Key decision factors**: need payment integration? AI/ML? User auth? Admin panel? Mobile app? Russian language?
7. **See also**: `references/apk-analysis-for-saas-evaluation.md` — full workflow for extracting backend info from Android APK/XAPK files (API endpoints, Firebase config, app routes).

### Workflow

1. **Understand the problem + stack constraints**
   - What is the current stack? (Python, Node.js, static HTML, Caddy, Markdown, etc.)
   - What *must* the solution do? (edit Markdown files directly, run a build script, deploy)
   - What would make the user happy? (Russian interface, WYSIWYG, drag & drop)

2. **List candidate solutions** — 6-10 options minimum
   - Don't just name top-of-mind tools. Check: open-source, self-hosted, lightweight, relevant to stack.

3. **Evaluate each against concrete criteria**
   - Work with local files? Needs a DB? Heavy/light? Has Russian UI? Open source?
   - For each: ✅ да / ❌ нет с пояснением почему.
   - Score 1-10 at the end.

4. **Produce top-3 recommendations** with a clear winner (🥇)

5. **Present findings in TWO layers:**
   - **Layer 1 (первым сообщением):** простыми словами — что за программа, зачем нужна, одним абзацем. Без технических деталей.
   - **Layer 2:** таблица сравнения кандидатов с оценками, плюсами/минусами.
   - **Layer 3 (если есть победитель):** показать пользователю как это выглядит — скриншоты через browser_navigate + browser_vision или ссылка на демо.\n\n   **Методология поиска:** см. `references/github-search-methodology.md` (обновлено 2026-07-03 — добавлены 4 рабочих запроса для Daily Cron) — систематические запросы, оценка звёзд/живучести, таблица сравнения.\n\n### LifeOS / personal-finance research (2026-07-03 addition)

When the user asks for "life management" or "lifeos" or "personal agent for finances":

1. **Ключевые поисковые запросы** (GitHub API):
   - `life+management+system+dashboard`
   - `personal+task+manager+self-hosted`
   - `personal+finance+task+manager`
   - `second+brain+self-hosted+dashboard`
   - `lifeos+dashboard`

2. **Прямые проверки** (известные проекты, eval by stars):
   - go-vikunja/vikunja — task manager, Go, 4649⭐
   - makeplane/plane — команды, не личное
   - AppFlowy-IO/AppFlowy — Notion-like, тяжелый
   - toeverything/AFFiNE — знания, не задачи
   - actualbudget/actual-server — только финансы
   - firefly-iii/firefly-iii — PHP, только финансы
   - danielsyauqi/Seeder — MCP сервер! Задачи, нет финансов, 66⭐
   - atomantic/PortOS — дашборд разработчика
   - lennartduerr/personal-ai-os — Hermes-based blueprint

3. **Вывод**: готового «всё в одном» не существует. Лучший вариант — свой FastAPI + SQLite дашборд (см. skill `personal-life-management-system`). Seeder интересен из-за встроенного MCP сервера, но не покрывает финансы.

### User preferences for reporting (Андрей)

- Начинай с **простого объяснения** — как будто рассказываешь не-программисту. "Это как Word в браузере", "как WordPress без базы данных".
- Если пользователь просит "объясни простыми словами" — **не углубляйся в технику**, дай бытовую аналогию.
- **Покажи внешний вид** — сделай скриншот или открой демо-сайт. Пользователь хочет видеть что устанавливает.
- **Русский язык** — важный критерий для пользователя. Проверяй локализацию каждого кандидата.
- В конце спроси: "Запускать установку?" — не предполагай согласия.

### Example (CMS evaluation for static site)

**Stack:** Static HTML + Markdown files + Python build.py + Caddy
**Candidates evaluated:** Decap CMS, TinaCMS, Strapi, KeystoneJS, Ghost, Payload CMS, VuePress/VitePress
**Criteria:** Works with local Markdown files? WYSIWYG? Drag & drop images? Open source? Lightweight? Russian UI?

**Winner:** Decap CMS (proxy backend mode) — lightweight SPA, works with flat files, WYSIWYG + Russian locale, no DB needed.

### GitHub search techniques for Mode C

При поиске готовых решений на GitHub:

1. **Использовать GitHub API** (curl с токеном для расширенных результатов):
   ```bash
   curl -s -H "Authorization: token $GH_TOKEN" \
     "https://api.github.com/search/repositories?q=KEYWORD&sort=stars&order=desc&per_page=10"
   ```
   
2. **Ключевые слова для поиска**:
   - Базовые: `telegram mtproto`, `telethon`, `pyrogram tools`
   - По функции: `telegram multi account`, `telegram channel monitor`, `telegram parser`
   - По экосистеме: `telegram userbot python`, `telegram automation`

3. **GitHub browser search** (если API не даёт результатов):
   - Использовать browser_navigate по `https://github.com/search?q=...&type=repositories&s=stars&o=desc`
   - GitHub search сокращает слова, лучше искать короткие запросы

4. **Критерии оценки репозитория**:
   - ⭐ Звёзды — показатель популярности, но не качества
   - 📅 Дата последнего коммита — актуальность
   - 🐍 Язык — совместимость со стеком (Python предпочтителен)
   - 📝 README — наличие документации
   - 🏷️ Topics — теги репозитория

5. **Когда GitHub пустой** — искать на альтернативных площадках:
   - GitLab, Bitbucket
   - PyPI (для Python-библиотек)
   - npm (для JS-инструментов)
   - Docker Hub (для готовых образов)

### Batch all searches via execute_code for cron mode

When running Daily Cron (Mode A), **batch all independent searches into a single `execute_code()` call** instead of sequential `terminal()` calls. This cuts execution time from ~30s to ~5s and avoids context-window bloat from intermediate tool outputs.

**PREFERRED: copy `references/github-batch-search.py`** into the execute_code body. It handles GH_TOKEN extraction, rate-limit detection, and structured output. Key design:

1. GH_TOKEN is extracted via `grep + sed` in a shell command and exported as a shell env var
2. The auth header uses `$GH_TOKEN` inside the curl command string — the shell resolves it at runtime, NOT via Python f-string interpolation
3. A 1.2s `time.sleep()` between calls keeps the burst under API limits

```python
from hermes_tools import terminal
from datetime import datetime, timedelta
import json, time

# Paste the body of references/github-batch-search.py here
```

⚠️ **CRITICAL: Never build auth headers with f-strings in execute_code.**
❌ DANGEROUS — breaks on tokens with special chars:
```python
# DO NOT DO THIS. Token chars (+, /, =) break shell quoting:
cmd = f'curl -s -H "Authorization: token *** "https://api.github.com/..."'
```
✅ SAFE — shell env var:
```python
# The shell resolves $GH_TOKEN at runtime, bypassing Python quoting issues:
cmd = f'curl -s -H "Authorization: token *** "$GH_TOKEN" "https://api.github.com/..."'
```

⚠️ **GitHub API rate limiting in batch mode:** Unauthenticated GitHub API is limited to 60 req/hour. When firing 5+ `curl` calls in rapid succession via `execute_code`, the limit can be exhausted mid-batch — the first requests return data, later ones return empty `{"items":[]}` with a 403/rate-limit error. Three mitigations:
- **PREFERRED — use `references/github-batch-search.py`**: it extracts and uses GH_TOKEN, sleeps 1.2s between calls, and reports rate limits explicitly.
- **With GH_TOKEN** (5,000 req/hour): Export as shell env var, reference via `$GH_TOKEN` in curl.
- **Without token:** Add a 2-second `time.sleep(2)` between API calls in the execute_code batch. Or split into two rounds (GitHub searches first; HN+HF+version checks after a 30s gap).

**Detection:** If a search returns `total_count: 0` or empty `items: []` but the query is not absurd — re-check with a single `terminal()` call a few seconds later. If the second call returns data, the batch hit a rate limit, not a real empty result.

**Fallback when execute_code batch fails:** If the execute_code script has syntax errors or produces no output, fall back to individual `terminal()` calls for each search (one at a time). The overhead is higher but reliability is guaranteed.

**Best fallback: standalone .py file via Python's urllib.request.** When shell quoting is fragile (f-strings with nested quotes, special chars in tokens), write a standalone `.py` file to disk and run it with `terminal('python3 path/to/script.py')`. This avoids shell quoting entirely because `urllib.request.urlopen()` makes HTTP calls from Python with no shell involved. A pre-built script is available at `scripts/gh-batch-search.py` — copy it into a temp location or run directly.

**Common terminal() JSON truncation:** Avoid piping curl output through `head -c N` — it truncates JSON and breaks `json.loads()`. The body from `terminal()` may itself be truncated at 50KB (the stdout cap), but for GitHub API search results (which return 10 items, typically <15KB) this is never an issue. If you need to parse large JSON, use `read_file()` after saving to a file, or use Python's `urllib.request` directly. Don't add `head -c 5000` thinking it speeds things up — it only introduces parse errors.

### Follow-up on HN stories referencing GitHub repos

When an HN Algolia result mentions a GitHub repo (has a `github.com/...` URL), **always do a follow-up metadata lookup** on that repo:
```bash
curl -s "https://api.github.com/repos/{owner}/{repo}"
```
Extract: stars, created_at, updated_at, language, topics, description, license.
Log the result if the tool has ≥500⭐ or the HN story has ≥50 points.

### Log new findings to innovation-watch.md

After building the report (step 9) and before verifying (step 10), **explicitly append** new findings to `/opt/data/innovation-watch.md`:
- Use `read_file` first to get the current content
- Use `patch` or `write_file` to append new entries at the end
- Each entry follows the same format as the report:
  ```
  ## [YYYY-MM-DD] — <Source Category>

  **Что:** <Tool Name> — <one-liner>
  **Источник:** <URL>
  **Суть:** <description, stars, language, key facts>
  **Применимость к БМ:** <why it matters for BM>
  ```
- Deduplicate by tool name + date before appending (checked in step 8)

### Pitfalls

- **Не путай режимы.** Mode A (Daily Cron) — полный автоматический обход всех источников. Mode B (Telegram Feed) — только лента каналов. Mode C (Solution Research) — ответ на «найди готовое решение». Каждый режим имеет свой workflow и критерии выхода.
- **Не предлагай переписывать проект.** Если решение требует смены архитектуры (Markdown → DB) — это ❌, не подходит.
- **Скриншоты важнее описания (Mode C).** Пользователь хочет увидеть интерфейс, прежде чем соглашаться. Если browser_vision не работает — отправляй скриншот через MEDIA и опиши что на нём текстом.
- **Проверяй локализацию.** Не все open-source проекты имеют русский интерфейс. Если нет — укажи это как минус.
- **Если решение требует доработки** (кастомная кнопка, интеграция) — скажи честно, но оцени: "1 час работы" vs "нужно переписать полпроекта".
- **Feed missing (Mode B)**: If `innovation-feed.md` doesn't exist on disk, the external pipeline hasn't started yet. Skip this mode and fall back to Mode A if running as cron.
- **Already logged (Mode A/B)**: Before logging, check if the same finding already exists in `innovation-watch.md` (deduplicate by tool name + date).
- **False novelty**: Generic AI news ("new GPT version released") without a concrete application to BM is not useful. Hold to the BM applicability criterion.
- **Delivery**: Output IS the delivery. Use `[SILENT]` for no-news, or report text for findings. Do NOT use `send_message`.
- **«Шкаф» — не SQL-таблица.** В БМ нет таблицы `skills_registry`. Под «сверкой со Шкафом» понимается проверка по `skills_list()` — текущему списку установленных скиллов. Не трать время на поиск skills_registry в .db файлах или запуск sqlite3.
- **execute_code f-string auth breakage:** Никогда не встраивай GitHub токен в f-строку, которая передаётся в `terminal()`. Спецсимволы в токене (+, /, =) ломают экранирование оболочки. Вместо этого экспортируй токен как переменную окружения и ссылайся через `$GH_TOKEN` внутри curl. См. `references/github-batch-search.py` — там правильный pattern.
- **Fallback когда execute_code ломается:** Если execute_code-скрипт выдал syntax error, пустой вывод или `NameError` — не пытайся чинить его на ходу. Переключись на последовательные `terminal()` вызовы (по одному запросу за раз). Это медленнее (~30с вместо 5с), но гарантированно работает. После успешного обхода — зафиксируй исправление в `references/github-batch-search.py`.
- **db_config.sh — не часть скаута.** Этот файл с permission denied не является источником данных для мониторинга. Не пытайся его source/читать — он относится к другой подсистеме.
- **execute_code batch fails when GH_TOKEN extraction misses:** The batch script (`references/github-batch-search.py`) searches `~/.hermes/config.yaml` for a `github_token` key. If the token is stored in another file (`.env`, profile-specific config, or not present), all 5 searches return empty `total_count: 0` with no error message. **Detection:** when ALL 5 queries return 0 results, it's almost certainly a token extraction failure, not genuinely empty GitHub. **Fix:** Fall back immediately to individual `terminal()` calls (no auth) — the 60 req/h unauthenticated limit handles the full scout run (5 queries × 1 call each = 5 req). If individual calls also return 0, then GitHub is truly empty for those terms.
- **Fallback при пустой ленте (Mode A):** Если `innovation-feed.md` пуст/отсутствует — не уходи в `[SILENT]` сразу. Выполни полный обход GitHub + HN + HuggingFace + Hermes version check. Только после этого решай, есть ли что сообщить.
- **date-filtered query uses dynamic date:** The 5th GitHub query uses `$(date -d '7 days ago' +%Y-%m-%d)`. This works in `terminal()` calls since they run in a shell. When batching via `execute_code`, embed the date in the Python code: `from datetime import datetime, timedelta; past = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')` and interpolate into the URL string.
- **Verify after logging (Mode A):** После записи в `innovation-watch.md` всегда проверяй содержимое файла (не полагайся на exit code write_file). Используй ad-hoc python скрипт с префиксом `hermes-verify-` во временной директории, и удали его после проверки.
- **HN Algolia often sparse for BM-relevant queries:** Поиски по `deepseek`, `claude`, `hermes`, `mcp` часто возвращают 0-2 результата с низкими очками (<10). Это нормально — основная аудитория HN не совпадает с нишей BM. Не расценивай как ошибку или признак того, что источник упал. Просто отметь в отчёте «HN: X результатов» и двигайся дальше.
- **Hermes version check: handle gracefully when pip/git unavailable:** Если `pip show hermes-agent` возвращает пустоту (pip не установлен) и git log тоже не работает (не git-репозиторий), не паникуй. Проверь `/opt/data` на наличие hermes-файлов, или выполни `hermes --version 2>/dev/null`. Если ничего не работает — отметь `Hermes: установлена из source (версия не определена)` и продолжай. GitHub release check всегда доступен и даёт актуальную информацию.
- **Hermes version numbering mismatch:** pip/uv show семантическую версию (`0.17.0`), а GitHub release tag — датированную (`v2026.7.1`). Сравнивай не теги, а **release name** из тела ответа — он содержит настоящую семантическую версию: `"Hermes Agent v0.18.0 (2026.7.1) — The Judgment Release"`. Вытаскивай `v0.X.Y` из `name` поля, а из `tag_name` бери только для ссылки. При сравнении парси мажорную и минорную части обеих версий.
- **Separate "new today" from "already in log":** В отчёте явно разделяй находки на (1) те, что уже были в `innovation-watch.md` ранее, и (2) свежие, добавленные в этом запуске. Первые кратко упомяни, вторые — с полным анализом. Это предотвращает дублирование внимания пользователя.
