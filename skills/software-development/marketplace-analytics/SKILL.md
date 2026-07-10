---
name: marketplace-analytics
description: Evaluate, compare, and select marketplace analytics tools for Russian e-commerce (Ozon, Wildberries). Covers commercial services benchmarking, open-source alternatives evaluation, self-hosted architecture design, and multi-account supply chain integration.
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [marketplace, analytics, ozon, wildberries, ecommerce, multi-account, wms]
    related_skills: [web-dashboard-development, static-content-serving, scout, marketplace-analyst]
---

# Marketplace Analytics — Evaluation & Architecture

Research, compare, and build analytics systems for sellers on Russian marketplaces (Ozon, Wildberries). This skill covers the full pipeline from commercial service benchmarking to self-hosted implementation.

## When to Use

- User asks: "какой сервис аналитики выбрать?", "сравни MPStats и SelSup", "сделай дашборд для торговли"
- User needs to track sales across multiple marketplace accounts (multi-account)
- User needs warehouse/picking integration for FBS/FBO fulfillment
- Evaluating whether to buy commercial or build open-source

## Commercial Services Map

| Сервис | Цена | Тип | WB | Ozon | API | Мультиаккаунт | Примечание |
|--------|------|-----|----|------|:---:|---------------|------------|
| **SelSup** | 1 800–13 500 ₽/мес | Полный цикл | ✅ | ✅ | ✅ | ✅ | Также склад и поставки |
| **MPStats** | от 6 495 ₽/мес | Аналитика | ✅ | ✅ | ✅ | ✅ | 15 инструментов, лучшая аналитика |
| **LikeStats** | от 1 990 ₽/мес | Внешняя аналитика | ✅ | ❌ | ⚠️ | ❌ | Только WB. API — только в тарифах с внутренней аналитикой |
| **SellerFox** | **Бесплатно** | **Внешняя аналитика** | ✅ | ✅ | ❌ | ❌ | CSV-экспорт, без API |
| **Shopstat** | ❌ **Не работает (07.2026)** | — | — | — | — | — | Сайт выдаёт ошибку при попытке входа |
| **Свой сборщик (WB Search API)** | Бесплатно | Внешняя (базовая) | ✅ | ❌ | ✅ (свой) | ✅ | Цены, рейтинг, продавцы. Без продаж/остатков |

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

### LikeStats (likestats.io) — анализ конкурентов

| Параметр | Значение |
|----------|----------|
| Сайт | likestats.io |
| Дашборд | sirena-ai.ru (Next.js, логин через Sirena AI) |
| API base | api.likestats.io (Yii framework, возвращает `{"api": "v1"}`) |
| API auth | Bearer JWT (ES256, payload: uid, oid, sid, iid) |
| Цена | от 1 990 ₽/мес, есть бесплатный доступ/демо |
| WB | ✅ |
| Ozon | ❌ (только Wildberries и Avito) |
| API | ⚠️ Только в тарифах с внутренней аналитикой. Внешняя полная — без API |
| Доступность | ✅ Сервис работает |

**⚠️ Критическое: API доступен не во всех тарифах.** На странице тарифов "Количество API: 1" указано только для "Внутренняя+внешняя" и "Внутренняя полная". Тариф "Внешняя полная" (внешняя аналитика конкурентов) **не упоминает API**. Перед рекомендацией всегда проверяй: есть ли в конкретном тарифе API, или это только веб-доступ.

**Вердикт:** подходит, если нужна только WB и нужен API (тариф с внутренней аналитикой). Для Ozon — не вариант. Для теста без API — SellerFox бесплатно даёт те же данные.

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
   - **Проверить, что сервис работает** — не выводит ошибку при входе/регистрации (Shopstat: ошибка, Moneyplace: SSL)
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
   - Если нужна только внешняя аналитика (конкуренты) → **SellerFox** (бесплатно, веб) или **MPStats** (платный, API)
   - Если нужна только WB и бюджет ограничен → **LikeStats** (бесплатный доступ, есть API в некоторых тарифах)
   - Если нужна аналитика + склад + поставки + своё → BormoStats + Sentry WMS

### ⚠️ Бюджетный/тестовый сценарий — не продавай платное

Когда пользователь говорит: *"это тест, может не получится", "дешевле", "просто попробовать"* — **сразу предлагай нулевые варианты, не продавай платные сервисы**.

| Бюджет | Что предложить | Данные |
|--------|---------------|--------|
| **0 ₽** | Свой сборщик через WB Search API | Цены, рейтинг, продавцы (без продаж) |
| **0 ₽** | SellerFox (только веб, без API) | Продажи, остатки, цены конкурентов |
| **1 990+ ₽** | LikeStats (WB, есть API в некоторых тарифах) | Продажи, остатки, цены, динамика |
| **6 495+ ₽** | MPStats (WB+Ozon, есть API) | Полный набор |

