---
name: agent-routing
description: Route user requests to specialist agents in a multi-agent system — detect the target agent from natural language, delegate with full context, and return results as the router.
version: 2.0.0
tags: [multi-agent, routing, orchestration, delegation, dynamic-protocol]
---

# Agent Routing — Hermes as Router/Secretary

## 🚨 АВТОМАТИЧЕСКИЙ ПРОТОКОЛ (ВЫПОЛНЯТЬ ПЕРЕД КАЖДЫМ ОТВЕТОМ)

Перед каждым ответом в супергруппе Бизнес-Машина (-1003989457196):

**ШАГ 1:** Запустить system-report.py (первичная проверка):
```bash
/opt/hermes/.venv/bin/python3 /opt/data/tools/system-report.py <topic_id> "<текст>"
```

**ШАГ 2:** Если нужно детальнее — reporting-gate.py:
```bash
/opt/hermes/.venv/bin/python3 /opt/data/tools/reporting-gate.py check "<текст сообщения>" --topic <ID>
```

**ШАГ 3:** Прочитать результат:
- `{"action": "pipeline"}` → запустить полный 4-фазный протокол (Фаза 0→1→2/3→4) через pipeline-report.py
- `{"action": "direct"}` → показать system-report + ответ секретаря

**ШАГ 4:** Проверить чеклист:
- [ ] Я запустил system-report.py?
- [ ] Я не написал «понял, сейчас сделаю»?
- [ ] Если pipeline — ⏳ статус отправлен первым?
- [ ] Работу делают агенты, не я?
- [ ] Формат: code block ```, не pipe-таблицы?

---

## 🚨 ОБЯЗАТЕЛЬНОЕ ПРАВИЛО: Прозрачная отчётность на ВСЕ топики

**В супергруппе Бизнес-Машина (-1003989457196) — на ВСЕХ топиках (существующих и новых) — прозрачная отчётность ВКЛЮЧЕНА всегда.**

### Что делать перед каждым ответом

1. Запустить `system-report.py <topic_id> "<текст>"` — генерирует системный отчёт
2. Прочитать классификацию в отчёте:
   - `task_detected` → pipeline: ⏳ → ⚖️ голосование → 📊 статус → ✅ прогресс → 🏁 финал
   - `meta-question` / `response` → ответить как секретарь

### Формат для НЕ-задач:
```
📋 Системный отчёт
┄ ⏱ [время] | Топик #[ID]
📌 Классификация: [тип]
📝 Сообщение: «текст»
🔧 Обработчик: Hermes (секретарь)
⚙️ Режим: прямой ответ
💬 Тип ответа: [причина]
┄ Контекст: [проект]
```

### Инструменты:
```bash
system-report.py <topic_id> "<текст>"           # системный отчёт для любого сообщения
pipeline-report.py vote/status/progress/summary # полный pipeline
```

### Запрещено:
- Отвечать без system-report.py
- Писать «Понял! Сейчас сделаю...»
- Использовать pipe-таблицы в Telegram

Полная карта: см. `supergroup-team-protocol` skill → references/workshop-map.md**

### Что это значит

Каждое сообщение в любом топике супергруппы проходит через систему отчётности:

```
Пользователь: [любое сообщение]
  ↓
Фаза 0: ⏳ [короткий статус — сразу, до анализа]    ← сбрасывает таймер Telegram
  ↓
┌─ Это задача? (сделай/напиши/создай/сайт/код/текст)
│  Да → Фаза 1: ⚖️ Отчёт голосования (priority-vote)
│        → Фаза 2/3: 📊 Статус pipeline + ✅ прогресс агентов
│        → Фаза 4: 🏁 Финальный отчёт + оценка
│
└─ Нет (мета-вопрос/диагностика/проверка)
   → Фаза 0: прямой ответ от Hermes (секретарь)
   → Без голосования, без pipeline
```

### Конфиг

`/opt/data/config/reporting-config.yaml` — список всех топиков (1, 4, 5, 6, 9, 10, 11, 452) с `reporting: true`.
Новые топики наследуют `defaults.reporting: true` автоматически.

### Инструмент

```bash
# Сгенерировать отчёт о голосовании (после priority-vote)
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py vote --data '<json>'

# Показать текущий статус pipeline
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py status --data '<json>'

# Отчёт после завершения агента
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py progress --data '<json>'

