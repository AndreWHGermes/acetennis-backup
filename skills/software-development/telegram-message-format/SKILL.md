---
name: telegram-message-format
title: Telegram Message Format
description: >-
  Format all Telegram messages to match the user's preferred visual style —
  clean, factual, юзабилити-ориентированный. Modeled after GermesPC's
  diagnostic report format.
triggers:
  - Writing any message in Telegram (diagnostic, analysis, report, status)
  - Formatting technical information for the user
  - Structuring multi-section findings in Telegram
  - User reports table rendering issues / raw markdown visible
  - Configuring a new Hermes instance (parse_mode, final_response_markdown)
  - Debugging format differences between Hermes instances
---

# Telegram Message Format — GermesPC Style

## 🚨 Ключевой факт: серверный gateway ломает pipe-таблицы (26.06.2026)

У пользователя два экземпляра Hermes:
- **Локальный (ПК, Windows)** — **v0.17.0** (19 июня 2026). Pipe-таблицы `| --- |` рендерятся правильно: серый заголовок, чередование серых/белых строк.
- **Серверный (Docker, Linux)** — **v0.15.1** (29 мая 2026). Gateway **автоматически конвертирует** pipe-таблицы в bullet-список. Это вшито в gateway, не отключается.

**Разрыв: 3 недели разработки, ~несколько коммитов между v0.15.1 и v0.17.0.**

**Поэтому на серверном Hermes (v0.15.1):**
- pipe-таблицы НЕ ИСПОЛЬЗОВАТЬ — превращаются в `Ярлык... • Статус: ✅`
- Для таблиц с чередованием строк → HTML → скриншот → MEDIA: (процесс описан в разделе Таблицы, Режим C)
- Для простых колонок → ` ``` ` code block с `|` внутри

**Коренная причина (технически):**
Файл: `/opt/hermes/agent/markdown_tables.py::realign_markdown_tables()`

Функция `_render_vertical()` вызывается когда таблица шире доступного терминала (panel_width = columns - 12). В Docker — 80 колонок → 68. Двухколоночная таблица с русским текстом (~70+ символов) не влезает → vertical fallback.

Решение-костыль: `echo 'COLUMNS=200' >> /opt/data/.env` + `hermes gateway restart`

---

## 🔄 Безопасное обновление Hermes (26.06.2026)

Когда пользователь хочет обновиться с v0.15.1 до v0.17.0 (чтобы починить таблицы):

**Предварительная разведка (обязательно):**
```bash
# 1. Какая версия сейчас? Есть ли апдейт?
docker exec hermes hermes --version
# 2. Как управляется контейнер?
ssh root@172.17.0.1 'docker inspect hermes --format "{{.Name}} {{.HostConfig.RestartPolicy.Name}} {{.Config.Image}}"'
# 3. Проверить restart policy — если unless-stopped, перезапустится сам
# 4. Сколько диска? df -h /
# 5. Где volumes?
docker inspect hermes --format '{{range .Mounts}}{{.Source}} → {{.Destination}}{{"\n"}}{{end}}'
```

**План безопасного обновления:**

```
ШАГ 1 — Полный бэкап с хоста
  ssh root@172.17.0.1 'cp -a /opt/hermes/data /opt/hermes/data.backup.$(date +%Y%m%d_%H%M)'

ШАГ 2 — Сохранить текущий образ для отката
  ssh root@172.17.0.1 'docker tag 5c3d11f8f78b hermes-agent:v0.15.1'

ШАГ 3 — Pull новой версии
  ssh root@172.17.0.1 'docker pull nousresearch/hermes-agent:latest'

ШАГ 4 — Замена контейнера (volumes сохраняются)
  ssh root@172.17.0.1 '
    docker stop hermes && docker rm hermes
    docker run -d --name hermes --restart unless-stopped \
      -v /opt/hermes/data:/opt/data \
      -v /opt/hermes/config:/opt/config \
      nousresearch/hermes-agent:latest'

ШАГ 5 — Проверка (30 сек)
  ssh root@172.17.0.1 'docker logs hermes --tail 20'

ШАГ 6 — Если не работает — откат
  ssh root@172.17.0.1 '
    docker stop hermes && docker rm hermes
    docker run -d --name hermes --restart unless-stopped \
      -v /opt/hermes/data:/opt/data \
      -v /opt/hermes/config:/opt/config \
      hermes-agent:v0.15.1'
