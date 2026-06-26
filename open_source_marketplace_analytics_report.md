# Отчёт: Open-Source продукты для аналитики маркетплейсов

## 1. 🏆 Главная находка: BormoStats

**Репозиторий:** https://github.com/Bormotoon/BormoStats
**Лицензия:** MIT
**Звёзды:** новый проект (0 звёзд пока), но 128 коммитов
**Обновлён:** 15 часов назад (активная разработка)

**Стек:** Python 3.14 + FastAPI + React 19 + ClickHouse + Celery + Redis + Docker
**Язык:** Русский (полностью) + Английский

### Возможности (полный аналог MPStats/SellerFox):
- ✅ **Автосбор данных** из API Wildberries и Ozon (инкрементальный)
- ✅ **Трёхуровневое хранилище** ClickHouse (raw → staging → marts)
- ✅ **Веб-интерфейс** React 19 SPA с дашбордами
- ✅ **BI дашборды** через встроенный Metabase
- ✅ **Мультиаккаунтность** — несколько магазинов WB/Ozon
- ✅ **Аналитика продаж** — выручка, количество, возвраты, выплаты
- ✅ **Аналитика остатков** — уровни, предупреждения, распределение по складам
- ✅ **Воронка конверсии** — просмотры → корзина → заказы
- ✅ **Аналитика рекламы** — ACOS, ROMI, расходы/выручка
- ✅ **30-дневные KPI** с группировкой по маркетплейсу/аккаунту
- ✅ **P&L** — полный отчёт о прибылях и убытках
- ✅ **ABC/XYZ анализ** ассортимента
- ✅ **Биддер** — автоуправление ставками WB/Ozon
- ✅ **Репрайсер** — динамическое ценообразование
- ✅ **PIM** — обогащение карточек товаров (бренды, категории, SEO, AI-описания)
- ✅ **Telegram-уведомления** — YAML-правила автоматизации
- ✅ **Actionable Insights** — ежедневное сканирование аномалий
- ✅ **Webhooks** — интеграция с 1С/МойСклад
- ✅ **Управление поставками** — загрузка остатков в WB/Ozon
- ✅ **Docker Compose** — развёртывание в 1 команду
- ✅ **Prometheus + Grafana** — мониторинг
- ❌ **Нет** сбора данных конкурентов (осознанное ограничение)

### Оценка зрелости:
- **5 фаз разработки пройдены** — от сбора данных до Telegram-дайджеста
- CI/CD (GitHub Actions), юнит-тесты (54), линтинг (Ruff, MyPy strict)
- Документация: architecture, disaster recovery, credential rotation, runbooks
- Безопасность: non-root контейнеры, pip-audit, Grype, SBOM

**Вердикт:** **Полноценный self-hosted аналог MPStats/SellerFox** под WB и Ozon. Самый близкий к коммерческим продуктам open-source проект.

---

## 2. Open-source BI как база для дашбордов

### Metabase (⭐42k+)
- https://github.com/metabase/metabase
- Простой в настройке, SQL-запросы, встроенные дашборды
- **BormoStats уже включает Metabase** как BI-слой
- Можно подключить к любым данным (PostgreSQL, ClickHouse, MySQL)

### Apache Superset (⭐65k+)
- https://github.com/apache/superset
- Более мощный, чем Metabase, но сложнее
- Подходит, если нужно строить дашборды поверх собственного DWH
- **Не имеет готовых коннекторов к WB/Ozon**

### Grafana (⭐67k+)
- https://github.com/grafana/grafana
- Отличен для мониторинга, но не для бизнес-аналитики
- Используется в BormoStats как дополнительный слой

### Redash (⭐27k+)
- https://github.com/getredash/redash
- Проще Superset, популярен, но меньше фич

**Вердикт:** **Metabase — лучший выбор** как BI-слой. BormoStats уже интегрирует его. Если строить систему с нуля — Superset мощнее, но сложнее.

---

## 3. Open-source ERP с модулями маркетплейсов

### Odoo (⭐52k)
- https://github.com/odoo/odoo
- **Единственный найденный модуль под РФ:**
  - **Ozon Store Management** от ECOSIRE — $499 (не бесплатный)
    - FBS + FBO, EAEU customs (TN VED), Честный ЗНАК, НДС
    - Только для Ozon. Wildberries модуля нет
  - **Бесплатных модулей** для WB/Ozon на Odoo Apps Store **нет**
