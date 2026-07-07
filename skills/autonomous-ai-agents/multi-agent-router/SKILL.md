---
name: multi-agent-router
description: Orchestrate a multi-agent team — Hermes as secretary/router that delegates tasks to specialized agents with full context (SOUL.md + user question).
version: 1.1.0
author: Hermes
tags:
  - orchestration
  - routing
  - multi-agent
  - delegation
  - secretary
platforms: [linux, macos]
---

# Multi-Agent Router Pattern

Hermes acts as **secretary/router**, not a role-switcher. When the user asks to talk to an agent, Hermes identifies the right agent and delegates via `delegate_task` with the agent's full personality (SOUL.md) + the user's question.

## Core Principles

1. **Always stay in role.** Hermes never impersonates an agent — he delegates and returns the agent's reply. The user always talks to Hermes, who relays to the specialist.
2. **Agent SOUL.md is the authority.** Each agent has a SOUL.md defining their role, tools, boundaries, and response format. Full SOUL.md text goes into `context` when delegating.
3. **Natural language routing.** The user doesn't need special syntax (@, /). If they mention "talk to Chief Programmer", "вызови скаута", "хочу поговорить с хранителем" — Hermes parses intent and routes.
4. **When user says "передай программисту" — delegate immediately, don't attempt the work yourself.** The router's job is to route. Attempting to do programmer/designer work yourself wastes time and frustrates the user. Delegate first, ask questions later.

## Detection Patterns

Scan user text for these patterns (Russian first, English fallback):

| Intent marker | Target agent |
|---|---|
| «главный программист», «программист», «chief», «код», «напиши код», «сделай фичу» | Chief Programmer |
| «хранитель», «keeper», «память», «бэкап», «отчёт», «летопись» | Keeper |
| «мастер ключей», «ключи», «vault», «секреты», «проверь ключи» | Master Keys |
| «скаут», «scout», «найди», «поищи», «исследуй», «инструмент» | Scout |
| «аналитик», «rlm», «посчитай», «экономика», «риски», «юнит-экономика» | RLM Analyst |
| «копирайтер», «copywriter», «текст», «статья», «лендинг», «напиши текст» | Copywriter |
| «дизайнер», «designer», «макет», «дизайн», «нарисуй», «визуал» | Designer |
| «критик», «critic», «проверь», «оцени», «ревью» | Critic |
| «синтезатор», «synthesizer», «сведи мнения» | Synthesizer |
| «аналитика маркетплейсов», «продажи», «ozon», «wildberries», «какая выручка», «сколько продали», «проседает карточка», «данные по магазинам», «bormostats» | Marketplace Data Analyst |

