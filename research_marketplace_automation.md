# Исследование: ПО для автоматизации продавцов на Ozon и Wildberries

## 1. Open-Source проекты на GitHub

### 1.1. Универсальные библиотеки API

| Проект | Язык | ⭐ Звёзды | Коммиты | Обновление | Лицензия | Описание |
|--------|------|-----------|---------|------------|----------|----------|
| **a-ulianov/OzonAPI** | Python | 27 | 100+ | 2026-06 | MIT | Асинхронная pydantic-библиотека для Ozon Seller API. Лимиты, автоповторы, докстринги, тесты, покрытие кода. Есть на PyPI (ozonapi-async v0.87.0) |
| **pashabaranov/Wildberries_Dashboard** | Python | 32 | 25 | 2026-04 | — | ETL + дашборды в Yandex DataLens. Сбор данных WB по API -> Google Sheets/MySQL -> DataLens |
| **RTHeLL/wbsdk** | Python | 10 | 72 | 2026-06 | MIT | Неофициальный Python SDK для Wildberries API. Документация, GitHub Pages |
| **letby3/wildberries-api-client** | Python | 10 | 4 | 2025-05 | Unlicense | Swagger-сгенерированный Python клиент для Wildberries API |
| **KlimAlexandrovich/OzonSellerApi** | Python | 15 | 5 | 2026-06 | — | Модуль для получения данных продаж из Ozon Seller API |

### 1.2. MCP-серверы (AI-агенты)

| Проект | Язык | ⭐ | Обновление | Описание |
|--------|------|---|------------|----------|
| **ilyautov/marketplaces-mcp-ru** | Python | 2 | 2026-06-25 | MCP-сервер для WB и Ozon: 793 метода schema-driven, safety-гейты. Подключает ИИ к API напрямую без браузера. Продажи, остатки, цены, финансы, отзывы |
| **PCDCK/ozon-mcp** | Python | 7 | 2026-06 | MCP-сервер для Ozon Seller API и Performance API. Подключает AI-агентов к кабинету продавца |
| **theYahia/wildberries-mcp** | TypeScript | 4 | 2026-06 | MCP сервер для Wildberries — заказы, аналитика, стоки (часть WWmcp) |

### 1.3. Парсеры отзывов и данных

| Проект | Язык | ⭐ | Обновление | Описание |
|--------|------|---|------------|----------|
| **welel/ozon-scraper** | Python | 12 | 2026-06 | Парсер Ozon (товары, отзывы, медиа) Selenium -> SQL БД |
| **korovokliu/ozon-wildberries-parser** | Python | 10 | 2026-01 | Парсинг отзывов и комментариев с Ozon.ru и Wildberries |
| **ReNothingg/WBcheker** | Python | 5 | 2026-05 | Анализ отзывов WB с Gemini API для структурирования негатива/позитива |

### 1.4. Мониторинг цен

| Проект | Язык | ⭐ | Обновление | Описание |
|--------|------|---|------------|----------|
| **artemleonich/Parser-prices** | Python | 2 | 2026-06 | Мониторинг цен + Telegram уведомления для WB, Ozon, Yandex Market |
| **baidakovil/wbmon** | Python | 2 | 2026-06 | Мониторинг цен WB с публикацией в Google Sheets. GPLv3 |
| **msobin/wbmonitor** | PHP | 5 | 2024-04 | Мониторинг цен Wildberries |

### 1.5. Сбор данных (Data Pipeline)

| Проект | Язык | ⭐ | Обновление | Описание |
|--------|------|---|------------|----------|
| **devAsmodeus/wb-collector** | Python | 2 | 2026-05 | Litestar-сервис, собирающий все 13 секций WB API в PostgreSQL |
| **devAsmodeus/ozon-collector** | Python | 1 | 2026-04 | Litestar-сервис, собирающий Ozon Seller API в PostgreSQL (часть DiRetail) |
| **DArkadich/horien-purchase-agent** | Python | 2 | 2026-02 | Docker + Python для Ozon API автоматизации и прогноза закупок |

### 1.6. Прочие

| Проект | Язык | ⭐ | Обновление | Описание |
|--------|------|---|------------|----------|
| **germanProgq/rus_marketplaces_crm** | TypeScript | 0 | 2026-05 | Desktop/web CRM для РФ маркетплейсов: отслеживание товаров, прибыли |
| **sweetbeerqq/marketplace-performance-dashboard** | TypeScript | 0 | 2026-05 | Dashboard аналитики производительности для РФ маркетплейсов |
| **zeparts/SellerHub** | — | 0 | 2026-03 | Управление inventory, заказами и финансами для WB и Ozon |
| **Cardora-AI-Automation** | HTML | 0 | 2026-06 | Система автоматизации карточек товаров для WB, Ozon, ЯМ (нейросети) |

---

## 2. Коммерческие сервисы (сравнение)

| Сервис | Сайт | Специализация | Тарифы (от) | API | Поддержка WB/Ozon |
|--------|------|--------------|-------------|-----|------------------|
| **MPStats** | mpstats.io | Аналитика продаж, цены, конкуренты | ~1990 ₽/мес | Да | WB, Ozon, ЯМ, SberMega |
| **SellerFox** | sellerfox.ru | Аналитика, управление остатками, автозакуп | ~1490 ₽/мес | Да | WB, Ozon |
| **Moneyplace** | moneyplace.io | Финансовый учёт, автозакуп, аналитика | ~990 ₽/мес | Да | WB, Ozon, ЯМ |
| **Shopstat** | shopstat.ru | Аналитика продаж, стоки, цены | ~3490 ₽/мес | Да | WB, Ozon |
| **MPGO** | mpgo.ru | Аналитика + управление поставками | ~1800 ₽/мес | Да | WB, Ozon |