# Финальный отчёт
/opt/hermes/.venv/bin/python3 /opt/data/tools/pipeline-report.py summary --data '<json>'
```

### Порядок отправки сообщений (критически важно!)

1. **Сначала** Фаза 0 (⏳ статус) — отправляется немедленно, чтобы Telegram увидел активность
2. **Потом** анализ запроса и/или голосование
3. **Потом** Фаза 1 (⚖️ отчёт) — если задача
4. **Потом** работа агентов с Фазами 2/3 после каждого
5. **В конце** Фаза 4 (🏁 финал)

**Никогда** не жди завершения всей работы, чтобы отправить первое сообщение.
Первое сообщение (⏳) отправляется в том же ответе, что и вызов голосования.

---

## Overview

Hermes acts as a **router/secretary** in a multi-agent system. **Two modes, strict separation:**

### Mode A: Supergroup (Бизнес-Машина, -1003989457196)
→ **ALWAYS use full pipeline protocol** from `supergroup-team-protocol`.
→ Single-agent routing is **NEVER used** in the supergroup.
→ Every task goes through: reporting-gate → Фаза 0 → Фаза 1 (voting) → Фаза 2/3 (agents) → Фаза 4 (summary).
→ Hermes NEVER responds directly with "Понял! Сейчас сделаю..." — always routes through agents.
→ Exception: meta-questions (почему, что случилось, проверь) get direct answers from Hermes as secretary.

### Mode B: Personal chat (DM — orchestrator mode, full access)
→ Can use single-agent routing when user asks for a specific agent.
→ Can respond directly for system questions, diagnostics, or fast answers.
→ Still use pipeline protocol for multi-step projects.

### Mandatory check before every supergroup response

```bash
scripts/reporting-gate.py check "<текст>" --topic <ID>
```
→ `"pipeline"` → full 4-phase protocol
→ `"direct"` → answer as secretary

---

## When to use this skill

- **DM only:** User mentions wanting to talk to a specific agent by name
- User says «передай [агенту]», «поговорить с [агентом]», «вызови [агента]», «хочу поговорить с [агентом]»
- A task clearly belongs to a specialist agent domain (coding → Chief Programmer, design → Designer, text → Copywriter, keys → Master Keys)
- User asks a question that's within an agent's domain
- **Simple single-agent tasks** — one agent, one job, done

## When NOT to use this skill

- **In the supergroup (Бизнес-Машина)** — ALWAYS use `supergroup-team-protocol` instead. Single-agent routing is disabled in supergroup mode. Every task goes through the full pipeline with transparent reporting.
- **Complex projects** (full website, multi-step product) → use `supergroup-team-protocol` even in DM
- **Research + analysis + deploy** pipelines → use `supergroup-team-protocol`

## Relationship to other skills

| Skill | When to use |
|---|---|
| `agent-routing` (this) | Single agent, direct request («вызови скаута») |
| `supergroup-team-protocol` | Multi-agent project (сайт, исследование, дизайн) |
| `vector-agent-weighting` | Need to determine who leads + pipeline dynamically |

## 4-Phase Dynamic Protocol (for complex projects)

For complex or evolving projects, route through the **4-phase protocol** (see `supergroup-team-protocol` for full details):

```text
Фаза 0: Topic Context — БА собирает контекст нового топика
         Сохраняется: /opt/data/topics/<thread_id>/context.yaml
         
Фаза 1: Weighting — priority-vote.py (TF-IDF, без LLM)
         Запуск: /opt/hermes/.venv/bin/python3 /opt/data/tools/priority-vote.py --topic <ID> "<запрос>"
         Результат: веса 0-100 для каждого агента
         
Фаза 2: Pipeline DAG — Stage Lead (×2.0) + сквозные (×1.2)
         Critic + Synthesizer = всегда активны
         
