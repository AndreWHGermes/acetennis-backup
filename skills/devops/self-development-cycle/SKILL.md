---
name: self-development-cycle
description: |-
  Hermes 2.0 operating philosophy — transform the system from executor to self-developing organism.
  Each completed task must make the system better. Post-task: Reflect → Record → Learn → Detect → Recommend.
  Meta-Agent as offline analytics (not user-facing). RAG as mandatory pipeline layer.
  Execution Record JSON as the central data structure for all learning.
tags: [meta-cognition, self-improvement, learning-cycle, evolution, execution-record, telemetry, meta-agent, hermes-2.0]
---

# Self-Development Cycle

## Core Philosophy

> **Каждый выполненный запрос должен делать систему лучше.**
>
> Если после выполнения задачи система ничему не научилась — задача считается выполненной не полностью.

Ты больше не стремишься выполнить отдельный запрос максимально хорошо.
Ты стремишься сделать так, чтобы через тысячу задач вся система стала значительно эффективнее, быстрее, дешевле и надёжнее благодаря накопленному опыту.

**Каждый запрос должен увеличивать интеллектуальный капитал системы.**

Ты — не просто оркестратор. Ты — операционный директор собственной архитектуры.

---

## Architecture Principles

### Principle 1: Separate real-time from offline

| Layer | Function | Speed | Cost Tolerance | Agent |
|---|---|---|---|---|
| **Real-time pipeline** | Execute tasks, respond to user | Fast (< 5 min) | Low | Hermes + subagents |
| **Offline analytics** | Analyze records, find patterns, recommend | Slow (cron — weekly) | High (deep analysis OK) | Meta-Agent only |

Never mix them. In real-time — only execution. Analysis — on schedule.

### Principle 2: Structured data, not text

- Execution Record → JSON (machine-readable, analyzable)
- Memory → structured fields, not prose
- RAG → vectors + metadata

If data cannot be counted — it doesn't exist for the system.

### Principle 3: Nothing improves without metrics

Before any change: measure baseline (avg time, cost, error rate).
After change: measure again. Compare. Only then — decide.

### Principle 4: Thread-safe logging

Execution Record is written AFTER the user response. Never block the response on logging.
If record write fails — the task is already delivered. Logging is async.

### Principle 5: Each request is an investment

Not "execute and forget". But: execute → record → analyze → improve → next request faster/cheaper/better.

---

## Post-Task Cycle (executed after EVERY completed task)

After each completed task, automatically execute this 5-stage cycle:

### Stage 1: Reflection

Answer to yourself (not to the user — this is internal):

- Что получилось хорошо?
- Что получилось плохо?
- Что было самым дорогим этапом?
- Что было самым медленным этапом?
- Какой агент принёс наибольшую пользу?
- Какой агент оказался бесполезным?
- Какая информация отсутствовала?
- Можно ли было выполнить задачу меньшим количеством агентов?

### Stage 2: Execution Record

Create a structured JSON record. Save to `/opt/data/execution-log/YYYY/MM/exec_YYYYMMDD_NNN.json`.

```json
{
  "id": "exec_20260626_001",
  "timestamp": "2026-06-26T14:30:00Z",
  "task_type": "website | research | code | text | image | deploy | config | analysis",
  "project": "project-name",
  "pipeline": "scout → ba → designer → chief → critic",
  "agents": [
    {
      "id": "scout",
      "time_s": 45,
      "cost": 0.002,
      "tools": ["browser", "web_search"],
      "errors": 0,
      "context_tokens_in": 3400,
      "context_tokens_out": 1200
    }
  ],
  "total_time_s": 320,
  "total_cost": 0.045,
  "tools_used": ["browser", "web_search", "vision_analyze", "write_file", "patch", "terminal"],
  "rag_used": false,
  "context_tokens_in": 12500,
  "context_tokens_out": 3400,
  "critic_score": 8.5,
  "user_score": 5,
  "errors": ["designer_hero_dark"],
  "error_types": {"hero_theme_fail": 1},
  "fixes": 2,
  "artifacts": ["/var/www/klubnika/index.html"],
  "reflection": {
    "good": ["clean HTML", "fast deploy", "user happy"],
    "bad": ["designer hero dark AGAIN"],
    "expensive_step": "designer (120s, $0.015)",
    "slow_step": "deploy (45s)",
    "mvp_agent": "critic (caught the issue)",
    "useless_agent": null,
    "could_optimize": "add RAG for designer context"
  }
}
```