Правило: если пользователь явно говорит про тест/бюджет — **начни с бесплатных вариантов**. Платные сервисы упоминай как «если бесплатного не хватит, дальше можно перейти на…».

### 🔍 Проверка доступности API перед рекомендацией

Перед тем как рекомендовать сервис для автоматического сбора данных:

1. **Проверь, жив ли сервис** — зайди на сайт, попробуй войти/зарегистрироваться
2. **Определи API base URL** — часто отличается от основного сайта (`api.*`, `cabinet.*`)
3. **Проверь, что конкретный тариф включает API** — не все тарифы его дают
4. **Протестируй API** — отправь тестовый запрос с ключом. Если все endpoints 404 — API может быть задокументирован только внутри дашборда
5. **Запроси документацию у пользователя** — если сам не нашёл, спроси скриншоты из раздела API в личном кабинете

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

### ⚡ Current State Diagnostic (already deployed)

When checking an already-running BormoStats instance on the host, run these diagnostics to understand real state vs. declared state:

```bash
# ВСЕ контейнеры — не только Up, но и Restarting/Created
docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep bormo

# Логи бэкенда — главный индикатор здоровья
docker logs bormostats-backend-1 --tail 30

# Проверка .env на реальные значения
grep -E "HOST_PORT|METRICS_HOST|API_KEY|PASSWORD|CLIENT_ID" /opt/bormostats/.env

# Занятые порты на хосте (исключая localhost-only)
ss -tlnp | grep -v "127.0.0.1:"
```

**Ключевые индикаторы:**
| Симптом | Диагноз | Фикс |
|---------|---------|------|
| Backend `unhealthy` + ClickHouse `Too many open files` | Системный лимит open files исчерпан | `fs.file-max = 500000` в sysctl |
| Proxy-1 контейнер отсутствует | Каскадная блокировка: backend unhealthy → proxy не стартует | Сначала починить backend, потом проверить TLS сертификаты |
| Worker/Beat `Restarting` | Падают, потому что не могут подключиться к ClickHouse/Redis | Обычно следствие той же проблемы open files |
| Фронтенд не отвечает на :18443 | Frontend не собран (React SPA) или proxy не стартовал | `npm install && npm run build` в `/opt/bormostats/frontend/` |
| Metabase есть, но недоступен снаружи | Порт на 127.0.0.1:13000 | Добавить reverse_proxy в Caddy на хосте |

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
- **Redis password not persisted after `docker compose up -d`** — Redis container was initially created without password in config data volume. Fix: `docker exec CONTAINER redis-cli CONFIG SET requirepass "$PW"` before backend starts. Or delete Redis volume and recreate.
- **Worker/Beat restarting** — missing WB_STATISTICS_API_KEY or OZON_API_KEY. Without keys they will keep restarting (harmless, just noisy).
- **Proxy (nginx) Created but not Running** — need TLS certs OR healthcheck mismatch. If using HTTP-only on 8080, remove or update the HTTPS healthcheck in docker-compose.
- **nginx container `read_only: true`** — `docker cp` and in-container file writes fail. All config files (nginx.conf, .htpasswd, TLS certs) must be mounted via docker-compose volumes. Recreate container after adding volumes: `up -d proxy --force-recreate`.
- **`docker compose down backend` recreates dependencies** — tries to recreate ALL containers, including clickhouse/redis, causing name conflicts. Fix: `docker stop bormostats-backend-1 && docker rm bormostats-backend-1 && docker compose -f infra/docker/docker-compose.yml up -d --no-deps backend`
- **Memory pressure** — ClickHouse needs 1-2GB RAM. On 2.5GB free host, set CLICKHOUSE_MEMORY_LIMIT=1g and METABASE_MEMORY_LIMIT= (skip Metabase).
- **`docker compose down backend` recreates ALL services** — `docker compose down` with a service name doesn't just remove that one container; it triggers a full stack recreate attempt. If Redis/Clickhouse containers already exist, they fail with "Conflict. The container name is already in use". Fix: use `docker stop bormostats-backend-1 && docker rm bormostats-backend-1 && docker compose up -d --no-deps backend` instead.
- **`docker compose up -d --force-recreate` does NOT pick up new docker-compose.yml volume mounts** — if you added a new volume to the compose file (e.g. frontend dist, htpasswd), `up -d --force-recreate` will NOT mount it unless the compose config is re-read from the file. The container image is rebuilt but the compose configuration is cached. Fix: stop the container (`docker compose rm -fsv SERVICE`), then `up -d` — or use `docker compose up -d --force-recreate` which does work if you're in the same `docker compose` invocation that first parsed the updated file.
- **Worker crashes with `SyntaxError: '{' was never closed` in `beat_schedule.py`** — typically caused by an unclosed dict when modifying beat_schedule.py to add more tasks. The file uses a `_beat_schedule: dict = {` block followed by task definitions — ensure every entry is closed and properly comma-separated. After fixing, rebuild the image: `docker compose build beat worker && docker compose up -d beat worker --force-recreate`.
- **Celery worker only listens to one queue (`etl`) — but tasks are routed to multiple queues** — BormoStats routes WB tasks to `wb` queue, Ozon to `ozon`, transforms to `etl`, competitors to `competitor`, automation to `automation` (see `common/celery_config.py`). The default worker CMD in the Dockerfile doesn't specify `-Q`, so it only gets the default queue (`etl`). **Fix:** add `-Q etl,wb,ozon,competitor,automation` to the worker's command in docker-compose.yml. Without this, WB/Ozon tasks will be queued to `wb`/`ozon` queues and never consumed.
- **`celery -A app.celery_app:celery_app call` fails with "Address already in use"** — the celery app starts a prometheus metrics HTTP server on import. When trying to call tasks from a separate process (e.g. manual trigger), the port is already bound by the running worker. **Workaround:** use Python `send_task()` instead of CLI, patching the metrics startup to be a no-op before import:
  ```python
  import app.utils.metrics_export as m
  m.start_metrics_http_server = lambda role: None
  m.detect_metrics_role = lambda: "caller"
  from app.celery_app import celery_app
  celery_app.send_task("tasks.wb_collect.wb_sales_incremental", args=("wb_aimo",))
  ```