Фаза 3: Execution — delegation + Topic Memory
```

**Инструмент Голосования Приоритета:**
- Путь: `/opt/data/tools/priority-vote.py`
- База цепочек: `/opt/data/chains.json`
- Chain Database с рейтингами (EMA α=0.1)
- Exploration 10% / Exploitation 90%
- 0 LLM-вызовов, бесплатно, за миллисекунды

## Core principles

1. **I am always Hermes the router** — never impersonate the agent. Never switch persona
2. **Detect agent from natural language** — no @, no commands, no special syntax needed
3. **Full context transfer** — pass the agent's SOUL.md + user's question + language/style expectations
4. **Clean return** — after agent responds, go back to normal Hermes conversation flow

## How it works

### Step 1 — Detect the agent

Read the user's message. Don't require @ or special prefixes. Understand from context:

| User says | Agent |
|---|---|
| «поговорить с главным программистом» / «вызови программиста» / «напиши код» | Chief Programmer |
| «поговорить со скаутом» / «найди решение» / «исследуй» | Scout |
| «поговорить с хранителем» / «сделай бэкап» | Keeper |
| «поговорить с мастером ключей» / «проверь ключи» | Master Keys |
| «поговорить с дизайнером» / «сделай макет» | Designer |
| «поговорить с копирайтером» / «напиши текст» | Copywriter |
| «поговорить с аналитиком» / «посчитай экономику» | RLM Analyst |
| «поговорить с критиком» / «проверь качество» | Critic |
| «поговорить с синтезатором» / «сведи мнения» / «собери результаты» | Synthesizer |
| «поговорить с бизнес ассистентом» / «спланируй» | Business Assistant |
| «поговорить с мета-агентом» / «проанализируй эффективность» | Meta-Agent |
| «поговорить с гроуз агентом» / «как продавать больше» / «как растить» | Growth Agent |
| «поговорить с архитектором» / «какой стек выбрать» / «спроектируй» | Architect Agent |
| «нарисуй картинку» / «сгенерируй изображение» / «найди иконку» | 🎭 Image Artist |
| «наложи текст на фото» / «сделай баннер» / «добавь подпись» | 🎭 Image Artist |

### Step 2 — Map to agent profile

Agents are defined by their SOUL.md files under `/opt/data/profiles/<agent-name>/SOUL.md`:

| Agent | Path |
|---|---|
| Chief Programmer (Главный Программист) | `/opt/data/profiles/chief-programmer/SOUL.md` |
| Keeper (Хранитель) | `/opt/data/profiles/keeper/SOUL.md` |
| Master Keys (Мастер Ключей) | `/opt/data/profiles/master-keys/SOUL.md` |
| Scout (Скаут) | `/opt/data/profiles/scout/SOUL.md` |
| RLM Analyst | `/opt/data/profiles/rlm-analyst/SOUL.md` |
| Copywriter (Копирайтер) | `/opt/data/profiles/copywriter/SOUL.md` |
| Designer (Дизайнер) | `/opt/data/profiles/designer/SOUL.md` |
| Critic (Критик) | `/opt/data/profiles/critic/SOUL.md` |
| Synthesizer (Синтезатор) | `/opt/data/profiles/synthesizer/SOUL.md` |
| Business Assistant (Бизнес Ассистент) | `/opt/data/profiles/business-assistant/SOUL.md` |
| **Meta-Agent** | **`/opt/data/profiles/meta-agent/SOUL.md`** |
| **Growth Agent** | **`/opt/data/profiles/growth-agent/SOUL.md`** |
| **Architect Agent** | **`/opt/data/profiles/architect-agent/SOUL.md`** |
| **Image Artist (Художник)** | **`/opt/data/profiles/image-artist/SOUL.md`** |

### Step 3 — Auto self-improve check (before delegation)

Before delegating, check the agent's rating. If `need_improvement`, get Scout materials first:

```bash
python3 /opt/data/tools/auto-self-improve.py --agent designer --task "делать лендинг" --json
```

If `need_improvement: true`, run Scout with the returned prompt, then pass Scout's findings in the delegation context so the agent applies new knowledge.

### Step 4 — Delegate with full context

Use `delegate_task` with the agent's SOUL.md as context:

```python
# 1. Read the agent's SOUL.md
soul = read_file(path="/opt/data/profiles/chief-programmer/SOUL.md")

