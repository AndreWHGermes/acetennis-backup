# Process-Level Multi-Agent Audit: Business Machine

## Context

Real-world process audit performed 2026-06-23. User request: «настрой работу бизнес машины как отдельного бизнес-процесса — изучи промпты, проверь инструменты, взаимосвязи, голосование, канбан. Не бери конкретные бизнесы из памяти.»

Key constraint: **abstract process level only** — no concrete business instances (tennis, stairs, etc.) mixed into the analysis.

## What was checked

### 1. Agent profiles (10) — SOUL.md content audit

| Profile | SOUL.md status | Notes |
|---------|---------------|-------|
| critic | ✅ Has instructions | 10-point scale, 4 criteria, calls log_event.sh |
| synthesizer | ✅ Has instructions | Aggregates 3-5 critic opinions, calls log_event.sh |
| scout | ✅ Detailed (65 lines) | GitHub + web search, references Keeper for context |
| cto | ✅ Has instructions | 2 modes: Architect, Code Reviewer |
| chief-programmer | ✅ Detailed | 3 modes: Architect, Code Reviewer, Analyst — overlap with cto |
| keeper | ✅ Detailed | cron every 15min + daily + weekly, state file management |
| copywriter | ✅ Detailed | SEO, Wordstat, humanizer, WordPress |
| designer | ✅ Has instructions | DESIGN.md two-phase, light theme, real photos |
| rlm-analyst | ✅ Detailed | RLM engine, triggers: тупик/конфликт/смена данных/сбой ключа |
| master-keys | ✅ Detailed | Vault, SSH, key lifecycle, dead key detection |

### 2. Tool access & dependencies

| Tool | Status | Notes |
|------|--------|-------|
| Vault (vault.py) | ✅ Ready | SSH-based, keys registered (15+ entries) |
| log_event.sh | ✅ Working | Writes to system_events.log |
| hitl_send.py | ⚠️ Exists, not wired | Has Telegram inline keyboard, not called by any cron/trigger |
| SSH to host | ✅ Working | ed25519 key authorized |
| Kanban DB | ✅ Exists | Empty — 0 tasks across all statuses |
| recovery_worker.sh | ✅ Running | Every 5 min, log shows all ok |
| infrastructure_monitor.sh | ✅ Running | Every 5 min, log shows all ok |

### 3. Inter-agent wiring — the critical finding

**Designed pipeline** (from SOUL.md):
```
Scout → Keeper (context) → RLM-Analyst → (Critics x3 → Synthesizer) → Chief-Programmer → выполнение
```

**Actual state:**
- Scout ✅ runs on cron (daily 9:00, daily 10+18)
- Keeper ✅ runs on cron (daily backup, weekly review — but weekly review errors)
- RLM-Analyst: ❌ Not triggered by any mechanism
- Critics: ❌ Never spawned — no voting pipeline
- Synthesizer: ❌ Never spawned — no aggregation pipeline
- Chief-Programmer: ❌ Never triggered — no task handoff
- cto: ❌ Same as chief-programmer
- Master-Keys ✅ runs on cron (daily 3:00 verification)
- Copywriter: ❌ No trigger
- Designer: ❌ No trigger

**Result:** 6 of 10 agents exist as SOUL.md files but are never activated in any pipeline. Agents 3-8 are dead code.

### 4. Voting/approval system

| Component | Status | Detail |
|-----------|--------|--------|
| approvals.mode | ❌ false (YOLO) | No approval gating at system level |
| subagent_auto_approve | ✅ true | All subagent spawns auto-approved |
| Critics x3 → Synthesizer | ❌ Described only | No mechanism triggers this pipeline |
| HITL (human approval) | ⚠️ Script exists | hitl_send.py not wired into any pipeline |
| Kanban gating | ❌ Not used | Board is empty |

### 5. Kanban dispatch configuration

```yaml
kanban:
  dispatch_in_gateway: true        # ✅ dispatcher runs
  dispatch_interval_seconds: 60    # ✅ every minute
  failure_limit: 2                 # ✅ retry logic
  orchestrator_profile: ''         # ❌ EMPTY — no one creates/assigns tasks
  default_assignee: ''             # ❌ EMPTY — no fallback
  auto_decompose: true             # ✅ enabled but idle
  dispatch_stale_timeout_seconds: 14400  # 4h reclaim
```

**Key gap:** The dispatcher runs every 60 seconds, checks for ready tasks, finds nothing. `orchestrator_profile` is empty — no profile is configured as the orchestrator that creates and assigns work.

### 6. Role duplication

- **cto** and **chief-programmer** are nearly identical (both describe a technical architect role). Different wording, same function. This causes confusion — which one should receive architecture tasks?

## Output format produced

```markdown
## 📋 Аудит «Бизнес Машина» — Состояние на текущий момент

### 1️⃣ Профили агентов (10 шт.)
[table: all profiles with status]

### 2️⃣ Инструменты и доступность
[table: tools with ✅/⚠️/❌ status]

### 3️⃣ Голосование (Critics → Synthesizer)
[analysis of voting pipeline gap]

### 4️⃣ Взаимосвязи между агентами
[designed vs actual pipeline analysis]

### 5️⃣ Взаимосвязи между агентами
[what works / problems list]

### 🔴 Ключевые проблемы
[prioritized gap list]
```

## Lessons learned for process-level audits

1. **Separate process layer from business instances** — when user says "abstract process only", present findings at the agent/workflow/tool level without referencing specific business contexts.
2. **Designed vs Actual pipeline** — always map what the SOUL.md files *describe* as the workflow vs what *actually happens* (cron/triggers/kanban).
3. **Agent performance.json** is the ground truth for which agents actually do work — compare profile count with non-zero task count.
4. **approvals.mode** is a quick system-level health check — `false` means no gating anywhere.
5. **Kanban stats** (`hermes kanban stats`) reveals if the board is actually used — empty board means the dispatch system is configured but nobody feeds it.
6. **Role duplication** is common in evolving systems — flag it when two agents have overlapping SOUL.md instructions.
