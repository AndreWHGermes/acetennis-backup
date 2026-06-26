# Open-Source Ecosystem for Russian Marketplace Analytics

## Full-Platform Solutions

| Project | Stars | Stack | Maturity | WB | Ozon | Notes |
|---------|-------|-------|----------|----|------|-------|
| **BormoStats** | 0 | Python 3.14 + FastAPI + React 19 + ClickHouse | Medium (128 commits) | ✅ | ✅ | **Best option** — MIT, self-hosted, русский |
| **WB-Ozon-Dashboard** | 2 | Python/React | Low | ✅ | ✅ | Pet project |
| **BormoStats** (browser ext) | 0 | JS | Low | ✅ | ✅ | SERP tracking + prices |
| **data_for_wb_ozon** | 0 | FastAPI + PostgreSQL + React | Very Low (5 commits) | ✅ | ✅ | Portfolio project |
| **mp-sync** | 0 | Python | Very Low | ✅ | ✅ | Analytics for MPs |
| **SellerHub** | 0 | — | Very Low | ✅ | ✅ | Inventory, orders, finances |

## WMS / Warehouse Systems (can be adapted)

| Project | Stars | Stack | What it does | Could cover |
|---------|-------|-------|-------------|-------------|
| **Sentry WMS** | 10 | Python/Flask + React + RN + PostgreSQL | Full WMS: picking, packing, shipping, inventory, mobile app, connector framework | ✅ Warehouse + picking + labels |
| **InvenTree** | 7175 | Python/Django + DRF | Inventory management, BOM, purchases, sales, plugin system | ⚠️ Inventory only, no WMS |
| **GreaterWMS** | 4301 | Python/Django + Vue.js | WMS with logistics focus | ⚠️ Chinese, hard to adapt |
| **ModernWMS** | 1544 | .NET + Vue.js | Receiving, shipping, inventory | ⚠️ .NET stack |
| **open-warehouse-system** | 102 | TypeScript + Next.js | WMS for cross-border fulfillment | ⚠️ New, not proven |
| **warehauser** | 8 | Python/Django DRF | Lightweight WMS | ⚠️ Very simple |

## BI Layer (can be used as dashboard base)

| Project | Stars | Complexity | Best for |
|---------|-------|------------|----------|
| **Metabase** | 42k+ | Low | Quick SQL dashboards. BormoStats already includes it |
| **Apache Superset** | 65k+ | Medium | Powerful but complex |
| **Grafana** | 67k+ | Medium | Monitoring, not business analytics |
| **Redash** | 27k+ | Low | Simpler than Superset |

## API Libraries (building blocks for custom dev)

### Ozon
| Library | Stars | Language | License |
|---------|-------|----------|---------|
| **a-ulianov/OzonAPI** | 27 | Python | MIT |
| **mephistofox/python-ozon-api** | 21 | Python | — |
| **gam6itko/ozon-seller** | 119 | PHP | MIT |
| **diPhantxm/ozon-api-client** | 49 | Go | — |

### Wildberries
| Library | Stars | Language | License |
|---------|-------|----------|---------|
| **glmn/wb-private-api** | 111 | JS | — |
| **matacoder/wildberries-rest-api** | 67 | Python/Django | — |
| **artanador/wb-api** | 9 | Python | MIT |
| **Dakword/WBSeller** | 50 | PHP | MIT |
| **RTHeLL/wbsdk** | 10 | Python | MIT |

### Universal (both platforms)
| Library | Stars | Language | Description |
|---------|-------|----------|-------------|
| **ilyautov/marketplaces-mcp-ru** | 2 | Python | MCP-сервер для AI-агентов (793 метода) |
| **anpateu/Updating-Marketplaces** | 4 | — | PIM + МойСклад + Ozon + WB |

## Label Printing

| Library | Stars | For | Description |
|---------|-------|-----|-------------|
| **pklaus/brother_ql** | 692 | Brother QL thermal printers | Python driver for label printing |
| **pklaus/brother_ql_web** | 317 | Brother QL | Web service for browser-based printing |
| **Daylily-Informatics/zebra_day** | 17 | Zebra ZPL printers | ZPL template management |

## Key Conclusions

1. **BormoStats — единственный viable open-source вариант** для РФ маркетплейсов. Все остальные — pet-проекты (0-2 звезды, 1-5 коммитов).
2. **Sentry WMS — лучшая open-source WMS** для кастомной интеграции с Ozon/WB. Имеет Connector Framework.
3. **Metabase — лучший BI-слой** для самостоятельной сборки. BormoStats уже включает его.
4. **OzonAPI (a-ulianov) — лучшая Python-библиотека Ozon.** Мультиаккаунтность, MIT, активна.
5. **brother_ql — лучший драйвер для термопринтеров.** Поддерживает Brother QL-серию.
6. **marketplaces-mcp-ru — перспективный MCP-сервер** для AI-интеграции (793 метода, обе площадки).