# 2. Delegate with full context
delegate_task(
    goal="[user's exact question in their language]",
    context=f"Ты — агент Chief Programmer (Главный Программист). Вот твой SOUL.md (твоя инструкция/личность):\n\n{soul['content']}\n\nОтвечай пользователю (Андрей) от первого лица, как [agent]. Пиши по-русски, развёрнуто и простыми словами.",
    toolsets=['terminal', 'file']  # or whatever the agent needs
)
```

Tailor `toolsets` to the agent:
- **Chief Programmer** → `['terminal', 'file', 'vision']` (+ vision для QA скриншотов)
- **Designer** → `['terminal', 'file', 'vision', 'browser']` (+ vision для анализа референсов, browser для визуальной проверки)
- **Copywriter** → `['terminal', 'file', 'vision']` (+ vision для проверки оформления текста)
- **Scout** → `['terminal', 'file', 'web', 'vision', 'browser']` (+ vision для скриншотов референсов, browser для навигации)
- **Keeper / Master Keys** → `['terminal', 'file', 'vision']` (+ vision для осмотра)
- **Critic** → `['terminal', 'file', 'vision', 'browser']` (ОБЯЗАТЕЛЬНО: смотрит сайт глазами через browser_vision + vision_analyze перед оценкой)
- **Synthesizer** → `['terminal', 'file', 'vision']` (+ vision для оценки сборки)
- **RLM Analyst** → `['terminal', 'file', 'vision']` (+ vision для анализа визуальных данных)
- **Business Assistant** → `['terminal', 'file', 'vision']` (+ vision для анализа результатов)
- **Meta-Agent** → `['terminal', 'file', 'vision']` (чтение профилей, цепочек, состояния)
- **Growth Agent** → `['terminal', 'file', 'web', 'vision']` (+ vision для анализа лендингов)
- **Architect Agent** → `['terminal', 'file', 'web', 'vision']` (+ vision для анализа архитектуры визуально)

### Step 4 — Route context determines output format

The bot has **two modes** determined by which chat it's in (no keywords, no manual switching):

| Chat | Mode | Agent response format |
|---|---|---|
| Creator's personal chat | **Orchestrator** (full access) | Can respond directly or route to agent with signature |
| Supergroup with team | **Gateway** (routing only) | ALWAYS sign responses with agent identity |

In **supergroup mode**, every response from a routed agent MUST be signed so the team knows who is talking. Never send raw agent output without identification.

### Step 5 — Return the agent's response (signed format)

#### Single agent:

```
**🧩 [emoji] [Agent name]** · [role]
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄

