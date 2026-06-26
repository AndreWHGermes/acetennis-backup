# BormoStats — Open-Source Marketplace Analytics Platform

## General Info

- **GitHub:** https://github.com/Bormotoon/BormoStats
- **License:** MIT (free, self-hosted, can fork)
- **Language:** Russian (full UI + docs) + English
- **Last update:** June 2026 (daily commits)
- **Stars:** 0 (new project)
- **Commits:** 128+ (5 completed development phases)

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.14 + FastAPI |
| Frontend | React 19 SPA |
| Database | ClickHouse (OLAP DWH) |
| Queue | Celery + Redis |
| BI | Metabase (embedded) |
| Monitoring | Prometheus + Grafana |
| Deployment | Docker Compose |
| CI/CD | GitHub Actions |
| Testing | pytest (54 tests), Ruff, MyPy strict |
| Security | non-root containers, pip-audit, Grype, SBOM |

## Actual Codebase Architecture (discovered 25.06.2026 — deep code study of 20+ files)

Unlike most tools that only document README features, this section captures the **actual file structure and patterns** from real code at `/opt/bormostats/` on the host.

### Backend Structure (`backend/app/`)

```
main.py                    — FastAPI app = FastAPI(title="BormoStats API", ...) + 20+ routers
├── api/v1/                — все обработчики по доменам
│   ├── pim.py             — CRUD brands, categories, products, AI generation, bulk-update
│   ├── stocks.py          — current stock, stock history (MetricsService + raw SQL)
│   ├── integrations.py    — webhook CRUD + stock push to Ozon/WB
│   ├── ads.py, bidder.py  — реклама и управление ставками
│   ├── kpis.py, pnl.py    — финансовая аналитика
│   ├── insights.py        — Actionable Insights
│   ├── costs.py           — дополнительные расходы
│   ├── abc_xyz.py         — ABC/XYZ анализ
│   └── organizations.py, accounts.py — мультиаккаунтность
├── models/                — Pydantic модели (Create/Update/Response)
│   ├── pim.py             — BrandCreate/BrandUpdate/Brand, Category, ProductPim
│   ├── integrations.py    — WebhookSubscription, WebhookLog
│   ├── bidder.py          — AdCampaign, AdRule
│   ├── repricer.py        — PriceRule
│   └── user.py, admin.py, organization.py, ...
├── services/              — бизнес-логика
│   ├── pim_service.py     — прямые ClickHouse INSERT/SELECT (паттерн merge-and-insert)
│   └── (прочие сервисы — разбросаны по папкам)
├── core/
│   ├── deps.py            — DI: ChClientDependency, CurrentUserDependency, ролевая авторизация
│   ├── config.py          — Pydantic Settings из .env
│   ├── logging.py         — структурированное логирование
│   └── ratelimit.py       — ограничение запросов
├── db/
│   └── ch.py              — ClickHouse клиент (http-пул, execute() с параметрами)
└── plugins/               — плагинная система
```

**Ключевые паттерны (обязательны для WMS-модуля):**
- **Аутентификация:** `X-API-Key` → `dim_user` в ClickHouse → роли (admin/viewer/manager) через `require_admin_key_or_org_role(OrgMemberRole)`
- **ClickHouse доступ:** `ChClientDependency` — получает `clickhouse_client` из зависимостей FastAPI, передаёт в сервис
- **Работа с данными:** Прямые SQL-запросы (нет ORM). Паттерн `merge-and-insert` = `SELECT ... FINAL` для чтения, `INSERT INTO ... VALUES` для записи
- **Миграции:** Скрипт `apply_migrations.py` читает SQL из `warehouse/migrations/` и выполняет против ClickHouse

### Frontend Structure (`frontend/src/`)