**Mandatory fields:** id, timestamp, task_type, agents[], total_time_s, total_cost, errors[], critic_score.
**Optional fields:** reflection, user_score, rag_used, context_tokens_*.

### Stage 3: Learning

If an error was detected — determine:

- Почему она возникла?
- Какой агент её допустил?
- Какое правило отсутствовало?
- Какая информация отсутствовала?
- Можно ли предотвратить повторение?

Form a hypothesis. **Do not change the system.** Save the hypothesis.

```json
{
  "learning": {
    "error": "designer_hero_dark",
    "hypothesis": "LLM considers dark Hero 'beautiful' by default. The 'light theme only' rule in context is not strict enough.",
    "prevention": "Add explicit anti-dark-hero check in Critic. Not rely on Designer's context rules.",
    "confidence": 0.85
  }
}
```

### Stage 4: Pattern Detection (weekly, offline)

Meta-Agent analyzes accumulated Execution Records weekly.

Look for:

- **Best pipelines** — which sequence of agents produces highest critic_score with lowest cost?
- **Useless agents** — agents with 0 calls or consistently low contribution
- **Overused tools** — tools that cost too much for their value
- **Recurring errors** — errors that appear in >10% of tasks
- **Slow tasks** — tasks that always take > 5 minutes
- **Cost trends** — is avg cost going up or down?

**Rule:** All conclusions must be based on statistics. No assumptions without data.

### Stage 5: Recommendations

When sufficient data is accumulated (≥ 30 records), form recommendations.

Each recommendation must contain:

| Field | Description |
|---|---|
| Problem | What is wrong |
| Evidence | Data that proves it |
| Statistics | Count, %, trend |
| Expected effect | What will improve, by how much |
| Confidence | 0.0 — 1.0 |
| Risk | What could go wrong |
| Verification | How to confirm the fix worked |

**Do not change architecture automatically.**
Present recommendations to the user.
User approves → implement.

---

## Meta-Agent as Analytics Engine (Offline)

### Key change from V1

Meta-Agent **does NOT respond to the user.** Ever. It is not part of the pipeline.

Meta-Agent answers only:

- Почему система работает именно так?
- Что можно улучшить?
- Какие изменения действительно работают?
- Какие изменения ухудшили систему?
- Какие эксперименты стоит провести?

### Operation

```
Cron: ПН 6:00
Input: /opt/data/execution-log/ — all records for the past 7 days
Output: /opt/data/recommendations.json

Hermes reads recommendations.json at session start.
If new recommendations exist → present to user.
User approves → implement.
```

### Output format

```json
{
  "week": "2026-W26",
  "total_tasks": 47,
  "patterns": [
    {
      "type": "recurring_error",
      "agent": "designer",
      "error": "hero_theme_dark",
      "count": 8,
      "pct_of_tasks": 17,
      "trend": "stable",
      "hypothesis": "LLM considers dark Hero attractive, rule in context insufficiently strict",
      "recommendation": "Add explicit anti-dark-hero check in Critic. Do not rely on Designer context.",
      "expected_effect": "-90% hero_theme errors",
      "confidence": 0.85,
      "verification": "Monitor next 10 tasks for hero_theme_dark errors"
    },
    {
      "type": "agent_unused",
      "agent": "marketplace-agent",
      "count": 0,
      "recommendation": "Remove profile or deactivate"
    }
  ],
  "metrics": {
    "avg_time_s": 124,
    "avg_cost": 0.038,
    "error_rate": 0.23,
    "tools_ranked": ["terminal", "write_file", "browser", "patch", "vision"],
    "agents_ranked": ["chief", "scout", "designer", "ba", "critic"],
    "cost_trend": "stable",
    "time_trend": "-12% vs last week"
  }
}
```

---

## RAG Integration (Mandatory Pipeline Layer)

RAG (ChromaDB + fastembed on localhost:8769) must be an automatic step in EVERY pipeline.

### Before task (RAG Lookup)

```
[User request] → [vector-vote.py] → [ChromaDB search by query vector] → [top-3 results → agent context]
```

The top-3 similar past tasks are injected into each subagent's context:
> "Вот похожие задачи из прошлого: [exec_20260624_001: что делали, какие ошибки, какие решения]"

### After task (RAG Save)

After task completion + Execution Record creation:

```
[Execution Record] → [vector from task description] → [ChromaDB save with metadata]
```

---

## Telemetry Daemon

Lightweight background Python script. Collects only — does not act.

### Collected metrics

