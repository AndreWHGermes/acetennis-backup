---
name: system-blueprint
category: software-development
description: Design and document complex systems using parallel specialized agents — deploy Architect, Programmer, Business Analyst, Researcher, and Critic in parallel for a multi-disciplinary review, then synthesize into a structured blueprint.
version: 1.0.0
tags: [system-design, architecture, blueprint, specification, multi-agent, review, crm]
---

# System Blueprint Protocol

Design a complex system from requirements to a deployable blueprint using parallel specialized agents.

## When to use

- Building a new system from scratch (CRM, dashboard, web app, bot) based on user requirements
- Redesigning or documenting an existing system
- Any project that crosses multiple domains (backend, frontend, Telegram, infrastructure, business logic)
- The user provides a brief, technical specification, or business description and asks for a plan

## Process (5 parallel agents → synthesis → iterate)

### Step 1: Gather context

Collect all input from the user:
- Business goals and constraints
- Technical preferences (stack, hosting, scale)
- User roles and permissions
- Existing infrastructure (Docker, domain, server specs)

Save input as structured files under the project directory.

### Step 2: Deploy parallel agents

Dispatch **up to 4 agents simultaneously** via `delegate_task` using batch mode (`tasks` array). Each agent gets full context and a focused goal:

| Agent | Role | Focus |
|---|---|---|
| **Architect** | System architect | Component diagram, data schema, API endpoints, deployment topology, integration points |
| **Chief Programmer** | Technical lead | Complexity assessment (1-5), implementation risks, edge cases, performance, hardest components |
| **RLM/Business Analyst** | Business logic analyst | Business risks, MVP scope, success metrics, adoption challenges, financial model, iteration priorities |
| **Scout** | Researcher / market analyst | Existing open-source solutions, alternatives to building from scratch, comparison matrix, "buy vs build" analysis |
| **Critic** *(dispatch in a second wave after collecting first 4)* | Reviewer | Strategic errors, contradictions in requirements, missing features, overengineering, weakest points |

**Context field** must include: full requirements, stack preferences, existing infrastructure, and files to read. Pass the language preference (Russian in the example session).

### Step 3: Synthesize

When all agents return, build a single unified document:

1. **Decide "build from scratch vs fork existing"** — use Scout's research to decide
2. **Incorporate Critic's corrections** into the plan (kill overengineering, fix contradictions, add missing requirements like backup and audit log)
3. **Structure the spec** as a single `.md` file with sections:
    - Concept (role of the builder, key principles)
    - Tech stack (table)
    - Roles and permissions (matrix)
    - Business lifecycle (statuses, flow diagram)
    - Database schema (ER diagram + key tables)
    - Telegram infrastructure (bot structure, groups, topics, commands)
    - Web interface (pages per role)
    - Integrations (Google Sheets, file storage, PDF)
    - Background workers (scheduled tasks, notifications)
    - Deployment (Docker Compose, domains, SSL, backup)
    - Implementation phases (timeline with dependencies)
    - What's deferred (after launch)
    - Readiness criteria (checklist)
4. **Validate** — check the spec against all agent outputs, resolve contradictions

### Step 4: Iterate with the user

- Present the unified plan
- Accept corrections and trade-off decisions from the user
- Update the spec with each round of feedback
- When the user sends an external review (e.g., a zip with a separate team's documentation), **merge** their feedback into the spec — update stack, rules, structure, and principles to match

### Step 5: External audit by a stronger model (pre-coding readiness check)

Before starting implementation, send the complete specification package to a **stronger external LLM** (e.g. Claude Opus 4.6 via TokenDance proxy) for a final readiness audit.

**When to use:** User asks for "a second opinion", "stronger model review", or "readiness check before coding". Typically after 2-3 rounds of internal iteration.

**Process:**

1. **Collect all spec files** — main spec, architecture docs, research reports, changelogs, audit verdicts. Typically 10-15 files, ~150-200 KB total.

2. **Prepare the prompt** (see `references/external-audit-prompt.md`). Structure must include:
   - Task: read all files, analyze architecture, find contradictions
   - Exact file paths the model should read
   - Required output format: problems, risks, recommendations, readiness score
   - Stack, roles, financial model context

3. **Send to the strongest available model:**
   - Preferred: **Claude Opus 4.6** via TokenDance (`https://token.eastai.com/v1/messages`) — best analysis, $5/1M in
   - Fallback: DeepSeek V4 (128K context, no 504 timeout issues)
   - ⚠️ Claude Code CLI (v2.1.195+) does NOT work with TokenDance — block Anthropic at the CLI level. Use direct Python API calls instead.

4. **Handle API quirks (TokenDance):**
   - Opus models send `thinking` blocks by default → add `'thinking': {'type': 'disabled'}` to get text
   - Large prompts (>100KB) may 504 → split into 2-3 parts or use streaming
   - Key in `/opt/data/.td_key` (51 chars)

5. **Incorporate feedback:**
   - Fix all critical blockers before coding
   - Re-run audit after fixes if blockers were significant
   - Target: ≥8/10 readiness before starting Phase 1

## Pitfalls

| Pitfall | Prevention |
|---|---|
| **Stale Docker / dead infrastructure** | Always check `docker ps`, `free -h`, `df -h` on the server FIRST. If Docker is down, the MVP timeline starts after fixing it |
| **Overengineering for 5 users** | Critic will flag this. Cut: Gantt → checklist, Kanban drag-n-drop → table+buttons, real-time sync → hourly cron |
| **Two incompatible stacks** | Decide ONE stack per session. PHP+MySQL or Python+FastAPI — not both. Fork an existing system OR write from scratch, never both |
| **AI as a runtime dependency** | The builder agent (Hermes) must NOT be required at runtime. All background tasks use APScheduler/cron, not AI calls |
| **Missing backup and audit from the start** | Backup (`pg_dump`) and `event_log` table are non-negotiable — add them before the first real order |
| **"Buy vs build" left undecided** | Scout research must conclude with a clear recommendation (e.g., "ERPNext 9/10 — adapt in 2-3 weeks") or the architect has no foundation |
| **15+ statuses in a simple workflow** | Collapse to 6-8 real statuses. The rest are sub-statuses or flags |
| **Contact masking blocking work** | If contacts are hidden until price_agreed, and the approval takes days, the contractor stalls. Solution: strict never-open (admin mediates) OR a time-based override |

## Templates

- `templates/crm-spec.md` — full 14-section CRM specification template with the StairsOS structure

## References

- `references/parallel-design-review.md` — parallel agent dispatch pattern with exact task prompts for each role
