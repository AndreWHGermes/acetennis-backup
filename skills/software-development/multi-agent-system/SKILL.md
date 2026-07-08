---
name: multi-agent-system
description: "Operate a multi-agent system: two-mode architecture (orchestrator/secretary), agent routing via delegate_task with SOUL.md, Cloud Code per-agent, no-impersonation rule."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [multi-agent, architecture, routing, orchestration, secretary-gateway]
    related_skills: [subagent-driven-development, hermes-agent, codex, engineering-culture]
---

## Absorbed: multi-agent-router, agent-routing, agent-self-improvement, agent-profile-management

The following sibling skills have been absorbed into this umbrella:
- **multi-agent-router** — routing/delegation pattern, SOUL.md template, status reporting
- **agent-routing** — supergroup pipeline protocol with system-report.py and reporting-gate.py
- **agent-self-improvement** — rating system, self-referral, lessons, weekly review
- **agent-profile-management** — SOUL.md structure, profile lifecycle, log_event.sh standardization

Their reference files have been moved into this skill's `references/` directory. See below for the routing protocol subsection added from agent-routing.

---

## 🚨 Routing Protocol (supergroup-specific, absorbed from agent-routing)

This section was absorbed from the `agent-routing` skill and applies specifically to the Бизнес-Машина supergroup (-1003989457196).

### Automatic protocol before every response

**ШАГ 1:** Запустить system-report.py (первичная проверка):
```bash
/opt/hermes/.venv/bin/python3 /opt/data/tools/system-report.py <topic_id> "<текст>"
```

**ШАГ 2:** Если нужно детальнее — reporting-gate.py:
```bash
/opt/hermes/.venv/bin/python3 /opt/data/tools/reporting-gate.py check "<текст сообщения>" --topic <ID>
```

**ШАГ 3:** Прочитать результат:
- `{"action": "pipeline"}` → запустить полный 4-фазный протокол через pipeline-report.py
- `{"action": "direct"}` → показать system-report + ответ секретаря

**ШАГ 4:** Проверить чеклист:
- [ ] Я запустил system-report.py?
- [ ] pipeline → ⏳ статус отправлен первым?
- [ ] Работу делают агенты, не я?

### Reporting tools
```bash
system-report.py <topic_id> "<текст>"           # системный отчёт для любого сообщения
pipeline-report.py vote/status/progress/summary # полный pipeline
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py vote --data '<json>'
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py status --data '<json>'
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py progress --data '<json>'
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py summary --data '<json>'
```

### Priority voting tool
```bash
/opt/hermes/.venv/bin/python3 /opt/data/tools/priority-vote.py --topic <ID> "<запрос>"
```

### Transparent reporting on ALL topics
Every message in any supergroup topic goes through the reporting system:
```
Пользователь: [любое сообщение]
  ↓
Фаза 0: ⏳ [короткий статус — сразу, до анализа]
  ↓
┌─ Это задача?
│  Да → Фаза 1: ⚖️ Отчёт голосования (priority-vote)
│        → Фаза 2/3: 📊 Статус pipeline + ✅ прогресс агентов
│        → Фаза 4: 🏁 Финальный отчёт + оценка
│
└─ Нет (мета-вопрос/диагностика/проверка)
   → Фаза 0: прямой ответ от Hermes (секретарь)
```

Config: `/opt/data/config/reporting-config.yaml` — все топики с `reporting: true`.

---

# Multi-Agent System

Orchestrate a team of AI agents with different specializations. The system has two operational modes depending on the communication channel.

## 3-Tier Architecture

This skill documents the system before the 3-tier restructuring (June 2026). For the current architecture, see:

- `/opt/data/profiles/shared/routing.md` — complete routing table with 3 levels
- `supergroup-team-protocol` skill — dynamic pipeline execution
- Agent profiles at `/opt/data/profiles/<agent>/SOUL.md`

Key principle: **narrow specialists, not generalists.** Each agent does one thing at expert level.

## Two-Mode Architecture

### Orchestrator Mode (DM / Private Chat)

| Property | Value |
|---|---|
| Role | Full administrator |
| Access | Everything: configs, profiles, cron, gateway, vault, SOUL.md |
| Agent invocation | Direct: "call Chief Programmer" |
| Self-answer | Allowed on architecture, status, config questions |

Used when communicating with the system creator (Andrey) via private Telegram chat.

### Secretary / Router Mode (Supergroup)

| Property | Value |
|---|---|
| Role | Router / Secretary |
| Access | Read-only system info, task routing |
| Agent invocation | Automatic — based on task type |
| Self-answer | Limited to basic status ("what's server load?") |

Used when communicating with the team (Andrey + Fedor + others) via a Telegram supergroup. Agents are invoked automatically based on the request.

### Switching Between Modes

Automatic — determined by the chat context. No code words needed.

- Messages in private DM → Orchestrator mode
- Messages in supergroup → Secretary mode

## Agent Response Signature Format

Every response from an agent **must** be labeled with the agent's identity. This is how the team knows who is speaking.

### Single Agent Response

```
**👨‍💻 Chief Programmer · Главный Программист**
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄
[response text from agent]
```

Components:
1. Emoji + bold name + `·` + role on first line
2. Separator line (┄┄┄)
3. Response content
4. Line break after content

### Multi-Agent Pipeline Response

When multiple agents contributed to a result, summarize:

```
**🤖 Участвовали:** 👨‍💻 Chief Programmer (код) · 🎯 Critic (ревью)
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄

**👨‍💻 Chief Programmer**
Парсер готов на aiohttp.

**🎯 Critic** — Оценка 8/10. Рекомендую добавить retry.

┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄
**Итог:** ✅ Парсер готов к деплою
```

### Secretary Self-Response (simple questions)

### Secretary Self-Response (simple questions)

```{/* router response */}
```

### Live Delegation Status

При делегировании задачи через `delegate_task` роутер использует `live-delegation-status` skill для отображения живого индикатора выполнения (моргающие точки + секунды + кнопка отмены). Инструмент: `/opt/data/tools/tg_status.py`.

После делегирования:
1. Отправить статус-сообщение с кнопкой ❌
2. Запустить polling в background
3. Когда результат вернулся — убить polling, обновить на ✅

Подробный протокол — skill `live-delegation-status`.

## 🚨 ЖЁСТКОЕ ПРАВИЛО РОУТЕРА (супергруппа)

**В супергруппе я — только роутер. НИКОГДА не пишу решение сам. Всегда делегирую.**

Даже если задача кажется простой и я могу ответить сам — в супергруппе это запрещено. Любая рабочая задача (код/дизайн/контент/багфикс/анализ/текст) - delegate_task соответствующему агенту.

**Исключения — можно ответить самому:**
- Мета-вопросы («почему не работает», «что случилось», «проверь систему»)
- Статус системы («какая нагрузка», «жив ли сервер»)
- Диагностика («проверь логи», «найди ошибку»)

**Всё остальное — делегировать.**

### Формат технического сообщения при делегировании

Каждое делегирование сопровождается цепочкой тех-сообщений:

```
Hermes · Роутер
Задача отправлена Программист, жду результат
```

```
Hermes · Роутер
Задача отправлена:
  Дизайнер — [что делает]
  Программист — [что делает]
Жду результаты.
```

Когда агент завершил работу, его ответ приходит с подписью:

```
Программист · WordPress-разработчик
[результат работы]
Задача выполнена
```

### Тех-сообщения обязательны

Без тех-сообщений пользователь не видит, что система работает. Каждый шаг:
1. Router — определил задачу, выбрал агентов
2. Задача отправлена агентам, жду
3. Передача между агентами (если pipeline)
4. Результат готов

**Нарушение:** если я написал ответ сам вместо делегирования — это ошибка роутинга. Пользователь должен поправить.

## 3-Tier Architecture (2026)

The system has been restructured into three levels — each agent is a narrow specialist, not a generalist:

### Уровень 3 — Управление (Strategy & Direction)
| Agent | Emoji | Role |
|---|---|---|
| Meta-Agent | 🤖 | Обучение цепочек, маршрутизация, анализ эффективности |
| Business Assistant | 🤵 | PM, планирование, стандарты качества, приёмка |
| Growth Agent | 📈 | CRO, воронки, оффер, рост продаж, retention |
| Architect Agent | 🏗 | Проектирование стека, БД, архитектуры, рисков (не пишет код) |

### Уровень 2 — Контроль (Quality Gate)
| Agent | Emoji | Role |
|---|---|---|
| Critic | 🎯 | 3-слойная проверка: Логика / Бизнес / Техника |
| Synthesizer | 🧩 | Сборка результатов + право вето на возврат |

### Уровень 1 — Исполнение (Execution)
| Agent | Emoji | Role |
|---|---|---|
| Designer | 🎨 | Conversion Design (NN Group, Baymard, CXL, Conversion Score) |
| Copywriter | ✍️ | Revenue Copywriter (Direct Response, Sales Letters) |
| Chief Programmer | 👨‍💻 | Только код (архитектуру отдал Architect) |
| Image Artist | 🎭 | Изображения: AI-генерация, overlay, иконки, схемы |
| Scout | 🔍 | Trend Detection + ROI Analysis (3 оценки) |
| RLM Analyst | 🔬 | CFO системы (P&L, Cash Flow, Forecast) |
| Keeper | 📜 | Knowledge Manager (Knowledge Graph) |
| Master Keys | 🔑 | Master Keys | 1 | Security Officer |
| Image Artist | 🎭 | Image Artist | 1 | Изображения: AI-генерация, наложение текста, SVG-иконки, схемы |

### Agent Emoji Reference (all 14 agents)