```

**Гарантии:**
- ✅ Все данные в volume (`/opt/hermes/data`) — контейнер можно пересоздать без потерь
- ✅ `restart: unless-stopped` — контейнер вернётся после ребута хоста
- ✅ Старый образ сохранён как `hermes-agent:v0.15.1` — откат за 30 секунд
- ✅ Бэкап на хосте — последняя страховка

**Допустимые значения `final_response_markdown`:**
- `strip` (default) — срезает Markdown-синтаксис → всё как plain text
- `render` — рендерит Markdown в Telegram-формат (рекомендуется)
- `raw` — оставляет Markdown-синтаксис как есть

**Допустимые значения `telegram.parse_mode`:**
- `Markdown` — стандартный Markdown, не требует экранирования
- `HTML` — HTML-теги (`<b>`, `<code>`, `<pre>`), НО таблицы не работают
- `MarkdownV2` — требует экранирования спецсимволов, не рекомендуется

## Core Principle

The user finds GermesPC's (PC agent) message style more pleasant and usable than the default Hermes format. Match it exactly — BUT adapt to Telegram's actual markup capabilities.

## Telegram-Native Format

Утверждён пользователем 26.06.2026 (две сессии — ранняя и поздняя). Использовать для всех сообщений в Telegram. Формат протестирован и одобрен на реальных сообщениях.

When Hermes sends messages directly (not reporting on PC agent), use this format — guaranteed to render correctly in ALL official Telegram clients.

### Structure Template

```
**🔥 Заголовок темы**
Короткая вводная фраза.

- **Компонент** → значение ✅
- **Компонент** → значение ✅
- **Компонент** → значение ✅

▬▬▬

**Заголовок следующего раздела**
Текст с `командами` в обратных кавычках.

**Вопрос к пользователю?**
```

### Formatting Rules

#### Opening Header
- `**🔥 Гермес**` or `**🔥 Название**` — bold with emoji
- Direct, no meta-commentary

#### Section Headers
- `**жирный**` with or without emoji
- NOT `#`, `##`, `###` — these render as plain text

#### Status Lists
```
- **Название параметра** → значение ✅
- **Название** → значение
```
- Dash `-` for bullet
- `**bold**` for parameter name
- `→` arrow for value separator
- Emoji (✅⚠️🔴) for status

#### Code and Technical Details
- `` `code` `` in backticks is fine for: commands, file paths, error codes, package names, technical terms (inline only)
- ❌ **BLOCK: Do NOT send full code files, code blocks with >5 lines, raw logs, or file dumps as the message body.** User complaint (29.06.2026): «Не присылай сюда куски кода присылай текст с пояснением ситуации». Instead: explain what the code does in plain language — architecture, logic, changes made.
- ❌ Screenshots of code are also wrong — user needs explanation, not visuals of code

#### Таблицы (26.06.2026 — проверено на серверном Hermes)

**Режим А — Pipe table в Markdown (работает на ЛОКАЛЬНОМ Hermes, НЕ гарантирован на серверном):**

На свежей установке Hermes (локальный ПК, Windows) pipe-таблицы рендерятся с чередованием серых/белых строк. Заголовок — на сером фоне. Это поведение «из коробки».

```
## ✅ Что настроил

| Компонент | Статус |
|---|---|
| Ярлык на рабочем столе | ✅ Запустить Hermes.bat |
| Защита от дублей | ✅ Проверка дублей |
```

**Режим B — Code block с ровными колонками (работает на ВСЕХ версиях):**

