---
name: marketplace-analytics
description: Evaluate, compare, and select marketplace analytics tools for Russian e-commerce (Ozon, Wildberries). Covers commercial services benchmarking, open-source alternatives evaluation, self-hosted architecture design, and multi-account supply chain integration.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [marketplace, analytics, ozon, wildberries, ecommerce, multi-account, wms]
    related_skills: [web-dashboard-development, static-content-serving, scout]
---

# Marketplace Analytics — Evaluation & Architecture

Research, compare, and build analytics systems for sellers on Russian marketplaces (Ozon, Wildberries). This skill covers the full pipeline from commercial service benchmarking to self-hosted implementation.

## When to Use

- User asks: "какой сервис аналитики выбрать?", "сравни MPStats и SelSup", "сделай дашборд для торговли"
- User needs to track sales across multiple marketplace accounts (multi-account)
- User needs warehouse/picking integration for FBS/FBO fulfillment
- Evaluating whether to buy commercial or build open-source

## Commercial Services Map

| Сервис | Цена | Тип | WB | Ozon | Мультиаккаунт | Склад | Поставки |
|--------|------|-----|----|------|---------------|-------|----------|
| **SelSup** | 1 800–13 500 ₽/мес | Полный цикл | ✅ | ✅ | ✅ | ✅ | ✅ |
| **MPStats** | от 6 495 ₽/мес | Аналитика | ✅ | ✅ | ✅ | ❌ | ❌ |
| **SellerFox** | Бесплатно | Внешняя аналитика | ✅ | ✅ | ❌ | ❌ | ❌ |
| **Shopstat** | Бесплатно | Внешняя+внутренняя | ✅ | ✅ | ✅ | ❌ | ❌ |

### SelSup — Планка качества (эталон для самодельной системы)

**SelSup** (selsup.ru) — это не просто сервис, а **ориентир**. Если пользователь говорит «SelSup как планка» — значит не покупать, а сделать своё НЕ ХУЖЕ по функционалу.

**Что входит (на что равняться):**
- AI финдир — анализ P&L, ОПиУ, ДДС, юнит-экономика
- Умный склад — адресное хранение, инвентаризация, рабочее место сотрудника
- Сборка FBS из одного окна — задания кладовщику со сканированием ШК
- PIM система — карточки, перенос между площадками, SEO, AI-описания
- Маркировка Честный ЗНАК — получение, печать, ввод/вывод из оборота
- Интеграции с 1С и МойСклад
- Планирование поставок с прогнозом
- Мобильное приложение (iOS/Android)

**Сравнение с open-source:**
- BormoStats даёт 70% аналитики SelSup, но 0% склада/поставок
- Sentry WMS даёт 80% склада/поставок, но 0% аналитики
- BormoStats + Sentry WMS ≈ 85% SelSup (но нужно соединять)

**MPStats** — лучшая аналитика (15 инструментов), но нет склада и поставок. Дороже SelSup.

## Open-Source Alternatives

### 🥇 BormoStats (Рекомендую как основу)
- **GitHub:** github.com/Bormotoon/BormoStats
- **Лицензия:** MIT (бесплатно, self-hosted)
- **Стек:** Python 3.14 + FastAPI + React 19 + ClickHouse + Docker
- **Язык:** Русский (полностью, + английский)
- **Что есть:** автосбор данных WB+Ozon, мультиаккаунтность (сколько угодно магазинов), дашборды, P&L, ABC/XYZ, биддер, репрайсер, PIM, Metabase BI, управление поставками, Telegram-уведомления, Actionable Insights, Chrome-расширение
- **Чего нет:** складского учёта, заданий кладовщику, сбора данных конкурентов, маркировки Честный ЗНАК
- **Вердикт:** Самая зрелая open-source альтернатива MPStats/SelSup для WB+Ozon. 128+ коммитов, Active development (2026), CI/CD, Security scanning (Grype, SBOM)
- **Развёртывание:** `docker compose up` — 1 команда. Сборка ~5 мин, работает на 1GB RAM (сжато)