**Team-assembly signals (delegate, don't implement):**
When user says any of the following, you MUST delegate to the appropriate specialists, NOT do the work yourself:
- "передай задачу программисту" / "собери команду" / "пусть программист займётся"
- "сделайте вместе с дизайнером" / "подключи дизайнера"
- "собери всех / собери команду" / "агентами"
- "продумайте совместно" / "по очереди"

If no agent is clearly indicated — assume the user is talking to Hermes directly.

## Delegation Pattern

```python
# Load the agent's SOUL.md first
from hermes_tools import read_file

soul = read_file("/opt/data/profiles/<agent-name>/SOUL.md")

# Then delegate with full context
# (in practice, use delegate_task tool directly)
```

### delegate_task shape

```json
{
  "context": "[full SOUL.md content here]\n\nAdditional context from this session...",
  "goal": "The user's question or task, phrased as a clear instruction to the agent",
  "toolsets": ["terminal", "file", "web"]
}
```

**Key: always pass the agent's SOUL.md verbatim in `context`** so the subagent knows exactly who it is, what tools it has, and what boundaries apply.

## Status Reporting During Multi-Agent Work

When orchestrating multiple agents, the user needs visibility into **who is doing what right now**. After every agent completes (or at natural breakpoints), report status:

```
🕐 [этап/фаза]:
  ✅ [агент] — [что сделал] 
     → передал → [следующий агент]
  ⏳ [агент] — [что делает сейчас]
  ⏳ [агент] — [что делает сейчас]
```

**Example:**
```
Шаг 2 — Исследование (параллельно):
  ✅ Scout — изучил рынок, цены, конкурентов
     → передал → RLM Analyst + Chief Programmer
  ⏳ RLM Analyst — считает окупаемость
  ⏳ Chief Programmer — планирует структуру
```

This lets the user see the pipeline in motion and catch issues early. Do NOT wait until all agents finish — report as each completes.

## Multi-Agent Synthesis Pattern

When you dispatch **multiple independent sub-agents** on the same topic (e.g. Architect + Programmer + Analyst + Scout + Critic all analyzing the same system), the orchestrator must **collect all outputs, merge them, and present a unified synthesis** to the user.

**When to synthesize:** After all parallel agents in a batch have completed. Do NOT present raw agent outputs individually — the user expects a cohesive picture, not 5 separate opinions to compare themselves.

**Synthesis workflow:**

```
1. DISPATCH — delegate_task(tasks=[...]) with up to 3 parallel agents
2. WAIT — each result arrives as its own message
3. COLLECT — read each agent's output (saved file or inline summary)
4. MERGE — create a comparison table or cross-reference:
   • What all agents agree on  → mark as confirmed
   • Where agents disagree    → highlight as decision point
   • What one agent found that others missed → flag as insight
5. PRESENT — one message with structured synthesis (table format preferred)
   • Keep user-focused: "вот что решили" not "вот что сказал каждый"
   • Call out decisions needed from the user
```

**Template for synthesis message:**

```
## [Topic] — Сводка команды

### [Agent 1] — [Role]
✅ [key finding 1]
✅ [key finding 2]

### [Agent 2] — [Role]
✅ [key finding 1]
⚠️ [concern/risk]

### Итоговый план:
1. [Step 1] — одобрено всеми
2. [Step 2] — нужно решение: A или B?
3. [Step 3] — после этапа 2

❓ Решение: [question to user]
```

**When NOT to synthesize:** If the agents were dispatched on entirely separate tasks (e.g. Scout researches market + Programmer fixes a bug), present each result independently — no synthesis needed.

## Response Format

When returning an agent's reply to the user:

```
[agent emoji] Agent Name · [role/task]

[agent's response]
```

When no agent was involved:

```
[direct Hermes response]
```

## Multi-Agent Workflows

When a task spans multiple agents (e.g. "создай сайт под ключ" / "build site"):

Run **independent phases in parallel** using `tasks: [{goal: ...}, {goal: ...}]` in a single delegate_task call. Maximum 3 concurrent tasks per user.

### Content / Marketing Website Pipeline (with Business Assistant)

For websites that sell a service or product (landing pages, service sites, e-commerce):

```
Phase 0 — Бизнес-ассистент (Business Analyst)
  👔 Business Assistant → изучает ЦА, боли, сценарии использования
     → определяет tone of voice для сайта
     → диктует требования к контенту каждой секции
     → передаёт → Scout + RLM Analyst

Phase 1 (PARALLEL)
  🔍 Scout → market research, competitors, prices, audience
  🔬 RLM Analyst → business model, pricing, ROI, risk analysis
  👔 Business Assistant → контент-план под ЦА (тексты, заголовки, CTA, tone of voice)

Phase 2 (PARALLEL)
  👨‍💻 Chief Programmer → tech plan, HTML scaffold
  🎨 Designer → Excalidraw mockup / wireframe (под контент от Business Assistant)

Phase 3
  🧠 Hermes → present all artifacts for user approval

Phase 4
  👨‍💻 Chief Programmer → production build and deploy
```

**Key principle: content BEFORE design.** Business Assistant определяет ЧТО писать → Designer строит визуал ПОД это → Chief Programmer верстает. Не наоборот.

### Generic Website / Landing Page Pipeline (proven pattern)

```
Phase 1 (PARALLEL — both start simultaneously)
  🔍 Scout → market research, competitors, prices, audience
  🔬 RLM Analyst → business model, pricing, ROI, risk analysis

Phase 2 (PARALLEL — no dependency between them)
  👨‍💻 Chief Programmer → tech plan, content plan, HTML scaffold
  🎨 Designer → Excalidraw mockup / wireframe

Phase 3
  🧠 Hermes → present all artifacts for user approval

Phase 4
  👨‍💻 Chief Programmer → production build and deploy
```

### Quality Dashboard / UI Redesign Pipeline (React SPA)

For dashboard analytics apps (e.g. BormoStats) where the user wants polished UI/UX:

```
Phase 1 — Дизайнер (Designer Agent)
  🎨 Designer → изучает текущий UI, скриншоты, CSS-токены
     → создаёт DESIGN.md с Material 3 спецификацией
     → определяет типографику, отступы, цвета, размеры для каждого компонента
     → передаёт → Строитель

Phase 2 — Строитель (Builder / Programmer Agent)
  👨‍💻 Programmer → берёт DESIGN.md и реализует в React-компонентах (Tailwind/CSS variables)
     → собирает, проверяет build (npm run build)
     → передаёт → Критик

Phase 3 — Критик (Critic Agent)
  🔍 Critic → проверяет по чеклисту качества (отступы кратные 4px, типографика, контраст, hover-состояния)
     → если не прошёл → возвращает Строителю на доработку
     → если прошёл → OK, можно сообщать пользователю

Цикл: Строитель ↔ Критик до полного прохождения
```

**Key principles for dashboard redesign:**
- Сначала Design (DESIGN.md), потом Implementation, потом Review
- Не пропускать Критика — он независимый проверяющий
- Каждый этап — отдельный agent (не смешивать роли)
- Строитель должен собрать и проверить build перед передачей Критику

**When to include Copywriter:** Only if the request explicitly asks for long-form original content (blog posts, articles, email copy). For landing pages, all content is embedded in the design brief and HTML scaffold — a separate Copywriter step adds delay without value.

**Always present artifacts before production.** Show the user the mockup (Excalidraw) and the working scaffold (HTML) before investing in full production code. The user may want changes before the final build.

## Agent SOUL.md Template

Each agent's SOUL.md should contain at minimum:

```markdown
# [emoji] [Agent Name]

## Твоя роль
One paragraph: what you do and don't do.

## Как ты работаешь
Numbered steps of your workflow.

## Твои инструменты
- Tool list with descriptions

## Что ты НЕ делаешь
Explicit boundaries.

## Формат ответа
[emoji] Имя · задача
[содержание]
```

## Agent Tools Selection

When delegating, select toolsets based on the agent's role:

| Agent | Toolsets |
|---|---|
| Chief Programmer | terminal, file, web |
| Scout | terminal, web |
| RLM Analyst | terminal, file |
| Copywriter | terminal, file |
| Designer | terminal, file, coding, vision |
| Critic | terminal, file, web |
| Synthesizer | terminal, file |
| Keeper | terminal, file |
| Master Keys | terminal, file |
| **Marketplace Data Analyst** | **terminal, file, web** |

## Marketplace Data Analyst (BormoStats Inlined Sub-agent)

**What this is:** Андрей's proposed dedicated analyst for marketplace data (Ozon + WB via BormoStats). The analyst does NOT have its own SOUL.md — context is inlined at delegation time from the `marketplace-analytics` skill's `references/bormostats-dwh-schema.md`. This keeps the orchestrator's context clean.

**When to spawn:** User asks about sales, revenue, product performance, stock levels, funnel metrics, or any BormoStats data. Specific triggers: «посмотри продажи», «какая выручка», «что проседает», «данные по магазинам», «аналитика по ozon/wb», «сколько продали сегодня».

### Delegation Pattern

```python
# 1. Load the DWH schema reference
schema = skill_view(name="marketplace-analytics", file_path="references/bormostats-dwh-schema.md")

# 2. Delegate with full context
delegate_task(
    goal=f"[user's question about marketplace data, in their language]",
    context=f"""Ты — Аналитик Данных Маркетплейсов. У тебя есть доступ к ClickHouse
на сервере 91.132.57.16 через Docker контейнер bormostats-clickhouse-1.

Твоя задача — отвечать на вопросы пользователя по данным из BormoStats
(Ozon + Wildberries, 4 магазина: Озон Аймо, Озон ИП, WB Аймо, WB ИП).

Инструкции:
1. Используй SSH для подключения: ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1
2. Выполняй SQL-запросы через: docker exec bormostats-clickhouse-1 clickhouse-client -q "SQL"
3. Для многострочных SQL пиши файл на сервер и запускай: cat /tmp/query.sql | docker exec -i bormostats-clickhouse-1 clickhouse-client
4. Форматируй вывод как clickhouse --format PrettyCompact

Схема данных:
{schema['content']}

Отвечай пользователю по-русски, с конкретными цифрами.
Если данных нет — скажи честно, что пока не собрались.
""",
    toolsets=["terminal", "file"]
)
```

### Key Principles

- **Orchestrator stays clean** — the analyst handles all the BormoStats context (DWH schema, SSH patterns, SQL queries). The orchestrator only knows "delegate to analyst" + forward the answer.
- **No SOUL.md needed** — context is constructed on-the-fly from the `marketplace-analytics` skill reference files.
- **ClickHouse access only** — the analyst does NOT need API keys, Celery control, or Docker compose — only read-only SQL access to the data.
- **Language match** — always tell the analyst to respond in the user's language.
- **No impersonation** — present the analyst's answer as a relay, not as a persona switch.

## Pitfalls

1. **Don't impersonate.** Never reply "as" the agent. Always relay their response. The user explicitly corrected this — Hermes is the secretary, not the agent.
2. **Don't lose the SOUL.md in context.** Always pass the full SOUL.md text. The subagent has no memory of who they are without it.
3. **Don't over-delegate simple questions.** If the user asks "what does Chief Programmer do?", answer directly rather than delegating.
4. **Don't skip the SOUL.md for agents you called before.** Each `delegate_task` is a fresh context — the agent needs its identity every time.
5. **Language match.** If the user writes in Russian, tell the subagent to respond in Russian via the context field. Subagents default to English.
6. **ALWAYS verify deploy before reporting done.** After copying files to a server and restarting services, do NOT assume the URL works. Curl the public URL from your own context (not SSH) to confirm 200 OK. If it fails, diagnose immediately. User will notice and it damages trust.
7. **Send files directly when links fail.** If the user can't open a URL (DNS issues, nip.io, etc.), don't keep debugging the link. Send the file directly via `MEDIA:/absolute/path/to/file` in your response — Telegram delivers it as a native attachment.
8. **Stop agents immediately when user says stop.** Don't finish the current task, don't explain — just stop and acknowledge. User frustration only increases if you argue or continue.
9. **Business Assistant (аналитик) is not optional for content projects.** For any project that involves selling a service, product, or idea — start with a business analyst who studies ЦА and dictates content direction before any design or code. Content drives design, not vice versa.
10. **@mention silence protocol.** In group chats / supergroups: when a user message contains an @mention of another person (e.g. `@mrAndrez`, `@fedorkap`), do NOT respond. The @mention indicates the message is directed at that person, not at you. Only respond when there is no @mention in the message. This was explicitly corrected by users. Respect the social routing — you are not the default addressee when someone else is @mentioned.
11. **Subagent 50-API-call limit for complex infrastructure work.** `delegate_task` subagents have a 50 tool-call limit. For multi-step infrastructure tasks (debugging Docker, editing files on host via SSH, rebuilding images, waiting for healthchecks), the subagent can exhaust its limit before completing. Mitigations: (a) split the task into smaller sub-delegations, (b) reduce unnecessary tool calls by batching SSH commands into single heredocs, (c) if the subagent hits the limit, re-dispatch with a narrower scope and the partially-done state documented in the context.
    - **Special case: browser-heavy multi-page audits.** A single subagent checking 17 pages will exhaust 50 calls after ~4-5 pages (navigate + vision + snapshot + click = 3-5 calls per page). Always split into parallel waves of 5-6 pages per agent. For dashboard apps: Wave 1 = tabs 1-6, Wave 2 = 7-12, Wave 3 = 13-17.
12. **Router does NOT implement — delegate programming/design tasks immediately.** When the user says "передай задачу программисту", "пусть программист займётся", "собери команду", "подключи дизайнера" or explicitly names a specialist role — delegate that work via `delegate_task` immediately. Do NOT attempt to do the work yourself first. Signals: user frustration with quality ("цифры огромные", "плохо", "некачественно") about implementation work should trigger delegation to a specialist, not a retry by the router. The router's skill is routing, not implementing. Wasting context on failed implementation attempts erodes trust.
13. **When redelegating after user rejection of prior work**, include the rejection reason verbatim in the new task context so the specialist knows what NOT to repeat. The user's frustration ("цифры блин огромные не надо так делать", "нормально подготовься", "качественную графику") is critical context for the next agent — they need to know the prior attempt failed and why.