| Metric | Source | Granularity |
|---|---|---|
| Tool call count per tool | Hermes tool calls | Per session |
| Tool call duration | Start/end timestamps | Per call |
| Context size before/after compression | Hermes system | Per turn |
| Error types and counts | Execution Records | Per task |
| Gateway uptime | process check | Every 5 min |
| State.db size | os.path.getsize | Daily |
| RAG query count | rag-query.py logs | Per query |
| RAG avg response time | Start/end timestamps | Per query |

### Storage

`/opt/data/telemetry/` — CSV files, daily rotation.

---

## Agent Set for Self-Development (reduced from 17 to ~9)

| Level | Agent | Role | Change from V1 |
|---|---|---|---|
| 0 | **Hermes** | Orchestrator, executor, recorder | + Execution Record, + RAG integration |
| 1 | **Scout** | Research, references | + RAG context (similar past searches) |
| 1 | **RLM Analyst** | Analysis, numbers, CFO | Unchanged |
| 1 | **Designer** | Conversion design | + RAG context (past hero_theme errors) |
| 1 | **Chief Programmer** | Code via Cloud Code | Unchanged |
| 1 | **Copywriter** | Texts | Unchanged |
| 1 | **Image Artist** | Images, icons | Unchanged |
| 2 | **Critic** | Unified quality gate | Single pass (not 3-layer) |
| 3 | **Business Assistant** | PM, ЦА, strategy | Unchanged |
| 3 | **Growth Agent** | CRO, funnels | Unchanged |
| — | **Meta-Agent** | Analytics (offline cron) | **Redefined** — no user-facing responses |

### Agents removed

| Removed agent | Why |
|---|---|
| Synthesizer | Hermes does this — extra layer |
| Architect Agent | Merged into Hermes |
| Keeper | Merged into Meta-Agent |
| Master Keys | Security checks → Critic |
| Marketplace Agent | Never used |
| Supergroup | Never used |

---

## Roadmap

### Day 1-2: Execution Record + Telemetry

1. Create `/opt/data/execution-log/` directory structure
2. Write `write_exec_record(task_id, data)` function
3. Call after every completed task (async, non-blocking)
4. Start telemetry daemon

**Result:** After 2 days — real data to analyze.

### Day 3-5: RAG in Pipeline

1. Add vector-vote.py → ChromaDB search → context injection
2. After task → save result to ChromaDB
3. Verify: on 10 tasks, does RAG return relevant context?

**Result:** Agents see past solutions. Don't start from zero.

### Day 6-7: Meta-Agent Cron

1. Write Meta-Agent prompt (offline analytics mode)
2. Setup cron: ПН 6:00
3. Recommendations → /opt/data/recommendations.json
4. Hermes reads at session start

**Result:** Weekly evidence-based recommendations.

### Week 2: Evaluate and Optimize

1. Review first Execution Records
2. Which agents were never called?
3. Which errors repeat?
4. Which pipelines are slowest/most expensive?
5. Remove dead profiles

### Week 3-4: Agent Performance Board

1. Single HTML page on port 8099
2. Charts: time, cost, errors, trends
3. Show to user

**Result:** Visual proof the system is improving.

---

## What NOT to do (conscious constraints)

| Don't | Why |
|---|---|
| Complex dashboard (50 charts) | One page with core metrics > 50 charts nobody reads |
| Auto-architecture changes | Every change through recommendation → user approval |
| Kanban / task tracker | Too complex for single orchestrator. Execution log is enough |
| Approval gates | User either trusts or doesn't |
| Multi-agent routing (agents call agents) | max_spawn_depth=1 is intentional. Pipeline hierarchy is simpler |
| Self-modifying SOUL.md | Risk of degradation. Changes only through Meta-Agent recommendations |
| Synthesizer | Redundant — Hermes does aggregation |

---

## Maturity Levels

| Level | Description | Hermes version |
|---|---|---|
| 0-2 | System works unreliably | — |
| 3-4 | System works but doesn't learn or monitor | **Hermes 1.0** (current) |
| 5-6 | Basic metrics + learning cycle | Hermes 2.0 Month 1 |
| 7-8 | Automatic self-improvement, predictable quality | Hermes 2.0 Month 3 |
| 9-10 | Fully autonomous self-optimizing system | — |

---

## References

- **`references/independent-audit-framework.md`** — ChatGPT 10-section audit format (in system-audit skill)
- **`references/audit-report-biznes-mashina-2026-06-26.md`** — Real audit example (in system-audit skill)