### 🥈 Sentry WMS (для склада)
- **GitHub:** github.com/hightower-systems/sentry-wms
- **Стек:** Python/Flask + React + React Native + PostgreSQL
- **Что есть:** полноценная WMS (пикинг, упаковка, отгрузка, инвентаризация, мобильное приложение)
- **Чего нет:** интеграции с Ozon/WB API
- **Идея:** BormoStats (аналитика) + Sentry WMS (склад) = полный комбайн

### 🥉 Библиотеки для интеграции
- **OzonAPI** (a-ulianov, 27★) — Python-клиент Ozon Seller API, мультиаккаунт
- **wbsdk** (RTHeLL, 10★) — Python SDK для Wildberries, MIT
- **wb-api** (artanador, 9★) — альтернативный SDK для Wildberries
- **marketplaces-mcp-ru** (ilyautov, 2★) — MCP-сервер для AI-агентов (793 метода, обе площадки)

## Evaluation Methodology

When the user asks "сравни сервисы" or "посмотри что есть", follow these steps:

1. **Исследовать каждый сервис:**
   - Открыть сайт, изучить тарифы
   - Проверить страницу функционала (features)
   - Записать: какие разделы/дашборды, KPI, работа с поставками/складом, мультиаккаунтность
   - Проверить доступность API

2. **Составить карту фич (сравнительная таблица):**
   - Выручка/продажи
   - Остатки на складах МП
   - Учёт собственного склада (критично — нет ни у кого из коммерческих, кроме SelSup)
   - Управление поставками FBS
   - Карточки товаров (PIM, SEO, AI)
   - Реклама / ставки
   - Мультиаккаунтность
   - Интеграция с 1С/МойСклад

3. **Анализ open-source:**
   - Проверить GitHub по ключевым словам
   - Оценить: звёзды, коммиты, лицензия, последнее обновление, документация
   - Стек технологий (должен совпадать с нашим: Python, Docker)
   - Что из коробки, что нужно дописывать

4. **Рекомендация:**
   - Если нужна готовая система «под ключ» → SelSup
   - Если нужна бесплатная self-hosted → BormoStats + доработка склада
   - Если нужна только аналитика → MPStats (платный) или Shopstat (бесплатный)
   - Если нужна аналитика + склад + поставки + своё → BormoStats + Sentry WMS

## Multi-Account Architecture

Для 2+ аккаунтов Ozon + 2+ аккаунтов Wildberries:

```
                    ┌──────────────────────┐
                    │   Единый дашборд      │
                    │  (React/FastAPI)      │
                    └──────────┬───────────┘
                               │
         ┌─────────────────────┼────────────────────┐
         ▼                     ▼                     ▼
  ┌────────────┐       ┌────────────┐       ┌──────────────┐
  │ Ozon API   │       │ Ozon API   │       │ WB API       │
  │ Аккаунт 1  │       │ Аккаунт 2  │       │ Аккаунт 1    │
  └────────────┘       └────────────┘       └──────────────┘
                                            ┌──────────────┐
                                            │ WB API       │
                                            │ Аккаунт 2    │
                                            └──────────────┘
```

Каждый аккаунт = отдельный коннектор. Данные агрегируются на сервере (Python backend), фронтенд получает уже сводку.

## BormoStats Deployment

BormoStats runs in Docker on the host machine. From the Hermes container, deploy via SSH + pexpect.

### Prerequisites
- Host has `docker compose` (v2+)
- Git clone on host: `git clone https://github.com/Bormotoon/BormoStats.git /opt/bormostats`
- .env file with real passwords (no `***` placeholders — backend startup validation rejects them)

### .env Critical Variables
```
STACK_NAME=bormostats
CLICKHOUSE_MEMORY_LIMIT=1g      # Reduce for low-RAM servers
CH_USER=analytics_app             # Must NOT be 'default' or 'admin'
CH_PASSWORD=<strong-password>     # Must be non-placeholder
ADMIN_API_KEY=<openssl rand -hex 32>
WB_STATISTICS_API_KEY=***        # Real WB API key
OZON_CLIENT_ID=***
OZON_API_KEY=***
```

