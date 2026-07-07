---
name: marketplace-api-reference
description: "Полный справочник API Wildberries и Ozon для интеграции с BormoStats. Endpoint'ы, авторизация, форматы запросов/ответов."
version: "1.3"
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
- **Ответ:** массив объектов с `nmId`, `totalPrice`, `forPay`, `quantity`, `srid`, `barcode`
- **⚠️ Критическое поле — payout:** В ответе есть поле `forPay` (реальная выплата продавцу, УЖЕ в рублях). Поле `ppvzForPay` (из старой документации) **ОТСУТСТВУЕТ** в реальном ответе API.
  - ❌ **НЕПРАВИЛЬНО:** `payout_rub = item.get("ppvzForPay") / 100` → всегда 0
  - ✅ **ПРАВИЛЬНО:** `payout_rub = item.get("forPay")` → корректная выплата в рублях
  - `price_rub` должен браться из `priceWithDisc` (цена продажи), а `payout_rub` из `forPay` (выплата)
- **Rate limit:** 1 запрос/мин (персональный), 1 запрос/2ч (базовый)
- **Хранение:** 90 дней

#### GET /api/v1/supplier/orders
- **Параметры:** те же что у sales
- **Ответ:** массив с `nmId`, `totalPrice`, `quantity`, `isCancel`

### 2. Остатки на складах (DEPRECATED → новый)

#### ❌ GET /api/v1/supplier/stocks — DEPRECATED (удаляется 23 июня 2026)
#### ✅ POST /api/analytics/v1/stocks-report/wb-warehouses — ЗАМЕНА
- **Headers:** `Authorization: Bearer <token>`
- **Body:** `{"nmIds": [111, 222], "chrtIds": [], "limit": 250000, "offset": 0}`
- **Ответ:** `{"data": {"items": [{"nmId", "chrtId", "warehouseId", "warehouseName", "regionName", "quantity", "inWayToClient", "inWayFromClient"}]}}`
- **Rate limit:** 3 запроса/мин
- **Требует nmIds — получить их из stocks/sales**
- **Важно:** Поле `supplierArticle` в payload stock-ответа содержит vendor code (артикул). Используется для маппинга nm_id → vendor_code в dim_product_cost.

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

#### ✅ GET https://content-api.wildberries.ru/content/v2/object/all?limit=1000 — список категорий (subject'ов)
- **Headers:** `Authorization: Bearer <token>`
- **Ответ:** `{"data": [{"subjectID", "parentID", "subjectName", "parentName"}]}`
- **Rate limit:** щадящий, ~1000 записей в ответе
- **Использование:** получить subjectID для нового товара, найти parent-категорию, сопоставить с комиссией

### 6. Публичный поисковый API WB (Competitor Research — без токена)

#### ✅ GET https://search.wb.ru/exactmatch/ru/male/v5/search — поиск товаров (публичный, без авторизации)

- **Параметры:**
  - `query` — URL-encoded поисковый запрос
  - `dest=-1257786` — регион (Россия, обязательный)
  - `resultset=catalog` — формат выдачи
  - `sort=popular|rate|priceup|pricedown` — сортировка
  - `spp=30` — версия API
  - `limit=100` — макс элементов в выдаче
  - `curr=rub` — валюта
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

### 7. Маппинг nm_id → vendor_code (артикул) для себестоимости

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

#### POST /v3/posting/fbs/list
- **Body:** `{dir, filter: {since, to}, limit: 1000, offset, with: {analytics_data, financial_data}}`
- **Ответ:** `{result: {postings: [...], has_next}}`
- **Пагинация:** через offset + limit

#### POST /v2/posting/fbo/list
- Аналогично FBS, но без `with`

### 2. Остатки

#### POST /v4/product/info/stocks (FBS/rFBS)
- **Body:** `{cursor: "", filter: {visibility: "ALL"}, limit: 100}`
- **Ответ:** `{items: [{offer_id, product_id, stocks: [{present, reserved}]}]}`

#### POST /v2/analytics/stock_on_warehouses (FBO)
- **Body:** `{limit: 1000, offset: 0, warehouse_type: "ALL"}`
- **Ответ:** `{result: {rows: [{free_to_sell_amount, item_code, sku, warehouse_name, reserved_amount}]}}`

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

### 6. Себестоимость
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
| POST /api/analytics/v1/stocks-report | 3 запроса/мин |
| POST /api/analytics/v3/sales-funnel/* | 3 запроса/мин |
| GET /adv/v3/fullstats | 3 запроса/мин |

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
| POST /v3/product/list (Ozon) | ✅ Работает | Получение product_id по offer_id; заменил `/v2/product/list` (404) |