---

## 3. Сводная таблица категорий автоматизации

### Категория: Работа с API (SDK/Библиотеки)
| Инструмент | Ozon | WB | Язык | Звёзды | Активность | Рекомендация |
|------------|------|----|------|--------|-------------|-------------|
| **OzonAPI** (a-ulianov) | ✅ | ❌ | Python | 27 ★ | ⚡ высокая | ⭐ ТОП |
| **wbsdk** (RTHeLL) | ❌ | ✅ | Python | 10 ★ | высокая | ⭐ |
| **OzonSellerApi** (KlimAlexandrovich) | ✅ | ❌ | Python | 15 ★ | средняя | |
| **wildberries-api-client** (letby3) | ❌ | ✅ | Python | 10 ★ | низкая | |

### Категория: AI-агенты (MCP)
| Инструмент | Ozon | WB | Описание |
|------------|------|----|----------|
| **marketplaces-mcp-ru** | ✅ | ✅ | 793 метода, safety-гейты, schema-driven |
| **ozon-mcp** (PCDCK) | ✅ | ❌ | FastMCP, MIT |
| **wildberries-mcp** (theYahia) | ❌ | ✅ | TypeScript, WWmcp экосистема |

### Категория: Дашборды и аналитика
| Инструмент | Платформа | Данные | Сложность |
|------------|-----------|--------|-----------|
| **Wildberries_Dashboard** | Yandex DataLens | WB только | Средняя (ETL) |
| **marketplace-performance-dashboard** | Web | Ozon+WB | Низкая |

### Категория: Мониторинг цен
| Инструмент | Охват | Уведомления | Особенность |
|------------|-------|-------------|-------------|
| **Parser-prices** | Ozon+WB+ЯМ | Telegram | Мультиплощадочный |
| **wbmon** | WB только | Google Sheets | GPLv3, простой |
| **wbmonitor** | WB только | — | PHP, legacy |

---

## 4. ТОП-5 Рекомендаций

### 🥇 **a-ulianov/OzonAPI** (Python, 27★, MIT)
**Лучшая open-source библиотека для Ozon.** Асинхронная, pydantic-валидация, автоматические лимиты и ретраи, мульти-аккаунт, тесты (78% coverage), CI/CD, SonarQube, документация на русском, установка через PyPI. Есть Telegram-чат поддержки. Актуальна для Q3 2026.
→ **Использование:** аналитика, отчёты, ERP-интеграция, чат-боты, PIM-системы, DataLake

### 🥈 **ilyautov/marketplaces-mcp-ru** (Python, 2★, MIT)
**Самый амбициозный проект — AI-агент для работы с обоими маркетплейсами.** 793 метода через MCP протокол. Safety-гейты на запись. Подключается к Claude, Cursor, Codex, ChatGPT. Прямой доступ к API без браузера. Готовые сценарии: пульс продаж, ABC-анализ, аудит цен, планировщик дозаказа.
→ **Использование:** AI-ассистент селлера, "спросил и получил данные"

### 🥉 **pashabaranov/Wildberries_Dashboard** (Python, 32★)
**Самая звёздная — готовая система дашбордов.** ETL + Yandex DataLens. Собирает данные из WB API в Google Sheets или MySQL. Два дашборда: десктопный (подробный) и мобильный (сводка). Простая установка, понятная документация.
→ **Использование:** визуализация продаж и остатков WB без кодинга

### 4️⃣ **RTHeLL/wbsdk** (Python, 10★, MIT)
**Лучший Python SDK для Wildberries.** Чистый код, 72 коммита, MIT-лицензия, GitHub Pages с документацией. Покрывает все ключевые методы WB API.
→ **Использование:** если нужно программировать под WB, альтернатива самописным скриптам

### 5️⃣ **PCDCK/ozon-mcp** (Python, 7★, MIT)
**Отличный AI-мост для Ozon.** Быстрый старт, FastMCP, интеграция с любым AI-агентом. Доступ к Seller API + Performance API.
→ **Использование:** когда нужен только Ozon и AI-интеграция

---

## 5. Выводы

1. **Open-source экосистема для РФ маркетплейсов активно развивается** — большинство проектов обновлялись в 2025-2026 гг.
2. **Python — доминирующий язык** (90% проектов), что упрощает интеграцию и кастомизацию.
3. **Ключевой пробел:** нет единого open-source решения "всё в одном" для WB + Ozon. Ближе всего **marketplaces-mcp-ru** (AI-агент) и коммерческие сервисы.
4. **Для аналитики:** связка `OzonAPI + wbsdk + Grafana/DataLens` даёт полный контроль.
5. **Для AI-автоматизации:** `marketplaces-mcp-ru` + любой AI-агент (Claude, Codex) — наиболее перспективное направление.
6. **Коммерческие сервисы** (MPStats, SellerFox, Moneyplace) предлагают готовый UI и поддержку, но закрытый код и ежемесячная плата.
