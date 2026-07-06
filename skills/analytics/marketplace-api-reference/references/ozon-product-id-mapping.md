# Ozon Product ID Mapping — offer_id → product_id

## Проблема

В сырых данных Ozon (`raw_ozon_posting_items`) поле `ozon_product_id` всегда равно 0. Из-за этого `stg_sales.product_id = '0'` для всех Ozon товаров, и себестоимость в `dim_product_cost` не может быть разной для разных товаров.

## Решение: API /v3/product/list

### Эндпоинт

```
POST https://api-seller.ozon.ru/v3/product/list
```

**Headers:** `Client-Id`, `Api-Key`, `Content-Type: application/json`
**Body:**
```json
{"filter": {"visibility": "ALL"}, "limit": 100}
```
**Пагинация:** ответ содержит `last_id` → передать в `body["last_id"]` для следующей страницы.

### ⚠️ Важно: /v2/ НЕ работает

`POST /v2/product/list` → **404**.
Правильный endpoint — `/v3/product/list`. Подтверждено на практике 05.07.2026.

### Auth

Используются **те же** `Client-Id` и `Api-Key`, что и для остального Seller API. Отдельные ключи не нужны.

## Полученный маппинг (05.07.2026)

### Ozon Аймо (account_id: ozon_aimo) — 9 товаров

| offer_id | product_id | sku | Название | Archived |
|----------|-----------|-----|----------|:--------:|
| BOX/7+1 | 3525892810 | 3463431464 | Комплект для уборки дома | No |
| LDH4RCZ10R | 2765980025 | 2890313045 | Туалетная бумага Lidehui 10 рулонов | No |
| XZH5RCZ12R | 2766008519 | 2890335108 | Xingzhihe 12 рулонов | No |
| YNR4RL8P02 | 1420271795 | 1884497908 | Облачко 2 уп*120 шт | No |
| YNR4RL8P08 | 1420276382 | 1884501479 | Облачко 8 уп*120 шт | No |
| YR4RL8P01 | 3390983253 | 3358578238 | Перышко 1 уп*100 шт | No |
| YR4RL8P03 | 1289329370 | 1782628046 | Перышко 3 уп*100 шт | No |
| YR4RL8P08 | 1289329368 | 1782628040 | Перышко 8 уп*100 шт | No |
| YR4RL8P16 | 1306158865 | 1796362891 | Перышко 16 уп*100 шт | No |

### Ozon ИП (account_id: ozon_ip) — 3 товара

| offer_id | product_id | sku | Название | Archived |
|----------|-----------|-----|----------|:--------:|
| YR4RL8P01 | 4351090662 | 4114349434 | Перышко 1 уп*100 шт | No |
| YR4RL8P03 | 4297558965 | 4073482812 | Перышко 3 уп*100 шт | No |
| YR4RL8P08 | 4352621165 | 4115547944 | Перышко 8 уп*100 шт | No |

## Как обновить маппинг

Раз в месяц (или при добавлении новых товаров) — перезапрашивать через API:

```python
import os, json, urllib.request

accounts = [
    ("ozon_aimo", os.environ["OZON_ACCOUNT_1_CLIENT_ID"], os.environ["OZON_ACCOUNT_1_API_KEY"]),
    ("ozon_ip", os.environ["OZON_ACCOUNT_2_CLIENT_ID"], os.environ["OZON_ACCOUNT_2_API_KEY"]),
]

for name, cid, key in accounts:
    products = []
    last_id = None
    while True:
        body = {"filter": {"visibility": "ALL"}, "limit": 100}
        if last_id:
            body["last_id"] = last_id
        resp = urllib.request.urlopen(
            urllib.request.Request("https://api-seller.ozon.ru/v3/product/list",
                data=json.dumps(body).encode(),
                headers={"Client-Id": cid, "Api-Key": key, "Content-Type": "application/json"}))
        result = json.loads(resp.read())["result"]
        products.extend(result["items"])
        last_id = result.get("last_id")
        if not last_id:
            break
    print(f"{name}: {len(products)} products")
    for p in products:
        print(f"  {p['offer_id']} -> {p['product_id']} (sku={p['sku']})")
```

## Обновление в БД

После получения маппинга:

1. **Создать временную таблицу** `tmp_offer_to_product` с колонками (account_id, offer_id, ozon_product_id)
2. **Вставить новые записи в dim_product** (с правильным ozon_product_id)
3. **Только если stg_sales уже имеет данные:** вставить новые записи в stg_sales с правильным product_id = toString(ozon_product_id)
4. **Очистить и перевставить dim_product_cost**
5. **Перестроить mrt_profit_daily**

Примечание: шаг 3 требует осторожности — stg_sales использует ReplacingMergeTree, и дубликаты могут возникнуть при перевставке старых данных.
