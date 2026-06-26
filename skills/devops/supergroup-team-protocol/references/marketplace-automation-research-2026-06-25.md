# Исследование: Open-source инструменты автоматизации Ozon/Wildberries

**Дата:** 25 июня 2026
**Автор:** 🔍 Scout + 🔬 RLM Analyst
**Контекст:** Поиск готового ПО для автоматизации работы продавцов на маркетплейсах (Ozon + Wildberries)

## Методология

Scout просканировал GitHub по 10+ запросам: `ozon api seller python`, `wildberries api python`, `marketplace analytics russia`, `seller analytics open source`, `ozon wildberries automation`, `ozon review parser`, `wildberries price monitor`, `ozon stock management`.

**Всего найдено:** 19 проектов в 6 категориях. Большинство обновлялись в 2025-2026.

## ТОП-5 проектов

| # | Проект | ⭐ | Язык | Лицензия | Назначение |
|---|--------|---|------|----------|-----------|
| 1 | **a-ulianov/OzonAPI** | 27★ | Python | MIT | Ozon Seller API — асинхронная библиотека |
| 2 | **ilyautov/marketplaces-mcp-ru** | 2★ | Python | MIT | AI-агент для WB+Ozon (793 метода, MCP) |
| 3 | **pashabaranov/Wildberries_Dashboard** | 32★ | Python | — | ETL + Yandex DataLens дашборды |
| 4 | **RTHeLL/wbsdk** | 10★ | Python | MIT | Python SDK для Wildberries |
| 5 | **PCDCK/ozon-mcp** | 7★ | Python | MIT | AI-мост для Ozon через MCP |

## Категории найденных инструментов

| Категория | Проектов | Описание |
|-----------|----------|----------|
| **API/SDK** | 7 | OzonAPI, wbsdk, OzonSellerApi, wildberries-api-client и др. |
| **MCP-серверы (AI-агенты)** | 3 | marketplaces-mcp-ru, ozon-mcp, wildberries-mcp |
| **Парсеры отзывов** | 3 | ozon-scraper, ozon-wildberries-parser, WBcheker |
| **Мониторинг цен** | 5 | Parser-prices, wbmon, wbmonitor и др. |
| **Data Pipeline** | 2 | wb-collector, ozon-collector (PostgreSQL) |
| **CRM/Дашборды** | 3 | rus_marketplaces_crm, marketplace-performance-dashboard, SellerHub |

## Вердикт RLM Analyst: что брать

| Инструмент | Решение | Приоритет | Причина |
|-----------|---------|-----------|---------|
| **OzonAPI** | ✅ Брать | P0 | Лучшая OSS-библиотека Ozon, зрелая (100+ коммитов, тесты) |
| **wbsdk** | ✅ Брать | P0 | Лучший Python SDK для WB, MIT, 72 коммита |
| **marketplaces-mcp-ru** | ✅ Брать | P1 | Единственный AI-агент для обеих площадок сразу |
| **Wildberries_Dashboard** | ⚠️ Заменить на Grafana | P2 | Привязан к Yandex DataLens |
| **ozon-mcp** | ❌ Не брать | — | Дублируется с marketplaces-mcp-ru |

## Стоимость и сроки

| Пакет | Часы | Стоимость | Срок | ROI |
|-------|------|-----------|------|-----|
| **MVP** (SDK + AI) | 30 ч | 45 500 ₽ | 2 нед | 645% |
| **Production** (SDK+AI+дашборды) | 52 ч | 80 500 ₽ | 5 нед | 571% |
| **Full** (всё + автозакуп) | 72 ч | 110 500 ₽ | 2 мес | 450% |

**Окупаемость:** 2.5 месяца
**Экономия:** ~500 000 ₽/год (840 часов ручного труда)

## Сравнение с коммерцией

Open-source дешевле в **1.4×** в первый год и **8×** на второй (84 000 ₽ vs 117 120 ₽/год).

## Файлы результата

- `/opt/data/research_marketplace_automation.md` — полный отчёт Scout (19 проектов, 6 категорий)
- `/opt/data/business_analysis_marketplace_automation.md` — бизнес-анализ RLM Analyst (390 строк, ROI, риски, дорожная карта)
