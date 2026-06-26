# Исследование open-source компонентов для marketplace-системы

## Контекст
- 2 аккаунта Ozon + 2 аккаунта Wildberries
- Свой склад с кладовщиком
- Нужна система: остатки → прогноз поставок → задание кладовщику (сборка, коробки, этикетки)
- Сейчас поставки формируются вручную через личный кабинет

---

## 1. ГОТОВЫЕ ПРОЕКТЫ, КОТОРЫЕ МОЖНО ВЗЯТЬ КАК ОСНОВУ

### 1.1 Sentry WMS ★★★★★ — РЕКОМЕНДУЕМАЯ ОСНОВА
- ⭐ 10 stars (НОВЫЙ, v1.30.0, очень активно развивается — 30 релизов за 3 месяца)
- **Ссылка:** https://github.com/hightower-systems/sentry-wms
- **Стек:** Python/Flask, React, React Native (Expo), PostgreSQL, Redis
- **Лицензия:** Apache 2.0
- **Что есть:**
  - ✅ **Picking** — волновой и batch-пикинг с оптимизацией маршрута, подтверждение сканированием
  - ✅ **Receiving** — приёмка по PO со сканированием
  - ✅ **Put-Away** — размещение с подсказкой ячейки
  - ✅ **Packing** — верификация при упаковке
  - ✅ **Shipping** — отслеживание, ввод трек-номеров
  - ✅ **Inventory** — учёт остатков, cycle counting, перемещения между складами
  - ✅ **Picking Tickets** — печать заданий на сборку с штрихкодами (Code 128)
  - ✅ **Packing Slips** — печать упаковочных листов с брендированием
  - ✅ **Mobile App** — React Native приложение для ТСД/сканера
  - ✅ **Connector Framework** — подключаемые интеграции с ERP/маркетплейсами (вебхуки, channel availability publishing)
  - ✅ **Admin Panel** — React веб-панель с дэшбордами
  - ✅ **Multi-warehouse** — поддержка нескольких складов
  - ✅ **Audit Log** — неизменяемый лог с SHA-256 chain
- **Чего нет (нужно дописать):**
  - ❌ Специфической интеграции с Ozon Seller API и Wildberries Seller API
  - ❌ Мультиаккаунтного дэшборда (несколько аккаунтов маркетплейсов)
  - ❌ Печати этикеток Ozon/WB (ZPL)
  - ❌ Прогноза поставок на основе остатков
  - ❌ Формирования заданий кладовщику со списком товаров для поставки

### 1.2 InvenTree (7175 ⭐) — Хранилище + API
- **Ссылка:** https://github.com/inventree/InvenTree
- **Стек:** Python/Django, DRF, PostgreSQL/MySQL
- **Лицензия:** MIT
- **Что есть:** Мощная система управления запасами, партии, серийные номера, BOM, закупки, продажи. Есть plugin system.
- **Чего нет:** WMS-функций (пикинг, размещение), мобильного приложения для склада, интеграции с РФ маркетплейсами
- **Когда подходит:** Как бэкенд для товаров если нужна сложная номенклатура, но для склада придётся дописывать многое

### 1.3 GreaterWMS (4301 ⭐)
- **Ссылка:** https://github.com/GreaterWMS/GreaterWMS
- **Стек:** Python/Django, Vue.js
- **Лицензия:** Apache 2.0
- **Описание:** Open-source WMS с фокусом на логистику и склад. Есть Docker, мобильное приложение.
- **Минус:** Китайский проект, документация на китайском, сложно адаптировать под РФ маркетплейсы

### 1.4 ModernWMS (1544 ⭐)
- **Ссылка:** https://github.com/fjykTec/ModernWMS
- **Стек:** Vue.js + .NET
- **Лицензия:** Apache 2.0
- **Описание:** Простая, но полная WMS-система. Есть приёмка, отгрузка, инвентаризация.
- **Минус:** Стек .NET (не Python), китайский проект

### 1.5 open-warehouse-system (102 ⭐)
- **Ссылка:** https://github.com/BarneyD66/open-warehouse-system
- **Стек:** TypeScript, Next.js
- **Лицензия:** MIT
- **Описание:** WMS для cross-border складов, fulfillment, 3PL. Новый проект (2026).
- **Интересно:** Есть биллинг, возвраты, fulfillment