На серверном Hermes (где gateway auto-rewrite) — использовать ` ``` ` code block для таблиц. Даёт серый фон, ровные колонки через `|` разделитель, но БЕЗ чередования строк.

```
```
Компонент               | Статус
Ярлык на рабочем столе  | ✅ Запустить Hermes.bat
Защита от дублей        | ✅ Проверка дублей
```
```

**Режим C — Скриншот (для таблиц с чередованием полос на серверном Hermes):**

Когда нужна таблица с чередованием серых/белых строк, а pipe-таблицы не работают — через HTML → скриншот → MEDIA:.

Процесс (4 шага):
1. Сгенерировать HTML: `python3 /opt/data/tools/table-gen.py ...`
2. Запустить HTTP-сервер: `cd /opt/data && python3 -m http.server 8099`
3. `browser_navigate(...)` + `browser_vision(...)` — скриншот сохраняется
4. `send_message(..., "MEDIA:<path>")` — отправка как фото

**CSS-параметры (спецификация HermesPC, подтверждена пользователем):**
```css
.report { border: 1px solid #d9d9d9; border-radius: 18px; overflow: hidden; }
th { background: #efefef; padding: 18px; font-weight: 600; }
td { background: #ffffff; padding: 18px; border-top: 1px solid #d9d9d9; }
```

**Шаблон:** `/opt/data/templates/table-template.html`
**Генератор:** `/opt/data/tools/table-gen.py`

**Что делать при настройке нового Hermes (чтобы работал Режим А):**
```bash
hermes config set final_response_markdown render
hermes config set telegram.parse_mode Markdown
```

#### Dividers
- `▬▬▬` (Unicode, plain text) — visually separates sections
- `———` (em-dashes) — alternative
- NOT `---` (markdown horizontal rule)

#### Closing
- `**Вопрос в конце?**` — bold, full sentence
- Examples: **Визуально всё ок?**, **Работаем дальше?**

#### Tone
- Direct, factual, no fluff
- Friendly with emoji 😊 🚀 ✅
- End with a question to engage

## Working Elements (26.06.2026 — проверено на серверном Hermes с final_response_markdown=render)

| Элемент | Синтаксис | Статус | Примечание |
|---|---|---|---|
| Bold | `**текст**` | ✅ | |
| Italic | `*текст*` | ✅ | |
| Inline code | `` `text` `` | ✅ | |
| Code block | ` ``` ` | ✅ | Для таблиц-заменителей |
| Link | `[text](url)` | ⚠️ | Markdown link may render as plain unclickable text on some Telegram clients (Android, iOS). Fall back to raw `http://...` URL for guaranteed clickability |
| Raw URL | `http://...` | ✅ | Always clickable, always works |
| Spoiler | `||text||` | ✅ | |
| **Заголовок** | `## текст` | ✅ | Рендерится как жирный текст |
| **Разделитель** | `---` | ✅ | Тонкая линия |
| **Pipe table** | `\| --- \|` | ⚠️ | Auto-rewrite в row-group bullets на серверном gateway |
| HTML `<table>` | `<table>` | ❌ | Показывает сырой HTML |
| **Скриншот таблицы** | MEDIA: | ✅ | Единственный способ получить чередование строк на серверном Hermes |

**Ключевое замечание:** На ЛОКАЛЬНОМ Hermes (свежая установка) pipe-таблицы РАБОТАЮТ с чередованием строк. Различие в версии/коде gateway — не в конфиге.

### parse_mode — правильные настройки (исправлено 26.06.2026)

После отладки:

```bash
# Критично: режим рендеринга. 'strip' → tables auto-converted to bullets
hermes config set final_response_markdown render

# Для Telegram parse_mode
hermes config set telegram.parse_mode Markdown

# Для широких таблиц (чтобы избежать _render_vertical fallback)
echo 'COLUMNS=200' >> /opt/data/.env
```

- `final_response_markdown` — валидны только `render`, `strip`, `raw`. `auto` → невалиден → молча сбросится в `strip`.
- `render` — Rich Markdown рендерер, оставляет pipe tables как есть
- `strip` — срезает Markdown + realign + vertical fallback
- `Markdown` (parse_mode) — стандартный, экранирование не нужно
- `MarkdownV2` — требует экранирования всех спецсимволов — не рекомендуется
- `HTML` — таблицы НЕ работают (Telegram Bot API не поддерживает `<table>`, даже с parse_mode='HTML')

## Ссылки — raw URL vs Markdown (исправлено 07.07.2026)

**Проблема:** На некоторых Telegram-клиентах (Android, iOS) markdown-ссылки `[текст](url)` рендерятся как неактивный plain-текст, а не как кликабельная ссылка. Пользователь дважды указал на это.

**Правило:** Всегда отправлять URL как raw-ссылку: `http://example.com/path` — без markdown-обёртки. Telegram сам делает её кликабельной.

- ✅ `http://91.132.57.16/booking/` — кликабельно
- ❌ `[Открыть](http://91.132.57.16/booking/)` — может быть не кликабельно
- ❌ `http://91.132.57.16/booking/` обёрнутая в текст без пробела — тоже проблема

**Исключение:** Если платформа гарантированно поддерживает markdown-ссылки (Telegram Desktop, веб-версия), можно использовать `[текст](url)`. Но для универсальности — raw URL.

### Russian Text Formatting (Стиль на русском)

(rest of existing content stays)

### Opening
- Start with: **Так, вижу картину. Вот что произошло:** (regular text, not bold)
- Direct, factual lead-in. No meta-commentary like "Понял!", "Всё, разобрал", "Давай попробую"

### Headings
- Use **bold** for section headings (e.g. **Анализ падения системы**)
- NOT `##` markdown headers (Telegram renders them differently)
- Headings end with colon `:` when they introduce a list/table
- Some headings (like the main topic) may end without colon

### Body Text
- ALL regular text — no `code` backticks for technical terms
- Technical terms (IDs, paths, error codes, commands) are written in plain text, not monospace
- WHY: `code` makes the font monospace, which looks visually different from the GermesPC style
- Exception: None. Everything in regular font.

### Emoji Markers
- 📅 — for dates / timeline events
- ⚡ — for critical events in tables
- ❌ — for secondary issues / problems
- ✅ — for completed fixes (when needed)
- Format: emoji + SPACE + text

### Tables
- **Bold** headers for BOTH columns: **Время** | **Событие**
- Pipe | as column separator (Telegram renders this cleanly)
- Regular text for values (no code)
- Left-align both columns
- Empty line before and after the table

### Lists
- Bullet list with ❌ for problems
- Numbered items: `1 text — description` (just plain text, no bold, no code)
- Em dash — between item and description

### Closing
- Full question in **bold**: **Хочешь, чтобы я что-то из этого поправил?**
- NOT short versions like **Поправить?** or **Запустить?**

### Spacing
- Empty line between every section heading and its content
- Empty line between sections
- Consistent em dash (—, U+2014) throughout, never hyphen

### Tone
- Direct, factual, no fluff
- "Судя по всему" for inferred conclusions
- "Самое важное —" to highlight the key finding
- "А до этого —" for contextual history

## Absorbed: telegram-message-formatting

The sibling skill `telegram-message-formatting` (social-media) has been absorbed here. It covered Telegram Bot API markdown basics (what works, what doesn't). Its key content is integrated below, and its reference file is now at `references/telegram-markdown-guide.md`.

## Streaming Mode (line-by-line appearance)

The user noticed that enabling `agent.streaming: true` in Hermes config makes messages appear **построчно** (line by line) in Telegram — the bot creates a message, then edits it progressively as tokens arrive.

**Effect on formatting:**
- While streaming, `**bold**` markers may be visible as raw `**text**` before Telegram processes them
- Once the message is complete, formatting kicks in: `**text**` → **text**
- This can cause a "font jump" where text appears large/bold briefly, then snaps to normal
- Final rendered message is the same quality as non-streaming, the path to it is just noisier

**User observed behavior from another Hermes instance:**
- "пишет и я вижу что появляются строчки и также они пропадают" — lines appear and disappear
- Fast, responsive feel — like watching someone type
- Some intermediate status messages get replaced by final answer

**Trade-off:**
- Streaming: feels more alive, messages arrive faster visually
- No streaming: cleaner arrival, no formatting flicker, but single dump

### Enabling Streaming

Streaming in Telegram gateway requires TWO settings (not just one):

```bash
# 1. Enable agent-level token streaming
hermes config set agent.streaming true

# 2. ALSO enable gateway-level streaming with transport
#    (hermes config can't create nested dicts under gateway, use sed)
sed -i '/^  port: 8642$/a\  streaming:\n    enabled: true\n    transport: auto' /opt/data/config.yaml

# 3. Check for DUPLICATE streaming keys
grep -n "streaming" /opt/data/config.yaml
# If two lines appear under `agent:` section, the LAST one wins (YAML).
# Fix: remove the duplicate — keep only one `streaming: true`.

# 4. MUST restart gateway for changes to take effect:
hermes gateway restart
```

**Gateway streaming transport options:**

| transport | Behaviour |
|-----------|-----------|
| `auto` | Prefer native Telegram `sendMessageDraft` (Bot API 9.5+); fall back to edit |
| `draft` | Force native draft streaming; fall back to edit |
| `edit` | Progressive `editMessageText` — legacy (default) |
| `off` | Disable streaming entirely |

**Pitfall — agent.streaming alone is NOT enough:**
Setting only `agent.streaming: true` enables model token streaming, but the Telegram gateway won't act on those tokens unless `gateway.streaming.enabled: true` is also set. Both are required for the visible "appearing line by line" effect.

**Pitfall — duplicate streaming keys:**
The config file can end up with TWO `streaming` settings under `agent:` section (e.g. lines 35 and 220). The YAML parser uses the LAST value, so `streaming: false` on line 220 wins even if line 35 says `true`. Always `grep -n "streaming" config.yaml` to verify there's only one active entry.

### Итоговый пример сообщения (26.06.2026 — с правильным форматированием)

```
## ✅ Что настроил

| Компонент | Статус |
|---|---|
| Ярлык на рабочем столе | ✅ Запустить Hermes.bat |
| Защита от дублей | ✅ Проверяет, не запущен ли уже Hermes |
| Починка tmux | ✅ Автоматически правит права |
| Запуск в tmux | ✅ Через фоновую сессию |

---

### 🔧 Что тебе осталось сделать (1 минута)

Нажми Win + R → введи `shell:startup` → Enter
→ В папке Автозагрузки создай ярлык на `C:\Users\Админ\Desktop\Запустить Hermes.bat`

Всё. После этого при включении компа — я жду тебя в Telegram через минуту 🚀
```

**Ключевые элементы этого формата:**
- `## ✅ Что настроил` — заголовок (рендерится как жирный текст)
- `| Компонент | Статус |` — pipe table (рендерится с чередованием серых/белых строк)
- `---` — разделитель (тонкая линия)
- `- пункт` — список с дефисом
- `` `shell:startup` `` — inline code для команд
- `🚀` — эмодзи

**Примечание:** формат использует НАТИВНЫЙ Markdown Telegram, не HTML, не скриншоты. Подтверждено работой локального Hermes на ПК пользователя.

## Anti-patterns

### Verbosity (user complaint 27.06.2026)
- ❌ Много промежуточных сообщений: «сейчас сделаю то, потом это, жду результат»
- ❌ Поточное перечисление действий вместо одного компактного блока
- ❌ ASCII-боксы и таблицы в статусных сообщениях
- ✅ Вместо этого: один-два коротких статуса по делу, конкретно и без воды
- ✅ Формат: `⏳ [agent emoji] — [что делает]` (3-5 слов на агента)
- ✅ После завершения: `✅ [agent] — [что сделал] ➡️ [кому передал]`

## Multi-Agent Team Reporting (27.06.2026)

Формат технических сообщений при работе с командой агентов. Все сообщения на русском.

### Team Assembly (при сборе команды)
```
⏳ Собираю команду: 🕵️ Scout (исследование) + 🔬 RLM (анализ)
```
или
```
⏳ Команда: 👨‍💻 Chief Programmer (код) · 🎯 Critic (ревью)
```

### Pipeline Status (поэтапно)
```
⏳ 🕵️ Scout — поиск 20 референсов...
✅ Scout: готово ➡️ передаю Designer
⏳ 🎨 Designer — макет по референсам...
```

### Chain Completion (итог pipeline)
```
✅ Chain: Scout ➡️ BA ➡️ Chief ➡️ Critic. Всё ок.
```

### Interrupt Message (системное)
```
⚡ Прерываю текущую задачу. Скоро отвечу на твоё сообщение.
```

### Правила
1. **ВСЕ технические сообщения на русском языке**
2. Коротко: 1-2 предложения на статус, не больше
3. Сначала ⏳ статус, потом результат ✅
4. Стрелка ➡️ показывает кто кому передаёт
5. Эмодзи агента обязательно (🕵️ 👨‍💻 🎨 🎯 🔬 🤵 и т.д.)
6. Не ждать 6+ минут тишины — статус после каждого агента
7. Не писать «Понял!», «Сейчас сделаю», «Хорошо» — сразу переходить к делу

### For ALL modes (истинные антипаттерны)
- ❌ HTML-теги (`<table>`, `<tr>`, `<td>`, `<style>`) — Telegram не рендерит таблицы даже в HTML-режиме
- ❌ Мета-комментарии: «Понял!», «Давай исправлю», «Сейчас сделаю»
- ❌ MarkdownV2 без необходимости — экранирование ломает 90% сообщений
- ❌ `final_response_markdown: auto` — невалидное значение, молча сбрасывается в `strip`
- ❌ **Куски кода как ответ** — никогда не присылать raw-код, логи, файлы в тело сообщения. Пользователь сказал: «Не присылай сюда куски кода, присылай текст с пояснением ситуации». Вместо кода — объяснить словами: что делает этот код, какой у него принцип, какие изменения вносит.

### Верные элементы (не антипаттерны!)
✅ `## заголовок` — РАБОТАЕТ с parse_mode='Markdown'
✅ `| --- | таблица` — РАБОТАЕТ если COLUMNS достаточно широк
✅ `---` разделитель — РАБОТАЕТ
✅ `**жирный**` — базовое форматирование

### Colonising terminal for tables (новое, 26.06.2026)
❗ Если таблицы превращаются в bullets → проверь COLUMNS
❗ Не вини parse_mode — виноват `_render_vertical()` в `/opt/hermes/agent/markdown_tables.py`
❗ Решение: `echo 'COLUMNS=200' >> /opt/data/.env` + restart gateway

### For GermesPC diagnostic style only (PC agent reports)
- ❌ `code backticks` for technical terms (changes visible font)

### For Hermes Bot style (Telegram-Native format)
- ❌ Plain text for commands — use `` `code` `` instead
- ❌ Relying on `#` or `---` even as decoration — user explicitly rejected this
