---
name: marketplace-api-reference
description: "Полный справочник API Wildberries и Ozon для интеграции с BormoStats. Endpoint'ы, авторизация, форматы запросов/ответов."
version: "1.7"
author: "Hermes"
category: "analytics"
---

# Marketplace API Reference — Справочник API

## Методология: как исследовать API

**⚠️ Критическое правило: НЕ угадывать endpoint'ы API.**
Пользователь явно указал: «не надо играть в угадайку. Возьми скаута, поставь ему задачу изучить документацию.»

**Правильный workflow при интеграции нового API:**

1. **Скаутинг (delegate_task):** Отправляй скаута с goal: «Изучить официальную документацию [площадка] API и вернуть ПОЛНЫЙ рабочий справочник endpoint'ов». В context укажи:
   - Какие конкретные endpoint'ы нужны
   - Где искать документацию (GitHub-репозитории, официальные docs, OpenAPI specs)
   - Формат ответа: method + URL + headers + request body + response body + rate limits
   - Запрет на догадки: «только из документации, ничего не домысливать»

2. **Источники документации (когда официальный сайт заблокирован/недоступен):**
   - **Wildberries:** GitHub `Slimpers/WB-API-parser-MD` (полный разбор OpenAPI в md), `DragonSigh/wildberries-api-docs`
   - **Ozon:** GitHub `DragonSigh/ozon-seller-api-docs`, `DragonSigh/ozon-performance-api-docs`
   - **Поиск:** `api.github.com/search/repositories?q=[platform]+api+docs`

3. **Верификация каждого endpoint'а:**
   - После получения документации — протестировать с реальным токеном
   - Проверить форматы полей (был кейс: `selectedPeriod` требует `start`, а не `begin`)
   - Проверить rate limits на практике

4. **Обновление кода:** После подтверждения — обновить endpoints.py, client.py, парсеры

### ⚠️ JWT Token Extraction from .env