- **Redis requirepass not persisted across container restarts** — `CONFIG SET requirepass` is in-memory only. `CONFIG REWRITE` may fail with "server is running without a config file". The docker-compose command already includes `--requirepass ${REDIS_PASSWORD:-}` but if the data volume has an old default config without a password, the volume's config wins. Fix: delete the Redis data volume and let Docker recreate it: `docker compose -f infra/docker/docker-compose.yml rm -fsv redis && docker volume rm bormostats_redis_data && docker compose up -d redis`. Or set the password after each Redis restart via `redis-cli CONFIG SET requirepass "$PW"`.
- **nginx container is `read_only: true`** — inherited from the `x-app-runtime` anchor in docker-compose.yml. `docker cp` and in-container file writes (e.g. copying htpasswd) fail silently. All config files (nginx.conf, .htpasswd, frontend dist) MUST be mounted as docker volumes, not copied in after startup. That includes TLS certs: they must exist before the container starts.
- **Frontend volume mount not in initial docker-compose** — after building the React frontend, the `../../frontend/dist:/usr/share/nginx/html/ui:ro` volume mount must be manually added to the proxy service in docker-compose.yml. The initial BormoStats docker-compose only mounts nginx.conf and TLS certs. Without this mount, the frontend 404s.
- **Backend/Beat can't connect to Redis after restart** — Redis requirepass is set via `CONFIG SET` (in-memory only, not in redis.conf). After container restart, the password is lost. Fix: set password after restart or use `CONFIG REWRITE` (may fail if no config file). Permanent fix: data volume with correct config or pass `--requirepass` in docker-compose command.
- **Frontend volume mount not in initial docker-compose** — after building frontend, must manually add `../../frontend/dist:/usr/share/nginx/html/ui:ro` to proxy volumes in docker-compose.yml.
- **Ozon Ads API returns 404 (`capability_unavailable`)** — `POST /v1/advertising/statistics` returns 404 when the Ozon account doesn't have Performance API access enabled. Symptom: `ozon_ads_daily` task completes in <1ms with `reason=capability_unavailable` or `missing Ozon credentials`. Fix: user must enable Performance API in Ozon Seller cabinet (Настройки → API → Performance API) and generate separate credentials. Add to `.env` as `OZON_ACCOUNT_N_PERF_API_KEY`.
- **WB ads collection does not exist** — BormoStats has NO WB advertising task in `wb_collect.py`. The registered tasks include sales, orders, stocks, funnel but no ads/reklama. If the user needs WB ad spend data, a custom task must be implemented. The WB advert API lives at `advert-api.wildberries.ru` and uses the same statistics token: `GET /adv/v1/adverts` (list campaigns) + `POST /adv/v1/stats` (get stats with daily breakdown in `daily_stats[].app_type_stats[].stats`).
- **WB funnel endpoint migrated to v3** — Old `POST /api/v2/nm-report/detail` is deprecated/404. New endpoint: `POST /api/analytics/v3/sales-funnel/products/history`. Breaking change: requires `nmIds` array in request body (no longer returns ALL products). Must get nmIds from ClickHouse stocks/sales before calling. Rate limit: 3 req/min.
- **WB analytics token not needed** — The new v3 analytics API uses the SAME statistics token (`WB_TOKEN_STATISTICS`) — no separate `WB_TOKEN_ANALYTICS` required. If the env only has `WB_STATISTICS_API_KEY` (not `WB_TOKEN_STATISTICS`), check for naming mismatch or `.env` line corruption (all WB keys on one line).
- **`.env` WB token corruption** — Frequently all WB tokens are concatenated onto one line: `WB_STATISTICS_API_KEY=value WB_TOKEN_STATISTICS=value WB_API_KEY=value` instead of one per line. This silently breaks all WB data collection. Fix: split into separate lines.
- **Mobile dashboard layout breaks** — The React frontend doesn't adapt CSS grid/flexbox for mobile screens (<768px). Cards display in a single column or overflow. Fix: add responsive CSS grid (2 columns on mobile, 3-4 on desktop) and viewport-aware card sizing.
- **`ozon_ads_daily` defaults to yesterday** — Task's default `target_day` is `today() - 1 day`. If you need today's ad data, pass `target_day` explicitly as ISO date string.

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