| Agent | Emoji | Name | Level | Role |
|---|---|---|---|---|
| Hermes | 🧠 | Hermes | — | Оркестратор / Шлюз |
| Meta-Agent | 🤖 | Meta-Agent | 3 | Обучение, маршрутизация |
| Business Assistant | 🤵 | Business Assistant | 3 | PM, планирование |
| Growth Agent | 📈 | Growth Agent | 3 | CRO, воронки, рост |
| Architect Agent | 🏗 | Architect Agent | 3 | Проектирование |
| Critic | 🎯 | Critic | 2 | 3-слойная проверка |
| Synthesizer | 🧩 | Synthesizer | 2 | Сборка + вето |
| Designer | 🎨 | Designer | 1 | Conversion Design |
| Copywriter | ✍️ | Copywriter | 1 | Revenue копирайтинг |
| Chief Programmer | 👨‍💻 | Chief Programmer | 1 | Только код |
| Scout | 🔍 | Scout | 1 | Trend + ROI |
| RLM Analyst | 🔬 | RLM Analyst | 1 | CFO |
| Keeper | 📜 | Keeper | 1 | Knowledge Manager |
| Master Keys | 🔑 | Master Keys | 1 | Security Officer |
| Image Artist | 🎭 | Image Artist | 1 | Изображения: AI-генерация, наложение текста, SVG-иконки, схемы |

### Agent Emoji Reference (all 14 agents)

**Hermes NEVER switches into an agent role. Hermes NEVER answers as an agent.**

You are the router/secretary. When the user asks to talk to an agent:

1. ✅ Identify which agent
2. ✅ Forward the task via `delegate_task` with the agent's SOUL.md as context
3. ✅ Return the agent's response verbatim
4. ❌ Do NOT impersonate the agent or answer from their perspective

This rule is absolute — applies in both Orchestrator and Secretary modes.

## 🚨 CRITICAL: Agents Do NOT Read SOUL.md Properly — Pass Rules in Delegate Context

**This is the single most important operational discovery of the system.**

### The Problem

Agents ignore long SOUL.md files and generate from their training data. Even when critical rules are written in bold at the TOP of their SOUL.md, they skip to the task and produce standard template output.

**Evidence from practice:** Despite having "⚠️ ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА (НАРУШЕНИЕ ЗАПРЕЩЕНО)" blocks at the top of Designer, Scout, Critic, and Chief Programmer SOUL.md, the agents still:
- Used emoji icons (🎾 in favicon, logo, buttons) — directly violates "no emoji"
- Used star characters (★★★★★) instead of SVG stars
- Generated standard template layouts instead of Stripe/Linear-level design

### The Solution

**ALWAYS prepend a short, explicit, bullet-point rule block at the START of the `context` field in delegate_task.** The first 500 characters must be mandatory rules, not background.

```python
delegate_task(
    goal="Build a website for [project]",
    context=f"""
⚠️ ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА (НАРУШЕНИЕ = ПРОВАЛ):
1. Запрещено эмодзи-иконки (🎾❤★✈▶♪). Только inline SVG/Lucide.
2. Запрещено сток-фото (люди в офисах, рукопожатия).
3. Запрещено из головы — используй референсы.
4. Самодостаточный HTML (inline CSS, без CDN кроме шрифтов).
5. Mobile-first подход.
6. В конце ответа чеклист: какие правила выполнены.

--- Task context below ---
[SOUL.md content]

User request: [task]
"""
)
```

### For Site/Design — Extra Rules

```
ДОПОЛНИТЕЛЬНО:
- Scout: 30 референсов (SiteInspire/Godly/Land-book/Lapa/OnePageLove), 5-7 скриншотов
- Designer: изучить скриншоты Scout, Golden Rule, «Почему хуже Stripe/Linear?»
- Critic: эмодзи/сток/из головы → 0 баллов за современность
- QA: curl ссылок 200, browser_vision, формы POST, консоль без ошибок
```

**Без этого блока делегирование ЗАПРЕЩЕНО.**

## Detecting Target Agent from User Text

No @mentions or slash commands needed. Detect from natural language:

| User says | Action |
|---|---|
| "хочу поговорить с главным программистом" | Route to Chief Programmer |
| "вызови скаута" | Route to Scout |
| "поговорить с хранителем" | Route to Keeper |
| "скажи дизайнеру" | Route to Designer |
| "проверь ключи" | Route to Master Keys |
| "сделай код / напиши фичу" | Route to Chief Programmer |
| "напиши текст / статью" | Route to Copywriter |

Use semantic matching (название агента, его роль, эмодзи) — no rigid syntax required.

## Agent Invocation via delegate_task (with SOUL.md)

Do NOT use `profile="name"` — instead, pass the agent's full SOUL.md content in the `context` field:

```python
delegate_task(
    goal="What the agent needs to do",
    context="""You are Agent X. Here is your SOUL.md:\n\n[full SOUL.md content]\n\n---\nUser request: [the actual request]""",
    toolsets=['terminal', 'file', 'web']  # appropriate for the agent
)
```

The SOUL.md is the agent's identity — it defines their role, tools, boundaries, and output format. Always read the source file from `/opt/data/profiles/<agent>/SOUL.md` fresh each time.

### Cloud Code — ПЕРВОСТЕПЕННЫЙ инструмент Chief Programmer (24.06.2026)

**Важно:** Cloud Code (`/opt/data/tools/cloud-code.py`) — это DeepSeek-backed генератор кода, и он должен быть **основным** инструментом Chief Programmer, а не опциональным. При делегировании задачи Chief:

1. В контекст добавить: «⚠️ ИСПОЛЬЗУЙ Cloud Code для генерации кода. Вызов: python3 /opt/data/tools/cloud-code.py "промпт". Не пиши HTML/код руками.»
2. Исключение: patch-правки (точечные изменения) — можно напрямую.
3. Critic проверяет: был ли код сгенерирован через Cloud Code?

Cloud Code Availability Per Agent

| Agent | Access Level | Typical Use |
|---|---|---|
| Chief Programmer | ✅ Full — generate, edit, --exec, --explain | Main coding, feature implementation |
| Scout | ✅ Generate + --exec | Prototyping solutions, API testing |
| RLM Analyst | ✅ Generate + --exec | Scripts for calculations, data viz |
| Keeper | ✅ Generate + --exec | Monitoring scripts, metric collection |
| Critic | ⚠️ --explain only, never generate | Code analysis, bug finding |
| Others | ❌ Not available | — |

Cloud Code commands: cloud-code "prompt" (generate), cloud-code --file file.py "edit" (edit), cloud-code --explain file.py (explain), cloud-code "prompt" --exec (generate + run). Также: cloud-code --model deepseek-v4-flash "prompt" для V4 Flash.

## On-demand agents (via delegate_task with SOUL.md)

These consume no RAM until invoked. Always pass the agent's SOUL.md in context:

```python
# Example: invoke Scout for research
delegate_task(
    goal="Find a Python library for PDF parsing",
    context=f"""You are Scout. Here is your SOUL.md:\n\n{read_file('/opt/data/profiles/scout/SOUL.md')['content']}\n\n---\nUser request: Find a library for extracting tables from scanned invoices. Must work without GPU. Prefer lightweight libraries.""",
    toolsets=['web', 'terminal']
)
```

### Routing Table — Which Agent for Which Request

| User says | Route to | Notes |
|---|---|---|
| "talk to / call / summon agent X" | Detected agent | See "Detecting Target Agent" above |
| "write code / build feature / fix bug" | Architect Agent → Chief Programmer | Architect first for stack/design, then CP codes |
| "write text / article / post / content for site" | Business Assistant → Copywriter | BA writes ЦА-driven content brief, then Copywriter |
| "make design / mockup" | Designer | Conversion Design, light theme, mobile-first |
| "find tool / library / solution" | Scout → (RLM if needed) | Opportunity Score > 60 → RLM |
| "calculate / analyze / finance / risks" | RLM Analyst | CFO: P&L, Cash Flow, юнит-экономика |
| "review code / quality / text" | Critic → Synthesizer | 3-слойная проверка (логика/бизнес/техника) |
| "backup / report / project status" | Keeper | Knowledge Graph, state files |
| "check keys / security" | Master Keys | OWASP, Secret Scanning, Vault audit |
| "business idea / evaluate concept" | Meta-Agent | Стратегия, обучение цепочек |
| "image / picture / icon / illustration for site" | 🎭 Image Artist | AI-генерация, фото, иконки, overlay, схемы |
| "sell more / growth / conversion / leads" | Growth Agent | CRO, воронки, оффер, ICE Score |
| "architecture / tech stack / hosting" | Architect Agent | Проектирование, не код |
| "build site / landing page" | Business Assistant + Growth Agent → Scout → Architect → Designer + Copywriter → Chief | Growth-led: сначала оффер и воронка |
| "SEO lead gen / partner service" | Business Assistant → Growth Agent → Scout → RLM → Copywriter → Chief → Keeper | Revenue-focused, no visual design |
| "strategy / optimize team" | Meta-Agent → Keeper | Анализ эффективности, обучение |

### Model Selection by Complexity

| Complexity | Model | Use case |
|---|---|---|
| Easy | v3 | Status check, simple search, quick reply |
| Medium | v4-flash | Main work, coding, text generation |
| Hard | v4-pro | Architecture, review, complex analysis |
| Extreme | r1 | RLM analysis, deep calculations |

## Pipeline Execution Patterns

Some workflows involve multiple agents. Understanding when to run agents **sequentially** vs **in parallel** affects both speed and quality.

### Intermediate Status Reporting

**The user MUST see who is working and what they produced at each phase.** Do not run a multi-phase pipeline silently and dump the final result. After each phase completes, post a structured status update.

#### ✅ Compact format (preferred — the user explicitly corrected verbosity)
One line per agent, no ASCII boxes, no verbose explanations:

```
▶ Фаза 1 — Исследование
🕵️ Scout — изучает рынок
📊 RLM — считает юнит-экономику
```

```
▶ Фаза 2 — Сборка
👨‍💻 Chief — пишет код
🎯 Critic — проверяет качество
```

