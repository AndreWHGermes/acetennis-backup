# Ozon Stock Data Interpretation — остатки и поставки

## Источник данных

Таблица `mp_analytics.raw_ozon_stocks` собирается через `POST /v2/analytics/stock_on_warehouses`.

## Ключевые поля payload

| Поле | Описание | Пример |
|------|----------|--------|
| `item_code` | Артикул (offer_id) | `YR4RL8P03` |
| `free_to_sell_amount` | Доступно для продажи | `3` |
| `reserved_amount` | Зарезервировано под текущие заказы | `0` |
| `promised_amount` | Обещано (в processing — ещё не в резерве) | `26` |
| `warehouse_name` | Склад Ozon | `КЕМЕРОВО_РФЦ` |
| `sku` | SKU Ozon | `1782628040` |

## Интерпретация

- **`free_to_sell_amount > 0`** ✅ — товар есть в наличии, продажи идут
- **`free_to_sell_amount = 0, promised_amount > 0`** 🟡 — товар закончился, но продажи продолжаются за счёт обещанных поставок (скоро уйдёт в минус)
- **`free_to_sell_amount = 0, promised_amount = 0`** 🔴 — товара нет, продажи остановлены
- **`reserved_amount > 0`** — заказы уже зарезервированы, скоро уйдут

## Пример запроса для проверки

```python
def check_ozon_stocks(cid, key):
    """Вернуть сводку по остаткам"""
    result = ozon_api(cid, key, "/v2/analytics/stock_on_warehouses", {
        "limit": 1000, "offset": 0, "warehouse_type": "ALL"
    })
    for row in result.get("result", {}).get("rows", []):
        free = row.get("free_to_sell_amount", 0)
        promised = row.get("promised_amount", 0)
        status = "✅" if free > 0 else ("🟡" if promised > 0 else "🔴")
        print(f"  {status} {row['item_code']}: free={free}, promised={promised}, склад={row['warehouse_name']}")
```

## Когда пора везти поставку

Сигналы из ClickHouse (таблица `mrt_supply_planning_daily`):
- `is_critical = 1` — система считает, что пора пополнять
- `days_until_stockout = 0` — товар закончится сегодня
- `latest_stock = 0` — на складе 0

Сигналы из raw_ozon_stocks:
- `free_to_sell_amount = 0` по всем складам для артикула
- Наличие FBO-заказов в статусе `awaiting_packaging` без свободного остатка