JWT токены WB содержат спецсимволы (backtick `), которые ломают парсинг при записи Python-скриптов через `write_file`. **Не используй** raw-строки (r-строки) или regex с backtick для извлечения токена.

**❌ НЕПРАВИЛЬНО — сломается на backtick:**
```python
m = re.search(r'WB_STATISTICS_API_KEY=*** env)
```

**✅ ПРАВИЛЬНО — построчное чтение:**
```python
with open('.env') as f:
    lines = f.read().split('\n')
token = ''
for line in lines:
    if line.startswith('WB_STATISTICS_API_KEY'):
        eq = line.find('=')
        if eq >= 0:
            token = line[eq+1:].strip()
            break
```

**✅ ПРАВИЛЬНО — find + срез:**
```python
idx = content.find('WB_STATISTICS_API_KEY=*** idx < 0: break
start = idx + len('WB_STATISTICS_API_KEY=*** = content.find('\n', start)
token = content[start:end].strip() if end > start else content[start:].strip()
```

Проблема: backtick в составе JWT (например `eyJh...NiIs...`) при записи в Python-файл через write_file парсится как незакрытая строковая литература. Разделение на строки и поиск без raw/regex решает проблему.

## Wildberries API

### Базовые URL

| API | URL | Назначение |
|-----|-----|------------|
| Статистика | `https://statistics-api.wildberries.ru` | Продажи, заказы, старые остатки |
| Аналитика | `https://seller-analytics-api.wildberries.ru` | Воронка, остатки (новые) |
| Продвижение | `https://advert-api.wildberries.ru` | Рекламные кампании |
| Маркетплейс | `https://marketplace-api.wildberries.ru` | Поставки, склады, FBS-заказы |
| Контент (категории) | `https://content-api.wildberries.ru` | Список категорий (subjects) для создания карточек |
| Комиссии | `https://common-api.wildberries.ru` | Комиссии по категориям (FBO/FBS) |

### Авторизация

- **Формат:** `Authorization: Bearer <JWT>`
- **Один токен на всё:** да, если при создании токена в кабинете WB (Настройки → API) выбраны категории (Статистика, Аналитика, Продвижение)
- **Битовая маска JWT:** поле `s` в payload определяет доступ — бит 2 (аналитика), бит 5 (статистика), бит 6 (продвижение). См. `references/wb-jwt-bitmask.md` для полной расшифровки.
- **Срок жизни:** 180 дней

### 1. Статистика (продажи, заказы)

#### GET /api/v1/supplier/sales
- **Параметры:** `dateFrom` (обяз), `flag` (1 = по дням), `dateTo`, `key`
- **Ответ:** массив объектов. **КЛЮЧЕВЫЕ ПОЛЯ:**
  | Поле | Тип | Что содержит | Примечание |
  |------|-----|-------------|------------|
  | `paymentSaleAmount` | int | **ФАКТИЧЕСКОЕ КОЛИЧЕСТВО** проданных единиц в этой записи | ⚠️ **НЕ `quantity`!** Поле `quantity` ОТСУТСТВУЕТ в API |
  | `priceWithDisc` | float | Цена за **одну единицу** со скидкой | Использовать для `price_rub` |
  | `forPay` | float | **СУММАРНАЯ ВЫПЛАТА** продавцу за ВСЕ единицы в этой записи | Использовать для `payout_rub` |
  | `totalPrice` | int | Полная цена заказа (все единицы × цена) | Цена, которую заплатил покупатель ДО комиссии |
  | `finishedPrice` | int | Финальная цена для покупателя с учётом всех скидок | |
  | `srid` | string | Уникальный ID продажи | |
  | `nmId` | int | ID товара WB | |
  | `barcode` | string | Штрихкод | |
  | `supplierArticle` | string | Артикул продавца | |
  | `warehouseName` | string | Название склада WB | |
- **⚠️ ⚠️ КРИТИЧЕСКАЯ ОШИБКА 1 — quantity:** Поле `quantity` ОТСУТСТВУЕТ в API ответе. Фактическое количество продаж хранится в `paymentSaleAmount`. Парсер, берущий `item.get("quantity")`, всегда получит None → quantity падает на `1` (fallback). **Выручка занижается в 9.5 раз.**
- **⚠️ ⚠️ КРИТИЧЕСКАЯ ОШИБКА 2 — price_rub priority:** Поле `forPay` — это ВЫПЛАТА ЗА ВСЕ единицы (paymentSaleAmount), а не за штуку. Цена за единицу — `priceWithDisc`. Если парсер берёт `forPay` как price_rub — цена единицы искажается.
- **✅ Правильный парсинг (исправлено 2026-07-08):**
  ```python
  quantity = _safe_int(item.get("paymentSaleAmount") or item.get("quantity") or item.get("saleQty") or 1, 1)
  price_rub = _safe_float(item.get("priceWithDisc") or item.get("totalPrice") or item.get("forPay"))
  payout_rub = _safe_float(item.get("forPay")) or 0.0  # forPay — это ВЫПЛАТА за ВСЕ единицы; sum(payout_rub) корректна
  ```
- **Rate limit:** 1 запрос/мин (персональный), 1 запрос/2ч (базовый). После 429 ждать ≥60с.
- **Хранение:** 90 дней
- **Проверка корректности данных в ClickHouse:**
  ```sql
  -- Сравнить stored quantity vs real quantity из payload
  SELECT account_id, sum(quantity) as stored, 
         sum(JSONExtractInt(payload, 'paymentSaleAmount')) as real_qty,
         round(sum(price_rub * quantity)) as stored_revenue,
         round(sum(JSONExtractFloat(payload, 'priceWithDisc') * JSONExtractInt(payload, 'paymentSaleAmount'))) as real_revenue
  FROM raw_wb_sales WHERE toDate(event_ts) >= today() - 1
  GROUP BY account_id
  ```

#### GET /api/v1/supplier/orders
- **Параметры:** те же что у sales
- **Ответ:** массив с `nmId`, `totalPrice`, `quantity`, `isCancel`

### 2. Остатки на складах (ДВА API — разная полнота данных)

**⚠️ КРИТИЧЕСКОЕ ОТКРЫТИЕ:** Два API stocks дают РАЗНУЮ полноту данных. Нельзя слепо переходить на новый API — старый возвращает данные по ВСЕМ складам, новый — только по запрошенным nmId и по одному складу.

#### GET /api/v1/supplier/stocks?dateFrom= — ПОЛНЫЕ ОСТАТКИ ПО ВСЕМ СКЛАДАМ (РЕКОМЕНДУЕТСЯ)
- **Параметры:** dateFrom (обяз) — дата начала периода
- **Ответ:** массив объектов со складами, где есть товар продавца
- **Ключевые поля:**
  | Поле | Описание |
  |------|----------|
  | warehouseName | Название склада (Электросталь, Казань, Котовск...) |
  | supplierArticle | Артикул продавца (YR4RL8P03...) |
  | nmId | ID товара в WB |
  | quantity | Количество на складе |
  | inWayToClient | В пути к клиенту |
  | inWayFromClient | В пути от клиента (возврат) |
  | barcode | Штрихкод |
  | quantityFull | Полное кол-во (включая товары в обработке) |
- **ПРЕИМУЩЕСТВО:** Возвращает данные по ВСЕМ складам. Для WB Аймо — 14 складов, ~1081 шт суммарно.
- **Статус:** WB официально помечает как deprecated, но **НА 08.07.2026 ВСЁ ЕЩЁ РАБОТАЕТ и возвращает ПОЛНЫЕ данные**. Не переходить на новый API, пока старый действительно не отключат.
- **Rate limit:** **1 запрос/мин** (строгий! после 429 ждать 60+ секунд). Этот endpoint самый строгий по rate limit среди всех WB API — один запрос в минуту на весь токен, независимо от количества аккаунтов.
- **Аккаунты:** Если оба аккаунта (Аймо и ИП) используют один глобальный токен (`WB_TOKEN_STATISTICS`) — данные будут **идентичные** для обоих аккаунтов, т.к. API возвращает одни и те же продажи. Для раздельных данных нужны РАЗНЫЕ токены на каждый аккаунт.
- **Использование:** Для аналитики остатков по складам — **ЭТОТ endpoint самый полный и нужный**.

#### POST /api/analytics/v1/stocks-report/wb-warehouses — НОВЫЙ, НО ОГРАНИЧЕННЫЙ
- **Body:** {"nmIds": [111, 222], "chrtIds": [], "limit": 250000, "offset": 0}
- **Ответ:** {"data": {"items": [{"nmId", "chrtId", "warehouseId", "warehouseName", "regionName", "quantity", "inWayToClient", "inWayFromClient"}]}}
- **Rate limit:** 3 запроса/мин
- **НЕДОСТАТОК:** Требует nmIds. Возвращает данные только по запрошенным nmId. Фактически — 1 склад (СПБ Шушары), ~72 шт vs 1081 из старого API.
- **Важно:** Поле supplierArticle в payload содержит vendor code для маппинга nm_id → vendor_code.

**Вывод:** Для полной картины «сколько товара на каком складе» использовать старый API (GET /api/v1/supplier/stocks?dateFrom=). Новый — только если старый отключат.

### 3. Воронка продаж (funnel)

#### ✅ POST /api/analytics/v3/sales-funnel/products/history
- **Headers:** `Authorization: Bearer <token>`
- **Body:**
  ```json
  {
    "nmIds": [1234567, 7654321],
    "selectedPeriod": {"start": "2024-10-17", "end": "2024-10-23"},
    "aggregationLevel": "day"
  }
  ```
- **Важно:** поле внутри selectedPeriod — `start`, НЕ `begin`
- **Важно:** передавай `date` объекты, не `datetime`! `.isoformat()` datetime даёт `2026-07-04T00:00:00` → API вернёт 400
- **Ответ:** массив `[{product, history: [{date, openCount, cartCount, orderCount, orderSum, buyoutCount, buyoutSum, buyoutPercent, addToCartConversion}], currency}]`
- **Rate limit:** 3 запроса/мин
- **Максимум данных:** последняя неделя
- **Обновление:** 1 раз в час

### 4. Реклама (продвижение)

#### ✅ GET /adv/v1/promotion/count — список кампаний
- **Headers:** `Authorization: Bearer <token>`
- **Ответ:** `{"adverts": [{"type": N, "status": N, "count": N, "advert_list": [{"advertId": X}]}]}`
- **Rate limit:** 5 запросов/сек

#### ✅ GET /adv/v3/fullstats — статистика кампаний (РАБОТАЕТ, 200 OK)
- **Параметры query:** `ids` (через запятую, макс 50), `beginDate`, `endDate`
- **Ответ:** `null` если нет данных, или массив со статистикой (`advertId`, `atbs`, `clicks`, `cpc`, `cr`, `ctr`, `orders`, `revenue`, `spent`, `boosterStats`)
- **Максимальный период:** 31 день
- **Rate limit:** 3 запроса/мин
- **Auth:** тот же `Authorization: Bearer <token>` (статистика/продвижение)
- **Примечание:** Endpoint может вернуть `null` даже при 200 — это нормально, значит нет данных за период

#### ❌ POST /adv/v1/stats — НЕ РАБОТАЕТ (404)
- Документация описывает его, но на практике возвращает 404
- Использовать `GET /adv/v3/fullstats` вместо него

#### ❌ POST /adv/v1/stat/words, POST /adv/v1/normquery/stats — 404

### 5. Комиссии WB (Commission API)

#### ✅ GET https://common-api.wildberries.ru/api/v1/tariffs/commission — комиссии по категориям
- **Headers:** `Authorization: Bearer <token>` (тот же статистический токен)
- **Ответ:** `{"report": [{"subjectID", "subjectName", "parentID", "parentName", "kgvpMarketplace", "kgvpSupplier", "kgvpBooking", "kgvpPickup", "paidStorageKgvp", ...}]}`
- **Ключевые поля:**
  - `kgvpMarketplace` — комиссия при продаже со склада WB (FBO), %
  - `kgvpSupplier` — комиссия при продаже со своего склада (FBS), %
  - `paidStorageKgvp` — стоимость хранения на складе WB, %
- **Rate limit:** агрессивный — после ~3-5 запросов подряд возвращает **429 Too Many Requests**. Между запросами делать паузу ≥10-15 сек.
- **Объём данных:** ~7420 записей (все категории WB)
- **Формат:** `GET` запрос без тела

**Проверенные комиссии для сантехники BACHLI (2026-07-06):**

| Категория WB (subjectName) | FBO % | FBS % | Parent |
|---------------------------|:-----:|:-----:|--------|
| Смесители | **31%** | 25% | Сантехника |
| Системы и гарнитуры душевые | **31%** | 25% | Сантехника |
| Полотенцесушители | **31%** | 25% | Сантехника |
| Трапы для душа | **31%** | 25% | Сантехника |
| Сифоны | **31%** | 25% | Сантехника |
| Лейки для душа | **31%** | 25% | Сантехника |
| Шланги для душа | **31%** | 25% | Сантехника |
| Держатели и штанги для душа | **31%** | 25% | Сантехника |
| Полки для ванной | **31%** | 25% | Сантехника |
| Биде | **31%** | 25% | Сантехника |
| Унитазы | **31%** | 25% | Сантехника |
| Кабины душевые | **31%** | 25% | Сантехника |
| Раковины | **31%** | 25% | Сантехника |
| Насадки на кран | **31%** | 25% | Сантехника |
| Арматура сливная | **31%** | 25% | Сантехника |
| Крепления для смесителей | **31%** | 25% | Сантехника |
| Изливы для смесителей | **31%** | 25% | Сантехника |
| Картриджи для смесителей | **31%** | 25% | Сантехника |
| Диверторы | **31%** | 25% | Сантехника |
| Донные клапаны | **31%** | 25% | Сантехника |
| Краны шаровые | **31%** | 25% | Сантехника |
| Фильтры для душа | **31%** | 25% | Сантехника |
| Вентили для радиаторов | **31%** | 25% | Сантехника |
| Поручни для ванной комнаты | **31%** | 25% | Сантехника |
| Экраны под ванну | **31%** | 25% | Сантехника |
| Комплектующие к полотенцесушителям | **31%** | 25% | Сантехника |
| Переносные души-биде | **31%** | 25% | Сантехника |
| Ограждения душевые | **31%** | 25% | Сантехника |
| Поддоны для душа | **31%** | 25% | Сантехника |
| Сиденья для унитаза | **31%** | 25% | Сантехника |
| Мыльницы | **28%** | 25% | Хозяйственные товары |
| Ершики для унитаза | **33%** | 25% | Хозяйственные товары |
| Держатели для туалетной бумаги | **33%** | 25% | Хозяйственные товары |
| Стаканы для зубных щеток | **33%** | 25% | Хозяйственные товары |
| Дозаторы для ванной | **33%** | 25% | Хозяйственные товары |
| Карнизы для ванной | **33%** | 25% | Хозяйственные товары |
| Наборы аксессуаров для ванн | **33%** | 25% | Хозяйственные товары |
| Держатели для ванной | **33%** | 25% | Хозяйственные товары |
| Крючки настенные | **25%** | 25% | Хранение вещей |
| Вешалки настенные | **30%** | 25% | Мебель корпусная |
| Контейнеры для ванной комнаты | **30%** | 25% | Хранение вещей |
| Сифоны для воды | **25%** | 25% | Посуда и инвентарь |
| Полотенца банные | **33%** | 25% | Текстиль для дома |
| Гигиенические изделия | **31%** | 25% | Здоровье |

**Вывод для сантехники:** основная комиссия WB — **31% FBO**. Исключения: мыльницы (28%), крючки (25%), вешалки (30%), держатели/стаканы/ершики (33%).

#### ✅ POST https://content-api.wildberries.ru/content/v2/get/cards/list — карточки своих товаров (ПРАВИЛЬНЫЙ PATH!)
- **Метод:** POST
- **URL:** `https://content-api.wildberries.ru/content/v2/get/cards/list`
  - ⚠️ ВАЖНО: правильный путь — **`/content/v2/get/cards/list`**, НЕ `/api/v2/cards/list` (возвращает 404!)
  - ⚠️ ВАЖНО: правильный путь — **`/content/v2/get/cards/list`**, НЕ `/content/v2/cards/list` (возвращает 404!)
- **Headers:** `Authorization: Bearer <token>` (тот же токен статистики)
- **Body:**
  ```json
  {
    "settings": {"cursor": {"limit": 100}},
    "filter": {"textSearch": "артикул", "nmIDs": [123, 456]}
  }
  ```
- **Ответ:** `{"cards": [{"nmID", "imtID", "vendorCode", "brand", "title", "description", "subjectName", "characteristics", "dimensions", "sizes": [{"skus", "price": {"basic", "product"}}], "photos": [...], "video", "createdAt", "updatedAt"}]}`
- **Доступные фильтры:** `nmIDs` (массив), `vendorCodes` (массив артикулов), `textSearch` (поиск по тексту), `subjectID` (категория)
- **ОГРАНИЧЕНИЕ:** возвращает ТОЛЬКО свои карточки. Для конкурентов не работает.
- **Price info (`sizes[].price`) может быть `null`/`None`** — цены не всегда доступны через Content API.
- **Полезные применения:**
  - SEO-оптимизация: получить описание, title, характеристики → через LLM улучшить
  - Отслеживание изменений: сохранять снимки карточек в ClickHouse раз в день
  - Проверка заполненности: фото, видео, характеристики, размеры
- **Rate limit:** щадящий, >1000 карточек за запрос
- **Особенность auth:** Если токен статистики `WB_TOKEN_STATISTICS` не даёт доступа к Content API — попробовать `WB_STATISTICS_API_KEY` (созданный с флагом Контент в кабинете WB)

#### ✅ GET https://content-api.wildberries.ru/content/v2/object/all?limit=1000 — список категорий (subject'ов)
- **Headers:** `Authorization: Bearer <token>`
- **Ответ:** `{"data": [{"subjectID", "parentID", "subjectName", "parentName"}]}`
- **Rate limit:** щадящий, ~1000 записей в ответе
- **Использование:** получить subjectID для нового товара, найти parent-категорию, сопоставить с комиссией

### ⛔ Известные ограничения инфраструктуры

### Контейнер worker — read-only filesystem
Контейнер `bormostats-worker-1` имеет read-only rootfs (без volume mounts). Это означает:
- Нельзя изменить код внутри контейнера (endpoints.py, client.py, parsers.py, tasks/*.py)
- Нельзя обновить Celery beat schedule через `docker cp`
- Нельзя запустить `pip install` для новых библиотек

**Решение:** Использовать Hermes cron с `no_agent=true` и скриптом, который пишется в worker-контейнер через `pipe`:
```bash
cat script.py | ssh root@172.17.0.1 "docker exec -i bormostats-worker-1 python3"
```
Или напрямую писать данные в ClickHouse через SSH + clickhouse-client.

**Созданные скрипты (Hermes ~/.hermes/scripts/):**
| Скрипт | Назначение | Расписание | Режим |
|--------|-----------|:----------:|:------:|
| `wb_stocks_collector.py` | Сбор остатков WB (старый API) | Каждый час в :55 | no_agent |
| `wb_sales_fix.py` | Фикс quantity в продажах (paymentSaleAmount) | Каждые 15 мин (:07, :37) | no_agent |
| `wb_cards_collector.py` | Сбор карточек WB (Content API) | Ежедневно 6:00 | no_agent |
| `wb_card_analysis.py` | Анализ карточек (скоры, предложения) | Ежедневно 6:30 | no_agent |
| `ozon_collector.py` → `ozon_collector_v2.py` | Сбор Ozon: stocks_v2 (warehouses), analytics, products/barcodes, postings, finance | Каждые 30 мин (:15, :45) | no_agent |
| `ozon_stock_summary.py` | Еженедельная сводка Ozon по складам (вызывается LLM cron) | ПН 4:00 UTC | LLM script |

### Аккаунты WB — дублирование данных
Оба аккаунта (wb_aimo, wb_ip) используют один глобальный токен `WB_TOKEN_STATISTICS`. API возвращает одни и те же данные. В ClickHouse данные дублируются. При анализе учитывать это — либо брать среднее, либо использовать один аккаунт как основной.

Следующие публичные API WB блокируют запросы с серверных IP (Timeweb, Hetzner и др. хостинги).

| API | URL | Ошибка | Причина |
|-----|-----|:------:|---------|
| **Поиск товаров** | `search.wb.ru` | 429 / 403 | Cloudflare + rate limit по IP |
| **Карточки товаров** | `card.wb.ru` | 403 Forbidden (Angie) | WB защита, блокирует все серверные IP |
| **Сайт** | `www.wildberries.ru` | Cloudflare Challenge | Капча, не проходит автоматизация |
| **Подсказки** | `suggestions.wb.ru` | DNS не резолвится | Возможно, только для клиентских приложений |

**Это НЕ влияет на работу авторизованных API (statistics-api, marketplace-api, content-api, common-api, advert-api).** Они работают с токеном и имеют отдельные лимиты.

**Обход для сбора данных о конкурентах:**
1. **Авторизованные API** — Content API возвращает только СВОИ карточки, не чужие
2. **MPStats.ru** или Telegram-боты (@mpstats_bot, @wbguard_bot, @wildprice_bot) — бесплатный базовый функционал
3. **Браузер с резидентским прокси** (Browserbase Residential Proxy ~$20/мес) — единственный способ автоматизировать поиск через браузер
4. **Ручной сбор** — с домашнего/мобильного IP (не заблокирован) через обычный браузер

#### ✅ GET https://search.wb.ru/exactmatch/ru/male/v5/search — поиск товаров (публичный, без авторизации)

- **Обязательные параметры (изменение API с середины 2026):**
  - `resultset=catalog` — **обязательный!** Без него API возвращает ошибку 500 "поле resultset должно быть задано"
  - `query` — URL-encoded поисковый запрос
  - `dest=-1257786` — регион (Россия)
  - `sort=popular|rate|priceup|pricedown` — сортировка
  - `spp=30` — версия API
  - `limit=100` — макс элементов в выдаче
  - `curr=rub` — валюта
  - `appType=1` — тип приложения (1=сайт)
- **User-Agent:** обязателен. Работает с `Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36`
- **Rate limit:** ~10-15 запросов/мин, затем 429
- **Ответ:** `{total, products: [{id, brand, supplierId, name, sizes: [{price: {product}}], reviewRating, feedbacks, subjectId}], metadata}`
- **Ключевые поля:**
  - `total` — общее количество товаров на WB (показатель конкуренции!)
  - `products[].supplierId` — ID продавца
  - `products[].sizes[0].price.product // 100` — цена в рублях
  - `products[].reviewRating`, `products[].feedbacks` — рейтинг и отзывы

**Пример запроса:**
```python
import urllib.request, json, urllib.parse
q = urllib.parse.quote('смеситель для раковины')
url = f"https://search.wb.ru/exactmatch/ru/male/v5/search?ab_instants=1&curr=rub&dest=-1257786&query={q}&resultset=catalog&sort=popular&spp=30&limit=100"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36"})
with urllib.request.urlopen(req, timeout=10) as resp:
    data = json.loads(resp.read())
total = data.get('total', 0)
products = data.get('products', [])
sellers = set(p.get('supplierId', 0) for p in products if p.get('supplierId'))
prices = [p.get('sizes', [{}])[0].get('price', {}).get('product', 0)//100 for p in products if p.get('sizes')]
```

**⚠️ Ozon:** аналогичный публичный API блокируется (307/антибот). Для Ozon — браузер с резидентными прокси или MPStats/SellerFox.

### 7. Поставки (Supplies) — Marketplace API

Поставки на WB — это бронирование временного слота для отгрузки товаров на склад WB (FBO) или для отправки заказов FBS. Используется тот же токен статистики, если при его создании была выбрана категория «Маркетплейс».

#### ⚠️ POST /api/v3/supplies — СОЗДАНИЕ ПОСТАВКИ (осторожно!)
- **Метод:** POST с пустым телом создаёт новую поставку
- **Ответ:** `{"id": "WB-GI-253162860"}` — ID созданной поставки
- **⚠️ Важно:** Не вызывать случайно! POST с пустым телом создаёт реальную поставку в кабинете WB. Если заказов на доставку нет — поставка создаётся пустая.
- **🚫 Удалить поставку:** `DELETE /api/v3/supplies/{id}` — но вернёт **409 SupplyHasOrders**, если в поставку уже привязаны заказы. Через API удалить поставку с заказами нельзя — только через личный кабинет WB.
- **Формат ID поставки:** `WB-GI-` + число (например `WB-GI-253162860`)

#### ✅ GET /api/v3/supplies — список поставок
- **Параметры:** `limit` (макс 100, default 10), `next` (пагинация, 0 = сначала)
- **Ответ:** `{"supplies": [{...}]}`
- **Ключевые поля в объекте поставки:**
  | Поле | Тип | Описание |
  |------|-----|----------|
  | `id` | string | ID поставки (WB-GI-...) |
  | `name` | string | Название (задаётся при создании в кабинете) |
  | `createdAt` | ISO datetime | Дата создания |
  | `scanDt` | ISO datetime или null | Дата сканирования (закрыта) |
  | `closedAt` | ISO datetime или null | Дата закрытия |
  | `rejectDt` | ISO datetime или null | Дата отклонения |
  | `done` | bool | Завершена ли |
  | `recommendedWhId` | int | ID склада (0 = не назначен) |
  | `cargoType` | int | Тип груза |
- **Пагинация:** `GET /api/v3/supplies?limit=100&next=0` — получить все. Для следующей страницы передать ID последней поставки как `next`.
- **Фильтрация активных:** Проверять `!closedAt && !rejectDt` на клиенте (API не имеет фильтра по статусу)

#### ✅ GET /api/v3/supplies/{id} — детали поставки
- **Ответ:** полный объект поставки (те же поля, что в списке)

#### ✅ GET /api/v3/supplies/{id}/orders — заказы в поставке
- **⚠️ Endpoint существует, но может вернуть 404 для пустых/старых поставок**

#### ✅ GET /api/v3/supplies/{id}/barcodes — штрихкоды поставки
- **⚠️ Endpoint существует, но может вернуть 404 для пустых/старых поставок**

### 8. Склады (Warehouses)

#### ✅ GET /api/v3/warehouses — список складов
- **Ответ:** массив `[{name, officeId, id, cargoType, deliveryType, isDeleting, isProcessing}]`
- **Пример:** `{"name": "Уткина Заводь своими силами", "officeId": 10999, "id": 1204560, ...}`

### 9. FBS заказы (Orders v3 API)

#### ✅ GET /api/v3/orders — заказы, ожидающие подтверждения
- **Параметры:** `limit` (макс 100), `next` (пагинация), `status` (new|confirm|complete)
- **Ответ:** `{"orders": [...], "next": 0}`
- **⚠️ Важно:** Этот endpoint работает только если у токена есть доступ к **Маркетплейс API**. Статистический токен без scope "Маркетплейс" возвращает пустой список `{"orders": [], "next": 0}` при любом статусе.
- **Для проверки реальных заказов на сборку использовать:** `GET /api/v1/supplier/orders` (статистика) — но он показывает ВСЕ заказы (в т.ч. уже доставленные). Фильтр по `isCancel=false` не означает "ожидает сборки".
- **Различие между API:**

  | API | Что показывает | Когда использовать |
  |-----|---------------|-------------------|
  | `/api/v1/supplier/orders` | Все заказы за период (история) | Аналитика продаж |
  | `/api/v3/orders?status=new` | Только заказы, ждущие подтверждения | Операционный контроль FBS |

### 11. Ключевое различие: FBO vs FBS — разные сущности, не путать!

При работе с marketplace нужно чётко разделять ДВЕ РАЗНЫЕ операции:

**📦 FBO (Fulfillment by Operator) — пополнение склада маркетплейса**
- Товар хранится на складе Ozon/WB
- Мы везём товар на их склад → это называется **ПОСТАВКА (supply)**
- Маркетплейс сам отгружает покупателю
- API: `GET /api/v3/supplies` (WB), через личный кабинет (Ozon)
- Как отвечать пользователю: "пополнение склада", "поставка на склад"

**🚚 FBS (Fulfillment by Seller) — отгрузка со своего склада**
- Товар хранится на НАШЕМ складе
- Мы сами пакуем и отправляем покупателю
- Заказы приходят → мы собираем → отгружаем
- API: `GET /api/v3/orders?status=new` (WB), `POST /v3/posting/fbs/list` (Ozon)
- Как отвечать пользователю: "отгрузка покупателю", "заказы на сборку"

**⚠️ КРИТИЧЕСКАЯ ОШИБКА — НЕ ПУТАТЬ:**
Когда пользователь спрашивает "что нужно отгрузить/собрать" — сначала уточнить:
1. FBO: "посмотреть остатки на складах и запланировать пополнение?"
2. FBS: "посмотреть заказы на сборку со своего склада?"

**Для этого пользователя (Андрей Вишня):**
- "Поставка" = FBO пополнение склада маркетплейса
- "Отгрузка" = FBS отправка со своего склада
- На его проекте: все заказы идут через FBO. FBS не активно.
- Нужно анализировать остатки на складах → определять дефицит → формировать поставку (supply)

Stock API (`POST /api/analytics/v1/stocks-report/wb-warehouses`) возвращает payload каждого товара с полем `supplierArticle`, которое и есть артикул.

```python
# Извлечение vendor_code из payload raw_wb_stocks
import json
payload = json.loads(stock_record["payload"])
vendor_code = payload.get("supplierArticle", "")  # например "YR4RL8P03"
```

**Проверенный маппинг (актуально на 05.07.2026):**
| nm_id | vendor_code | Товар |
|-------|-------------|-------|
| 966861763 | YR4RL8P03 | Перышко по 3 (300 шт) |
| 288504056 | YR4RL8P08 | Перышко по 8 (800 шт) |

---

## Ozon Seller API

### Базовый URL
- **Seller API:** `https://api-seller.ozon.ru`
- **Performance API:** `https://api-performance.ozon.ru`

### Авторизация (Seller API)
- **Headers:** `Client-Id: <id>`, `Api-Key: <key>`, `Content-Type: application/json`
- **Ключи:** из кабинета Ozon → Настройки → API-ключи

### 1. Заказы (постинги)

#### POST /v3/posting/fbs/list (FBS)
- **Body:** `{dir, filter: {since, to}, limit: 1000, offset, with: {analytics_data, financial_data}}`
- **Ответ:** `{result: {postings: [...], has_next}}` — объект с полем `postings` (массив)
- **Пагинация:** через offset + limit
- **Примечание:** У этого пользователя FBS не активно (0 постингов)

#### POST /v2/posting/fbo/list (FBO — ОСНОВНОЙ)
- **Body:** `{dir, filter: {since, to}, limit: 100, ...}`
- **Ответ:** `{result: {postings: [...], has_next: bool}}` — объект с `postings` (массив), НЕ плоский массив!
- **Фактически:** при коллекции читать `data.get("result", {}).get("postings", [])`
- **Проверено 2026-07-08:** для ozon_aimo 52 FBO постинга за последние часы
- **Статусы FBO (мониторинг отгрузок):**

  | Статус | Описание |
  |--------|----------|
  | `awaiting_packaging` | Ожидает упаковки на складе Ozon |
  | `awaiting_deliver` | Ожидает передачи в доставку |
  | `delivering` | В процессе доставки покупателю |
  | `cancelled` | Отменён |
  | `delivered` | Доставлен |

- **Пример мониторинга за день:**
  ```python
  r = ozon_api("/v2/posting/fbo/list", {
      "dir": "ASC",
      "filter": {"since": "2026-07-08T00:00:00Z", "to": "2026-07-08T23:59:59Z"},
      "limit": 50, "offset": 0,
      "with": {"analytics_data": True}
  })
  for p in r.get("result", []):
      print(p.get("status"), p.get("posting_number"), 
            [pr.get("name","") for pr in p.get("products",[])])
  ```

### 2. Остатки (Stocks)

#### POST /v2/analytics/stock_on_warehouses (FBO — ОСНОВНОЙ)
- **Метод:** POST
- **Тело:** `{"limit": 1000, "warehouse_type": "ALL"}`
- **Ответ:** `{"result": {"rows": [{"free_to_sell_amount", "present_amount", "item_code", "sku", "warehouse_name", "reserved_amount", "promised_amount", "item_name"}]}}`
- **Ключевые поля:**
  | Поле API | Содержит | Примечание |
  |----------|----------|------------|
  | `sku` | ID товара Ozon | Маппится в `ozon_product_id` |
  | `item_code` | Артикул продавца (YR4RL8P03) | |
  | `warehouse_name` | Название склада Ozon | ХОРУГВИНО_РФЦ, КОЛЕДИНО_РФЦ... |
  | `free_to_sell_amount` | Доступно к продаже | Самый важный показатель |
  | `promised_amount` | Обещано поставщиком (в пути) | |
  | `present_amount` | Физически на складе | |
  | `reserved_amount` | Зарезервировано под заказы | |
- **Таблица в ClickHouse:** `raw_ozon_stocks_v2` (создана 08.07.2026)
- **Сбор:** каждые 30 мин через Hermes cron (ozon-collector-hourly)

### 3. Товары (product list)

#### ✅ POST /v3/product/list — список товаров (РАБОТАЕТ, 200 OK)
- **Метод:** POST
- **URL:** `https://api-seller.ozon.ru/v3/product/list`
- **Headers:** `Client-Id: <id>`, `Api-Key: <key>`, `Content-Type: application/json`
- **Body:**
  ```json
  {"filter": {"visibility": "ALL"}, "limit": 100}
  ```
- **Пагинация:** через `last_id` в ответе → `body["last_id"]` в следующем запросе
- **Ответ:** `{result: {items: [{product_id, offer_id, sku, name, archived, is_discounted, has_fbo_stocks, has_fbs_stocks}], last_id}}`
- **Rate limit:** неявный, ~1-2 запроса/сек

#### ❌ POST /v2/product/list — НЕ РАБОТАЕТ (404)
- Ошибочно указан как `/v2/` в некоторых источниках. Реальный endpoint — `/v3/`.

### 4. Финансы

#### ✅ POST /v3/finance/transaction/list
- **Body:** `{filter: {date: {from, to}}, page: 1, page_size: 1000}`
- **Ответ:** `{result: {operations: [{operation_id, operation_type, operation_date, amount, type, items, services}], page_count}}`
- **Rate limit:** 1 месяц макс за запрос, пагинация по page
- **Типы операций:** `orders` (доход), `services` (комиссия+логистика), `returns` (возвраты), `compensation`, `other`

### 5. Financial Data в постингах (ключевое открытие)

При запросе с `"with": {"financial_data": true}` ответ содержит блок `financial_data.products[]`:

**Структура financial_data.products:**
```json
{
  "commission_amount": -460.35,      // Комиссия Ozon (отрицательная = расход)
  "commission_percent": 55,          // Процент комиссии
  "payout": 228.78,                  // Выплата продавцу (цена - комиссия - скидки)
  "product_id": 1782628046,          // SKU товара (совпадает с products[].sku)
  "old_price": 837,                  // Исходная цена (без скидок)
  "price": 279,                      // Фактическая цена покупателя (со скидками)
  "total_discount_value": 558,       // Сумма скидок
  "total_discount_percent": 66.7,    // Процент скидки
  "actions": [],                     // Типы применённых акций
  "quantity": 1,
  "currency_code": "RUB"
}
```

**Важные соотношения полей:**
- `price` (в financial_data) = что реально заплатил покупатель (после всех скидок)
- `payout` = `price - |commission_amount|` = что получит продавец
- `old_price` (в financial_data) ≠ `price` (в верхнем products[]). `financial_data.price` уже учитывает скидки.
- `commission_amount` — это ТОЛЬКО комиссия Ozon. Логистика, хранение и прочие услуги учитываются отдельно в finance_ops.

**Для незавершённых заказов** (статус != 'delivered'):
- `commission_amount` = 0
- `payout` = 0
- Это корректно — выплата ещё не произведена

**Как НЕ надо парсить (было в старой версии):**
```python
# ❌ Брать payout из products[] — там его нет, будет fallback на price
"payout": _safe_float(product.get("payout") or product.get("price"))
# ❌ Использовать product_id из products[] — поле называется "sku"
product.get("product_id")  # → всегда None/0
```

**Как надо парсить (исправлено 2026-07-05):**
```python
# ✅ Брать product_id из products[] по полю "sku"
prod_id = _safe_int(product.get("sku"))  
# ✅ Строить payout_map из financial_data.products по product_id
fin_products = posting.get("financial_data", {}).get("products", [])
payout_map = {_safe_int(fp.get("product_id")): _safe_float(fp.get("payout")) 
              for fp in fin_products if fp.get("payout", 0) > 0}
# ✅ Использовать реальный payout для завершённых заказов
payout = payout_map.get(prod_id, 0) or _safe_float(product.get("price"))
```

### 5. Реклама (Performance API)

#### Ozon Performance API — ОТДЕЛЬНАЯ авторизация
- **Client ID/Secret:** **отдельные** от Seller API, создаются в Настройки → API-ключи → вкладка Performance API
- **Токен:** `POST /api/client/token` с `{client_id, client_secret, grant_type: "client_credentials"}` → получаем Bearer token (30 мин)

#### POST /api/client/statistics — асинхронный отчёт
- **Headers:** `Authorization: Bearer <token>`
- **Body:** `{campaigns: ["123"], dateFrom, dateTo, groupBy: "DATE"}`
- **Ответ:** `{UUID: "..."}` — UUID отчёта

#### GET /api/client/statistics/{UUID}
- **Ответ:** `{UUID, state: "OK"|"IN_PROGRESS", link: "https://...csv"}`

#### 🔄 POST /v1/advertising/statistics (упрощённый, синхронный)
- Используется Seller API ключи (Client-Id + Api-Key)
- Может не работать для всех типов кампаний

### 6. Аналитика продаж (Ozon Analytics API)

#### POST /v1/analytics/data — продажи по дням и SKU (добавлено 2026-07-08)
- **Метод:** POST
- **URL:** `https://api-seller.ozon.ru/v1/analytics/data`
- **Headers:** `Client-Id`, `Api-Key` (те же, что для seller API)
- **Тело:**
  ```json
  {
    "date_from": "2026-07-01",
    "date_to": "2026-07-08",
    "metrics": ["ordered_units", "revenue", "returns", "canceled_units", "adv_revenue", "adv_spent"],
    "dimension": ["day", "sku"],
    "limit": 1000
  }
  ```
- **Доступные метрики (metrics):**
  - `ordered_units` — заказано единиц
  - `revenue` — выручка
  - `returns` — возвраты (шт)
  - `canceled_units` — отмены (шт)
  - `adv_revenue` — выручка с рекламы
  - `adv_spent` — расходы на рекламу
- **Доступные измерения (dimension):** `day`, `sku`, `sku_and_model`, `category`, `brand`
- **Ответ:** `{"result": {"data": [{"dimensions": [{"id": "...", "name": "..."}], "metrics": [74, 72492]}], "totals": [...]}}`
  - `dimensions` — массив, каждый элемент соответствует измерению (первый = day, второй = sku)
  - `metrics` — массив чисел в том же порядке, что запрошенные метрики
  - Пример: `dimensions: [{"id": "2026-07-01", "name": ""}, {"id": "1884501479", "name": "Название товара"}]`, `metrics: [74, 72492]` = 74 единицы, 72492₽ выручки
- **Rate limit:** неявный, ~2-3 запроса/сек
- **Ограничения:** макс период — 1 год, возвращает агрегированные данные (не детальные транзакции)
- **Полезно для:** анализа продаж по дням без парсинга постингов

### 7. Себестоимость
- **Ozon НЕ предоставляет** закупочные цены через API
- Данные нужно загружать отдельно
- **Важно:** Чтобы привязать cost к Ozon товару, нужно сначала получить `product_id` через `POST /v3/product/list`, а затем использовать его в `dim_product_cost.product_id`. Без этого все Ozon товары имеют `product_id = 0` и одинаковую себестоимость.

### 7. Маппинг offer_id → product_id (для dim_product_cost)

Проверенный маппинг для Ozon (получен через `/v3/product/list` 05.07.2026):

**Ozon Аймо (ООО) — 9 товаров:**
| offer_id | product_id | sku |
|----------|-----------|-----|
| YR4RL8P08 | 1289329368 | 1782628040 |
| YR4RL8P03 | 1289329370 | 1782628046 |
| YR4RL8P16 | 1306158865 | 1796362891 |
| YNR4RL8P02 | 1420271795 | 1884497908 |
| YNR4RL8P08 | 1420276382 | 1884501479 |
| LDH4RCZ10R | 2765980025 | 2890313045 |
| XZH5RCZ12R| 2766008519 | 2890335108 |
| YR4RL8P01 | 3390983253 | 3358578238 |
| BOX/7+1 | 3525892810 | 3463431464 |

**Ozon ИП — 3 товара:**
| offer_id | product_id | sku |
|----------|-----------|-----|
| YR4RL8P03 | 4297558965 | 4073482812 |
| YR4RL8P01 | 4351090662 | 4114349434 |
| YR4RL8P08 | 4352621165 | 4115547944 |

---

## Ключевые rate limits

### Wildberries (персональный токен, acc=3)
| Endpoint | Лимит |
|----------|-------|
| GET /api/v1/supplier/sales | 1 запрос/мин |
| GET /api/v1/supplier/orders | 1 запрос/мин |
| GET /api/v1/supplier/stocks (old) | **1 запрос/мин** |
| POST /api/analytics/v1/stocks-report | 3 запроса/мин |
| POST /api/analytics/v3/sales-funnel/* | 3 запроса/мин |
| GET /adv/v3/fullstats | 3 запроса/мин |
| GET /api/v3/supplies | щадящий, ~10 запросов/мин |
| GET /api/v3/warehouses | щадящий, ~10 запросов/мин |

**⚠️ 429 handling:** При получении 429 ждать 20-60с перед повторной попыткой. После 3+ последовательных вызовов разных endpoint'ов без паузы — rate limit срабатывает глобально на весь токен. Между вызовами РАЗНЫХ endpoint'ов делать паузу ≥3с. Для stocks old API (1 req/min) — ждать минимум 60с между запросами.

### Ozon
| Endpoint | Лимит |
|----------|-------|
| postings (FBS/FBO) | ~1-2 запроса/сек (неявный) |
| finance | ~1-2 запроса/сек |
| v3/product/list | неявный |
| Performance API | не указан явно |

---

## Связанные файлы

- `references/wb-commission-rates-plumbing.md` — полная таблица комиссий WB для сантехники (2026-07-06)
- `references/wb-jwt-bitmask.md` — расшифровка битовой маски JWT токенов WB
- `references/product-cost-loading.md` — загрузка себестоимости товаров: Google Sheets / Excel → dim_product_cost → mrt_profit_daily
- `references/ozon-product-id-mapping.md` — маппинг offer_id → product_id Ozon
- `references/ozon-stock-interpretation.md` — интерпретация остатков Ozon: free_to_sell, promised_amount, признаки критического дефицита
- `references/ozon-api-bormostats-mapping.md` — полный маппинг полей Ozon API → колонки ClickHouse. Для каждого endpoint'а: какие поля API, куда маппятся, типовые ошибки парсинга, DDL недостающих таблиц
- `references/wb-api-bormostats-mapping.md` — маппинг WB API → ClickHouse таблицы BormoStats, выявленные пробелы
- `references/wb-stocks-warehouse-analysis.md` — анализ остатков WB по складам: методика, пример данных, интерпретация

## Проверенные статусы (текущие токены)

| Endpoint | Статус с токенами ИП/Аймо | Примечание |
|----------|---------------------------|------------|
| GET /api/v1/supplier/sales | ✅ Работает | |
| GET /api/v1/supplier/orders | ✅ Работает | |
| POST /api/analytics/v1/stocks-report | ✅ Работает | Замена устаревшему stocks; payload содержит supplierArticle |
| POST /api/analytics/v3/sales-funnel/products/history | ✅ Работает | С `start` в selectedPeriod; передавать `date()`, не `datetime()` |
| GET /adv/v1/promotion/count | ✅ Работает | Список кампаний |
| GET /adv/v3/fullstats | ✅ Работает (с 2026-07-05) | Статистика рекламы |
| GET /adv/v1/stats | ❌ 404 | Описан в документации, но не работает |
| GET common-api/v1/tariffs/commission | ✅ Работает (с 2026-07-06) | Комиссии по всем категориям, ~7420 записей |
| GET content-api/v2/object/all | ✅ Работает | Список 1000+ subject-категорий WB |
| GET /api/v3/supplies (Marketplace API) | ✅ Работает | Список поставок WB; параметры limit/next |
| GET /api/v3/supplies/{id} | ✅ Работает | Детали конкретной поставки |
| GET /api/v3/warehouses | ✅ Работает | Список складов WB |
| POST /api/v3/supplies | ⚠️ Создаёт поставку | Пустое тело → новая поставка; **не вызывать случайно** |
| DELETE /api/v3/supplies/{id} | ❌ 409 если есть заказы | Удалить поставку с заказами нельзя через API |
| Ozon /v1/supply/list | ❌ 404 | Ozon не имеет публичного API поставок |
| POST /v3/product/list (Ozon) | ✅ Работает | Получение product_id по offer_id; заменил `/v2/product/list` (404) |