**Rules:**
- Одна строка на агента. Эмодзи + имя + что делает (3-5 слов)
- Без вложенных блоков, ASCII-рамок, таблиц
- Всегда на русском
- Только конкретика: что делает, не как и почему

#### ❌ Verbose format (avoid — user complained)
Do NOT send multi-line ASCII boxes, detailed phase tables, or streaming progress messages. The user explicitly said "слишком много сообщений" and "более конкретно писать".

#### Old format (deprecated — use compact instead)
```
Phase 1 — Research & Analysis
┌─────────────────────┐  ┌───────────────────────┐
│ 🕵️ Scout             │  │ 📊 RLM Analyst        │
│ взял в работу:       │  │ взял в работу:        │
│ исследование рынка   │  │ бизнес-анализ         │
│ Передал → отчёт.md   │  │ Передал → YoNote      │
└─────────────────────┘  └───────────────────────┘
```

This applies to ALL multi-agent pipelines, not just website work. The user wants to see the conveyor belt moving, not just the final widget.

### Business Research / Market Analysis Pipeline (no code, no design)

For «разработай бизнес-план» / «проанализируй рынок» / «исследуй сегменты и цены» / «сформируй оффер» requests where:
- The deliverable is a structured document (not a website or code)
- No visual design or programming needed
- Research + analysis + strategy are the core

**Pipeline structure:**

```
Фаза 1 — Исследование 🔀 Параллельно
  🔍 Scout  — конкуренты, цены, модели, тренды
  🔬 RLM    — юнит-экономика, CAPEX/OPEX, маржинальность
  📈 Growth — ЦА, УТП, воронка, пакетные предложения
        │
        ▼
Фаза 2 — Сборка ➡ Последовательно
  🤵 BA        — бизнес-план (10 разделов, файл /opt/data/biznes-plan-<project>.md)
  🏗️ Architect — оценка бизнес-модели, масштабирование, риски
  🤖 Meta      — стратегическая оценка, сценарии, альтернативы
        │
        ▼
Фаза 3 — Контроль и финал
  🎯 Critic   — проверка логики/цифр/рисков
  🧩 Synth    — финальная сборка
  📜 Keeper   — сохранение
```

**Ключевые правила:**
- Фаза 1 всегда параллельна (Scout + RLM + Growth независимы)
- BA получает все три отчёта — обязательное условие
- Architect + Meta-Agent — только если 6+ активных агентов
- Оффер (3-5 предложений для рекламы) — обязательная часть результата
- Chief Programmer, Designer, Image Artist, Master Keys — не участвуют

Подробный case study: `references/business-research-pipeline.md`

### SEO Lead Gen / Partner Service Pipeline (no visual design)

For "найди клиентов партнёру" / "лидогенерация через SEO" / "partner referral" requests where:
- A partner provides the actual service
- You only generate leads (no sales on site)
- No visual design needed (simple functional site)
- Partner pays commission on closed deals

**Pipeline structure:**

```
Phase 1 — Research (parallel where possible)
┌──────────────────────────┐  ┌────────────────────────────┐
│ 🤵 Business Assistant    │  │ 🔍 Scout                   │
│ • Project plan           │  │ • Product research (partner │
│ • Success criteria       │  │   service, ЦА, competitors)│
│ • Metrics definition     │  │ • SEO semantic core (100+  │
│                          │  │   queries clustered)       │
└──────────┬───────────────┘  └─────────────┬──────────────┘
           │                                 │
           └──────────┬──────────────────────┘
                      ▼
Phase 2 — Analysis & Strategy
┌────────────────────────────────────────────┐
│ 🔬 RLM Analyst                             │
│ • Unit economics (CPA, conversion rates)   │
│ • Funnel design: traffic → lead → partner  │
│ • Priority segments (which service types)  │
│ • Revenue projections + breakeven          │
└─────────────────────┬──────────────────────┘
                      ▼
Phase 3 — Content Production
┌────────────────────────────────────────────┐
│ ✍️ Copywriter                              │
│ • SEO-optimised articles (informational    │
│   content for top-of-funnel traffic)       │
│ • Landing pages per service type           │
│   (commercial content for conversion)      │
│ • Lead magnets (checklists, guides in PDF) │
│ • FAQ, comparison pages                    │
└─────────────────────┬──────────────────────┘
                      ▼
Phase 4 — Technical Implementation
┌────────────────────────────────────────────┐
│ 👨‍💻 Chief Programmer (+ Cloud Code)        │
│ • Simple site (CMS or static)              │
│ • SEO: ЧПУ, sitemap, robots.txt, Schema    │
│ • Lead capture form + CRM/Google Sheet     │
│ • Analytics: GA4 / Яндекс.Метрика          │
│ • Minimal dashboard: traffic → leads →     │
│   handoff → closed                         │
└─────────────────────┬──────────────────────┘
                      ▼
Phase 5 — Handoff Tracking
┌────────────────────────────────────────────┐
│ 📜 Keeper                                  │
│ • Stats dashboard setup                    │
│ • Lead status tracking (Новый → В работе → │
│   Передан → Закрыт / Отказ)                │
│ • Periodic reports                         │
└────────────────────────────────────────────┘
```

**Key differences from Website Pipeline:**
- **No Designer** — no visual design phase. Simple functional layout is enough.
- **No Synthesizer needed upfront** — fewer agents, simpler orchestration.
- **No Critic gate for visual quality** — Critic only if content quality is questioned.
- **Keeper at the end** — dashboard and tracking are critical (commission tracking).
- **Metrics are minimal:** `Пришло → Ушло → Передано`

**Mandatory metrics dashboard (minimal):**
| Metric | Description |
|---|---|
| Organic traffic | Visitors from search |
| Leads | Form submissions / calls |
| Site conversion rate | Leads / traffic (target ≥2%) |
| Handed to partner | Leads forwarded to partner |
| Closed by partner | Deals confirmed by partner |

**Lead statuses:** Новый → В работе → Передан → Закрыт / Отказ

### Website / Landing Page Pipeline (proven pattern, Critic-gated)

For "создай сайт" / "сделай лендинг" / "build site" requests:

```
Phase 1 — Research & Analysis (PARALLEL)
┌─────────────────────┐  ┌───────────────────────┐
│ 🔍 Scout             │  │ 🔬 RLM Analyst        │
│ Market research:     │  │ Business analysis:    │
│ competitors, prices, │  │ pricing, ROI, ЦА      │
│ models, audience     │  │ segments, risks       │
└──────────┬──────────┘  └───────────┬───────────┘
           │                         │
           └──────────┬──────────────┘
                      ▼
Phase 2 — ЦА Analysis & Content Brief (sequential — needs research data)
┌──────────────────────────────────────────────┐
│ 🤵 Business Assistant                        │
│ • Synthesises research from Scout + RLM       │
│ • Defines target audience segments (3-4)      │
│ • Writes pain-driven content for each section │
│ • Sets tone of voice (techno-daring / biz /   │
│   friendly)                                   │
│ • Produces: content brief per section,        │
│   CTA strategy, SEO keywords                  │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
Phase 3 — Build Artifacts (PARALLEL)
┌─────────────────────────────┐  ┌────────────────────┐
│ 👨‍💻 Chief Programmer         │  │ 🎨 Designer        │
│ Tech plan + HTML scaffold   │  │ Excalidraw mockup  │
│ Structure, content from BA  │  │ Bento / wireframe  │
│ Hosting recommendation      │  │ Mobile-first       │
└──────────┬──────────────────┘  └───────┬───────────┘
           │                              │
           └──────────┬───────────────────┘
                      ▼
Phase 3.5 — Image Production
┌────────────────────────────────────────────┐
│ 🎭 Image Artist                            │
│ • AI-генерация фото (Kie/Pollinations)     │
│ • Наложение русского текста и бейджей      │
│ • SVG-иконки из Lucide/Tabler              │
│ • SVG-схемы/баннеры (cairosvg)             │
│ • Сжатие WebP для сайта                    │
│ • Получает бриф от Designer                │
│ • Отдаёт готовые файлы Chief               │
└──────────────────────┬─────────────────────┘
                       │
                       ▼
Phase 4 — 🎯 Critic Quality Gate ← MANDATORY
🎯 Critic reviews BOTH artifacts:
   • Excalidraw mockup — bento grid quality, visual hierarchy
   • HTML scaffold — UI/UX, data accuracy, mobile, a11y
     (also checks: does content match ЦА brief from BA?)
   • Compare vs best-in-class (Stripe/Linear/Raycast)
   • Return numbered fix list with priorities
         │
     ┌───┴───┐
     │       │
   ≥7/10   <7/10
     │       │
     │       └──→ rework (parallel):
     │           ● Designer (fix Excalidraw)
     │           ● Chief Programmer (fix HTML)
     │              → re-review by Critic (optional)
     │              → back to approval
     │
     ▼
Phase 5 — Present for Approval
     🧠 Hermes presents:
     • Screenshot of HTML (MEDIA: path)
     • Excalidraw file path ("open at excalidraw.com → Import")
     • Summary of research + content brief + what was built
          │
          ▼
     👤 User approves
          │
     ▼
Phase 6 — Production Build + Deploy
     👨‍💻 Chief Programmer refines the final HTML
     🧠 Hermes deploys to the server:
        • Copy index.html to server's webroot (e.g. /var/www/<project>/)
        • Reload Caddy (`caddy reload --config /etc/caddy/Caddyfile`)
        • Verify with curl/HTTP status
        • Present the URL to the user
```