```
src/
├── main.jsx               — React.createRoot + HashRouter
├── App.jsx                — Routes: 16+ страниц через хэш-маршрутизацию
├── pages/
│   ├── Dashboard.jsx      — MetricCards + Charts (Chart.js bar/line/doughnut)
│   ├── Stocks.jsx         — MetricCards + BarChart + DataTable
│   ├── Pim.jsx            — 3 таба: products, brands, categories
│   ├── Sales.jsx, Ads.jsx, Pnl.jsx, ...
│   ├── Integrations.jsx   — Webhook subscriptions UI
│   └── (наш новый) Wms.jsx
├── components/
│   ├── Layout.jsx         — боковое меню + хедер с переключателем аккаунта
│   ├── DataTable.jsx      — универсальная таблица (сортировка, фильтры)
│   ├── FiltersBar.jsx     — фильтры по датам/аккаунтам/маркетплейсам
│   ├── Chart.jsx          — обёртка Chart.js
│   ├── MetricCard.jsx     — KPI-карточка (значение + дельта + тренд)
│   └── Spinner.jsx        — загрузчик
├── utils/
│   ├── api.js             — request() с X-API-Key, admin-key fallback, error handling
│   └── i18n.jsx           — useI18n() хук, ru/en словари
└── styles/
    └── index.css          — CSS-переменные MD3, TailwindCSS
```

**Ключевые паттерны (для WMS-фронтенда):**
- Хэш-маршрутизация (`#/wms`, `#/wms/tasks`)
- `utils/api.js` — `const data = await request('/api/v1/wms/tasks')` с автоподстановкой ключа
- `utils/i18n.jsx` — все строки через `t('wms.tasks')`, словари в одном файле
- CSS-переменные MD3: `--color-primary`, `--color-surface`, `md3-card-elevated`, `md3-button`

### ClickHouse Migration Pattern

Каждая миграция — SQL-файл в `warehouse/migrations/NNNN_name.sql`. Выполняется скриптом `apply_migrations.py` при старте.

**Измерения (dim_*) — ReplacingMergeTree:**
```sql
CREATE TABLE IF NOT EXISTS dim_brand (
    brand_id String,
    organization_id LowCardinality(String),
    name String,
    description String DEFAULT '',
    is_active UInt8 DEFAULT 1,
    created_at DateTime DEFAULT now(),
    updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, brand_id);
```

**Сырые данные (raw_*) — ReplacingMergeTree:**
```sql
CREATE TABLE IF NOT EXISTS raw_wb_sales (
    sale_id String,
    account_id LowCardinality(String),
    -- ... поля из API WB
) ENGINE = ReplacingMergeTree
ORDER BY (account_id, date, sale_id);
```

**Марты (mrt_*) — SummingMergeTree или AggregatingMergeTree:**
```sql
CREATE TABLE IF NOT EXISTS mrt_pnl_monthly (...)
ENGINE = SummingMergeTree
ORDER BY (account_id, month);
```

### PIM Module (шаблон для WMS)

PIM — самый новый модуль BormoStats, его структуру следует повторять.

**3 таба во фронтенде (Pim.jsx):** Products | Brands | Categories
**CRUD API:** GET/POST/PATCH/POST /api/v1/pim/brands, /categories, /products
**AI generation:** POST /api/v1/pim/products/{id}/generate — описания через LLM

### Stocks Module (существующий учёт остатков)

**API:** `GET /api/v1/stocks/current` — MetricsService + читает из ClickHouse
**Фронтенд:** 3 KPI-карточки (total stock, reserved, available) + BarChart + DataTable

**Важно:** Stocks текущие — это остатки на СКЛАДАХ МАРКЕТПЛЕЙСА (FBO), не на своём складе.

### Integrations Module (мост к внешним системам)

**API:**
- `POST /api/v1/integrations/stock/update` — принимает массив `[{sku, stock, warehouse_id}]`, отправляет на WB/Ozon
- Webhook subscriptions: CRUD подписок + лог выполнения
- Требует настройки `WB_STATISTICS_TOKEN`, `OZON_CLIENT_ID`, `OZON_API_KEY`

### Celery Structure (`workers/app/`)

```
beat_schedule.py — 24 периодические задачи
├── wb_collect   — сбор данных WB (каждые 5-15 мин)
├── ozon_collect — сбор данных Ozon (каждые 10-30 мин)
├── transforms   — raw → stg → mrt (каждые 15-30 мин)
└── бизнес-задачи — bidder, repricer, insights (каждые 3-5 мин)
```

### Docker Compose Services

