# P&L Mart Construction — mrt_pnl_monthly

## SQL Location
- **Module:** `/opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql` (local) → `/opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql` (Docker host)
- **Backend:** `backend/app/services/pnl_service.py` (endpoint `/api/pnl`)

## Data Sources

### stg_sales — Revenue (price_gross) and COGS
- `price_gross` = цена, которую заплатил покупатель (со скидками)
- Для Ozon: products[].price — цена со скидкой, не old_price
- Для WB: price_rub from raw_wb_sales
- **payout не используется как revenue** — для Ozon payout может быть 0 (незавершённые заказы)

### stg_finance_ops (Ozon only) — Marketplace costs
| type | Знак | Содержит |
|------|:----:|----------|
| orders | + | Выручка (дублирует stg_sales) |
| services | − | Комиссия МП + логистика + хранение + упаковка |
| returns | − | Стоимость возвратов |
| other | − | Эквайринг, прочие услуги |
| compensation | +/− | Компенсации |

### dim_product_cost — COGS per product
| marketplace | product_id | cost_price_rub |
|-------------|-----------|:--------------:|
| wb | nm_id | see below |
| ozon | product_id (из API /v3/product/list) | see below |

**Маппинг:** WB: nm_id (из raw_wb_stocks/raw_wb_sales). Ozon: product_id (из raw_ozon_posting_items.ozon_product_id, который был исправлен с `product_id`→`sku`).

### dim_additional_expense — Fixed OPEX
Добавляется через backend API `POST /api/pnl/expenses` или прямой INSERT:
```sql
INSERT INTO dim_additional_expense (expense_id, organization_id, category, amount_rub, month, description)
VALUES ('rent_202607', 'default', 'Аренда склада', 81380.0, '2026-07-01', 'Аренда склада июль 2026')
```

### stg_ads_daily — Ad costs
Пока не интегрирована — ad_cost_rub = 0 во всех записях.

## Rent Allocation

Аренда (81,380 ₽/мес) распределяется по магазинам **пропорционально доле в выручке**:
```sql
rent_share = total_rent * account_revenue / total_revenue
```

## Tax Calculation

Налог УСН 6% рассчитывается как 6% от revenue_rub для каждого магазина:
```sql
tax = revenue_rub * 0.06
```

Итого `additional_expenses_rub = rent_share + tax`.

## Calculation Chain

```
revenue - commission - logistics - returns - cogs = gross_profit
gross_profit - ad_cost = operating_profit
operating_profit = ebitda (без амортизации)
ebitda - rent_share - tax = net_profit
margin = net_profit / revenue * 100
```

## Deployment

Для обновления SQL необходимо:
1. Отредактировать файл локально
2. SCP на Docker host: `scp ... /opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql root@172.17.0.1:/opt/bormostats/workers/app/sql/marts/`
3. Запустить: `cat /tmp/mrt_pnl_monthly.sql | docker exec -i bormostats-clickhouse-1 clickhouse-client --database=mp_analytics`

**Внимание:** INSERT INTO без DELETE — данные накапливаются. При изменении SQL нужно сначала очистить:
```sql
ALTER TABLE mrt_pnl_monthly DELETE WHERE 1=1;
```

## ClickHouse Specifics

- CTE должны использовать `AS` для алиасов: `FROM dim_additional_expense AS e FINAL` (не `FINAL e`)
- Для JOIN CTE с одинаковыми именами колонок используй `USING (col1, col2)` вместо `ON` (избегает `ambigious identifier`)
- Если `USING` не подходит, алиасуй CTE: `FROM combined AS c LEFT JOIN other AS t ON t.month = c.month`
