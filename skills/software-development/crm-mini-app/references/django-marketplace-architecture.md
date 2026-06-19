# Django Marketplace Architecture

> Based on full architecture document created 2026-06-12 in Yonote: "План разработки Marketplace лестниц — архитектура, этапы, сроки"

## Target Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Backend | Django 5.x + DRF | Fast ORM, admin panel, REST API |
| Database | PostgreSQL | JSON fields for flexible stair specs |
| Telegram Bot | aiogram 3.x | Async, FSM, WebApp, best Python option |
| Frontend | Telegram WebApp (HTML/CSS/JS) | Opens inside Telegram, no install |
| AI Agent | Hermes (DeepSeek) | Automated order manager |
| File Storage | MinIO / S3 | Photos, documents |
| Queues | Redis + Celery | Background tasks, notifications |
| Containers | Docker + Compose | One deployment per service |

## Django Models

### User
- telegram_id (unique)
- username, first_name, last_name
- role: client / surveyor / manufacturer / admin
- phone, email, is_active
- balance (Decimal)
- created_at

### Order
- client (FK → User)
- status: 14-stage pipeline
- surveyor (FK → User, nullable)
- manufacturer (FK → User, nullable)
- source: site / telegram / recommendation
- created_at, updated_at

### StairSpecification
- order (FK → Order)
- stair_type, material, config
- h, w, l, h_ceiling (opening dimensions mm)
- steps_count, step_sizes
- equipment (completion list)
- photos (JSON — array of photo URLs)
- client_wishes (text)

### Proposal (KP)
- order (FK → Order)
- sale_price (client price)
- cost_price (cost)
- discount
- prepayment_percent
- valid_until

### Bid (anonymous trading)
- order (FK → Order)
- manufacturer (FK → User)
- price (manufacturer's offering price)
- delivery_days (timeline)
- comment
- status: pending / accepted / rejected
- created_at

### FinanceStage
- order (FK → Order)
- stage: advance / manufacturing / balance
- percent, amount
- plan_date, fact_date
- status: expected / received / overdue

### Commission
- order (FK → Order)
- user (FK → User)
- role: surveyor / manufacturer / system
- percent, amount
- status: earned / paid
- paid_at

### Document
- order (FK → Order)
- type: proposal / contract / delivery_act / installation_act / photo
- file (FileField / URL)
- status: draft / sent / signed
- created_at

### Task
- order (FK → Order)
- assignee (FK → User)
- type: measurement / proposal / production / delivery / installation
- title, description
- deadline, completed_at
- status: open / in_progress / done

## Anonymous Bidding Flow

1. Surveyor completes measurement → system creates StairSpecification
2. System creates Proposal (sale_price for client)
3. System creates anonymous Bid requests for ALL active manufacturers:
   - Visible: stair type, material, dimensions, equipment, deadline
   - Hidden: client name, phone, address, sale_price
4. Each manufacturer responds with their price + timeline
5. After 24-48h, system (or agent) selects best bid
6. Selected manufacturer gets full client data
7. Contract is formed → production begins

## Repo Structure

```
stairs-marketplace/
├── backend/
│   ├── config/          # settings, urls, wsgi
│   ├── apps/
│   │   ├── users/       # User model, roles
│   │   ├── orders/      # Order, StairSpecification
│   │   ├── bidding/     # Bid, anonymous trades
│   │   ├── finance/     # FinanceStage, Commission
│   │   ├── docs/        # Document, templates
│   │   └── calculator/  # StairMath calculator
│   ├── requirements.txt
│   └── Dockerfile
├── bot/
│   ├── bot.py           # aiogram entrypoint
│   ├── handlers/        # Commands, scenarios
│   ├── keyboards/       # Keyboards
│   └── Dockerfile
├── frontend/
│   ├── admin/           # Admin panel (WebApp)
│   ├── client/          # Client cabinet
│   ├── surveyor/        # Surveyor cabinet
│   └── manufacturer/    # Manufacturer cabinet
├── agent/
│   ├── hermes_bridge.py # Hermes API integration
│   ├── orchestrator.py  # Agent logic
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Implementation Phases

| Phase | Duration | Deliverables |
|-------|----------|-------------|
| 0 — Design | 1 day | Architecture, models, API, DB diagram |
| 1 — Backend | 5-7 days | Django, all models, admin, REST API, Telegram auth |
| 2 — Bot | 3-5 days | aiogram setup, Telegram ID login, WebApp integration |
| 3 — Frontend | 3-5 days | 4 role cabinets (admin, surveyor, manufacturer, client) |
| 4 — Bidding + Agent | 3-5 days | Anonymous bidding mechanics, Hermes agent logic |
| 5 — Finance + Docs | 3-5 days | Commission calculation, balance auto-distribution, contract templates |
| 6 — Launch | 2-3 days | Docker Compose, deploy, full-cycle testing |
| **Total** | **~20-25 days** | **Full MVP** |

## Market Research (Solutions Compared)

| Solution | Type | Score | Self-hosted | Stack |
|---------|------|-------|-------------|-------|
| **Cocorico** | Open-source (MIT) | 7/10 | Yes | Symfony PHP |
| Sharetribe | Deprecated OSS / SaaS | 4/10 | Partially | Node.js |
| Osclass | Open-source | 3/10 | Yes | PHP |
| Django custom | Build from scratch | 9/10 | Yes | Python/Django |

**Recommendation:** Django custom for full control over anonymous bidding + Telegram + AI agent integration. Cocorico as faster-start but limited option.
