# Daily Sales Check — How To Answer "Сколько сегодня продали?"

## Quick Command (with cancelled-order filtering for Ozon)

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 bash -s << 'HEREDOC'
PASSWORD=*** CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)
docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app --password "$PASSWORD" -d mp_analytics -q "
SELECT CASE s.account_id
    WHEN 'ozon_aimo' THEN 'Ozon Аймо'
    WHEN 'ozon_ip' THEN 'Ozon ИП'
    WHEN 'wb_aimo' THEN 'WB Аймо'
    WHEN 'wb_ip' THEN 'WB ИП'
END as store,
count(*) as items,
round(sum(s.price_gross), 2) as revenue,
round(sum(CASE WHEN s.marketplace='wb' THEN s.payout/100 ELSE s.payout END), 2) as payout,
min(s.event_ts) as first_order,
max(s.event_ts) as last_order
FROM stg_sales s
LEFT JOIN raw_ozon_postings r
  ON s.posting_number = r.posting_number
  AND s.account_id = r.account_id
WHERE s.day = today()
  AND s.is_return = 0
  AND (s.marketplace != 'ozon' OR r.status IS NULL OR r.status != 'cancelled')
GROUP BY s.account_id ORDER BY s.account_id
"
HEREDOC
```

> **⚠️ Critical: Ozon cancelled orders must be excluded!**
> The `ozon_sales_to_stg.sql` transform inserts ALL `raw_ozon_posting_items` regardless of the posting's delivery status, and `is_return` is always hardcoded to `0`. A simple `WHERE is_return = 0` does NOT filter out cancelled orders. Always LEFT JOIN `raw_ozon_postings` and filter `WHERE r.status != 'cancelled'` to get accurate revenue.

## Key Columns

| Column | Description |
|--------|-------------|
| `event_ts` | DateTime — when sale happened |
| `day` | Date — MATERIALIZED from `toDate(event_ts)` |
| `price_gross` | Price the customer paid (revenue) |
| `payout` | What seller receives after marketplace fees |
| `is_return` | 1 = return (exclude with `is_return = 0`) |

## WB Payout Note

WB stores `payout` in **копейках** (raw API returns `ppvzForPay`). The `stg_sales` transform divides by 100. If values look abnormally large (e.g., 37 million vs expected 370), the `/100` transform may not have run yet. Check with:
```sql
SELECT order_id, price_gross, payout FROM stg_sales 
WHERE day = today() AND marketplace = 'wb' AND is_return = 0 LIMIT 5
```

## Ozon Payout Note

For Ozon, `payout` comes from `financial_data.products.payout`. For **uncompleted** orders (not yet delivered), `financial_data.payout = 0`, so the parser **falls back to `product.price`** (the listing price, not 0). This means `payout = price` for undelivered orders — it LOOKS like no commission was charged, but in reality the financial data simply hasn't been posted yet.

For **delivered/completed** orders, `payout = price - commission_amount` once financial data is available.

To see real payout data, filter via `raw_ozon_postings.status = 'delivered'`:
```sql
SELECT s.account_id, round(sum(s.payout),2) as real_payout
FROM stg_sales s
JOIN raw_ozon_postings r ON s.posting_number = r.posting_number
  AND s.account_id = r.account_id
WHERE s.day = today() AND r.status = 'delivered'
GROUP BY s.account_id
```

## Accounts Summary

| ID | Display Name | Marketplace |
|----|-------------|-------------|
| `ozon_aimo` | **Ozon Аймо** | Ozon (client_id: 2404214) |
| `ozon_ip` | **Ozon ИП** | Ozon (client_id: 4413392) |
| `wb_aimo` | **WB Аймо** | Wildberries |
| `wb_ip` | **WB ИП** | Wildberries |
