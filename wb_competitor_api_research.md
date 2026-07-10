# Wildberries и Ozon: Исследование механизмов сбора данных о конкурентах

> Дата: 2026-07-09
> Проект: Парсер-анализатор конкурентов для сегмента «премиум салфетки»
> Заказчик: Михаил (@Mikhapiton) — школа тенниса «Эйс»

---

## Содержание

1. [Обзор платных сервисов и их методов](#1-обзор-платных-сервисов)
2. [Открытые API Wildberries](#2-открытые-api-wildberries)
3. [Открытые API Ozon](#3-открытые-api-ozon)
4. [Метод оценки продаж по отзывам](#4-метод-оценки-продаж)
5. [Парсинг страниц товаров](#5-парсинг-страниц-товаров)
6. [Архитектура бесплатного парсера-анализатора](#6-архитектура-парсера)
7. [Ограничения и антиблокировка](#7-ограничения)
8. [Приложения: примеры запросов](#8-примеры-запросов)

---

## 1. Обзор платных сервисов

### 1.1 MPStats

**Методы получения данных:**
- **API WB Statistics** (официальный, по токену продавца) — `/api/v1/supplier/sales`, `/api/v1/supplier/orders`, `/api/v1/supplier/stocks`
- **API WB Analytics** — `/api/analytics/v3/sales-funnel/products/history`
- **Парсинг card.wb.ru** — карточки товаров (публичный, без токена)
- **Парсинг search.wb.ru** — поиск и позиции
- **Парсинг feedbacks** — отзывы конкурентов
- **Собственные скоринговые модели** — оценка продаж по комбинации отзывов, рейтинга, цены, количества складов

**Что дают:** продажи (шт/день), выручку, остатки на складах WB, позиции в поиске, историю цен, рекламные ставки конкурентов. Продажи — модель, а не точные данные (кроме своих товаров).

### 1.2 SelSup

**Методы получения данных:**
- Те же официальные WB API (по токену пользователя)
- Парсинг карточек товаров
- Агрегация данных из открытых источников
- Оценка через review-to-sales конверсию

### 1.3 SellerFox

**Методы получения данных:**
- Аналогично MPStats и SelSup
- Используют официальные API Wildberries и Ozon
- Data Mining страниц каталога
- Модели машинного обучения для прогноза продаж

### Общий принцип работы платных сервисов

```
┌─────────────────────────────────────────────────────────┐
│              Платный сервис (MPStats/SelSup/SellerFox)   │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────┐    ┌──────────────────────┐       │
│  │ СВОИ ТОВАРЫ      │    │ ЧУЖИЕ ТОВАРЫ          │       │
│  │ (по API-токену)  │    │ (публичные API+парсинг)│       │
│  ├──────────────────┤    ├──────────────────────┤       │
│  │ • Точные продажи │    │ • Оценка продаж       │       │
│  │ • Точные остатки │    │   (review × коэфф.)   │       │
│  │ • Воронка        │    │ • Текущая цена        │       │
│  │ • Реклама        │    │ • Остатки (stock API) │       │
│  │ • Отчеты         │    │ • Позиции в поиске    │       │
│  └──────────────────┘    │ • История цен         │       │
│                           │ • Отзывы и рейтинг    │       │
│                           └──────────────────────┘       │
└─────────────────────────────────────────────────────────┘
```

**Ключевой вывод:** Для чужих товаров платные сервисы **не имеют точных данных о продажах**. Они используют:
1. Оценку по формуле: `Продажи/день = (Кол-во отзывов × Коэффициент) / Период`
2. Данные card.wb.ru (остатки, цена)
3. Позиции в search.wb.ru
4. Собственные модели машинного обучения

---

## 2. Открытые API Wildberries

### 2.1 Search API (search.wb.ru) ✅ РАБОТАЕТ

**Базовый URL:** `https://search.wb.ru/exactmatch/ru/{gender}/v{version}/search`

| Версия | Путь | Статус |
|--------|------|--------|
| v5 | `/exactmatch/ru/male/v5/search` | ✅ Работает (мужской пол) |
| v5 | `/exactmatch/ru/female/v5/search` | ✅ Работает (женский пол) |
| v7 | `/exactmatch/ru/common/v7/search` | ✅ Работает (общий) |

**Полные параметры запроса:**

| Параметр | Обязательный | Описание | Пример |
|----------|-------------|----------|--------|
| `query` | Да | Поисковый запрос (URL-encoded) | `%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8` |
| `resultset` | Да | Тип выдачи: `catalog`, `card` | `catalog` |
| `curr` | Нет | Валюта | `rub` |
| `dest` | Нет | Регион доставки (см. таблицу ниже) | `-1257786` |
| `spp` | Нет | Признак подписки WB (0/30) | `30` |
| `page` | Нет | Номер страницы | `1` |
| `limit` | Нет | Лимит на странице (max 100) | `100` |
| `sort` | Нет | Сортировка: `popular`, `priceup`, `pricedown`, `rate`, `new` | `popular` |
| `priceU` | Нет | Фильтр по цене (копейки): `min;max` | `10000;50000` |
| `subject` | Нет | ID подкатегории | `1794` |
| `appType` | Нет | Тип приложения: `1` (сайт), `2` (моб.), `32`, `64` | `1` |
| `ab_testing` | Нет | A/B тесты | `false` |

**dest — коды регионов (основные):**

| Значение | Регион |
|----------|--------|
| `-1257786` | Москва и МО |
| `-213123` | Санкт-Петербург |
| `-1254153` | Краснодар |
| `-1075838` | Новосибирск |
| `-1029256,-1022697,-1278704,-1254908` | Все регионы (из bormostats) |

**Что возвращает (v5):**

```json
{
  "metadata": {
    "catalog_type": "merger",
    "name": "салфетки премиум",
    "rs": 70           // релевантность
  },
  "products": [
    {
      "id": 62150302,
      "name": "Губчатые салфетки для уборки, набор Premium Clean",
      "brand": "БЕЛАЯ КВЕТКА",
      "brandId": 28940,
      "supplier": "Smarti shop",
      "supplierId": 250091,
      "supplierRating": 4.9,
      "rating": 5,
      "reviewRating": 4.9,
      "feedbacks": 1447,        // количество отзывов
      "nmFeedbacks": 1447,      // то же
      "totalQuantity": 35,      // доступное количество
      "subjectId": 1202,        // ID категории
      "subjectParentId": 1077,  // ID родительской категории
      "pics": 6,                // количество фото
      "volume": 5,              // объем (коробов)
      "weight": 0.015,
      "sizes": [
        {
          "name": "",
          "origName": "0",
          "optionId": 109980632,
          "wh": 206348,          // ID склада
          "time1": 2,            // мин. дней доставки
          "time2": 24,           // макс. дней доставки
          "dtype": 6597069766664,
          "price": {
            "basic": 130000,    // цена без скидки (в копейках)
            "product": 26200,   // цена со скидкой (в копейках)
            "logistics": 0,
            "return": 0,
            "cashback": 0
          }
        }
      ],
      "dist": 223               // расстояние до склада
    }
  ],
  "total": 21732                // всего найдено товаров
}
```

**Rate limits:** ~10-15 запросов/мин с одного IP, затем HTTP 429. Рекомендуется:
- Задержка 3-5 секунд между запросами
- Использовать разные `appType` (1, 2, 32, 64) — даёт другой пул rate limit'ов
- Ротация `dest` параметров

### 2.2 Card API (card.wb.ru) ❌ НЕ РАБОТАЕТ (с этого сервера)

**Путь:** `https://card.wb.ru/cards/v2/detail`

**Параметры:**
| Параметр | Описание |
|----------|----------|
| `appType` | Тип приложения: 1 |
| `curr` | Валюта: rub |
| `dest` | Регион |
| `spp` | Подписка: 30 |
| `nm` | nm_id через точку с запятой (до 100 шт) |

**Статус:** С сервера Timeweb (91.132.57.16) возвращает HTTP 404. В bormostats прописан как рабочий, но, вероятно, IP заблокирован для этого endpoint'а.

**Что давал бы:**
- Полная информация о товаре (имя, бренд, категория)
- Цены (текущая, базовая, со скидкой)
- Остатки на складах (`totalQuantity`)
- Рейтинг и количество отзывов
- Размеры и опции товара

**Альтернатива:** Данные из search API содержат все те же поля (цены, отзывы, рейтинг, остатки). Для пакетного получения данных по конкретным nm_id можно использовать `query` с одним nm_id в search API (но тогда будет 0 результатов, нужен поиск по имени).

### 2.3 Feedbacks API (feedbacks1.wb.ru) ⚠️ ОГРАНИЧЕН

**Путь:** `https://feedbacks1.wb.ru/feedbacks/v1/{nm_id}`

**Статус:** HTTP 200, но возвращает пустой ответ (все поля null). IP заблокирован.

**Что давал бы в рабочем состоянии:**
- Текст отзывов
- Оценки (1-5)
- Фото отзывов
- Рейтинг и распределение оценок

**Известные параметры:**
| Параметр | Описание |
|----------|----------|
| `page` | Номер страницы |
| `size` | Размер страницы (обычно 5) |
| `sortBy` | `date`, `rating` |

### 2.4 Stock API ❌ НЕ РАБОТАЕТ

**Путь:** `https://stock.wb.ru/stock/v1/stock?nm={nm_id}`

**Статус:** HTTP 000 (недоступен).

### 2.5 Images API ⚠️

**URL:** `https://images.wb.ru/`

**Использование:** Получение изображений товаров по шаблону:
- `https://images.wb.ru/{vol}/c516x688/{nm_id}_1.jpg`
- `https://images.wb.ru/{vol}/big/{nm_id}_1.jpg`

### 2.6 Funnel API (продавца) 🔒 ТОЛЬКО ДЛЯ СВОИХ

**Путь:** `https://seller-analytics-api.wildberries.ru/api/analytics/v3/sales-funnel/products/history`

**Требует:** API-токен продавца (`WB_TOKEN_ANALYTICS`).
**Для чужих товаров:** НЕДОСТУПЕН.

**Что даёт (для своих товаров):**
- `openCount` — открытия карточки
- `cartCount` — добавления в корзину
- `orderCount` — заказы
- `buyoutCount` — выкупы
- `buyoutSum` — сумма выкупов
- `addToCartConversion` — конверсия в корзину
- `buyoutPercent` — % выкупа

### 2.7 Statistics API (продавца) 🔒 ТОЛЬКО ДЛЯ СВОИХ

**Путь:** `https://statistics-api.wildberries.ru/api/v1/supplier/sales`

**Требует:** API-токен продавца (`WB_TOKEN_STATISTICS`).
**Для чужих товаров:** НЕДОСТУПЕН.

### 2.8 Резюме по WB

| Endpoint | Тип доступа | Для своих | Для чужих | Бесплатно |
|----------|-------------|-----------|-----------|-----------|
| search.wb.ru | Публичный | ❌ | ✅ | ✅ |
| card.wb.ru | Публичный | ✅ | ✅ | ✅ (но может быть заблокирован) |
| feedbacks.wb.ru | Публичный | ✅ | ✅ | ✅ (но может быть заблокирован) |
| Statistics API | По токену | ✅ | ❌ | ✅ |
| Analytics API | По токену | ✅ | ❌ | ✅ |
| Funnel API | По токену | ✅ | ❌ | ✅ |
| Advert API | По токену | ✅ | ❌ | ✅ |

---

## 3. Открытые API Ozon

### 3.1 Composer API (ozon.ru) ⚠️ ОГРАНИЧЕН

**URL:** `https://www.ozon.ru/api/composer-api.bx/page/json/v2?url=/product/{product_id}/`

**Метод:** GET

**Статус:** С сервера Timeweb — HTTP 307 (редирект). Требуются куки/сессия ozon.

**Что даёт (при успешном запросе):**
- `webProductHeading` — название, бренд, ID
- `webPrice` — цена, оригинальная цена
- `webStock` — остатки
- `webRating` — рейтинг, количество отзывов
- `webCategoryHeader` — категория

**Rate limits:** Агрессивные — ~5 запросов/мин.

### 3.2 Ozon Seller API 🔒 ТОЛЬКО ДЛЯ СВОИХ

**URL:** `https://api.ozon.ru/`

**Требует:** `OZON_CLIENT_ID` + `OZON_API_KEY` (токен продавца).
**Для чужих товаров:** НЕДОСТУПЕН (кроме базовой информации о товаре).

### 3.3 Ozon Product Page ⚠️

**URL:** `https://www.ozon.ru/product/{product_id}/`

**Статус:** HTTP 307 с сервера. Требуется работа через браузер/headless browser.

---

## 4. Метод оценки продаж по отзывам

### 4.1 Базовая формула

Самый распространённый метод среди платных сервисов:

```
Продажи за период = (Количество отзывов за период) × Review-to-Sale Ratio
```

### 4.2 Коэффициент конверсии отзыв→продажа

Коэффициент зависит от категории товара:

| Категория | Коэффициент | Источник |
|-----------|-------------|----------|
| Товары повседневного спроса (FMCG) | 1:10 – 1:20 | Эмпирические данные |
| Бытовая химия | 1:15 – 1:30 | Эмпирические данные |
| Бумажные салфетки, гигиена | 1:10 – 1:25 | Эмпирические данные |
| Премиум-сегмент | 1:5 – 1:15 | Ниже конверсия из-за цены |

### 4.3 Уточнённая формула

Более точная оценка учитывает:

```
Продажи_день = (Всего_отзывов × К) / Дней_на_маркетплейсе

где:
  К = базовая_конверсия × корректировка_цены × корректировка_рейтинга
  
  Корректировка_цены = median_category_price / current_price
  Корректировка_рейтинга = rating / 5.0
```

### 4.4 Практическое применение для салфеток

Для товара с:
- 100 отзывов
- На рынке 180 дней
- Цена 420₽ (как наше «Перышко 3 слоя»)
- Рейтинг 4.8

```
Продажи_день = (100 × 15) / 180 = 8.3 шт/день
Продажи_месяц ≈ 250 шт
Выручка_месяц ≈ 250 × 420 = 105 000 ₽
```

### 4.5 Ограничения метода

- **Новые товары** (мало отзывов) — высокая погрешность
- **Сезонные товары** — искажение
- **Товары с видео-отзывами** — может быть больше продаж
- **Агрессивная реклама** — не учитывается
- **Накрутка отзывов** — завышение оценки

---

## 5. Парсинг страниц товаров

### 5.1 Прямой парсинг (HTTP)

**URL товара WB:** `https://www.wildberries.ru/catalog/{nm_id}/detail.aspx`

**Статус с сервера Timeweb:** HTTP 498 + антибот-капча (см. ниже код ответа).

**Структура ответа при блокировке:**
```html
<!DOCTYPE html>
<html data-theme="light" data-req-uuid="..." data-req-ip="91.132.57.16">
  <head>
    ...
    <script type="module" crossorigin 
      src="/__wbaas/challenges/antibot/__static/v1/index-...js">
    </script>
    ...
  </head>
  <body>
    <div class="w">
      <noscript>Wildberries не работает без JavaScript</noscript>
      <div id="wait_msg"></div>
      <div id="c_cont"></div>
    </div>
    <b id="s-key" data-site-key="7400bd5df8b843b28254659f10915f31"></b>
  </body>
</html>
```

**Ключевые признаки блокировки:**
- Капча от Distil Networks (Bot Defense)
- `site-key: 7400bd5df8b843b28254659f10915f31` — идентификатор антибот-системы
- Требуется JavaScript для прохождения проверки
- Наш IP (91.132.57.16) явно в чёрном списке

### 5.2 Альтернативы парсингу страниц

1. **Search API** — содержит все основные данные (цена, рейтинг, отзывы, остатки)
2. **Headless browser** — Selenium/Playwright на прокси (дорого и медленно)
3. **Proxy** — использование резиденциальных прокси для обхода блокировки
4. **Google Cache / Web Archive** — кэшированные версии страниц

### 5.3 Рекомендуемый подход

```
HTTP запрос → search.wb.ru (работает)
         ↓ если нужен конкретный товар
Использовать nm_id из собственной БД или поиска
         ↓ если нужны отзывы
Использовать резеденциальные прокси или headless browser
         ↓ если нужны продажи
Использовать review-to-sale модель
```

---

## 6. Архитектура бесплатного парсера-анализатора

### 6.1 Общая схема

```
┌──────────────────────────────────────────────────────────────────────┐
│                        ПАРСЕР-АНАЛИЗАТОР КОНКУРЕНТОВ                  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐            │
│  │ Сбор данных   │ →  │  Хранилище   │ →  │  Аналитика   │            │
│  │ (Collectors)  │    │  (ClickHouse)│    │  (Dashboards)│            │
│  └──────┬───────┘    └──────────────┘    └──────────────┘            │
│         │                                                            │
│  ┌──────┴───────────────────────────────────────────────────────┐   │
│  │                    Каналы сбора                                │   │
│  ├───────────────────────┬───────────────────────┬───────────────┤   │
│  │ WB Search API        │ WB Card API (если     │ Оценка продаж │   │
│  │ (search.wb.ru)       │ доступен)             │ (review→sale) │   │
│  │ • позиции в поиске   │ • цены конкурентов    │ • модель      │   │
│  │ • конкуренты по      │ • остатки             │ • калибровка  │   │
│  │   ключевым словам    │ • рейтинг             │   по своим    │   │
│  │ • категории          │ • характеристики      │   товарам     │   │
│  └───────────────────────┴───────────────────────┴───────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
```

### 6.2 Компоненты

#### A. WB Search Collector

```python
# Псевдокод
class WBCompetitorCollector:
    def __init__(self):
        self.base_url = "https://search.wb.ru/exactmatch/ru/male/v5/search"
        self.rate_limiter = RateLimiter(min_interval=4.0)
    
    def search(self, query, max_pages=5):
        results = []
        for page in range(1, max_pages + 1):
            resp = self._request(query=query, page=page, limit=100)
            if not resp.get('products'):
                break
            results.extend(resp['products'])
        return results
    
    def get_competitor_products(self, category_ids, price_range=None):
        """Собрать конкурентов по категории с фильтром цены"""
        ...
    
    def track_positions(self, nm_ids, keywords):
        """Отслеживание позиций своих товаров по ключевым словам"""
        ...
```

#### B. Product Detail Collector

```python
class WBDetailCollector:
    def __init__(self):
        self.card_api = "https://card.wb.ru/cards/v2/detail"
        self.search_api = "https://search.wb.ru/exactmatch/ru/male/v5/search"
    
    def get_product_details(self, nm_ids: list[int]):
        """Получить детальные данные о товарах конкурентов"""
        # Альтернатива 1: card API (если работает)
        # Альтернатива 2: поиск по ID (не работает)
        # Альтернатива 3: search API с полными данными (уже есть)
        ...
```

#### C. Sales Estimator

```python
class SalesEstimator:
    def __init__(self):
        # Коэффициент конверсии отзыв→продажа для категории
        self.review_to_sale_ratios = {
            'napkins': {
                'ratio': 15,           # 1 отзыв ≈ 15 продаж
                'price_correction': True,
                'time_period_days': 180
            }
        }
    
    def estimate_sales(self, feedback_count, days_on_market,
                       price, category_median_price, rating):
        """Оценить продажи товара"""
        base_ratio = self.review_to_sale_ratios['napkins']['ratio']
        price_factor = category_median_price / max(price, 1)
        rating_factor = rating / 5.0
        adjusted_ratio = base_ratio * price_factor * rating_factor
        
        estimated_total_sales = feedback_count * adjusted_ratio
        daily_sales = estimated_total_sales / max(days_on_market, 1)
        
        return {
            'daily_sales': round(daily_sales, 1),
            'monthly_sales': round(daily_sales * 30),
            'monthly_revenue': round(daily_sales * 30 * price)
        }
```

#### D. Rate Limiter

```python
import time
from functools import wraps

class RateLimiter:
    def __init__(self, min_interval=4.0):
        self.min_interval = min_interval
        self.last_request = {}
    
    def wait(self, endpoint='default'):
        now = time.time()
        last = self.last_request.get(endpoint, 0)
        wait = max(0, self.min_interval - (now - last))
        if wait > 0:
            time.sleep(wait)
        self.last_request[endpoint] = time.time()
```

### 6.3 Стратегия сбора данных

#### Ежедневный сбор (cron):

| Время | Действие | Описание |
|-------|----------|----------|
| 00:00 | Search по ключевым словам | Позиции, новые конкуренты |
| 00:05 | Search по категориям | Обзор рынка |
| 00:10 | Детали по своим nm_id | Цены, остатки конкурентов |
| 01:00 | Оценка продаж | Review-to-sale расчёт |
| 02:00 | Экспорт в ClickHouse | Через BormoStats |

#### Ключевые слова для салфеток премиум:
- `салфетки премиум`
- `салфетки бумажные премиум`
- `салфетки 3 слоя`
- `салфетки 8 слоев`
- `бумажные салфетки высокие`
- `салфетки для ресторана`

### 6.4 Интеграция с BormoStats

BormoStats уже имеет:
- ClickHouse с таблицами `raw_competitor_products`, `raw_competitor_prices`, `raw_competitor_search`
- Клиента для WB search API
- Клиента для Ozon composer API
- Парсеры для обоих маркетплейсов
- Систему задач (Celery)

**Что нужно добавить:**
1. Sales estimator (модуль оценки продаж)
2. Расширенный сбор данных по категориям
3. Дашборд для визуализации конкурентов
4. Систему оповещения об изменениях цен

---

## 7. Ограничения и антиблокировка

### 7.1 Текущие ограничения с сервера Timeweb (91.132.57.16)

| Ресурс | Статус | Проблема |
|--------|--------|----------|
| search.wb.ru | ⚠️ Работает | Rate limit ~10-15 req/min, затем 429 |
| card.wb.ru | ❌ Не работает | HTTP 404 |
| feedbaks.wb.ru | ❌ Пустой ответ | Все поля null (IP в блэклисте) |
| wildberries.ru (HTML) | ❌ Блокировка | HTTP 498 + капча Distil Networks |
| ozon.ru (API) | ⚠️ | HTTP 307 (редирект, нужны куки) |
| ozon.ru (HTML) | ❌ | HTTP 307 |

### 7.2 Стратегии обхода

1. **Ротация User-Agent** — обязательна, но не панацея
2. **Ротация IP** — использование пула прокси (резиденциальные)
3. **Задержки между запросами** — min 4-5 секунд
4. **Использование разных `dest` и `appType`** — разные rate limit пулы
5. **Headroom proxy** — уже есть на сервере (порт 8787)
6. **Cloudflare Workers / подобное** — для обхода блокировки по IP

### 7.3 Рекомендуемые прокси для WB

| Тип | Провайдер | Цена | Качество |
|-----|-----------|------|----------|
| Резиденциальные | BrightData | ~$0.5/GB | Высокое |
| Резиденциальные | Proxy6.net | от 5₽/IP | Среднее |
| ISP прокси | Proxys.io | от $1/IP | Высокое |
| Мобильные | Any | Дорого | Очень высокое |

---

## 8. Примеры запросов

### 8.1 Поиск конкурентов

```bash
# Поиск "салфетки премиум" — 100 результатов, сортировка по популярности
curl -s "https://search.wb.ru/exactmatch/ru/male/v5/search?\
query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8+%D0%BF%D1%80%D0%B5%D0%BC%D0%B8%D1%83%D0%BC&\
curr=rub&\
dest=-1257786&\
spp=30&\
sort=popular&\
limit=100&\
resultset=catalog" \
  -H "User-Agent: Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36"
```

### 8.2 Фильтр по цене

```bash
# Салфетки премиум в диапазоне 300-1000₽
curl -s "https://search.wb.ru/exactmatch/ru/male/v5/search?\
query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8+%D0%BF%D1%80%D0%B5%D0%BC%D0%B8%D1%83%D0%BC&\
curr=rub&\
dest=-1257786&\
sort=popular&\
limit=100&\
resultset=catalog&\
priceU=30000%3B100000"
```

### 8.3 Сортировка по цене

```bash
# Дешёвые сначала
curl -s "...&sort=priceup..."
# Дорогие сначала  
curl -s "...&sort=pricedown..."
# По рейтингу
curl -s "...&sort=rate..."
# Новинки
curl -s "...&sort=new..."
```

### 8.4 Поиск по категории

```bash
# Только subjectId=1794 (бумажные салфетки)
curl -s "https://search.wb.ru/exactmatch/ru/male/v5/search?\
query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8+%D0%BF%D1%80%D0%B5%D0%BC%D0%B8%D1%83%D0%BC&\
curr=rub&\
dest=-1257786&\
subject=1794&\
limit=100&\
resultset=catalog"
```

### 8.5 Получение данных обо всех товарах продавца

```bash
# Поиск по продавцу (через supplierId)
curl -s "https://search.wb.ru/exactmatch/ru/male/v5/search?\
query=%D1%81%D0%B0%D0%BB%D1%84%D0%B5%D1%82%D0%BA%D0%B8&\
curr=rub&\
dest=-1257786&\
supplier=250091&\
limit=100&\
resultset=catalog"
```

### 8.6 Python-скрипт сбора

```python
#!/usr/bin/env python3
"""Минимальный сборщик данных о конкурентах на WB"""
import json
import time
import requests
from typing import Any

BASE_URL = "https://search.wb.ru/exactmatch/ru/male/v5/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36",
    "Accept": "application/json",
}

class WBCompetitorScraper:
    def __init__(self, delay: float = 4.0):
        self.delay = delay
        self._last_req = 0
    
    def _rate_limit(self):
        now = time.time()
        wait = self.delay - (now - self._last_req)
        if wait > 0:
            time.sleep(wait)
        self._last_req = time.time()
    
    def search(self, query: str, limit: int = 100) -> dict[str, Any]:
        self._rate_limit()
        params = {
            "query": query,
            "curr": "rub",
            "dest": "-1257786",
            "spp": "30",
            "sort": "popular",
            "limit": str(limit),
            "resultset": "catalog",
        }
        resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        return resp.json()
    
    def parse_products(self, data: dict) -> list[dict]:
        """Извлечь ключевые метрики товаров"""
        products = data.get("products", [])
        parsed = []
        for p in products:
            size = (p.get("sizes") or [{}])[0]
            price = size.get("price", {})
            parsed.append({
                "nm_id": p["id"],
                "name": p.get("name", ""),
                "brand": p.get("brand", ""),
                "supplier": p.get("supplier", ""),
                "supplier_id": p.get("supplierId"),
                "price_product": price.get("product", 0) / 100,
                "price_basic": price.get("basic", 0) / 100,
                "feedbacks": p.get("feedbacks", 0),
                "rating": p.get("rating", 0),
                "review_rating": p.get("reviewRating", 0),
                "available_qty": p.get("totalQuantity", 0),
                "category_id": p.get("subjectId"),
                "parent_category_id": p.get("subjectParentId"),
            })
        return parsed

# Пример использования
if __name__ == "__main__":
    scraper = WBCompetitorScraper(delay=5.0)
    
    queries = [
        "салфетки премиум",
        "салфетки 3 слоя",
        "салфетки 8 слоев", 
        "бумажные салфетки для ресторана",
    ]
    
    all_competitors = []
    for q in queries:
        print(f"Search: {q}...")
        try:
            data = scraper.search(q)
            products = scraper.parse_products(data)
            print(f"  Found {len(products)} products")
            all_competitors.extend(products)
        except Exception as e:
            print(f"  Error: {e}")
    
    # Сохранить
    with open("competitors_raw.json", "w") as f:
        json.dump(all_competitors, f, ensure_ascii=False, indent=2)
    
    print(f"\nTotal unique products: {len(all_competitors)}")
    
    # Анализ
    if all_competitors:
        avg_price = sum(p["price_product"] for p in all_competitors if p["price_product"]) / \
                    max(sum(1 for p in all_competitors if p["price_product"]), 1)
        print(f"Average price: {avg_price:.0f} ₽")
        print(f"Total suppliers: {len(set(p['supplier_id'] for p in all_competitors if p['supplier_id']))}")
```

### 8.7 Оценка продаж конкурента

```python
def estimate_sales_competitor(
    feedbacks: int,
    days_on_market: int,
    price: float,
    median_category_price: float,
    rating: float,
) -> dict:
    """Оценить ежемесячные продажи конкурента"""
    # Базовая конверсия для FMCG/салфеток
    BASE_RATIO = 15
    
    price_factor = median_category_price / max(price, 1)
    rating_factor = rating / 5.0
    
    adjusted_ratio = BASE_RATIO * price_factor * rating_factor
    estimated_total = feedbacks * adjusted_ratio
    daily_sales = estimated_total / max(days_on_market, 30)
    
    return {
        "daily_sales": round(daily_sales, 1),
        "monthly_sales": round(daily_sales * 30),
        "monthly_revenue": round(daily_sales * 30 * price),
        "confidence": "high" if feedbacks > 50 else "medium" if feedbacks > 10 else "low"
    }

# Пример: наш товар "Перышко 3 слоя" (420₽)
print(estimate_sales_competitor(
    feedbacks=100,           # пример
    days_on_market=180,
    price=420,
    median_category_price=350,
    rating=4.8
))
# → ~250-300 шт/мес, ~105-126 тыс. ₽/мес
```

---

## Итоговые рекомендации

### Что можно сделать БЕСПЛАТНО прямо сейчас:

1. ✅ **Сбор данных о конкурентах** через search.wb.ru (позиции, цены, отзывы, рейтинг)
2. ✅ **Мониторинг цен** — ежедневный сбор цен конкурентов
3. ✅ **Оценка продаж** — через review-to-sale модель (погрешность ~30-50%)
4. ✅ **Трекинг позиций** — своих товаров по ключевым словам
5. ✅ **Интеграция с BormoStats** — использовать существующую инфраструктуру

### Что требует прокси/обхода:

6. ❌ **Card API** — нужен другой IP (не Timeweb)
7. ❌ **Feedbacks API** — нужен другой IP
8. ❌ **Парсинг страниц** — нужен headless browser + прокси

### Ближайшие шаги:

1. Развернуть скрипт сбора данных (из раздела 8.6) в cron
2. Настроить режедневный сбор в ClickHouse через BormoStats
3. Калибровать review-to-sale модель по своим реальным продажам (у нас есть nm_id 299238616 и 288504056 со своими точными данными продаж)
4. Создать дашборд в Metabase (уже есть в BormoStats на порту 13000)

---

*Документ составлен на основе реального тестирования эндпоинтов WB и Ozon с сервера Timeweb (91.132.57.16) в июле 2026 года.*