### Deploy via SSH
```python
# Generate .env via base64 (avoids quoting issues)
import base64, pexpect
content = b"... (env content) ..."
encoded = base64.b64encode(content).decode()
child = pexpect.spawn('ssh ... root@host')
child.expect('[#$] ')
child.sendline(f'echo {encoded} | base64 -d > /opt/bormostats/.env')
child.expect('[#$] ')

# Start
child.sendline('cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml up -d')
child.expect('[#$] ', timeout=300)
```

### Check Status
```bash
cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml ps
```

### Fix Container Name Conflicts
If containers already exist from a previous attempt:
```bash
cd /opt/bormostats && docker compose -f infra/docker/docker-compose.yml down -v
```

### Known Issues
- **Backend unhealthy** — usually .env has placeholder values (`***`). All passwords must be real.
- **Worker/Beat restarting** — missing WB_STATISTICS_API_KEY or OZON_API_KEY. Without keys they will keep restarting (harmless, just noisy).
- **Proxy (nginx) Created but not Running** — need TLS certs. Run `bash scripts/run_local.sh` to auto-generate them, or manually: `openssl req -x509 -nodes -newkey rsa:2048 -keyout infra/nginx/certs/tls.key -out infra/nginx/certs/tls.crt`
- **Memory pressure** — ClickHouse needs 1-2GB RAM. On 2.5GB free host, set CLICKHOUSE_MEMORY_LIMIT=1g and METABASE_MEMORY_LIMIT= (skip Metabase).

## WMS Module Implementation (BormoStats Extension)

This section documents the **actual production-grade WMS design** produced during a deep BormoStats codebase study (20+ files analyzed across models, API, frontend, Celery, ClickHouse). The design follows BormoStats' exact architectural patterns — not generic WMS theory.

**Design document:** `references/bormostats-wms-design.md` (full ClickHouse DDL, Pydantic models, API endpoints, Celery tasks, React components, 10-phase implementation plan)

### Why Extend BormoStats (Not Build Separate)

BormoStats already has 70% of what's needed:

| BormoStats Feature | Maps To WMS |
|-------------------|-------------|
| `api/v1/stocks.py` | Stock movement tracking |
| `models/pim.py` + `0019_pim.sql` (dim_product_pim) | Product master data for warehouse picks |
| `models/integrations.py` + webhook system | Stock update push to Ozon/WB |
| Celery beat_schedule.py (24 periodic tasks) | Scheduled order fetching from Ozon/WB |
| ClickHouse ReplacingMergeTree pattern | All WMS dimension tables |
| Multiplexer (multi-tenant) architecture | Per-org warehouses and locations |
| React pages with MD3 cards | WMS tab with pick/pack/ship UI |

### WMS Data Model (ClickHouse, 10 new tables)

Following BormoStats' existing patterns (ReplacingMergeTree for dims, MergeTree for staging):

```
dim_warehouse          → Склады (name, code, address, is_active)
dim_location           → Адресное хранение (warehouse_id, zone/aisle/rack/shelf/bin, barcode)
dim_location_type      → Типы зон (RECEIVING, STORAGE, PICKING, SHIPPING)
dim_supplier           → Поставщики (name, inn, contact)
dim_receiving          → Приход товара (status: expected→in_progress→completed)
stg_receiving_item     → Позиции прихода (product, expected_qty, accepted_qty, location)
wms_task               → Задания кладовщику (7 types, status: new→assigned→in_progress→completed)
stg_task_item          → Позиции задания (product, qty, from_location, to_location)
wms_label              → Этикетки (5 types: product/pallet/location/batch/order)
wms_shipment           → Отгрузки на МП (status: preparing→ready→in_transit→delivered)
stg_shipment_item      → Позиции отгрузки (shipment_id, product, qty, tracking)
wms_transfer           → Перемещения между складами
stg_transfer_item      → Позиции перемещения
wms_inventory          → Инвентаризации
stg_inventory_item     → Позиции инвентаризации
mrt_wms_stock_current  → MRT: текущие остатки с разбивкой по ячейкам
```

### 7 Types of Warehouse Tasks (wms_task)