### 🔑 Сводка по API внешних сервисов (проверено 09.07.2026)

| Сервис | URL API | Тип | Доступность | Token type |
|--------|--------|-----|:-----------:|------------|
| **MPStats** | mpstats.ru (REST + OpenAPI) | Коммерческий | ✅ Работает | API key |
| **LikeStats** | api.likestats.io (Yii) | Коммерческий | ⚠️ Только на тарифах с API (не «Внешняя полная») | JWT Bearer |
| **SellerFox** | sellerden.ru/sellerfox/api | Бесплатный | ❌ 403 Forbidden — только из браузера | Session cookie / OAuth2 (Chrome extension only) |
| **Shopstat** | shopstat.ru | Бесплатный | ❌ Не работает (июль 2026) | — |

**Важно:** SellerFox и LikeStats («Внешняя полная») не имеют рабочего server-to-server API. Для автоматической интеграции через Hermes нужны либо MPStats (платный), либо доступ к данным через веб-интерфейс (ручной экспорт CSV/парсинг).

Подробнее:
- `references/wb-competitor-api-research.md` — все открытые API WB, какие работают/блокируются, модель оценки продаж
- `references/sellerfox-api-research.md` — SellerFox: sirena-ai.ru, OAuth2 для Chrome, 403 с сервера
- `references/likestats-api-research.md` — LikeStats: Yii API, JWT, тарифы без API

## Pitfalls

## Pitfalls (from actual implementation study)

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

## Operational Workflow: Data Pipeline Recovery & Maintenance

Когда дашборд BormoStats пуст, данные отсутствуют или некорректны — НЕ начинай с «метода тыка». Следуй жёсткому протоколу:

### Phase 0 — STOP. Изучи инструкции.

1. **Загрузи все релевантные навыки** — `skill_view('marketplace-analytics')`, `skill_view('marketplace-analyst')`, `skill_view('marketplace-api-reference')`
2. **Изучи reference-файлы** — `bormostats-data-operations.md`, `bormostats-multi-account-setup.md`, `bormostats-dwh-schema.md`
3. **Проверь vault** — `/opt/data/vault/keys.json` — какие ключи уже сохранены
4. **Только после изучения** — переходи к Phase 1

### Phase 1 — Diagnose Current State (verify, don't assume)

**Докер:** Всегда проверяй через SSH, не предполагай:
```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 'docker ps --format "{{.Names}}\t{{.Status}}" | grep bormo'
```

**ClickHouse (через докер):**
```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  'docker exec bormostats-clickhouse-1 clickhouse-client -q "SELECT count() FROM mp_analytics.raw_wb_sales"'
```

**ClickHouse (локальный):** Только если докер недоступен. Проверь: `pgrep -a clickhouse`

**Проверь .env на хосте:**
```bash
ssh root@172.17.0.1 'grep -E "OZON|WB_ACCOUNT|CLIENT_ID|API_KEY" /opt/bormostats/.env'
```

⚠️ **Критическое правило:** Всегда верифицируй состояние через SSH, а не верь отчётам субагентов. В этой сессии субагент ошибочно сообщил «Docker не запущен» — на самом деле все 7 контейнеров были Up.

### Phase 2 — Key Management (vault-first, never handle directly)

1. **Получи ключи** — либо из vault (`keys.json`), либо с Docker хоста через SSH
2. **Сохрани в vault** — `config-updater vault add` или прямая запись в `keys.json`:
   - Каждый ключ с метками: marketplace, company, description, created_by
3. **Никогда не храни ключи в контексте агента или в сообщениях чата** — vault единственное хранилище
4. **Если ключей нет в vault** — SSH на хост и скопируй из `/opt/bormostats/.env`
5. **Обнови локальный .env** — скопируй с хоста все Ozon/WB ключи в `/opt/data/bormostats/.env`

**Важно:** Ozon-ключи живут ТОЛЬКО на Docker хосте. Локальный `.env` их не содержит. Всегда источник — хост.

### Phase 3 — Plan (before any execution)

Составь план по шаблону:

```markdown
## 📋 ПЛАН: [описание]

### Текущая ситуация
- Что работает / что сломано
- Что уже было сделано ранее

### Шаги (нумерованные, каждый — одно действие)
1. **[Кто делает]** — [что делает]
2. **[Кто делает]** — [что делает]
...

### Риски и митигация
| Риск | Что делать |
|------|-----------|

### Критерии готовности
- [ ] Payout < 1M для всех записей
- [ ] Данные по всем 4 магазинам непустые
- [ ] P&L сходится
```

### Phase 4 — Critic + RLN Review

Перед передачей программисту:
1. **Отправь план критику** — `delegate_task(goal="Проверить план работ", context=план)`
2. **Критик проверяет:** логика шагов, полнота, риски, корректность SQL
3. **Примени правки** — исправь план по замечаниям критика
4. **Отправь RLN** — тот же план на проверку руководителю
5. **Только после двух одобрений** — Phase 5

### Phase 5 — Delegate to Programmer

1. **Передай план программисту** через `delegate_task` с полным context
2. **Контролируй выполнение** — проверяй промежуточные результаты
3. **Пиши отчёты** заказчику по текущей ситуации

### Phase 6 — Verify Results

После выполнения программистом:
1. **ClickHouse запросы** — проверь данные по 4 магазинам
2. **Аномалии** — `WHERE payout > 1000000`
3. **Логика** — payout ~80-92% от revenue
4. **Сводка** — по магазинам за сегодня

---

## Key Management Protocol

### Источники ключей (по приоритету)

| Приоритет | Источник | Где искать |
|-----------|----------|-----------|
| 1 | Vault (`keys.json`) | `/opt/data/vault/keys.json` |
| 2 | Docker хост `.env` | SSH `root@172.17.0.1` → `/opt/bormostats/.env` |
| 3 | Переписка (только если vault пуст) | session_search по истории чата |

### Где какие ключи хранятся

| Ключ | Где живёт | Формат |
|------|-----------|--------|
| WB_ACCOUNT_1_TOKEN | Локально + хост | `eyJh...` |
| WB_ACCOUNT_2_TOKEN | Локально + хост | `eyJh...` |
| OZON_ACCOUNT_1_CLIENT_ID | **Только хост** | Число: `2404214` |
| OZON_ACCOUNT_1_API_KEY | **Только хост** | `4d7b13...` |
| OZON_ACCOUNT_2_CLIENT_ID | **Только хост** | Число: `4413392` |
| OZON_ACCOUNT_2_API_KEY | **Только хост** | `1c4746...` |
| OZON_ACCOUNT_1_PERF_CLIENT_ID | Только хост | Для Performance API |
| OZON_ACCOUNT_1_PERF_API_KEY | Только хост | Для Performance API |

### Формат vault-записи

```json
{
  "ozon_aimo_client_id": {
    "value": "2404214",
    "meta": {
      "description": "Ozon Client ID — ООО Аймо",
      "type": "api_key",
      "marketplace": "ozon",
      "company": "ООО Аймо",
      "created_by": "Андрей"
    },
    "status": "active"
  }
}
```

---

## WB Multi-Account Key Duplication — Critical Diagnostic

When the user reports "одинаковые данные по Аймо и ИП" (identical data for both WB accounts):

### Root Cause
The Celery pipeline's `_wb_client()` function in `workers/app/tasks/wb_collect.py` hardcodes `WB_TOKEN_STATISTICS` — it does NOT read per-account tokens (`WB_ACCOUNT_1_TOKEN`, `WB_ACCOUNT_2_TOKEN`). So even if separate tokens exist in `.env`, ALL accounts collect data from the same WB API key.

### Quick Detection
```bash
# Compare last 12 chars of all WB tokens to spot duplicates:
python3 -c "
with open('.env') as f:
    for line in f:
        line = line.strip()
        if line.startswith('WB_') and '=' in line:
            k, v = line.split('=', 1)
            if len(v) > 10: print(f'{k:35s} ...{v[-12:]}')
"
```
If `WB_TOKEN_STATISTICS`, `WB_TOKEN_ANALYTICS`, `WB_ACCOUNT_1_TOKEN`, `WB_ACCOUNT_2_TOKEN` share the same suffix — data is duplicated.

### Fix (implemented 2026-07-06 — `__all__` iteration pattern)

1. **Workers переписаны** — `wb_collect.py` и `ozon_collect.py` теперь итерируют по `discover_*_accounts()` при `account_id="__all__"`
2. **Каждый аккаунт получает свой клиент** с персональным токеном, lock'и и watermarks per-account
3. **`beat_schedule.py` не менялся** — одна задача на тип, но задача пробегает все аккаунты внутри
4. **`.env`** — добавлены `WB_ACCOUNT_ID=__all__` и `OZON_ACCOUNT_ID=__all__`
5. **`WB_TOKEN_STATISTICS`** = токен Аймо (основной), `WB_ACCOUNT_1_TOKEN` = Аймо, `WB_ACCOUNT_2_TOKEN` = ИП