### 1.6 warehauser (8 ⭐)
- **Ссылка:** https://github.com/warehauser/warehauser
- **Стек:** Python/Django, DRF
- **Лицензия:** Apache 2.0
- **Описание:** Лёгкая WMS на Django. Простая, но extensible.

---

## 2. БИБЛИОТЕКИ ДЛЯ РАБОТЫ С API МАРКЕТПЛЕЙСОВ

### 2.1 Ozon Seller API (Python)

**a-ulianov/OzonAPI** (27 ⭐) — **РЕКОМЕНДУЮ**
- https://github.com/a-ulianov/OzonAPI
- MIT, активно обновляется (июнь 2026)
- Асинхронная Python-библиотека для Ozon Seller API
- Полное покрытие: каталог, цены, остатки, заказы, FBS, RFBS, склады
- Есть автоматические ретраи, лимиты, Pydantic-схемы, документация
- **Топики:** fbs, stocks, warehouses, prices, catalog — всё что нужно

**mephistofox/python-ozon-api** (21 ⭐)
- https://github.com/mephistofox/python-ozon-api
- Асинхронная библиотека для Ozon API

### 2.2 Wildberries Seller API (Python)

**artanador/wb-api** (9 ⭐) — **РЕКОМЕНДУЮ**
- https://github.com/artanador/wb-api
- SDK для работы с API продавца Wildberries
- Актуальный (июнь 2026)

**biohazardhome/wb-ozon-api** (9 ⭐)
- https://github.com/biohazardhome/wb-ozon-api
- Laravel-пакет для Ozon + Wildberries (PHP)

### 2.3 Универсальные

**ilyautov/marketplaces-mcp-ru** (2 ⭐, НОВЫЙ — июнь 2026)
- https://github.com/ilyautov/marketplaces-mcp-ru
- MCP-сервер для Wildberries и Ozon: продажи, остатки, цены, финансы, отзывы
- Schema-driven, safety-гейт на запись
- 793 метода! Можно подключить ИИ-агентов (Claude, ChatGPT, Codex)
- **Потенциал:** можно использовать как готовый API-слой для AI-функций

**anpateu/Updating-Marketplaces** (4 ⭐)
- https://github.com/anpateu/Updating-Marketplaces
- PIM-система с интеграцией МойСклад, Ozon, Wildberries

---

## 3. ПЕЧАТЬ ЭТИКЕТОК И ШТРИХКОДОВ

### 3.1 Brother QL (термопринтеры этикеток)

**brother_ql** (692 ⭐)
- https://github.com/pklaus/brother_ql
- Python-драйвер для Brother QL (QL-500, QL-800, QL-1100 и др.)
- Формирование растровых изображений для печати

**brother_ql_web** (317 ⭐)
- https://github.com/pklaus/brother_ql_web
- Web-сервис для печати на Brother QL через браузер

### 3.2 Zebra / ZPL

**zebra_day** (17 ⭐)
- https://github.com/Daylily-Informatics/zebra_day
- Библиотека для Zebra принтеров (сетевые), управление шаблонами ZPL

---

## 4. ЧТО НУЖНО ДОПИСАТЬ САМИМ

### Модуль 1: Мультиаккаунтный коннектор к маркетплейсам
- На базе Sentry WMS Connector Framework (уже есть webhooks, channel publishing)
- Добавить интеграции:
  - **Ozon Connector** — через a-ulianov/OzonAPI — синхронизация заказов, остатков, поставок
  - **Wildberries Connector** — через artanador/wb-api — синхронизация заказов, остатков, поставок
- Каждый аккаунт = отдельный "channel" в Sentry WMS
- Маршрутизация: заказы из Ozon → заказ в Sentry, после отгрузки → статус отправлен

### Модуль 2: Прогноз поставок (Supply Planning)
- Отсутствует во всех проектах
- Логика: анализировать остатки (Sentry inventory) + продажи (из Ozon/WB API) → прогноз
- Формировать заказ поставки (PO) в Sentry
- UI: дэшборд "что нужно заказать поставщикам"

### Модуль 3: Задание кладовщику (Picking for FBS supply)
- Sentry уже умеет создавать pick batches из Sales Orders
- Нужно: создать Sales Order на основе сформированной поставки (Ozon FBS)
- Picking ticket = задание кладовщику: "собрать X единиц товара A, B, C"
- Упаковать в коробки → наклеить этикетки Ozon/WB

