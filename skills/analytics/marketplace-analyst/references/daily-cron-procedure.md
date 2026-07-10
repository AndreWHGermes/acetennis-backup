# Daily Cron Procedure — Ежедневная аналитическая сводка

## Последовательность запросов (проверено 2026-07-09)

### 0. Получение пароля
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@172.17.0.1 \
  "cat /opt/bormostats/.env | grep CH_PASSWORD | head -1 | base64"
# Пароль: b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c
```

### 1. Диагностика Ozon ETL
```sql
-- Последние постинги
SELECT account_id, max(created_at) as last_posting, count() as total
FROM raw_ozon_postings GROUP BY account_id;

-- Статусы постингов за 3 дня
SELECT account_id, countIf(status='delivered') as delivered,
       countIf(status='cancelled') as cancelled,
       countIf(status='awaiting_packaging') as awaiting
FROM raw_ozon_postings WHERE toDate(created_at) >= today() - 3
GROUP BY account_id;

-- Стоки
SELECT account_id, max(snapshot_ts) as last_stock_snapshot
FROM raw_ozon_stocks GROUP BY account_id;
```

### 2. Продажи по магазинам (mrt_sales_daily, 7 дней)
```sql
SELECT account_id, day, sum(qty) as items, round(sum(revenue), 0) as revenue
FROM mrt_sales_daily WHERE day >= today()-7
  AND account_id IN ('ozon_aimo', 'ozon_ip', 'wb_aimo', 'wb_ip')
GROUP BY account_id, day ORDER BY account_id, day;
```

### 3. Продажи за сегодня и вчера (stg_sales, с фильтром cancelled Ozon)
```sql
SELECT CASE s.account_id
    WHEN 'ozon_aimo' THEN 'Ozon Аймо'
    WHEN 'ozon_ip' THEN 'Ozon ИП'
    WHEN 'wb_aimo' THEN 'WB Аймо'
    WHEN 'wb_ip' THEN 'WB ИП'
END as store,
s.day,
count() as items,
round(sum(s.price_gross), 0) as revenue,
round(sum(CASE WHEN s.marketplace='wb' THEN s.payout ELSE s.payout END), 0) as payout
FROM stg_sales s
LEFT JOIN raw_ozon_postings r
  ON s.posting_number = r.posting_number AND s.account_id = r.account_id
WHERE s.day >= today()-1 AND s.is_return = 0
  AND (s.marketplace != 'ozon' OR r.status IS NULL OR r.status != 'cancelled')
GROUP BY s.account_id, s.day ORDER BY s.account_id, s.day;
```

### 4. Топ-3 товара по выручке (7 дней)
```sql
SELECT s.account_id, s.product_id, d.title as name,
       sum(s.qty) as qty, round(sum(s.revenue), 0) as revenue
FROM mrt_sales_daily s
LEFT JOIN mp_analytics.dim_product d
  ON d.product_id = CAST(s.product_id, 'String') AND d.account_id = s.account_id
WHERE s.day >= today()-7 AND s.qty > 0
  AND s.account_id IN ('ozon_aimo', 'wb_aimo')
GROUP BY s.account_id, s.product_id, d.title
ORDER BY s.account_id, revenue DESC LIMIT 3;
```

### 5. Критические остатки WB
```sql
SELECT account_id, nm_id, max(amount) as stock
FROM raw_wb_stocks WHERE amount > 0
GROUP BY account_id, nm_id ORDER BY account_id, stock DESC;
```

### 6. Критические остатки Ozon
```sql
SELECT account_id, ozon_product_id, offer_id, present, reserved
FROM raw_ozon_stocks WHERE present > 0
ORDER BY account_id, present DESC;
```

### 7. Динамика WB по продуктам (для стокаут-диагностики)
```sql
SELECT day, product_id, sum(qty) as items, round(sum(revenue), 0) as revenue
FROM mrt_sales_daily WHERE day >= today()-7 AND account_id = 'wb_aimo' AND qty > 0
GROUP BY day, product_id ORDER BY day, revenue DESC;
```

### 8. Ozon реклама (finance_ops)
```sql
SELECT account_id, toDate(operation_ts) as d, type, round(sum(amount), 0) as total
FROM raw_ozon_finance_ops WHERE operation_ts >= today()-7
GROUP BY account_id, d, type ORDER BY d, type;
```

## Формат отчёта

См. раздел "Формат ответа" в SKILL.md. Ключевые секции:
1. Сводка продаж (таблица по магазинам)
2. Динамика день ко дню (WB)
3. Топ-3 товара
4. Критические остатки
5. Диагностика Ozon ETL
6. Реклама (если данные есть)
7. Рекомендации

## Известные аномалии (наблюдаемые)

| Дата | Аномалия | Причина | Статус |
|:----:|----------|---------|:------:|
| 2026-07-09 | Ozon нет данных с 06.07 | ETL остановлен | 🔴 Активно |
| 2026-07-09 | WB sales collapse 08.07 (374→74) | Стокаут Перышко | 🔴 Активно |
| 2026-07-08 | WB quantity fix завершён | Крон работает | ✅ |