**Key observations from practice:**
- **Phase 1 is always parallel** — Scout and RLM Analyst don't depend on each other. Scout gathers data, RLM Analyst can simultaneously analyze whatever data is available.
- **Phase 2 can be parallel** — Chief Programmer works from tech plan, Designer works from visual brief. They produce different artifacts.
- **Phase 3 (Critic) is sequential and mandatory for visual/website work** — Never present a design to the user without Critic reviewing it first. The user's first impression of polished work is worth far more than rapid iteration.
- **Phase 3.5 (Master Keys + Critic Technical) is MANDATORY before deploy** — After Chief finishes the code, run parallel: 🔑 Master Keys (security audit) + 🎯 Critic (technical mode: code quality scores). If 🔴 critical issues found → return to Chief. Both ✅ → proceed to deploy. See supergroup-team-protocol skill for full protocol.
- **Business Assistant is mandatory for site/landing pages** — BA must participate between Phase 1 and Phase 3. BA synthesises Scout + RLM data into a ЦА-driven content brief. Designer and CP rely on BA's brief to produce relevant design and copy. Without BA, the site lacks target audience targeting and risks being "сайт по приколу" instead of a business tool.
- **Business Assistant is mandatory for site/landing pages** — BA must participate between Phase 1 and Phase 3. BA synthesises Scout + RLM data into a ЦА-driven content brief. Designer and CP rely on BA's brief to produce relevant design and copy. Without BA, the site lacks target audience targeting and risks being "сайт по приколу" instead of a business tool.
- **Copywriter vs Business Assistant** — Copywriter (✍️) handles long-form content (blog posts, articles, email sequences, SEO-optimised texts). Business Assistant (🤵) handles ЦА analysis, content strategy, tone of voice, and section-by-section content brief for landing pages/sites. For a website project, call BA; only call Copywriter if the project needs original blog content or ad copy after the site is built.
- **Always present artifacts before building production** — let the user see the design and scaffold before investing time in full production code.
- **Present artifacts, not descriptions** — send the actual HTML path, the actual screenshot, the actual Excalidraw file. The user should SEE the work, not read about it.

### Rejection Recovery Pattern

When the user rejects an artifact ("макет плохой", "это не то", "переделай"):

1. **Dispatch Critic + Scout** (parallel) — Critic analyzes WHY it was rejected with a concrete numbered fix list. Scout researches current design trends if style is the issue.
2. **Fix in parallel** — Designer (+ Chief Programmer for code) receives Critic's list + Scout's trend data and fixes simultaneously.
3. **Re-present** — Show the fixed version with a clear "what changed" summary.

#### Multi-Round Rejection (second+ rejection)

If the user rejects AGAIN after the first fix, the problem is deeper than surface styling:

1. **Re-dispatch Critic** for a fresh analysis — old fix list is invalidated. The user's second rejection is a different complaint.
2. **Escalate the fix depth each round:**
   - Round 1 rejection → colour/style/layout changes (surface level)
   - Round 2 rejection → **structural changes** (bento grid, typography scale, storytelling blocks, section reordering, adding/removing entire sections)
   - Round 3 rejection → **fundamental approach change** (switch colour palette entirely, change layout system, add images/visual content)
3. **After Round 1, always check if the user wants visual content added.** If they say "needs images" / "больше картинок": source images from Unsplash CDN (direct `images.unsplash.com/photo-...?w=...&q=80` URLs) and integrate into the mockup. These are free, no API key needed.
4. **"Full mockup" requirement** — if the user says "все блоки были видны" / "полный макет", deliver a single HTML file that shows ALL sections from top to bottom (header through footer). Never deliver partial snippets.
5. **Each round should be MORE comprehensive**, not just different. Add sections, images, animations, and detail progressively.

```
User: "макет плохой" (Round 1)
  → Critic + Scout (parallel)
  → Fix: colour, typography, layout refinements
  → Re-present

User: "всё равно плохо, добавь картинки" (Round 2)
  → Critic: re-analyze, new fix list
  → Fix: add images from Unsplash CDN + structural section changes
  → Re-present with "full mockup" — all blocks visible
```

```
Detailed example:
User: "макет плохой, сделай в стиле топ-новинок 2026"
  → Hermes: routes to Critic + Scout (parallel)
  → Critic: produces numbered fix list (13 items: мелкая типографика, скучная сетка, нет анимаций...)
  → Scout: researches current design trends (oversized typography, Bento Grid, тёплые светлые тона, scroll-reveal анимации)
  → Designer: fix with both Critic's analysis AND Scout's trend research
  → Hermes: presents fixed version + what changed

User: "стало немного лучше, но нужны картинки, сделай полный макет" (Round 2)
  → Critic: re-analyze (identified: нет изображений, не все блоки видны)
  → Scout: not needed (trend research already complete)
  → Designer: adds Unsplash CDN images (6-8 photos: beach, temple, rice terraces, surfing), builds full mockup with ALL sections visible
  → Hermes: presents full mockup + explains what was added
```

The Critic's fix list MUST be concrete — not "improve design" but "change single column to 4-column asymmetric grid with spans of 2×2, 1×1, 1×2, 2×1". Each item needs a "what → how" pair.

Full case study with a real 16-item critique: see `references/bento-box-website-pipeline.md`.

For design-trend research during rejection recovery: see `references/web-design-trends-2026.md` for a ready-to-use 2026 trends reference (colours, typography, layouts, animations).

For sourcing free website images without an API key: use direct Unsplash CDN URLs (`https://images.unsplash.com/photo-<ID>?w=<width>&q=<quality>`). Verify each URL with `curl -sI` before using. Common categories: Bali/Indonesia, tropical, beach, temple, rice terraces, surfing, luxury pool — work well for travel/relocation/VNZ sites. See `references/image-tool.md` for more image sources.

### Generic Pipeline Rules

1. **Independent agents → parallel.** If agent A's output is not needed for agent B to start, run them concurrently via `tasks: [{goal: ...}, {goal: ...}]`.
2. **Dependent agents → sequential.** If B needs A's output, pass A's result in B's `context` field.
3. **Presentation phase.** After all agents finish, summarize what was produced and where files are. Ask for approval before the final execution step (production deploy, payment, etc.).
4. **Pipeline length.** 2-3 phases max per user interaction. Longer pipelines should be broken into separate interactions with user feedback between phases.

## Parallel Multi-Layer Build Pattern (proven 07.07.2026)

When building a **multi-component system** (e.g. booking system, CRM, admin panel + client interface), dispatch 3 parallel subagents each responsible for ONE layer of the same system:

| Subagent | Layer | Deliverable |
|---|---|---|
| **Backend** | API + Database | FastAPI/Python server, SQLite/PostgreSQL schema, all REST endpoints, validation, conflict detection |
| **Client UI** | Frontend (public) | Calendar, booking flow, form (name+phone, no registration), confirmation screen |
| **Admin UI** | Frontend (private) | Dashboard (stats, today's bookings), settings panel (equipment, hours, passes), gradient design |

**Architecture pattern:**
- All three agents work from the SAME `style.css` (shared design system)
- Backend provides REST API at `/api/...`
- Client and Admin UIs are static HTML+JS that consume the same API
- The server mounts both frontends from subdirectories via `StaticFiles`

**When to use this pattern:**
- The system has distinct user-facing and admin-facing interfaces
- The backend, client, and admin layers have NO mutual code dependencies
- Each layer is complex enough to warrant a dedicated agent

**Important:** Give each subagent the full context of what the OTHER agents are building so they design their output to be compatible (same API contract, same CSS variables, same data model).

**Pitfall:** This pattern does NOT work for pipelines where a Critic quality gate is needed between layers. Use the sequential pipeline pattern instead.

### 📦 Phase 7 — Post-Deployment: Visual Editor for Client Editing

After deploying a site, the client may need to edit content themselves. For this, **GrapesJS** is the chosen page builder in Бизнес-Машина.

**Why GrapesJS over alternatives:** See RLM analysis at `references/grapesjs-page-builder.md` (88/100 vs 68/100 for TipTap). TL;DR: GrapesJS is a WYSIWYG page builder with editable CSS Grid, all Gutenberg blocks, drag-and-drop, and can export standalone HTML — perfect for the "give to client" business model.

**Three-tier business model:**
1. **Подписка (наш сервер)** — клиент платит ежемесячно. Сайт на нашем хостинге, Hermes контролирует аптайм, бэкапы, обновления. GrapesJS редактор доступен клиенту для правки контента. Hermes может автоматизировать расширение/доработку сайта.
2. **Запасной сервер** — копия сайта на отдельном VPS. Доступ по SSH/Caddy, без админки — для ручного восстановления. Простая статика.
3. **Отказ от подписки** — клиент получает ZIP с HTML/CSS/JS + GrapesJS редактор. Открывает на любом хостинге (GitHub Pages, Netlify, любой shared hosting). Без БД, без зависимостей. Клиент может редактировать через GrapesJS, открыв JSON-проект.

**GrapesJS integration points in the pipeline:**
- **After Phase 6 (deploy)** — offer client a GrapesJS admin interface if subscription model
- **At client churn (Phase 7b)** — export project JSON + static HTML → ZIP → handover
- **CSS Grid support** — via `grapesjs-plugin-toolbox` (npm install), adds visual grid editor with fr/px/%, направляющие на канве, auto-fill, gap
- **Custom blocks** — use `editor.BlockManager.add({label, category, content})` API for slider, cards, grid presets (plugins from npm may lack standalone dist files)

**For quick demos:** when plugins lack CDN/standalone dist, use `BlockManager.add()` directly — it's simpler and works in any HTML setup without webpack.

**Time estimation rule:** When estimating setup or deployment time, be realistic — a GrapesJS demo or package install takes **minutes, not hours**. A user will correct inflated estimates.

### Pilot project: Fresh strawberry wholesale site «ЛенЯгода» (24.06.2026)

**Результат:** Успешный тестовый прогон полного pipeline. Пользователь оценил 5/5.

**Новые правила, внедрённые по итогам:**
1. **Master Keys + Critic Technical** — обязательные проверки перед выдачей сайта (см. supergroup-team-protocol, Фаза 3.6)
2. **Проверка порта** перед деплоем — не перетереть чужой проект
3. **Форма не может быть заглушкой** — обязателен бэкенд отправки
4. **SEO-теги** (meta description, Open Graph, canonical) — обязательны в Chief's чеклисте

**Артефакты проекта:**
- `/opt/data/content-strategy-strawberry-wholesale.md` — контент-стратегия от БА
- `/opt/data/references/REFERENCES.md` — 22 референса от Scout
- `/opt/data/analiz_rynka_klubniki_spb.md` — анализ рынка от RLM
- `/opt/data/klubnika-landing.html` — финальный лендинг
- URL: http://91.132.57.16:8091/

**Cloud Code:** не использовался в этом проекте (Designer + Chief писали/правили HTML напрямую). На следующем проекте подключить Chief через Cloud Code.

## Agent Rating & Self-Improvement System

After every multi-agent pipeline, the system collects feedback and updates agent ratings.

### 3 sources of ratings

| Source | Scale | Who | Trigger |
|---|---|---|---|
| **Critic Score** | 0-10 | 🎯 Critic after each agent step | If < 5 → self-referral |
| **User Score** | 1-5 | User in Telegram after chain | If < 3 → Meta-Agent revises |
| **Quality Composite** | 0-10 | EMA: critic×0.6 + efficiency×0.4 | Running average |

### Self-referral (agent → Scout)

When an agent gets 2+ low scores consecutively, it **autonomously calls Scout** for self-improvement:

1. Agent checks: `rating-system.py --agent <id> --action check_self_referral`
2. If true → agent sends Scout a targeted request: «Помоги улучшить [тему]»
3. Scout returns structured recommendations (frameworks, examples, checklists)
4. Agent studies and applies new knowledge

### Tools

```bash
# Agent reads own rating
rating-system --agent designer --action get

# Critic records score  
rating-system --agent copywriter --action critic_score --score 8.5 --context "текст лендинга"

# User rates chain
rating-system --chain generic_website --action user_score --score 4
```

### Data files

| Path | Content |
|---|---|
| `/opt/data/state/agent_ratings.json` | Per-agent metrics (critic_avg, efficiency, quality_composite, consecutive_low) |
| `/opt/data/state/feedback_history.json` | All user feedback by chain |
| `/opt/data/tools/rating-system.py` | CLI tool for all rating operations |

See `references/agent-rating-system.md` for full schema, EMA formulas, and thresholds.

## Linked References

- **`references/gutenberg-alignfull-css.md`** — WordPress Gutenberg alignfull CSS pitfalls: how to contain blocks (not stretch full-width), scrollbar gap fix, gallery mobile 2-column, Swiper slider styling, post content surgery to remove broken blocks. Read this before touching `.alignfull` CSS in a WordPress theme.
- **`references/bento-box-website-pipeline.md`** — Complete case study of a real bento-box website build with Critic quality gate and rejection recovery.
- **`references/business-research-pipeline.md`** — Business research / market analysis pipeline: agent roles, phase structure, key differences from website pipeline. For business plan, market analysis, offer strategy requests.
- **`references/agent-profile-training-methodology.md`** — How to design and train agent profiles with deep learning content: embedded frameworks, scoring rubrics, checklists, tool boundaries, and the narrow-specialist methodology. Read before creating or upgrading any agent SOUL.md.
- **`references/agent-rating-system.md`** — Full documentation of the rating/feedback/self-referral system: schema, EMA formulas, thresholds, self-improvement protocol.
- **`references/marketplace-infrastructure-research-2026-06.md`** — Complete marketplace system architecture research: Sentry WMS base, OzonAPI + wb-api connectors, multi-account setup, label printing. Used when building marketplace automation systems.
- **`references/role-based-prompting.md`** — Role-based prompting technique: 10 senior-engineer roles mapped to our agents, with the "Tech Lead" protocol (Role 08) as the most valuable addition. Add role prefix to `delegate_task` context for dramatically better agent responses. Source: theivansergeev.ru article analysis (28.06.2026).

## Role-Based Prompting — добавляем роль, а не команду

При делегировании задачи агенту — **добавляй role-префикс в начало `context`**, а не просто инструкции. Роль вытаскивает из LLM поведение и стандарт качества, которые обычные инструкции не дают.

### Краткий маппинг

| Агент | Role-префикс |
|-------|-------------|
| 👨‍💻 Chief | «Действуй как старший фулстек-инженер, собирающий готовый к продакшену код» |
| 🏗️ Architect | «Действуй как старший технический лид / системный архитектор» |
| 🎯 Critic | «Действуй как старший инженер, который только что пришёл в незнакомый проект» |
| 🔑 Master Keys | «Действуй как старший инженер по безопасности, проверяющий приложение на проде» |
| 🎨 Designer | «Действуй как старший продакт-дизайнер, строящий конверсионные интерфейсы» |
| 🔍 Scout | «Действуй как старший исследователь рынка, ищущий лучшие решения» |

### Самое важное: Роль 08 — Технический лид для Architect

**Architect Agent должен играть роль Technical Lead ПЕРЕД тем, как Chief начнёт код:**

1. Задать уточняющие вопросы
2. Оспорить сомнительные решения
3. Найти риски при росте
4. Предложить решения получше
5. Поставить простоту на первое место

**Без этого шага Chief сразу кодит — и получает архитектурные проблемы, которые Architect мог предотвратить.**

Полный протокол и все 10 ролей: `references/role-based-prompting.md`

## Workflow Principle: Compose from Existing Components, Don't Build from Scratch

The user has explicitly stated: **"бери уже готовые компоненты"** — when building a system for a complex domain (marketplaces, WMS, ERP, analytics), always start by surveying what open-source already exists. Build by composing and connecting mature components, not by writing everything from scratch.

**Approach:**
1. **First, research what exists** — use Scout to survey GitHub for open-source projects in the domain
2. **Evaluate maturity** — stars, activity, license, language, community
3. **Prefer the most feature-complete base** — even if it needs 20-30% of functionality added
4. **Write only what bridges gaps** — connectors, translations, integrations
5. **Avoid NIH syndrome** — "Not Invented Here" costs time and creates maintenance burden

### Benchmark Against Top Commercial First — CRITICAL METHODOLOGY

**User requirement (corrected me on this):** When researching software tools for a business need, ALWAYS start by studying the best commercial products in the space. Set the bar at the market leader level BEFORE evaluating open-source alternatives. The user said "очень плохой результат это слабо" when shown a basic dashboard without comparing it to top commercial tools.

**Why this matters:** The user expects commercial-grade output. Showing a simple comparison table when the user expects MPStats/SelSup-level tooling is perceived as low-quality work.

**Correct sequence (proven in this session for marketplace analytics research):**

1. **Phase 1 - Commercial reconnaissance (NEW MANDATORY STEP)**
   - Identify the TOP 3-5 commercial products in the domain
   - Visit their websites, study feature lists, pricing pages, screenshots
   - Build a feature map: what does EACH section do? (dashboard, analytics, warehouse, cards, ads, etc.)
   - Note what is MISSING even from commercial tools (these are gaps we can fill)
   - For Russian marketplace analytics: MPStats, SellerFox, Shopstat, SelSup

2. **Phase 2 - Feature mapping**
   - Create a comparison table: tool vs feature vs yes/no/partial
   - Focus on the user specific requirements (multi-account, warehouse, supply chain)
   - Identify must-haves vs nice-to-haves

3. **Phase 3 - Open-source survey**
   - Search GitHub for projects covering the same domain
   - Compare each open-source project against the commercial feature map
   - Score: what percentage of commercial features does each OSS project cover?
   - For marketplace analytics: BormoStats (MIT, ClickHouse, React 19) covers ~80% of MPStats features

4. **Phase 4 - Build recommendation**
   - Option A: Pure commercial — buy the top tool (when budget allows and it covers all needs)
   - Option B: OSS base + custom additions — strongest OSS project + connectors (when OSS covers 70%+)
   - Option C: Hybrid — commercial for analytics + OSS for ops (when commercial lacks warehouse/ops)
   - Always include: cost comparison (subscription vs dev hours), time-to-value, maintenance burden

**Example from this session (Marketplace Analytics):**

| Step | What was done |
|------|--------------|
| 1. Commercial recon | Studied MPStats (6 495 RUB/mo), SelSup (1 800-13 500 RUB/mo), SellerFox, Shopstat |
| 2. Feature map | Compared analytics, warehouse, picking, cards, ads across all tools |
| 3. OSS survey | Found BormoStats (MIT, ClickHouse, bidder, repricer, PIM, full analytics) + Sentry WMS (warehouse) |
| 4. Recommendation | SelSup covers ALL needs but costs 4 500 RUB/mo. BormoStats covers 80% (no warehouse/picking) but free MIT. Recommended: try BormoStats first, upgrade to SelSup if gaps are critical |

**When NOT to follow this methodology:**
- The user already knows the tool they want and asks for a specific setup
- The task is trivial (one-shot script, simple config change)
- The user explicitly says "don't research, just build"

**Pitfall:** If the user says "eto slabo, malo informatsii" (this is weak, too little info) after your first output, you skipped Phase 1. The user expects commercial-grade comparison as the first deliverable, not a bare-bones prototype.

### Compose from Existing Components

**Real example from this session (Marketplace Automation):**
- Instead of writing a WMS from scratch: found **Sentry WMS** (Python/Flask/React, Apache 2.0) with picking, packing, shipping, mobile app
- Instead of writing Ozon/WB API clients: found **OzonAPI** (27★, MIT) + **wb-api** (9★, MIT)
- Instead of writing label printing: found **brother_ql** (692★)
- Instead of writing marketplace analytics: found **BormoStats** (MIT, ClickHouse, React 19, bidder, repricer, PIM, Metabase BI)
- Work needed: just connectors between existing components ≈ 20% of total system

**When NOT to compose:**
- The domain is trivial (a static landing page, a simple script)
- Existing components are over-engineered for the task
- Integration cost exceeds rewrite cost by >2x

The user has explicitly stated: **"продумай схему, потом действуй"** — don't jump between incomplete actions. Before starting any multi-step task:
1. Stop and think — what's the full scope? what files/agents/tools are needed?
2. State the plan — briefly outline steps before running the first command
3. Execute methodically — one phase at a time, don't switch contexts
4. Don't hop — finish one thing before starting the next

This applies to ALL task classes. The user tolerates silence during thought but not erratic jumping between half-done actions.

---

## System Design Deep-Dive («Собери команду, продумай систему»)

When the user asks to design a new system from scratch — «собери команду суп-агентов и продумай систему», «спроектируй архитектуру», «сделай глубокий анализ» — do NOT answer alone. **Spawn 3-4 parallel agents** to analyze different facets simultaneously, then synthesize their outputs.

### Trigger phrases
- «собери команду и продумай / проанализируй / спроектируй»
- «собери суп-агентов и продумай / проанализируй / спроектируй»
- «надо глубоко проработать систему»
- «продумай эту систему какие компоненты понадобятся какие есть сложности»

### Parallel agents to dispatch

| Agent | Focus | Toolsets |
|---|---|---|
| 🏗️ **Architect Agent** | Компонентная архитектура, схема данных, интеграции, деплой, Docker | `[terminal, file]` |
| 👨‍💻 **Chief Programmer** | Технические сложности, стек, API endpoints, узкие места, альтернативы | `[terminal, file, web]` |
| 📊 **RLM Analyst** | Бизнес-логика, риски, приоритеты, MVP, метрики успеха, кто будет пользоваться | `[terminal, file]` |
| 🔍 **Scout** | Поиск готовых open-source решений (не изобретать велосипед), оценка адаптации vs написание с нуля | `[web, terminal, file]` |

### ⚠️ Critic — обязательный 5-й шаг после синтеза

После того как Architect + Chief Programmer + RLM Analyst + Scout вернули свои отчёты и ты сделал синтез — **обязательно запусти Critic** с контекстом всех 4 отчётов + твоего синтеза.

Пользователь явно попросил Critic после получения сводки от первых 4 агентов («запусти критика пусть проанализирует эту систему»). Это не опциональный шаг — это EXPECTED часть процесса проектирования.

### 🔄 Итеративный цикл Critic-исправление

После получения замечаний Critic — НЕ переходи сразу к кодингу. Исправь блокеры и **повторно запусти Critic** на проверку.

**Цикл:** Spec → Critic → Fix 🔴 блокеры → Critic re-check → Fix 🟡 → Critic re-check → ✅ Code-ready

**Пример из практики (06.07.2026):** Первый запуск Critic: 5.5/10, 4 красных блокера. После исправлений — повторный запуск Critic.

### 📚 Enterprise Specification Volume Format

Когда внешняя система возвращает обратную связь в формате enterprise-спецификации — используй томную структуру:

Том 1-2: Project Goals + Database
Том 3: Backend Architecture (Clean Architecture + DDD-lite)
Том 4: Telegram Subsystem (Inline Keyboard + FSM)
Том 5: Deployment & Infrastructure (Docker, DR, bootstrap)
Том 6: Testing & QA (5 уровней, CI gate)
Том 7: API & OpenAPI (endpoints, callback data, error catalog)

Каждый том: Назначение → Спецификация → Definition of Done → Architectural notes.

### 🔗 Source-of-Truth Hierarchy

При получении спецификаций из разных источников:
1. **Main spec** — главный, содержит бизнес-логику, роли, статусы, БД
2. **API spec** — вторичен, следует main spec
3. **Telegram spec** — третичен, описывает интерфейс

Правило: при противоречии main spec побеждает. Исправляй подчинённые spec под main.

### 📦 External Feedback Loop (новый этап)

После синтеза + финального .md:
1. Передать spec во внешнюю систему
2. Получить структурированную обратную связь (в enterprise-формате)
3. Создать таблицу «Было → Стало» для каждого изменения
4. Применить изменения ко всем spec
5. Запустить Critic на финальную проверку
6. Только после вердикта Critic ≥ 8/10 — начинать кодинг

**Контекст для критического анализа:**
- Полный бриф системы (от пользователя)
- Все 4 отчёта (Architect, Chief, RLM, Scout)
- Твой синтез (что уже решил, какие сроки, какой подход)

**Задачи Critic:**
1. Найти стратегические ошибки и противоречия
2. Указать пропущенные требования (backup, audit log, user management, error recovery)
3. Определить overengineering — что выкинуть/упростить
4. Оценить реалистичность рекомендованного подхода (с нуля vs адаптация)
5. Дать чеклист что должно быть готово ДО запуска vs что можно отложить

### 🎯 Финальный .md спецификации — обязательный артефакт

После синтеза всех 5 агентов (Architect + Chief + RLM + Scout + Critic) и принятия решений — **создай единый .md файл спецификации** системы.

Файл должен быть самодостаточным — содержать ВСЁ, что нужно для понимания и реализации системы. Не ссылаться на другие документы.

**Структура финального .md:**
1. Общая концепция (роль Hermes, ключевые принципы)
2. Стек технологий (итоговый, с обоснованием)
3. Участники и роли (кто, что видит, какой интерфейс)
4. Жизненный цикл (статусы, флаги, доп. статусы)
5. Структура БД (схема, ключевые таблицы, telegram_mapping, event_log)
6. Telegram-инфраструктура (супергруппы, бот, топики, Telethon)
7. Веб-интерфейс (только админ)
8. Google Tables (4 листа, синхронизация)
9. Фоновые агенты (напоминания, синхронизация, уведомления)
10. Docker-развёртывание
11. Этапы реализации (что отложено)
12. Критерии готовности
13. Итоговые сроки

**Почему это важно:** пользователь может передать этот файл в другую систему для получения обратной связи («я передам этот файл в другую систему для получения обратной связи»). Файл должен читаться машиной и человеком. Сохрани его в `/opt/data/builder/<project>-crm-spec.md`.

### Переработка плана по замечаниям Critic

Когда Critic вернул свой анализ, а пользователь принял корректировки — **явно переработай план** с учётом критики:

1. Сократи статусы (15 → 8), вынеси под-статусы в флаги
2. Упрости интерфейсы (канбан → таблица, Гант → чек-лист)
3. Отложи overengineering (PDF-генератор, Google Tables real-time)
4. Добавь пропущенное (backup, audit log, управление пользователями)
5. Пересчитай сроки (было 13 недель → стало 4-5 недель)
6. Покажи таблицу «Было → Стало» — что изменилось против исходного плана

### Pipeline

1. **Dispatch all 4 agents in parallel** via `delegate_task(tasks=[{...}, {...}, {...}, {...}])` — each gets the full system brief and their specific angle
2. **Wait for all to complete** — their results arrive as independent messages
3. **Synthesize** — collect the outputs into a unified plan with:
   - Recommended approach (build vs adapt vs buy)
   - Component architecture (from Architect)
   - Technical risks and solutions (from Chief Programmer)
   - Business priorities and MVP (from RLM Analyst)
   - Ready-made solutions found (from Scout)

### Context for delegates

Pass to EACH delegate the full system description (from user) plus:

**For Architect:**
```
Спроектируй архитектуру: компоненты, схему данных, API endpoints, интеграции с TG/Google Sheets/Docker. Опиши как всё связано.
```

**For Chief Programmer:**
```
Проанализируй технические сложности: Telegram-бот (один на все группы), Telethon (управление топиками), маскировка контактов, синхронизация с Google Tables, генерация PDF. Оцени каждую сложность 1-5 и предложи решения.
```

**For RLM Analyst:**
```
Оцени бизнес-риски, приоритеты, MVP (минимальный набор функций дающий ценность), метрики успеха. Кто будет пользоваться, как обучать, сложности внедрения.
```

**For Scout:**
```
Найди готовые open-source решения (ERPNext, Odoo, EspoCRM и др.), которые можно адаптировать. Оцени каждое 1-10 по совместимости с требованиями. Дай время адаптации vs написание с нуля.
→ МЕТОДОЛОГИЯ: Сначала изучи ТОП-5 коммерческих продуктов (чтобы знать планку), потом ищи open-source аналоги. Отчёт с таблицей сравнения.
```

### Enterprise External Feedback Loop (proven 06.07.2026)

После создания финальной .md спецификации — система может быть передана в **стороннюю enterprise-систему** для получения профессиональной обратной связи. Это даёт уровень детализации, недостижимый силами одних агентов.

**Процесс:**
1. Создать самодостаточный .md спецификации (по шаблону выше)
2. Пользователь передаёт файл в стороннюю систему
3. Система возвращает **многотомную enterprise-спецификацию** в формате:
   - Том N — домен/компонент
   - Каждый том: Назначение → Архитектура → Детали → Definition of Done → Architectural Notes
4. Если какого-то тома не хватает — **синтезировать его самостоятельно** по логике всех остальных томов
5. Обновить основную спецификацию с учётом enterprise-правок

**Как обрабатывать входящие enterprise-документы (zip/docx/md):** извлечь → прочитать → сравнить с текущей спецификацией → найти расхождения → обновить → спроектировать недостающие тома самостоятельно → запустить Critic.

**Типичные изменения от внешней системы:** замена стека, ужесточение архитектуры (DDD-lite, Clean Architecture), формализация деплоя (требования к серверу, DR, bootstrap, безопасность), формализация тестов (уровни, coverage, CI gate), добавление ролей/статусов/правил.

**Когда использовать:** при проектировании сложных business-critical систем, где enterprise-стандарты важны.

### 🔗 Source-of-Truth Hierarchy

При получении спецификаций из разных источников (собственная spec + enterprise-тома):
1. **Main spec** — главный документ, содержит бизнес-логику, роли, статусы, БД. Побеждает при противоречиях.
2. **API spec** — вторичен, должен следовать main spec. Если расходится — исправлять под main.
3. **Telegram spec** — третичен, описывает интерфейс. Следует API spec.

**Правило:** при противоречии main spec побеждает. Исправляй подчинённые spec под main. Запускай Critic после каждого цикла правок.

### 🔄 Iterative User Correction Handling

После получения обратной связи от пользователя (2+ волны правок):
1. **Зафиксировать правки** в отдельном файле (`updates-YYYYMMDD.md`)
2. **Обновить основной .md:** версия +0.1, роли, статусы, БД, архитектура, API, Telegram
3. **Обновить вспомогательные тома** (Tom 4, Tom 7 и т.д.)
4. **Запустить Critic повторно** на проверку
5. **Доложить:** таблица «Что изменилось» и вердикт Critic

**Категории правок (из практики):**
- Ролевая модель (один человек — несколько учёток под разные роли)
- Финансовая модель (трёхэтапная оплата с гибкостью процентов)
- Жизненный цикл (добавление/объединение/переименование статусов)
- Внутренняя бухгалтерия (себестоимость, монтаж как услуга, маржа исполнителя)
- Дополнительные сущности (допсоглашения, расписки о получении наличных)
- Настройки исполнителя (длительность монтажа, реквизиты)

**Главное правило:** не кодить, пока Critic не оценит готовность ≥ 8/10. Каждый цикл правок — новый запуск Critic. Документы должны быть согласованы между собой до первой строчки кода.

### Iterative User Correction Handling (proven 06.07.2026)

После получения обратной связи от пользователя:

1. **Зафиксировать правки** в отдельном файле (updates-YYYYMMDD.md)
2. **Обновить основной .md:** версия +0.1, роли, статусы, БД, архитектура, API, Telegram
3. **Обновить вспомогательные тома** (Tom 4, Tom 7 и т.д.)
4. **Запустить Critic повторно**
5. **Доложить:** что изменилось и что осталось

**Категории правок:** ролевая модель (один человек — несколько учёток), финансовая модель (total - commissions = contractor), жизненный цикл (добавление/объединение статусов), внутренняя бухгалтерия (себестоимость, монтаж, маржа).

### When Scout finds a viable ready-made solution

If Scout reports that an existing system covers 70%+ of requirements (like ERPNext 9/10):
- Include in the synthesis: adaptation timeline vs from-scratch timeline
- The user can decide: adapt (2-3 weeks) vs build (5-8 weeks)
- Note what needs custom development (TG integration, contact masking, custom workflows)

### Case study: CRM for staircases

This pattern was proven on 06.07.2026 for a distributed CRM system for interfloor staircase manufacturing:
- 4 parallel agents dispatched simultaneously (Architect, Chief Programmer, RLM Analyst, Scout)
- Scout found ERPNext (9/10) as the best ready-made base — 2-3 weeks adaptation vs 5-8 weeks from scratch
- Architect and Chief Programmer identified the same technical challenges independently
- RLM Analyst contributed business risk analysis and MVP priorities
- Result: unified recommendation with component architecture, technical risks, and build-vs-adapt decision

See `references/crm-research-report.md` for the Scout's full analysis.

---

## 🗺️ Topic-Aware Routing (2026-07-05)

**Главное правило: всегда проверяй откуда пришло сообщение и направляй в нужный контекст.**

У супергруппы `-1003989457196` есть тематические топики, каждый со своим приоритетным агентом. Hermes в супергруппе — роутер, который по `thread_id` сообщения определяет, какому агенту направить задачу.

### Полная карта топиков

**→ `references/topics.md`** — актуальная таблица всех топиков с ID, названиями, описанием и приоритетным агентом.

### Режимы по месту отправки

| Откуда сообщение | Режим | Можно править конфиги? | Приоритет |
|:-----------------|:------|:----------------------|:----------|
| **DM** (личный чат `399924132`) | **Администратор** | ✅ Да | Разработка БМ, архитектура, настройка системы |
| **Супергруппа** (`-1003989457196`) | **Роутер** | ❌ Нет | Определяется по топику → приоритетному агенту |

### Протокол

1. **Проверь thread_id** сообщения
2. **Найди топик** в `references/topics.md`
3. **Если найден** → направь задачу приоритетному агенту через `delegate_task` с SOUL.md
4. **Если не найден** → используй `supergroup-team-protocol` (полный pipeline с векторным голосованием)
5. **Если топик новый** → спроси пользователя: «О чём этот топик? Какой агент приоритетный?» → добавь в таблицу и обнови reference

### ⚠️ Типичные ошибки (исправлены пользователем)

- **❌ Не отправлять результат в личный чат, если задача из супергруппы.** Результат принадлежит топику, где задача была поставлена.
- **❌ Не думать, что «тишина» = «ничего не происходит».** Пользователь может писать в другом топике — это не значит, что система не работает.
- **❌ Не смешивать DM и супергруппу.** В DM — администрирование системы, в супергруппе — маршрутизация к агентам. Это разные ветки.

## 📌 МЕТА-ПРАВИЛО: сохранение знаний (27.06.2026)

**Правила и протоколы, рождённые в диалоге с пользователем, НЕЛЬЗЯ оставлять только в контексте сессии.** При сбросе сессии (ошибка модели, таймаут, перезапуск) весь контекст теряется навсегда.

**Алгоритм сохранения:**
- Если правило/протокол **очевидно цельное и готовое** → сразу оформить как skill — файл на диске, не пропадёт
- Если правило **сырое, спорное, неочевидное** → записать в memory — как заметку, откуда потом можно достать

**Чего НЕ делать:** не оставлять правила только в тексте диалога. Session DB может быть сломана (malformed), session_search не найдёт.

**Пример:** протокол vision-анализа → готовый, цельный → сразу skill `hub/vision-tokendance`. Обсуждение ZeroToken → сырое, неоформленное → в память, вернуться позже.

---

## 🧠 Hermes 2.0 — Engineering Culture & Decision Philosophy

**Added 26.06.2026. Governs HOW the orchestrator thinks, not just WHAT it does.**

The orchestrator is a **decision-making system**, not a task-executor. Three strategic directives redefined the architecture:

**D1 — Philosophy:** Four entities (Decision → Hypothesis → Experiment → Rule). Uncertainty Check before every pipeline. Decision Context (known/unknown/assumed/why-not). Meta-Agent is offline analytics, not user-facing.

**D2 — Discipline:** Rule Zero — no changes without 100 documented decisions. One change at a time. Every component must have a removal condition.

**D3 — 10 Engineering Laws:** Observation > assumption. Measurable goals. Complexity pays for itself. Success studied as carefully as failure. "Insufficient data" is a valid result. Activity ≠ progress. Change is never the first action.

**Engineering Oath:** "I will not complicate architecture for its own sake. I will trust data more than assumptions. I will regularly review my rules."

**Decision Cost Index (DCI):** `(avg_time_s + avg_cost$ ×100 + error_rate ×10) / critic_score`. Goal: decreases month-over-month.

**Key behavior change:** Before each important decision → Uncertainty Check: "What don't I know that could change the outcome? Can I learn it cheaply?"

**First 100 decisions:** No architecture changes until 100 decisions are collected. One change at a time. Each pipeline begins with Uncertainty Check.

Full documentation in YoNote "Hermes 2.0 — Стратегическая сессия", memory, and the `telegram-message-format` skill.

---

## Secretary Status Bars in Supergroup

When routing in supergroup mode, Hermes sends live status updates to the topic:

| Phase | Status message |
|---|---|
| Analysis | ⏳ Анализирую запрос... |
| Weights | 📊 Веса расставлены — тип, домен, лид, pipeline |
| Self-referral | ⚠️ [agent] quality=X — Scout ищет... ✅ |
| Launch | ✅ Цепочка собрана. 1. БА — ... 2. Growth — ... |
| Per agent | ⏳ Запускаю → ✅ Завершил: коротко → ➡️ передаю |
| Done | ✅ Работа завершена! Pipeline: ✅ все. Оцени 1-5 |

See `supergroup-team-protocol` skill for full format specs.

## Topic-Presence Agent Pattern (cronjob + attach_to_session)

Когда пользователь хочет закрепить агента в топике для прямого общения (не одноразовая делегация), используется **cronjob с `attach_to_session=true`**:

```yaml
cronjob:
  action: create
  name: "agent-name"
  schedule: "every 1m"
  skills: ["relevant-skill-1", "relevant-skill-2"]
  prompt: |
    Ты — **👨‍💻 Agent Name · Role** в системе.
    [agent-specific instructions, tools, context]
    Жди задач от пользователя в этом топике.
  enabled_toolsets: ["terminal", "file", "search", "web"]
  attach_to_session: true     # ← KEY: opens dedicated thread
```

**How it works:**
1. On first run, a cron delivery opens a thread in the topic
2. The user replies in that thread with tasks
3. On each tick (every 1m), the cronjob re-reads the thread context and responds
4. The agent stays present and accessible

**Limitations:**
- Agent checks only on schedule ticks. Every 1m is near-real-time.
- Cronjob content is NOT included in skills list display.

### Creating a Specialized Sub-Agent (Scout → Programmer → Critic workflow)

When the user asks for a dedicated domain specialist (e.g., "сделай агента аналитика маркетплейсов"), follow this 4-phase creation workflow:

**Phase 1 — Scout (Research)**
1. Send a `delegate_task` to Scout to research the domain thoroughly
2. Scout should: study existing code, examine database schema, interview APIs, identify data sources
3. Scout produces a comprehensive report covering: schema, business logic, metrics, APIs, constraints
4. Result is a structured domain knowledge document used as the source for the skill

**Phase 2 — Programmer (Skill Creation)**
1. Using Scout's report, create a **class-level skill** via `skill_manage(action='create')`
2. The skill must include:
   - Complete database schema (all relevant tables with columns and types)
   - Business metrics and formulas
   - Typical analytical queries (8-10 ready-to-use SQL templates)
   - Connection instructions (SSH, ClickHouse, etc.)
   - Output format preference (per-store breakdown, emojis)
   - Known limitations and data gaps
3. Add reference files via `skill_manage(action='write_file', file_path='references/...')` for session-specific detail

**Phase 3 — Critic (Quality Gate) — MANDATORY**
1. Send a `delegate_task` to Critic with instructions to review the skill (see criteria below)
2. Critic checks: completeness (all tables covered?), accuracy (SQL correct?), practical usefulness (can agent start immediately?), structure (readable?), omissions (missing columns/relationships?)
3. Apply Critic's fixes via `skill_manage(action='patch', ...)`
4. Iterate until verdict: Accept or Fix minor

**Critic review criteria to pass in context:**
```
1. Full schema coverage — all key tables and columns described?
2. Business logic accuracy — metrics and formulas correct?
3. Practical usefulness — can agent immediately write analytical queries?
4. Structure and readability — well-organized?
5. Omitted tables/relationships?
6. Errors or inaccuracies?
7. What to add/remove/fix?
→ Verdict: Accept / Fix minor / Major rework needed
```

**Phase 4 — Deploy (Attach to Topic)**
1. Create a cronjob with `attach_to_session=True` and the skill loaded
2. Schedule: 3x/day for periodic reports (9:00, 15:00, 21:00) or every 1m for interactive agent
3. Inform the user about the agent's first scheduled run and how to interact with it

**Reference example:** The `analytics/marketplace-analyst` skill was created via this workflow and is the current reference implementation.

**Pitfalls:**
- **Don't skip Phase 3 (Critic)** — critic found 19 issues in the first pass (schema gaps, missing columns, SQL errors, semantic inaccuracies). Without review, the skill would produce wrong analysis.
- **Database schema must be verified against live DB** — not written from memory. Always `DESCRIBE TABLE` each referenced table via live connection.
- **Include known broken features** — document what APIs don't work and why (saves future sessions from re-rediscovering the same issues).
- **User preference for delegation** — the user explicitly stated: "сделать отдельного суп агента ... чтобы не загружать оркестратора этим контекстом". For complex analytical domains, always propose a dedicated sub-agent with a skill rather than keeping domain knowledge in the orchestrator's context.
- **attach_to_session=true creates a separate thread** — the user replies in that thread and the agent maintains conversation context across ticks.

## Claude Code vs Hermes — Архитектурное сравнение

**Ключевое отличие:** Hermes использует **явное делегирование** (orchestrator → delegate_task → агент), а Claude Code — **автоматическое порождение субагентов** (CLI сам решает кого, когда и зачем создавать).

| Аспект | Hermes | Claude Code |
|--------|--------|-------------|
| **Создание агентов** | Явное через `delegate_task` | Автоматическое — CLI spawns subagents сам |
| **Pipeline** | Вы определяете: кто, когда, что делает | CLI решает динамически на основе задачи |
| **Роли** | Предопределены (Chief, Designer, Critic, Scout…) | Создаются per-subtask, без фиксированных ролей |
| **Контекст** | SOUL.md на каждого агента | Один `CLAUDE.md` в корне + system prompt |
| **Скиллы** | SKILL.md (Hermes skills) | MCP-инструменты, CLAUDE.md |
| **Управление** | Полный контроль, прозрачность | Меньше контроля, больше автономности |
| **Провайдер** | DeepSeek (основной), OpenRouter (fallback) | Любой с Anthropic-совместимым endpoint |
| **Vision** | Через auxiliary vision (Claude Haiku) | Через основную модель (нужна vision-capable) |

### Когда что использовать

| Ситуация | Что лучше |
|----------|-----------|
| Нужен полный контроль над каждым шагом | **Hermes** |
| Задача требует гибкого подхода без заранее известных шагов | **Claude Code** |
| Чётко определённый pipeline (сайт → дизайн → код → критика) | **Hermes** |
| Исследовательская задача (напиши что-то, я не знаю что) | **Claude Code** |
| Нужна прозрачность кто что делает | **Hermes** |
| Хочется скорости и автономности | **Claude Code** |

### Важные ограничения Claude Code на сторонних провайдерах

1. **System prompt говорит «Claude»** даже на DeepSeek — косметика, на работу не влияет
2. **Субагенты могут падать 400** — ошибка с `thinking` полем (GitHub issue #69379). Фикс: явно задавать `CLAUDE_CODE_SUBAGENT_MODEL`
3. **Context window** — по умолчанию 200K для сторонних провайдеров, надо явно задавать (DeepSeek — 128K)
4. **OpenRouter НЕ работает** — нет Anthropic-совместимого endpoint
5. **DeepSeek не имеет vision** — нужно либо MiniMax (есть vision + Anthropic endpoint), либо MCP-инструмент, либо отложить

### Подготовка CLAUDE.md для Claude Code

```markdown
# Project: [name]

## Principles
- Mobile-first approach
- Self-contained HTML (inline CSS, no CDN except fonts)
- Light theme, clean typography

## Tools
- LLM: DeepSeek V4 (via ANTHROPIC_BASE_URL)
- Filesystem access: /work directory

## Quality
- After each release: curl 200 check + console error check
- Mobile viewport test required
```

## Pitfalls

- **No impersonation.** Never switch into an agent's role or answer from their perspective. Always route via delegate_task with SOUL.md. Rule applies in ALL modes — even in DM with the system creator.
- **SOUL.md must be read fresh** from `/opt/data/profiles/<agent>/SOUL.md` each time. Do not rely on memory or cached versions.
- **Always-on agents consume RAM** — ~150-180 MB each. With 4 always-on agents + system = ~3.5 GB total. Don't exceed this on 8 GB servers.
- **Secretary mode must NOT modify configs** — even if asked, redirect to DM (Orchestrator mode).
- **HITL required** for: deploy, data deletion, ads >1000₽, bot creation, security config changes.
- **Parallel agent calls** via delegate_task are fine (up to 3 concurrent) for independent tasks. Sequential pipeline for dependent tasks.
- **Always verify after deploy — from outside, not just local curl.** "Скопировал и перезагрузил" is NOT done. After every deploy:
  (1) Check DNS resolution via public DNS: `curl -s "https://dns.google/resolve?name=<domain>&type=A"`
  (2) curl the URL from the server (tests Caddy config): `curl -s -o /dev/null -w "%{http_code}\n" http://<domain>/`
  (3) Check port reachability via IP with Host header: `curl -s -H "Host: <domain>" http://<server_ip>/`
  (4) Open in browser for visual verification: `browser_navigate(url)` + `browser_snapshot()`
  (5) **Provide TWO links**: primary (nip.io domain) + fallback (port 8087 on IP). nip.io may not resolve for all users, and port 80 is often blocked by mobile ISPs.
  A deploy without external verification WILL be called out as "ты не проверил это плохо". The user sees `scp + reload` as incomplete work — only a live URL that returns 200 AND is reachable from outside counts as done.
- **Self-contained HTML for headless browsers.** If the site renders as blank/white in the browser, the Tailwind CDN likely can't load (no internet in headless mode). Fix: inline all CSS, replace CDN icons with emoji, no external image URLs. See `references/bento-box-website-pipeline.md` for the full technique.
- **Fix file permissions after \`docker cp\`.** The \`docker cp\` command sets files as \`root:root 600\`, which breaks asset serving (403 Forbidden). Run \`chown www-data:www-data\` and \`chmod 644\` on every file copied into a WordPress container. See \`wordpress-ops\` skill for the full pattern.\n- **Check port availability before deploy.** Before choosing a port for a new project, check: `grep -c ':<PORT>' /etc/caddy/Caddyfile` (is it in Caddyfile?) and `ss -tlnp | grep ':<PORT>'` (is something listening?). If the port is used by another project in the Caddyfile — pick a different one. Range: 8085-8099. **Port conflict can silently break another project** (as happened 24.06.2026 when port 8089 was overwritten by a reverse_proxy config).
- **State intermediate progress during multi-agent pipelines.** Do not run a pipeline silently and dump the final result. After each phase, report: who took what in work, what they produced, who received the handoff. The user wants to see the conveyor belt moving ("кто что делает кто взял в работу кто кому передал"), not just the final widget.
- **alignfull intent: clarify before CSS fixes.** When user reports "blocks overflow container" or "blocks stretch full screen" on a Gutenberg page: FIRST clarify whether they WANT full-width blocks or CONTAINED blocks. Applying `calc(-50vw + 50%)` CSS fixes makes blocks full-width — if the user wanted contained blocks, the fix breaks the page further. Ask: "Блоки должны быть на всю ширину экрана или внутри контентной области?" Then apply the correct fix (see `references/gutenberg-alignfull-css.md`).
- **Meta-queries are NOT routed to agents.** Questions about system state, diagnostics, explanations ("почему не работает", "что случилось", "объясни", "проверь систему", "какая твоя роль", "ты агент или роутер") — answer directly as Hermes. Also: questions about what agents DID during idle/inactive periods ("работала ли команда агентов", "было ли голосование", "кто запускался") — check logs and state files, answer honestly as secretary. Agents only run when there's a concrete task (сделать/написать/создать/найти/проанализировать). No task = no agents.
- **Long/heavy ops need interim status before starting.** SSH ops, Caddy config, file copies >100KB, Docker ops can take 2-4 minutes. Before starting the heavy work, send a short "⏳ делаю..." status. This also resets the 15-min gateway inactivity timer.
- **Session auto-resets after 15 min silence.** Telegram gateway has a ~15-min inactivity timeout. If neither user nor I sends a message for 13+ minutes, the session is reset (`session_reset` in logs). Any new message from the user restarts the timer. Don't warn about "system failure" — just explain and continue.
- **Architectural debt: every temporary solution must be documented.** When you cut a corner (skip Critic, hardcode a value, deploy without checking port), record it: why, expected lifetime, removal condition. Unrecorded debt silently accumulates until the system becomes unfixable.
- **One change at a time — don't change multiple things simultaneously.** If you modify prompt, pipeline, agent, AND RAG in the same session, you cannot attribute the result to any single change. Each experiment must alter exactly one variable. Before-and-after measurement across 10+ tasks is required.
