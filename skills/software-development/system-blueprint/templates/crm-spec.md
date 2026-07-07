# System Specification Template

Use this template after collecting all agent outputs. Replace bracketed text with project-specific content.

---

# [Project Name] — System Specification

**Version:** 1.0  
**Date:** [date]  
**Type:** [CRM / dashboard / web app / bot / etc.]  
**Participants:** [user name] (owner), Hermes Agent (builder)  
**Domain:** [domain]  
**Server:** [IP/hostname]  

---

## 1. Overall Concept

### 1.1. Role of the builder

Hermes builds the system and exits. After handover, the system runs autonomously without AI.

### 1.2. Key Principles

1. [Principle 1 — e.g., One Telegram bot for all supergroups]
2. [Principle 2 — e.g., Telegram is primary interface, web is admin-only]
3. [Principle 3 — e.g., PostgreSQL is single source of truth]
4. [Principle 4 — e.g., Docker Compose is mandatory]
5. [Principle 5 — e.g., All actions are logged]
6. [Principle 6 — e.g., Contact masking is strict]

---

## 2. Tech Stack

| Layer | Technology | Rationale | Alternatives |
|---|---|---|---|
| Backend | [technology] | [reason] | [...] |
| ORM | [technology] | [reason] | [...] |
| Database | [technology] | [reason] | [...] |
| Queues / Scheduler | [technology] | [reason] | [...] |
| Telegram bot | [technology] | [reason] | [...] |
| Topic creation | [technology] | [reason] | [...] |
| Integrations | [technology] | [reason] | [...] |
| Frontend | [technology] | [reason] | [...] |
| File storage | [technology] | [reason] | [...] |
| PDF generation | [technology] | [reason] | [...] |
| Deployment | [technology] | [reason] | [...] |
| Background tasks | [technology] | [reason] | [...] |
| Backup | [technology] | [reason] | [...] |
| Builder | [role — building only, not runtime] | [reason] | — |

---

## 3. Roles and Permissions

| Role | Person | What they see | Interface |
|---|---|---|---|
| **Admin** | [owner] | Everything | Web + Telegram (notifications) |
| **Partner** | [source of leads] | Their own leads, commission only. **No client contacts** | Telegram bot |
| **Surveyor** | [name] | Assigned visits: address, phone (for visit only). Fills measurement data | Telegram bot + mini form |
| **Contractor** | [names] | Their orders: specs, photos, stages, expenses. **No client contacts** | Telegram bot |
| **Accountant** | optional | Finances only. No client data | Google Sheets |

### Contact masking rule

Contractors NEVER see client contacts. All communication is mediated through the admin via Telegram topics.

---

## 4. Business Lifecycle

### Statuses ([N] statuses)

```
[status_1] → [status_2] → [status_3] → ... → [status_N]
```

| Status | Description | Who changes it |
|---|---|---|
| [status_1] | ... | ... |
| [status_2] | ... | ... |
| ... | ... | ... |

### Sub-statuses (flags, not separate statuses)

- [flag_1] — [description, stored as field in table]
- [flag_2] — [...]

### Additional statuses

- **refused** — client refusal (with reason)
- **frozen** — frozen (client may return)
- **transferred** — transferred to another contractor
- **rework** — rework (defect/complaint)

---

## 5. Database Schema

### Tables ([N] tables)

```
[ER diagram in text/ASCII — list tables and their relationships]
```

### Key tables

**Table: [main_table_name]**

```sql
CREATE TABLE ... (
    ...
);
```

**Table: [mapping_table]** — the single source of truth for [interface ↔ system binding]

```sql
CREATE TABLE ... (
    ...
);
```

**Table: event_log** — audit

```sql
CREATE TABLE event_log (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50),   -- which entity
    entity_id INTEGER,         -- which record
    action VARCHAR(50),        -- created/updated/deleted/status_changed
    old_value JSONB,
    new_value JSONB,
    user_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP
);
```

---

## 6. Telegram Infrastructure

### Components

| Component | Purpose | Technology |
|---|---|---|
| Bot | Read/write messages, parse commands, notifications | [technology] |
| Admin account | Create supergroups, topics (one-time setup) | [technology] |
| Supergroups | Separate space per role | Created once |
| Topics | Separate channel per lead in each supergroup | Auto-create + manual fallback |

### Group structure

One supergroup per role:
- Supergroup: [Role_1] — [members]
- Supergroup: [Role_2] — [members]
- Supergroup: [Role_3] — [members]
- Supergroup: Admin — notifications

### Bot commands (MVP)

| Command | Who | Action |
|---|---|---|
| `/command_1` | [...] | ... |
| `/command_2` | [...] | ... |
| ... | ... | ... |

### Message processing algorithm