### Модуль 4: Печать этикеток Ozon/WB
- Сформировать ZPL/EPL для этикеток со штрихкодами Ozon/WB
- Использовать brother_ql или zebra_day
- Интегрировать в workflow Packing/Shopping в Sentry

### Модуль 5: Сводный дэшборд по всем аккаунтам
- Sentry Admin Panel уже есть — нужно расширить
- Показать:
  - Остатки по всем 4 аккаунтам (2 Ozon + 2 WB)
  - Заказы в обработке
  - Статус поставок
  - Прогноз

---

## 5. РЕКОМЕНДУЕМАЯ АРХИТЕКТУРА

```
┌─────────────────────────────────────────────────────┐
│              SENTRY WMS (Core)                       │
│  Flask API + PostgreSQL + React Admin + Mobile App  │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │  Connector Framework (уже есть!)             │   │
│  │  → Webhooks / HTTP sinks / Channel publishing│   │
│  └──────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         ▼             ▼             ▼
  ┌──────────┐  ┌──────────┐  ┌──────────┐
  │ Ozon API │  │ Ozon API │  │  WB API  │  ← Библиотеки
  │ Аккаунт1 │  │ Аккаунт2 │  │ Аккаунт1 │
  └──────────┘  └──────────┘  └──────────┘
                              ┌──────────┐
                              │  WB API  │
                              │ Аккаунт2 │
                              └──────────┘

         ┌───────────────────────────────┐
         │   Доп. модули (написать)      │
         │ 1. Multi-account dashboard    │
         │ 2. Supply forecast            │
         │ 3. FBS picking task generator │
         │ 4. Label printing (Ozon/WB)   │
         └───────────────────────────────┘
```

---

## 6. ИТОГ: СТРАТЕГИЯ РЕАЛИЗАЦИИ

### Вариант A (РЕКОМЕНДУЕТСЯ): Sentry WMS + доработки
**Затраты:** ~2-3 месяца разработки
**Стек:** Python/Flask (как Sentry), React (админка)
**Плюсы:**
- Sentry уже имеет 90% нужной WMS-функциональности
- Есть мобильное приложение для сканера
- Connector framework легко расширить под Ozon/WB
- Активное сообщество, частая публикация релизов
**Что дописать:**
1. Ozon Connector (~2 недели)
2. Wildberries Connector (~1 неделя)
3. Supply Planning модуль (~2 недели)
4. Label printing для Ozon/WB (~1 неделя)
5. Multi-account dashboard (~1-2 недели)

### Вариант B: InvenTree + надстройка WMS
**Затраты:** ~4-6 месяцев
**Плюсы:** Очень зрелая кодовая база, много интеграций, плагины
**Минусы:** Нет picking/packing/shipping из коробки, нет мобильного приложения

### Вариант C: С нуля на Django/Python
**Затраты:** ~6-12 месяцев
**Плюсы:** Полный контроль
**Минусы:** Долго, дорого, нет готовых компонентов

---

## 7. ПРОВЕРЕННЫЕ РЕПОЗИТОРИИ (ссылки)

| Проект | Stars | Ссылка |
|--------|-------|--------|
| **Sentry WMS** | 10 | https://github.com/hightower-systems/sentry-wms |
| InvenTree | 7175 | https://github.com/inventree/InvenTree |
| GreaterWMS | 4301 | https://github.com/GreaterWMS/GreaterWMS |
| ModernWMS | 1544 | https://github.com/fjykTec/ModernWMS |
| open-warehouse-system | 102 | https://github.com/BarneyD66/open-warehouse-system |
| warehauser | 8 | https://github.com/warehauser/warehauser |
| **OzonAPI (Python)** | 27 | https://github.com/a-ulianov/OzonAPI |
| python-ozon-api | 21 | https://github.com/mephistofox/python-ozon-api |
| **wb-api (Python)** | 9 | https://github.com/artanador/wb-api |
| marketplaces-mcp-ru | 2 | https://github.com/ilyautov/marketplaces-mcp-ru |
| **brother_ql** | 692 | https://github.com/pklaus/brother_ql |
| brother_ql_web | 317 | https://github.com/pklaus/brother_ql_web |
| zebra_day (ZPL) | 17 | https://github.com/Daylily-Informatics/zebra_day |