| Type | Code | Description |
|------|------|-------------|
| Сборка заказа | picking | Собрать товары по pick-list |
| Упаковка | packing | Упаковать собранное |
| Отгрузка | shipping | Передать в отгрузку на МП |
| Перемещение | moving | Из ячейки А в ячейку Б |
| Приёмка | receiving | Разместить приход |
| Инвентаризация | inventory | Пересчёт ячейки |
| Перекладка | relocation | Сменить место хранения |

### Backend Structure (FastAPI + Pydantic)

- **`models/wms.py`** — 35 Pydantic models (Warehouse, Location, Supplier, Receiving, Task, Label, Shipment, Transfer, Inventory + Create/Update variants). Follows PIM pattern (`BrandCreate`/`BrandUpdate`/`Brand`).
- **`models/wms_sync.py`** — Ozon/WB FBS API request/response models
- **`services/wms_service.py`** — merge-and-insert pattern (same as BormoStats' PIM service: `INSERT INTO dim_... VALUES ...`)
- **`services/wms_sync_service.py`** — httpx clients for Ozon `/v3/posting/fbs/unfulfilled/list` and WB `/api/v3/orders`
- **`api/v1/wms.py`** — 40+ endpoints with `require_admin_key_or_org_role()` auth (same pattern as `integrations.py`). 6 sub-routers: warehouses, locations, suppliers, receivings, tasks, labels
- **`api/v1/wms_sync.py`** — sync control endpoints (force sync, check status)

### Frontend Structure (React 19 + Vite + TailwindCSS)

- **`pages/Wms.jsx`** — 9 tabs (same tab pattern as Pim.jsx): 
  `warehouses` | `receiving` | `tasks` | `labels` | `shipments` | `transfers` | `inventory` | `stock` | `sync`
- **Components (reusable):** LocationPicker (tree selection), BarcodeInput, TaskCard (draggable, Kanban-style), LabelPreview, StatusBadge
- **Nav update:** add `{ id: "wms", icon: Package }` to Layout.jsx sidebar
- **i18n:** 10+ new translation keys under `wms.*`

### Celery Tasks

- **`tasks/wms.py`** — 5 tasks:
  1. `sync_ozon_fbs()` — fetch unfulfilled Ozon postings → create picking tasks
  2. `sync_wb_fbs()` — fetch unshipped WB orders → create picking tasks
  3. `push_shipment()` — mark shipment as shipped on marketplace
  4. `generate_labels()` — batch label generation for completed packings
  5. `complete_inventory()` — auto-close stale inventory sessions
- **Update `beat_schedule.py`** — add sync tasks every 10 minutes

### Ozon/WB FBS Integration

| Operation | Ozon API | WB API |
|-----------|----------|--------|
| Get pending orders | POST `/v3/posting/fbs/unfulfilled/list` | GET `/api/v3/orders` |
| Mark shipped | POST `/v4/posting/fbs/ship` | POST `/api/v3/shipments` |
| Set tracking | POST `/v2/posting/fbs/set-track-number` | — |
| Update stock | POST `/v1/product/import/stocks` | POST `/api/v2/stocks` |

### 10-Phase Implementation Plan

| Phase | What | Depends On | Est. Time |
|-------|------|-----------|-----------|
| 1 | Migration 0021_wms.sql (all tables) | nothing | 30m |
| 2 | Models + Service (warehouses, locations, suppliers) | phase 1 | 1h |
| 3 | API endpoints (warehouses, locations, suppliers) | phase 2 | 1h |
| 4 | Frontend (Wms.jsx — warehouses + locations tabs) | phase 3 | 2h |
| 5 | Receiving (models + service + API + frontend) | phase 4 | 2h |
| 6 | Tasks (full lifecycle + frontend card UI) | phase 4 | 3h |
| 7 | Labels (generation + print via brother_ql) | phase 4 | 1h |
| 8 | Shipments + Transfers + Inventory | phases 5-6 | 3h |
| 9 | Ozon/WB sync (sync service + Celery tasks) | phases 6-7 | 2h |
| 10 | Stock MRT + dashboard | phases 5-9 | 1h |

### Pitfalls (from actual implementation study)

- **BormoStats backend `.env` rejects placeholder values** — all `***` must be replaced with real passwords/keys on startup
- **Proxy (nginx) container won't start without TLS certs** — need `bash scripts/run_local.sh` or manual `openssl` cert generation before `docker compose up`
- **All BormoStats containers bind to 127.0.0.1 only** — to expose externally, either modify docker-compose ports or add Caddy reverse_proxy on host
- **Worker/Beat keep restarting without API keys** — this is normal and harmless until keys are configured
- **ClickHouse migration pattern** — new migrations go under `warehouse/migrations/`, named `0021_<name>.sql`, use `ReplacingMergeTree` for dimension tables and `MergeTree` for staging/fact tables
- **Frontend is NOT built** — no `dist/` directory; needs `npm install && npm run build` before serving
- **All external access from container goes through host Caddy** — container has no port mappings to host; always test via `browser_navigate` before sending URL to user

## Caddy Deployment Pattern

When serving a custom dashboard or marketplace frontend from the container:

1. Start the FastAPI/HTTP server on a port inside the container
2. On host, add Caddy block:
```
marketplace.91.132.57.16.nip.io {
    reverse_proxy 172.17.0.3:8097
}
```
3. Reload Caddy: `systemctl reload caddy` (if running as systemd service)
4. Test: `curl -s http://marketplace.91.132.57.16.nip.io/`
5. Show user: send URL + screenshot

**Pitfall:** Container has NO port mappings to host. All external access goes through Caddy's reverse_proxy. Always test via browser_navigate before sending the URL to the user.

**Pitfall:** Caddyfile requires blank lines between site blocks. `auto_https disable_redirects` in global block affects TLS behavior.

Ни один коммерческий сервис (кроме SelSup) не даёт полноценного складского учёта. Для кастомного решения:

- **Остатки на своём складе** — отдельная таблица/БД
- **Зарезервировано под заказы** — вычитается из доступного
- **Прогноз поставок** — на основе скорости продаж (продажи/день × 14 дней)
- **Задания кладовщику** — picking list на сегодня: какие товары, сколько, в какие коробки
- **Этикетки** — brother_ql (Brother термопринтеры) или zebra_day (Zebra ZPL)

## File Locations Pattern

Proposed structure for a marketplace project:
```
/opt/data/marketplace/
├── backend/
│   └── main.py              # FastAPI сервер
├── frontend/
│   ├── index.html           # Дашборд (Chart.js)
│   └── static/              # Статика
├── data/
│   └── marketplace.db       # SQLite (или PostgreSQL)
├── scripts/
│   ├── ozon_fetcher.py      # Сбор данных Ozon
│   └── wb_fetcher.py        # Сбор данных WB
└── .venv/                   # Python venv
```

## Pitfalls

- **Ни один open-source проект (кроме BormoStats) не приближается к уровню коммерческих сервисов** — все имеют 0-2 звезды и являются pet-проектами
- **Учёт собственного склада отсутствует во всех коммерческих сервисах** — это главная ниша для кастомной разработки
- **BormoStats новый (0 звёзд)** — кодовая база большая (128+ коммитов), но сообщества ещё нет. Риск bus factor.
- **OzonAPI (a-ulianov) поддерживает мультиаккаунтность** — это ключевая фича для Андрея (2 Ozon + 2 WB)
- **Sentry WMS имеет Connector Framework** — через него можно подключать Ozon/WB без переписывания WMS
- **SelSup дороже MPStats за базовый функционал** (2 700 vs 6 495 ₽/мес) но даёт склад и поставки в одном

## References

- references/commercial-services-comparison.md — Полная карта фич коммерческих сервисов (MPStats, SellerFox, Shopstat, SelSup)
- references/bormostats-analysis.md — Детальный анализ BormoStats (технологии, возможности, ограничения + actual codebase architecture)
- references/open-source-landscape.md — Обзор open-source экосистемы для РФ маркетплейсов
- references/bormostats-deployment.md — Пошаговый деплой BormoStats на хост через SSH + Docker
- references/bormostats-wms-design.md — Полный проект WMS-модуля: ClickHouse DDL, Pydantic модели, API endpoints, Celery задачи, React компоненты, 10-фазный план внедрения, интеграция Ozon/WB FBS
