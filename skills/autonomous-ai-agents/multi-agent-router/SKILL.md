---
name: multi-agent-router
description: Orchestrate a multi-agent team — Hermes as secretary/router that delegates tasks to specialized agents with full context (SOUL.md + user question).
version: 1.0.0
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
| Designer | terminal, file |
| Critic | terminal, file, web |
| Synthesizer | terminal, file |
| Keeper | terminal, file |
| Master Keys | terminal, file |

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