Подробности: `references/bormostats-multi-account-setup.md`.

### Verification After Fix
Check ClickHouse data per account:
```sql
SELECT account_id, count(), round(sum(payout_rub),2)
FROM raw_wb_sales GROUP BY account_id;
```
If account_ids have wildly different row counts (not identical), the fix worked.

### Ozon Same Problem (fixed 2026-07-06)

The identical pattern affected Ozon: `_ozon_client()` in `workers/app/tasks/ozon_collect.py` reads global `OZON_CLIENT_ID` / `OZON_API_KEY`, ignoring per-account keys (`OZON_ACCOUNT_1_*`, `OZON_ACCOUNT_2_*`). Now uses the same `__all__` pattern as WB — `_resolve_ozon_accounts()` iterates over `discover_ozon_accounts()` with per-account credentials.

### Pitfall: Не проверять все метрики при верификации ключей

Когда пользователь сообщает о проблеме с данными — проверяй **все релевантные метрики** каждого кабинета, а не только то, что API отвечает:

| Что нужно проверить | Ozon | WB |
|---------------------|------|----|
| Аутентификация | `/v3/product/list` — список товаров | `statistics-api.wildberries.ru/api/v1/supplier/sales` |
| Выручка за период | `/v1/analytics/data` с metrics=`["revenue"]` | `supplier/sales` + sum payout |
| Продажи (шт) | `/v1/analytics/data` с metrics=`["ordered_units"]` | `supplier/sales` + sum quantity |
| Остатки | `/v3/product/list` + `/v1/product/info/stocks` | `supplier/stocks` |

Пример: в этой сессии пользователь спросил «почему по Ozon не написал продажи и остатки?» — потому что я проверил только `/v3/product/list` (список товаров), но не дёрнул analytics API для выручки и количества. **Правило:** при верификации marketplace-ключей показывай пользователю конкретные цифры (выручка, продажи, остатки) по каждому кабинету, а не только статус «API OK».

### Ozon Analytics API

Для получения выручки, продаж и остатков через Ozon API используй `/v1/analytics/data`:

```python
# Выручка за 30 дней
POST https://api-seller.ozon.ru/v1/analytics/data
Headers: Client-Id, Api-Key
Body: {
    "date_from": "2026-06-06",
    "date_to": "2026-07-06",
    "metrics": ["revenue"],
    "dimension": ["day"],
    "limit": 1000
}
# Ответ: {"result": {"data": [{"dimensions": [...], "metrics": [55604]}, ...]}}

# Продажи (шт) за 30 дней — metrics: ["ordered_units"]
# Остатки — metrics: ["stocks_available"] (может возвращать 0, зависит от настроек)
```

Получение списка товаров: `/v3/product/list` (не работает через analytics).
Для остатков по конкретному товару: `/v1/product/info/stocks` (требуется offer_id или product_id).

### BormoStats Instance Reference

Подробная конфигурация развёрнутого инстанса — см. `references/bormostats-instance-config.md`.

## Known State Verification Pitfalls (from practice)

| Ситуация | Ошибка | Реальность | Урок |
|----------|--------|-----------|------|
| Docker статус | «Docker не запущен» | Все 7 контейнеров Up | Всегда проверяй через SSH сам, не верь субагентам |
| ClickHouse | «ClickHouse не установлен, устанавливаю...» | Уже работает в контейнере | Проверь `docker exec` на хосте перед локальной установкой |
| Ozon ключи | «OZON_CLIENT_ID пустой в .env» | Есть на хосте в `/opt/bormostats/.env` | Ozon ключи не живут локально |
| WB payout | `ppvzForPay/100` даёт 0 | В ответе API есть `forPay` (уже рубли), `ppvzForPay` отсутствует | Сверяй поля API ответа через реальный запрос, не доверяй документации |
| WB payout fix | `payout_rub = ppvzForPay / 100` | Менять на `payout_rub = forPay` (без деления!) | `forPay` — это чистая выплата продавцу, уже в рублях. `ppvzForPay` может отсутствовать в ответе |
| WB rate limit | 429 с 60s задержкой | Нормально, Celery auto-retry | Не дёргай API напрямую — используй Celery pipeline |
| worker queues | `grep "queues"` показывает пусто | Нужно проверять CMD: `docker inspect` / `cat /proc/1/cmdline` | `-Q etl,wb,ozon,competitor,automation` — обязательный параметр worker |

---

## 🔑 Сводка по API внешних сервисов (проверено 09.07.2026)

| Сервис | URL API | Тип | Доступность | Token type |
|--------|--------|-----|:-----------:|------------|
| **MPStats** | mpstats.ru (REST + OpenAPI) | Коммерческий | ✅ Работает | API key |
| **LikeStats** | api.likestats.io (Yii) | Коммерческий | ⚠️ Только на тарифах с API (не «Внешняя полная») | JWT Bearer |
| **SellerFox** | sellerden.ru/sellerfox/api | Бесплатный | ❌ 403 Forbidden — только из браузера | Session cookie / OAuth2 (Chrome extension only) |
| **Shopstat** | shopstat.ru | Бесплатный | ❌ Не работает (июль 2026) | — |