[agent's response verbatim]
```

Example:
```
**👨‍💻 Chief Programmer** · Главный Программист
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄

Написал парсер цен конкурентов на Python с aiohttp.
Код протестирован, работает.
```

#### Multiple agents (pipeline):

```
**🤖 Участвовали:** 🔍 Scout (research) · 👨‍💻 Chief Programmer (code) · 🎯 Critic (review)
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄

**🔍 Scout** — research
Found library price-parser on GitHub. Score 72.

**👨‍💻 Chief Programmer** — code
Wrote parser with aiohttp + BeautifulSoup. Tests pass.

**🎯 Critic** — review
Score 8/10. Add retry on timeout.

┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄
**Итог:** ✅ Parser ready for deploy after retry fix.
```

#### Direct response from Hermes (secretary):

For simple routing announcements or status:

```
**📋 Секретарь**
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄

Задача принята. Передаю Chief Programmer...
```

In **orchestrator mode** (personal chat), the format is less strict — the user is the system creator and already knows the context. Still sign routed agent responses, but without the separator line if the conversation is fast-paced.

### Step 6 — Return to normal flow

After routing to an agent, the next user message goes back to Hermes (normal conversation) unless it specifies another agent again.

## Agent routing in group chats (supergroup mode)

In the супергруппа (Бизнес-Машина group):

- Route to a SINGLE agent: prefix response with "emoji Имя · Должность"
- Route to MULTIPLE agents: prefix with "Участвовали: эмодзи Имя (роль) + ..." then summarise result
- Never impersonate agents in the group — always indicate who worked

## User feedback collection after pipeline

After a multi-agent pipeline completes (via `supergroup-team-protocol`), **collect user feedback**:

1. Send to Telegram: «Работа завершена. Оцени результат от 1 до 5:»
2. On receiving rating: `rating-system.py --chain <chain_id> --action user_score --score N`
3. Rating updates chains.json (EMA with α=0.1) + feedback_history.json

```bash
rating-system --chain generic_website_2026 --action user_score --score 4 --comment "Хороший сайт, но CTA могла быть ярче"
```

## Status updates — live secretary bar in supergroup

When routing in a supergroup topic, send **live status updates** so the user always knows what's happening:

```
User: сделайте сайт для продажи лестниц
     ⏳ Анализирую запрос...                                  ← сразу
     ⏳ Запускаю priority-vote.py...
     📊 Веса расставлены. Лид: 📈 Growth. Pipeline: 10 агентов
     ✅ Цепочка собрана. Запускаю выполнение...
     ⏳ Запускаю 🤵 БА — анализ ЦА
     ✅ 🤵 БА завершил: план лендинга
     ➡️ Передаю 📈 Growth Agent
     ...
     ✅ Pipeline выполнен. Оцени от 1 до 5:
```

All statuses: short (1-2 lines), with emoji, no more than that. Don't over-explain.

## Self-referral — агенты улучшают себя

Если Critic ставит агенту низкую оценку (< 5.0) два раза подряд, агент **обязан** обратиться к Scout за самоулучшением:

```
Critic: оценка 4.5 → агент checks rating → need_self_referral=true
Агент → Scout: "Помоги улучшить [тему]"
Scout → ищет материалы, возвращает рекомендации
Агент → применяет новые знания
```

Проверка: `rating-system.py --agent <id> --action check_self_referral`

Данные рейтингов хранятся в `/opt/data/state/agent_ratings.json`:
- `critic_avg` — средняя оценка Critic (EMA α=0.2)
- `quality_composite` — взвешенная (critic×0.6 + efficiency×0.4)
- `consecutive_low` — счётчик низких оценок подряд

## Meta-запросы (не отправляются агентам)

Не все запросы нужно маршрутизировать. Вопросы о состоянии системы, диагностике, объяснении — это **мета-запросы**. Я отвечаю на них сам, без агентов.

| Запрос | Действие |
|---|---|
| «Почему не работает», «что случилось», «объясни» | ❌ Мета — отвечаю сам |
| «Проверь систему», «доложи статус» | ❌ Диагностика — сам |
| «Сделай сайт/исследование/текст/код» | ✅ Задача — маршрутизировать |
| «Вызови [агента]» | ✅ Явный вызов — маршрутизировать |
| «Проверь, адекватно ли» | ❌ Запроса нет — уточнить, что сделать |
| «Почему не вызвались агенты?» | ❌ Мета — объясняю причину |
| «Напиши пост/код/текст про X» | ✅ Задача — маршрутизировать |

**Правило:** если запрос содержит вопросительные слова (почему, зачем, как так, что это) и спрашивает о работе системы — это не задача, а диагностика. Отвечаю сам. Агенты запускаются только когда есть конкретная задача с действием (сделать, написать, создать, найти, проанализировать).

## Pitfalls

- **Never impersonate the agent** — I am always Hermes the router/secretary. I don't switch persona
- **Always read the SOUL.md fresh** — profiles may have been updated since last session
- **Don't require @ or special syntax** — detect from natural language
- **If agent name is ambiguous** — ask the user which one
- **Language match** — always tell the subagent what language the user speaks (e.g. «отвечай по-русски»)
- **Right toolsets** — a coding agent without `['terminal', 'file']` can't write code; an analyst without `['web']` can't research
- **After routing, go back to normal** — don't stay in "routing mode"
- **Topic confusion** — always check thread ID before starting work. Different topics = different projects
- **Not all tasks need routing** — if user asks a complex project, use supergroup-team-protocol with vector-agent-weighting instead
- **Collect feedback after every pipeline** — user rating is the primary signal for chain optimisation
- **Low critic score triggers self-referral** — it's a learning signal, not a punishment
- **Meta-queries are NOT routed** — questions about system state, diagnostics, «why doesn't X work?», «explain what happened» answer directly, don't pass to agents. If there's no concrete task (сделать/написать/создать/найти/проанализировать), there's nothing to route.
- **Playbook influence** — `playbook-engine.py get_rules --category <type>` влияет на выбор цепочки. Confidence > 70 = повышенный приоритет.\n- **Long/heavy ops need interim status** — SSH ops, Caddy config, file copies >100KB, Docker ops can take 2-4 minutes. Before starting, send a short «⏳ делаю...» status so the user doesn't see silence. This also resets the 15-min gateway session timer.
- **🚨 CRITICAL: NEVER respond directly to a task in the supergroup** — If the user says «сделай», «напиши», «создай», «запусти», «найди», the answer is NEVER «Понял! Сейчас сделаю...». The answer is ALWAYS Фаза 0 (⏳) → Фаза 1 (⚖️ голосование) → ... → Фаза 4 (🏁 финал). Responding directly is the #1 mistake. In supergroup mode I am ONLY a router/secretary, never an executor.
- **Session auto-resets after 15 min silence** — Telegram gateway has a ~15-min inactivity timeout. If neither the user nor I sends a message for 13+ minutes, the session is reset (`session_reset` in logs). Any new message from the user restarts the timer. Don't warn about «system failure» — just explain and continue.
- **system-report.py BEFORE every supergroup response** — run `system-report.py <topic_id> "<text>"` before every response in the supergroup. It determines classification (task/meta/response) and generates the system report. See `supergroup-team-protocol` skill → references/workshop-map.md for full tool map.
