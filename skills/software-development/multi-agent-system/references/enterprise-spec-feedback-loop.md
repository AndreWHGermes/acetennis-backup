# Enterprise Spec Feedback Loop — Case Study: StairsOS CRM (06.07.2026)

## What happened

Проект прошёл полный цикл enterprise-проектирования:

1. **Пользователь дал бриф** → раскидал 4 агентам (Architect, Chief, RLM, Scout)
2. **Critic** — проверил и дал жёсткую критику
3. **Создан .md спецификации** (lesnitsy-crm-spec.md v1)
4. **Пользователь передал .md в стороннюю систему** → получил 6 томов enterprise-спецификации
5. **Том 7 (API)** — система не прислала, спроектирован самостоятельно
6. **Пользователь дал уточнения** по ролям и финансам → все тома обновлены
7. **Critic повторно** — финальная проверка

## Key deliverables

- `lesnitsy-crm-spec.md` — главная спецификация (v3.0, ~40 KB)
- `stairsos-tom3-backend-architecture.md` — Backend Architecture
- `stairsos-tom4-telegram-spec.md` — Telegram Subsystem
- `stairsos-tom5-deployment-spec.md` — Deployment & Infrastructure
- `stairsos-tom6-testing-spec.md` — Testing & QA
- `stairsos-tom7-api-spec.md` — API & OpenAPI
- `stairsos-updates-20260706.md` — user corrections log

## Stack decisions

- **Original:** ERPNext (Frappe Framework) — Scout found it 9/10
- **External spec corrected to:** FastAPI + SQLAlchemy 2 + Alembic + PostgreSQL 16 + Redis + APScheduler + MinIO + aiogram 3 + Docker Compose + Caddy
- **Architecture:** Clean Architecture + DDD-lite (not CRUD)
- **Roles:** Admin, Manager (выездной), Contractor (производство+монтаж), Partner

## Lessons

- Enterprise specs force standardization you wouldn't do alone (DR plan, bootstrap, CI gate)
- Missing toms → synthesize yourself; match the level of detail from existing toms
- User corrections to role/financial models are inevitable — plan for iterative spec updates
- Always re-run Critic after enterprise feedback integration