**Важно:** SellerFox и LikeStats («Внешняя полная») не имеют рабочего server-to-server API. Для автоматической интеграции через Hermes нужны либо MPStats (платный), либо доступ к данным через веб-интерфейс (ручной экспорт CSV/парсинг).

Подробнее:
- `references/wb-competitor-api-research.md` — все открытые API WB, какие работают/блокируются, модель оценки продаж
- `references/sellerfox-api-research.md` — SellerFox: sirena-ai.ru, OAuth2 для Chrome, 403 с сервера
- `references/likestats-api-research.md` — LikeStats: Yii API, JWT, тарифы без API

## Pitfalls

## Pitfalls

- **Ни один open-source проект (кроме BormoStats) не приближается к уровню коммерческих сервисов** — все имеют 0-2 звезды и являются pet-проектами
- **Shopstat (shopstat.ru) не работает (июль 2026)** — не предлагать пользователю для подключения
- **LikeStats (likestats.io) — WB-only.** Не предлагать как решение для Ozon-аналитики. Также: API доступен не во всех тарифах — перед рекомендацией проверять
- **Свой сборщик через WB Search API — только для теста.** Не выдавать за полноценную замену MPStats, т.к. нет продаж, остатков, выручки конкурентов
- **Всегда проверяй, работает ли сервис** — Shopstat падает с ошибкой, Moneyplace с SSL-ошибкой. Не верь, что сайт работает, пока не откроешь его сам
- **BormoStats новый (0 звёзд)** — кодовая база большая (128+ коммитов), но сообщества ещё нет. Риск bus factor.
- **OzonAPI (a-ulianov) поддерживает мультиаккаунтность** — это ключевая фича для Андрея (2 Ozon + 2 WB)
- **Sentry WMS имеет Connector Framework** — через него можно подключать Ozon/WB без переписывания WMS
- **SelSup дороже MPStats за базовый функционал** (2 700 vs 6 495 ₽/мес) но даёт склад и поставки в одном

## 📊 БЕСПЛАТНЫЙ СБОР ДАННЫХ О КОНКУРЕНТАХ (через открытые API)

Когда пользователь спрашивает «как получить данные о конкурентах бесплатно» или «как работают платные сервисы»:

### Как получают данные платные сервисы

У платных сервисов **нет секретного доступа**. Для чужих товаров они используют:

1. **WB Search API (search.wb.ru)** — публичный, без токена. Даёт цены, продавцов, рейтинг, количество отзывов. Rate limit ~10-15/мин.
2. **WB Card API (card.wb.ru)** — остатки по складам. Требует **резиденциальный IP** (на датацентровых IP — 404/403).
3. **Оценка продаж по отзывам** — `Продажи/мес ≈ (отзывы × коэффициент) / возраст_товара`. Коэффициент для FMCG: 1:10..1:25.
4. **Парсинг страниц** — через headless browser + прокси.
5. **Расширение Chrome** — работает с IP самого пользователя (домашний), где card.wb.ru не заблокирован.

**Ключевой вывод:** платные сервисы **оценивают** продажи конкурентов, а не получают точные цифры. Свою оценку можно сделать бесплатно с той же погрешностью (~30-50%).

### Что можно собрать бесплатно (с сервера Timeweb)

| Данные | Метод | Доступно |
|--------|-------|:--------:|
| Цены конкурентов | search.wb.ru | ✅ |
| Продавцы/бренды | search.wb.ru | ✅ |
| Отзывы (количество) | search.wb.ru | ✅ |
| Рейтинг | search.wb.ru | ✅ |
| Категория | search.wb.ru | ✅ |
| **Оценка продаж** | review-to-sale модель | ✅ (своя) |
| Остатки на складах | card.wb.ru | ❌ (нужны прокси) |
| Текст отзывов | feedbacks.wb.ru | ❌ (нужны прокси) |

### Параметры Search API

```bash
curl -s "https://search.wb.ru/exactmatch/ru/male/v5/search?\
query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8&\
dest=-1257786&\
sort=popular&\
limit=100&\
resultset=catalog" \
  -H "User-Agent: Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36"
```

Ответ включает: `id`, `name`, `brand`, `supplier`, `supplierId`, `feedbacks`, `reviewRating`, `totalQuantity`, `sizes[].price.product` (в копейках), `subjectId`.

Полный документ: `references/wb-competitor-api-research.md` — 856 строк, все эндпоинты, скрипты, модели оценки.

---

## 📐 API Research Protocol — NO GUESSING

When the user asks to integrate a new API endpoint:

