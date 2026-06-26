---
name: telegram-message-format
title: Telegram Message Format
description: >-
  Format all Telegram messages to match the user's preferred visual style —
  clean, factual, юзабилити-ориентированный. Modeled after GermesPC's
  diagnostic report format.
triggers:
  - Writing any diagnostic/analysis/report message in Telegram
  - Formatting technical information for the user
  - Structuring multi-section findings
---

# Telegram Message Format — GermesPC Style

## ⚠️ Critical: Telegram Markdown — What Works

**Telegram Bot API supports these elements (parse_mode=Markdown):**
- `**жирный**` — bold
- `*курсив*` — italic
- `` `код` `` — monospace (code)
- ```code block``` — code block
- `~зачёркнуто~` — strikethrough
- `[text](url)` — links
- `| --- |` **classic pipe tables** — ✅ WORK in Telegram Bot API (tested 26.06.2026)

**Telegram does NOT support (renders as plain text):**
- ❌ `# Заголовок` (H1), `##` (H2), `###` (H3)
- ❌ `---` horizontal dividers (markdown-style)
- ❌ Any HTML/CSS styling

**Important correction:** Pipe tables (`| --- |`) DO work in Telegram Bot API. The previous version of this skill incorrectly stated otherwise. Telegram renders them with column headers in bold and alternating row shading. Always use the full classic syntax with `|---|---|` divider row.

## Core Principle

The user finds GermesPC's (PC agent) message style more pleasant and usable than the default Hermes format. Match it exactly — BUT adapt to Telegram's actual markup capabilities.

## Telegram-Native Format

Утверждён пользователем 26.06.2026. Использовать для всех сообщений в Telegram. Формат протестирован и одобрен на реальных сообщениях.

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

#### Code / Commands
- `` `обратные кавычки` `` for: commands, file paths, error codes, technical terms
- Unlike the PC-agent diagnostic style (which uses plain text), Hermes bot messages SHOULD use backticks for technical items

#### Tables
- Pipe tables (`| --- |`) **DO work** in Telegram Bot API. Use classic syntax:
  ```
  | Компонент | Статус |
  |-----------|--------|
  | Параметр 1 | ✅ Описание |
  | Параметр 2 | ❌ Ошибка |
  ```
- Telegram renders column headers in bold with alternating row shading
- The `|---|---|` divider row is required — it triggers table formatting
- For 2-5 items, simple status lists (`- **Название** → ✅`) are preferred for compactness
- For 5+ rows or comparison data, pipe tables are better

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

### Telegram Compatibility Notes

| Feature | Markdown | Telegram HTML | Works? |
|---------|----------|---------------|--------|
| Bold | `**text**` | `<b>text</b>` | ✅ |
| Code | `` `text` `` | `<code>text</code>` | ✅ |
| Italic | `*text*` | `<i>text</i>` | ✅ |
| Strikethrough | `~text~` | `<s>text</s>` | ✅ |
| Code block | ```text``` | `<pre>text</pre>` | ✅ |
| Pipe tables | `\\| --- \\|` | — | ✅ (Bot API) |
| H1 `#` | `# text` | `<h1>` | ❌ |
| H2 `##` | `## text` | `<h2>` | ❌ |
| HR `---` | `---` | `<hr>` | ❌ |

### parse_mode

- Current: `Markdown` (standard) — no escaping needed
- `MarkdownV2` requires escaping: `_ * [ ] ( ) ~ > # + - = | { } . !`
- `HTML` is simpler (only escape `<`, `>`, `&`) and an alternative if Markdown issues arise

## Russian Text Formatting (Стиль на русском)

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

## Structure Template

```
Так, вижу картину. Вот что произошло:

**Заголовок раздела**

Самое важное — ключевая находка с деталями.

📅 Дата — описание события.

А до этого — контекстная история.

**Что происходило вокруг:**

**Время** | **Событие**
значение | описание

**Другие проблемы (не фатальные, но фоновые):**

❌ Проблема — описание

**Вероятная причина:**

Судя по всему, объяснение причинно-следственной связи.

**Что делать:**

1 Действие — инструкция
2 Действие — инструкция

**Хочешь, чтобы я что-то из этого поправил?**
```

## Anti-patterns

### For ALL modes
- ❌ `#`, `##`, `###` — Telegram doesn't render these
- ❌ `---` as horizontal rule — shows as plain text
- ❌ Short closing like **Поправить?**
- ❌ Meta-commentary: "Понял!", "Давай исправлю", "Всё, разобрал"
- ❌ Starting message with section heading directly (missing opening line)
- ❌ Forgetting to bold table headers

### For GermesPC diagnostic style only (PC agent reports)
- ❌ `code backticks` for technical terms (changes visible font)

### For Hermes Bot style (Telegram-Native format)
- ❌ Plain text for commands — use `` `code` `` instead
- ❌ Relying on `#` or `---` even as decoration — user explicitly rejected this