| Service | Image | Role | Mem Limit |
|---------|-------|------|-----------|
| proxy | nginx:1.27.5-alpine | TLS termination, routing | — |
| clickhouse | clickhouse/clickhouse-server | DWH | 1-2g |
| redis | redis:alpine | Cache + Celery broker | 512m |
| backend | собственный | FastAPI | 512m |
| worker | собственный | Celery worker | 1g |
| beat | собственный | Celery beat scheduler | 256m |
| metabase | metabase/metabase | BI dashboards | 1g |

All services use: `read_only: true`, `no-new-privileges`, `init: true`, `tmpfs: /tmp`

## Features (from README documentation)

### Data Collection
- ✅ Автосбор данных из API Wildberries и Ozon (инкрементальный)
- ✅ Трёхуровневое хранилище ClickHouse (raw → staging → marts)
- ✅ Веб-интерфейс React 19 SPA с дашбордами
- ✅ BI дашборды через встроенный Metabase

### Analytics
- ✅ Мультиаккаунтность — несколько магазинов WB/Ozon
- ✅ Аналитика продаж — выручка, количество, возвраты, выплаты
- ✅ Аналитика остатков — уровни, предупреждения, распределение по складам
- ✅ Воронка конверсии — просмотры → корзина → заказы
- ✅ Аналитика рекламы — ACOS, ROMI, расходы/выручка
- ✅ 30-дневные KPI с группировкой по маркетплейсу/аккаунту
- ✅ P&L — полный отчёт о прибылях и убытках
- ✅ ABC/XYZ анализ ассортимента

### Automation
- ✅ Биддер — автоуправление ставками WB/Ozon
- ✅ Репрайсер — динамическое ценообразование
- ✅ PIM — обогащение карточек товаров (бренды, категории, SEO, AI-описания)
- ✅ Telegram-уведомления — YAML-правила автоматизации
- ✅ Actionable Insights — ежедневное сканирование аномалий
- ✅ Webhooks — интеграция с 1С/МойСклад
- ✅ Управление поставками — загрузка остатков в WB/Ozon

### Infrastructure
- ✅ Docker Compose — развёртывание в 1 команду
- ✅ Prometheus + Grafana — мониторинг
- ✅ Документация: architecture, disaster recovery, credential rotation, runbooks

## What's Missing (needs custom development)

| Feature | Status | Notes |
|---------|--------|-------|
| **Складской учёт (свой склад)** | ❌ Отсутствует | Нужно добавить модуль |
| **Задания кладовщику (picking)** | ❌ Отсутствует | Нужно добавить модуль |
| **Сбор данных конкурентов** | ❌ Осознанное ограничение | Автор не делал намеренно |
| **Печать этикеток Ozon/WB** | ❌ Отсутствует | brother_ql или zebra_day |
| **Мобильное приложение** | ❌ Отсутствует | Sentry WMS имеет React Native |

## Comparison with Commercial Services

| Comparison | BormoStats (free) | MPStats (6 495 ₽/мес) | SelSup (от 2 700 ₽/мес) |
|------------|-------------------|----------------------|------------------------|
| **Price** | 0 ₽ (self-hosted) | 6 495 ₽/мес | 2 700-4 500 ₽/мес |
| **Data ownership** | ✅ Full (your server) | ❌ Cloud | ❌ Cloud |
| **Analytics** | ✅ P&L, ABC/XYZ, funnel | ✅ +15 tools | ✅ P&L, unit-econ |
| **Bidding / Repricing** | ✅ Built-in | ✅ Built-in | ❓ Not shown |
| **PIM / SEO** | ✅ AI descriptions | ✅ A/B testing | ✅ SEO |
| **Stock (warehouse)** | ❌ No | ❌ No | ✅ Yes |
| **Picking (kladaovshchik)** | ❌ No | ❌ No | ✅ Yes |
| **1C integration** | ✅ Webhooks | ❌ No | ✅ Native |
| **Support** | GitHub Issues | Chat/Phone | Chat/Phone + 24/7 |

## Verdict

**BormoStats — единственный open-source продукт, приближающийся к уровню MPStats.** Но он не даёт склада и поставок. Идеальная комбинация: BormoStats (аналитика + биддер + PIM) + кастомный модуль склада/кладовщика.

**Risks:**
- Новый проект (0 звёзд) — неизвестно, будет ли поддерживаться
- Один автор — bus factor = 1
- Нет сообщества — нельзя рассчитывать на помощь
