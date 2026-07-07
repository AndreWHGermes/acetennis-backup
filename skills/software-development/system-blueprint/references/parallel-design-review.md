# Parallel Design Review — Agent Dispatch Pattern

Exact task prompts and context for each role in a multi-agent system design review.

## Context preparation (shared base)

Before dispatch, compile a single `context` string containing:
- Full requirements from the user (tech brief + plain-language description)
- Stack preferences
- Existing infrastructure (server, Docker, domains, credentials available)
- Files on disk to reference
- Language preference (e.g., "Respond in Russian")

## Architect task

**Goal:** Design the system architecture: components, data schema, API endpoints, integrations, deployment.

**Context** = full shared base + emphasis on:

```
Describe:
1. Component architecture (services, their responsibility)
2. Data schema (tables, relationships, migrations)
3. API endpoints (full list with methods)
4. Integrations (Telegram, Google Sheets, file storage)
5. Deployment (Docker Compose, domains, SSL, CI/CD, backup)
6. Risks and constraints
7. Recommended implementation order
```

## Chief Programmer task

**Goal:** Analyze technical implementation difficulties and propose optimal solutions.

**Context** = full shared base + emphasis on:

```
Analyze each complexity on a 1-5 scale, with solution recommendations:

1. One bot for all supergroups — routing by supergroup_id
2. Telethon for topic management — rate limits, premium account, fallback
3. telegram_mapping — race conditions, UNIQUE constraints, advisory locks
4. Contact masking — Pydantic validator, FastAPI Depends
5. Google Tables sync — rate limits, Redis buffer queue, batch flush every 15-30s
6. PDF generation — WeasyPrint vs ReportLab vs Google Docs
7. Gantt + Kanban — frontend libraries, WebSocket sync
8. Auto-reminders — APScheduler vs cron
9. Cascade topic deletion — soft-delete in DB + Telethon DeleteTopicHistory
10. Deployment — Docker Compose, Caddy auto-SSL

Also give: alternative approaches, implementation order with dependencies.
```

## RLM / Business Analyst task

**Goal:** Analyze business logic, risks, MVP scope, success metrics, adoption challenges.

**Context** = full shared base + emphasis on:

```
Business analysis covering:
1. Risks (what could go wrong, why the system might not launch)
2. Priorities (what to build FIRST for business value)
3. MVP — minimal feature set that delivers value
4. Success metrics (business KPIs, adoption KPIs, technical KPIs)
5. Adoption challenges (who will use it, how to train them, risk of rejection)
6. Iteration recommendations (order of rollout with checkpoints)
7. Financial model analysis (revenue, costs, commissions, edge cases)
```

## Scout / Researcher task

**Goal:** Find existing open-source solutions that could be adapted instead of building from scratch.

**Context** = full shared base + emphasis on:

```
Find open-source CRM/ERP/back-office systems that could be forked:
1. Evaluate 8-10 systems minimum
2. For each: language, license, GitHub stars, activity, Docker support
3. Check for: roles/permissions, Kanban, Gantt, TG integration, production module, finance, PDF, API
4. Score each 1-10 against project requirements
5. Recommend top candidate with adaptation time estimate
6. Compare: adapt existing vs write from scratch (time estimate for each)
```

## Critic task (second wave)

**Goal:** Find strategic errors, contradictions, missing requirements, overengineering.

**Context** = full shared base + all 4 agent outputs from the first wave + emphasis on:

```
Analyze:
1. Strategic errors — what decisions in the plan are likely wrong
2. Contradictions — conflicts between requirements (e.g., "one bot for all groups" vs "role isolation")
3. Missing requirements — backup, audit log, user management, error recovery, defect handling
4. Overengineering — what to cut for a team of 3-5 people
5. Implementation risks — what parts cannot be prototyped, what breaks first in production
6. "Buy vs build" sanity check — is Scout's recommendation realistic?
7. Go/no-go checklist — what must be ready before the first real order
8. Rollback plan — how to recover if the system doesn't work
```

## Synthesis (after all agents return)

1. Read each agent's output file
2. Build a unified 14-section spec (see the template)
3. Resolve contradictions:
   - If Critic says "15 statuses is too many" → collapse to 8
   - If Scout says "ERPNext 9/10" but Critic says "overkill for 5 users" → use FastAPI from scratch
   - If Programmer says "Telethon 4/5 complexity" → use Bot API for topics, Telethon only as fallback
4. Present to user → accept corrections → iterate
