# Ozon Status Breakdown — Анализ статусов отправлений

## Зачем

`stg_sales` для Ozon включает **все** отправления независимо от статуса доставки.
Для корректного анализа нужно знать, какие заказы уже доставлены, а какие ещё в пути.

## Базовый запрос — разбивка по статусам на сегодня

```sql
SELECT 
  s.account_id,
  r.status,
  count(*) as items,
  round(sum(s.price_gross), 2) as revenue,
  round(sum(s.payout), 2) as payout
FROM stg_sales s
JOIN raw_ozon_postings r 
  ON s.posting_number = r.posting_number 
  AND s.account_id = r.account_id
WHERE s.day = today() 
  AND s.is_return = 0
GROUP BY s.account_id, r.status
ORDER BY s.account_id, r.status
```

## Только доставленные (реальная выплата)

```sql
SELECT 
  s.account_id,
  count(*) as items,
  round(sum(s.price_gross), 2) as revenue,
  round(sum(s.payout), 2) as payout_sum,
  round(sum(s.payout) / nullIf(count(*), 0), 2) as avg_payout_per_item
FROM stg_sales s
JOIN raw_ozon_postings r 
  ON s.posting_number = r.posting_number 
  AND s.account_id = r.account_id
WHERE s.day = today() 
  AND s.is_return = 0 
  AND r.status = 'delivered'
GROUP BY s.account_id
```

## Возможные статусы (из raw_ozon_postings)

| Статус | Значение |
|--------|----------|
| `awaiting_packaging` | Ждёт упаковки (продавец не отгрузил) |
| `awaiting_deliver` | Ждёт отгрузки (упакован, не передан курьеру) |
| `delivering` | В пути к покупателю |
| `delivered` | Доставлен |
| `cancelled` | Отменён (⚠️ исключать из отчётов!) |

## Пример вывода

```
ozon_aimo  awaiting_deliver    28    26 034 ₽
ozon_aimo  awaiting_packaging  34    33 486 ₽
ozon_aimo  delivering          76    70 604 ₽
ozon_ip    awaiting_deliver    12     8 928 ₽
ozon_ip    awaiting_packaging   6     3 776 ₽
ozon_ip    delivered           15     6 375 ₽
ozon_ip    delivering          12    12 488 ₽
```