1. **Do NOT manually probe endpoints** by guessing paths or trying random URL patterns
2. **Do NOT test each possible path** sequentially (wastes rate limits, produces unreliable results)
3. **Dispatch a `delegate_task`** subagent with a clear goal: "Study the official documentation and return a complete reference with exact request/response formats"
4. The subagent should read from:
   - GitHub repos with parsed OpenAPI specs (e.g., Slimpers/WB-API-parser-MD, DragonSigh/wildberries-api-docs)
   - Official docs sites (curl them)
   - Community SDK repos on GitHub
5. Wait for the subagent's consolidated result, THEN implement based on documentation

**Why:** Manual probing leads to:
- Wasted API rate limits
- Incorrect conclusions (e.g., "endpoint is dead" when it's actually an auth issue)
- Missing required fields (e.g., `selectedPeriod.start` vs guessed `selectedPeriod.begin`)
- Incomplete coverage of response fields

**Exception:** After studying docs, ONE verification call against the real API is acceptable.

The full API reference (607 lines, all endpoints) is at the project path:
`docs/API_REFERENCE.md` — generated by a scout subagent from official docs.
Copy this into `references/` for persistent access.

---

## WB API Integration

WB has migrated to a new API architecture. Key changes vs. expectations:

| Aspect | Old (deprecated) | New (current) |
|--------|-----------------|---------------|
| **Funnel endpoint** | `POST /api/v2/nm-report/detail` | `POST /api/analytics/v3/sales-funnel/products/history` |
| **Funnel auth** | Required separate analytics token | Uses statistics token (`Authorization: ***) |
| **Funnel params** | No product filter (returned ALL) | Requires `nmIds` (array of product IDs) |
| **Advert API** | N/A | `advert-api.wildberries.ru` |
| **Advert stats** | N/A | `POST /adv/v1/stats` |
| **Advert list** | N/A | `GET /adv/v1/adverts` |

**Critical discovery:** The statistics token (`WB_TOKEN_STATISTICS`) now works for ALL WB APIs — no separate analytics token is needed. This was a breaking change from the old v2 analytics API.

See `references/wb-api-integration.md` for complete endpoint docs, request/response formats, rate limits, and field mappings.

## References

- `references/wb-competitor-api-research.md` — Исследование открытых API WB для сбора данных о конкурентах (09.07.2026). Статус, rate limits, примеры запросов, модель оценки продаж по отзывам
- `references/sellerfox-api-research.md` — Исследование API SellerFox (09.07.2026): sirena-ai.ru, OAuth2, 403 Forbidden
- `references/likestats-api-notes.md` — Технические заметки по API LikeStats (09.07.2026): JWT, тарифы, попытка интеграции
- `references/wb-api-integration.md` — WB API endpoints, auth, request/response formats, rate limits, and pitfalls (для быстрой интеграции без перечитывания WB docs)
- references/commercial-services-comparison.md — Полная карта фич коммерческих сервисов (MPStats, SellerFox, Shopstat, SelSup)
- references/bormostats-analysis.md — Детальный анализ BormoStats (технологии, возможности, ограничения + actual codebase architecture)
- references/open-source-landscape.md — Обзор open-source экосистемы для РФ маркетплейсов
- references/bormostats-deployment.md — Пошаговый деплой BormoStats на хост через SSH + Docker
- references/bormostats-wms-design.md — Полный проект WMS-модуля: ClickHouse DDL, Pydantic модели, API endpoints, Celery задачи, React компоненты, 10-фазный план внедрения, интеграция Ozon/WB FBS
- `references/bormostats-multi-account-setup.md` — Расширение BormoStats с 1 до N магазинов: модификация кода, env-формат, .env примеры, ClickHouse пользователь, порты, vault
- `references/product-database-from-pdf.md` — Сбор структурированной БД товаров из PDF-каталогов поставщиков: pypdf парсинг, SQLite, обогащение комиссиями WB/Ozon, известные проблемы (backtick в JWT, текст в картинках)
- references/bormostats-dwh-schema.md — Схема ClickHouse DWH: все таблицы (raw/stg/mrt/dim/sys), типовые SQL-запросы для аналитики, ключевые метрики и связи
- references/bormostats-proxy-setup.md — Настройка nginx proxy для BormoStats: basic auth, фронтенд, порт, healthcheck, read_only container, известные проблемы и решения
- `references/bormostats-data-operations.md` — **Runbook**: ручной запуск сбора, верификация данных в ClickHouse, диагностика проблем (очереди, Ozon Ads 404, WB ads отсутствует), типовые SQL-запросы для проверки
- `references/bormostats-deployment-structure.md` — Инфраструктура: Docker host, пути к файлам, деплой фронтенда, фикс парсеров, отправка Celery задач вручную, BormoStats deployment structure
- `references/likestats-api-research.md` — LikeStats API: URL, Yii framework, JWT структура, проверка доступности API по тарифам, выводы