1. Bot receives message (supergroup_id, topic_id, text, attachments)
2. Determines role by supergroup_id (from users table)
3. Looks up telegram_mapping WHERE supergroup_id=X AND topic_id=Y
4. **If not found:** creates new lead + client + mapping entry
5. **If found:** gets lead_id, role → parses command → executes → updates DB → logs to event_log
6. Attachments → file storage
7. Status change → dispatch notification task

**Race condition protection:** PostgreSQL advisory lock + INSERT ON CONFLICT DO NOTHING

---

## 7. Web Interface

| Role | Web access | Pages |
|---|---|---|
| Admin | ✅ Full | Dashboard, [entity list], [entity card], Finance, Admin |
| [Other roles with web] | ⚠️ Minimal | ... |
| [Roles without web] | ❌ None | Telegram only |

### Structure (admin only)

```
/login
/dashboard
/[entity]              # Table with filtering
/[entity]/{id}         # Detail card
/finances
/admin                 # User management
```

---

## 8. Integrations

### Google Sheets

| Sheet | Contents | Sync frequency |
|---|---|---|
| Sheet 1 | [columns] | hourly |
| Sheet 2 | [columns] | hourly |
| Sheet 3 | [columns] | hourly |
| Sheet 4 | [columns] | hourly |

Sync: hourly cron + manual "Sync Now" button. Conflict resolution: last-write-wins with logging.

### File storage

- Service: [MinIO / local disk / S3]
- Content: [photos, PDFs, checks, drawings]
- Path pattern: `/{entity_type}/{entity_id}/{timestamp}_{filename}`

### PDF generation

- Service: [ReportLab / WeasyPrint / Google Docs / built-in]
- Documents: [contracts, estimates, acceptance acts]
- Approach: [templates, API, manual print]

---

## 9. Background Workers

| Worker | Schedule | Logic |
|---|---|---|
| Reminder | daily | Check deadlines, notify in Telegram < 2 days before due |
| Google sync | hourly | Batch-update Google Sheets, log results |
| Notifications | on status change | Notify all relevant parties in their Telegram topics |

---

## 10. Deployment

### Docker Compose

```yaml
services:
  backend: ...
  postgres: ...
  redis: ...
  minio: ...
  telegram-bot: ...
  caddy: ...
```

### Domain & SSL

- `[domain]` → Caddy auto-SSL
- `[domain2]` → frontend

### Backup

```bash
# Daily PostgreSQL dump
0 2 * * * pg_dump -U [user] [db] > /backup/[db]_$(date +\%Y\%m\%d).sql

# Rotate after 14 days
0 3 * * * find /backup -name "[db]_*.sql" -mtime +14 -delete
```

---

## 11. Project Structure

```
backend/      # FastAPI app (services, routers, models)
frontend/     # React/Vue admin panel
database/     # Alembic migrations, schema.sql, seeds
telegram/     # aiogram bot, handlers, keyboards
storage/      # MinIO / local file storage
docker/       # Dockerfile, docker-compose.yml
tests/        # pytest acceptance tests
docs/         # Documentation
scripts/      # Deployment, backup, health check scripts
```

### Development rules

1. Business logic in services only — controllers never touch DB directly
2. All schema changes through Alembic migrations — no manual ALTER TABLE
3. All errors logged (event_log + logger)
4. Each service is independently testable
5. Critical operations (create lead, change status, finance) have tests

---

## 12. Implementation Phases

| Phase | Contents | Timeline |
|---|---|---|
| 1 | Infrastructure (Docker + DB + backup) | [N days] |
| 2 | Database ([N] tables, migrations, event_log) | [N days] |
| 3 | Telegram (bot, supergroups, topic creation) | [N days] |
| 4 | Telegram bot (commands, routing, notifications) | [N days] |
| 5 | Web interface (admin only) | [N days] |
| 6 | Background workers (reminders, sync, notifications) | [N days] |
| 7 | Testing + handover | [N days] |
| **Total** | | **[N weeks]** |

---

## 13. Deferred (Post-Launch)

| Feature | Why deferred |
|---|---|
| Kanban drag-n-drop | Status table gives 90% of value |
| Gantt chart | Checklist with dates is sufficient for small teams |
| Full PDF generation | Start with Google Docs templates |
| Contractor web cabinet | TG bot covers all needs |
| Partner web cabinet | TG bot covers all needs until > 20 leads/month |
| Telegram Login | Simple role selection is sufficient for MVP |
| Mobile app / PWA | Telegram + web cover all scenarios |
| Multi-tenancy | Single business. Add tenant_id when expanding |

---

## 14. Readiness Criteria

1. ✅ Telegram bot processes commands in all supergroups
2. ✅ Creating a lead creates topics for all relevant roles (auto or manual)
3. ✅ Status changes sync between Telegram and web
4. ✅ Background workers run autonomously (reminders, sync)
5. ✅ Google Sheets update automatically (hourly)
6. ✅ Client contacts are masked from contractors
7. ✅ Daily backup is configured and verified
8. ✅ event_log captures all significant actions
9. ✅ System runs without the builder agent's involvement