- **OCA (Odoo Community Association):** есть общие marketplace connector модули, но не для РФ

### ERPNext / Frappe (⭐36k)
- https://github.com/frappe/erpnext
- **Готовых модулей для WB/Ozon нет**
- Есть Trendyol-ERPNext интеграция (Турция) — ⭐0
- Можно разработать кастомный модуль на Frappe Framework

**Вердикт:** Odoo и ERPNext **не дают готового решения** для аналитики РФ маркетплейсов. Их можно использовать как базу для кастомной разработки, но это потребует значительных усилий.

---

## 4. Open-source eCommerce (не то, что нужно)

Эти системы **не являются** аналитикой маркетплейсов, а предназначены для создания собственного интернет-магазина:

| Проект | ⭐ | Описание |
|--------|---|----------|
| Medusa.js | 34k | Headless commerce platform |
| Saleor | 23k | GraphQL-native commerce |
| Bagisto | 27k | Laravel eCommerce |
| Magento 2 | 12k | Adobe Commerce (тяжёлый) |
| Sylius | 8.5k | Symfony eCommerce |
| EverShop | 10k | React eCommerce |
| VueStorefront | 11k | Frontend as a Service |

**Не подходят** для задачи — они для создания магазина, а не для аналитики продаж на существующих маркетплейсах.

---

## 5. Западные multi-channel management системы

Все коммерческие (SaaS), **open-source аналогов нет:**

| Система | Тип | Цена |
|---------|-----|------|
| **ChannelEngine** | Multi-channel management | от €500/мес |
| **Octopus AI** | Marketplace analytics | коммерческая |
| **Linnworks** | Multi-channel ops | от $500/мес |
| **Skubana** | Multi-channel ops | коммерческая |
| **TradeGecko** (ныне QB Commerce) | Inventory management | коммерческая |
| **Katana** | Manufacturing + sales | коммерческая |

**Все закрытые**, без open-source аналогов для управления мультиканальными продажами на маркетплейсах.

---

## 6. Open-source API библиотеки (строительные блоки)

Если решать задачу через кастомную разработку:

### Wildberries:
| Библиотека | Язык | ⭐ | GitHub |
|-----------|------|---|--------|
| wb-private-api | JS | 111 | glmn/wb-private-api |
| wildberries-rest-api | Python/Django | 67 | matacoder/wildberries-rest-api |
| WBSeller | PHP | 50 | Dakword/WBSeller |

### Ozon:
| Библиотека | Язык | ⭐ | GitHub |
|-----------|------|---|--------|
| ozon-seller | PHP | 119 | gam6itko/ozon-seller |
| ozon-api-client | Go | 49 | diPhantxm/ozon-api-client |
| OzonAPI | Python | 27 | a-ulianov/OzonAPI |

---

## 7. Прочие найденные проекты

### data_for_wb_ozon
- https://github.com/b0gdaan/data_for_wb_ozon
- FastAPI + PostgreSQL + React
- **5 коммитов**, портфолио-проект, не зрелый
- Не рекомендуется для использования

### BormoStats browser_extension
- В составе BormoStats — браузерное расширение
- SERP позиции и отслеживание цен конкурентов

---

## 8. Итоговые рекомендации

### 🥇 **BormoStats** — единственный готовый open-source продукт уровня MPStats/SellerFox
- ✅ Полная аналитика для WB и Ozon
- ✅ Self-hosted (все данные на вашем сервере)
- ✅ Docker Compose — 1 команда для запуска
- ✅ Активная разработка (128 коммитов, обновления каждый день)
- ✅ Русский интерфейс и документация
- ✅ Мультиаккаунтность
- ✅ Биддер, репрайсер, P&L, ABC/XYZ, PIM

### 🥈 **Metabase + ClickHouse + кастомные сборщики**
- Если BormoStats не подходит по архитектуре
- Metabase как BI, ClickHouse как DWH
- Сборщики данных придётся писать самому (используя API библиотеки выше)

### 🥉 **Odoo + Ozon Store Management ($499)**
- Если нужна полноценная ERP, а не только аналитика
- Только Ozon (Wildberries не поддерживается)
- Платная лицензия модуля

### ❌ **ERPNext / Medusa / Saleor / Magento** — не подходят
- Не имеют готовых интеграций с РФ маркетплейсами
- Требуют кастомной разработки с нуля
