#!/usr/bin/env python3
"""
Hermes-совместимый скрипт: cводка по остаткам WB на складах.
Использование: cat script.py | ssh ... python3
Выводит в формате, читаемом в Telegram.
"""
import clickhouse_connect, os
from collections import defaultdict

ch = clickhouse_connect.get_client(host="clickhouse", port=8123, database="mp_analytics")

# Получаем последние данные по каждому аккаунту
rows = ch.query("""
    SELECT warehouse_name, account_id, supplier_article, quantity,
           in_way_to_client, snapshot_ts
    FROM raw_wb_stocks_old_api
    WHERE (account_id, snapshot_ts) IN (
        SELECT account_id, max(snapshot_ts) FROM raw_wb_stocks_old_api GROUP BY account_id
    ) AND quantity > 0
    ORDER BY account_id, warehouse_name, supplier_article
""").result_rows

if not rows:
    print("❌ Нет данных по остаткам. Сбор ещё не запущен.")
    exit(0)

# Группируем
by_acc = defaultdict(list)
for r in rows:
    by_acc[r[1]].append(r)

print("📦 *Остатки WB по складам*")
print()

for acc, items in sorted(by_acc.items()):
    label = "АЙМО (ООО)" if acc == "wb_aimo" else "ИП"
    print(f"▫️ *{label}*")
    
    by_wh = defaultdict(lambda: defaultdict(int))
    totals = defaultdict(int)
    for r in items:
        wh, _, art, qty, transit, _ = r
        by_wh[wh][art] += qty
        totals[wh] += qty
    
    for wh, arts in sorted(by_wh.items(), key=lambda x: -sum(x[1].values())):
        parts = [f"{art}: {qty}шт" for art, qty in sorted(arts.items())]
        print(f"  {wh} — {'; '.join(parts)} (всего {sum(arts.values())}шт)")
    
    total = sum(totals.values())
    print(f"  *Итого: {total} шт на {len(totals)} складах*")
    print()

# Поставки
supplies = ch.query("""
    SELECT account_id, count() as total,
           countIf(closed_at IS NULL AND done=0) as active,
           max(created_at) as last
    FROM raw_wb_supplies GROUP BY account_id
""").result_rows

if supplies:
    print("🚚 *Поставки*")
    for r in supplies:
        label = "АЙМО" if r[0] == "wb_aimo" else "ИП"
        last = str(r[3])[:16] if r[3] else "-"
        print(f"  {label}: {r[1]} всего, {r[2]} активных. Последняя: {last}")
    print()

# Склады
warehouses = ch.query("SELECT warehouse_name, account_id FROM dim_warehouse").result_rows
if warehouses:
    print("🏭 *Склады WB*")
    for r in warehouses:
        print(f"  • {r[0]} ({r[1]})")
