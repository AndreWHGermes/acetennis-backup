#!/usr/bin/env python3
"""
Hermes-совместимый скрипт: сводка по остаткам Ozon на складах.
Выводит в формате, читаемом в Telegram.
Запуск: (через cron или pipe в docker)
"""

import clickhouse_connect, os, sys
from collections import defaultdict
from datetime import datetime, timezone

CH_HOST = os.environ.get("CLICKHOUSE_HOST", "clickhouse")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = os.environ.get("CLICKHOUSE_PASSWORD", "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c")
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")

try:
    ch = clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT,
        username=CH_USER, password=CH_PASSWORD,
        database=CH_DB,
    )
except Exception as e:
    print(f"❌ ClickHouse: {e}")
    sys.exit(1)

now = datetime.now(timezone.utc)
print(f"📊 *Остатки Ozon по складам*")
print(f"_по состоянию на {now.strftime('%d.%m.%Y %H:%M')} МСК_")
print()

# --- 1. СВОДКА ПО ОСТАТКАМ ---
rows = ch.query("""
    SELECT
        account_id,
        warehouse_name,
        offer_id,
        product_name,
        free_to_sell,
        present,
        reserved,
        promised,
        snapshot_ts
    FROM mp_analytics.raw_ozon_stocks_v2
    WHERE (account_id, snapshot_ts) IN (
        SELECT account_id, max(snapshot_ts)
        FROM mp_analytics.raw_ozon_stocks_v2
        GROUP BY account_id
    )
    ORDER BY account_id, warehouse_name, offer_id
""").result_rows

if not rows:
    print("❌ Нет данных по остаткам Ozon.")
    print("   Сбор v2 запущен впервые — данные появятся после первого снятия.")
    print()

# Группируем по аккаунтам
by_acc = defaultdict(lambda: defaultdict(list))
for r in rows:
    by_acc[r[0]][r[1]].append(r)

for acc, warehouses in sorted(by_acc.items()):
    label = {
        "ozon_aimo": "АЙМО (ООО)",
        "ozon_ip": "ИП",
        "default": acc,
    }.get(acc, acc)
    print(f"▫️ *{label}*")

    grand_total_free = 0
    grand_total_promised = 0

    for wh_name, items in sorted(warehouses.items(), key=lambda x: -sum(i[4] + i[7] for i in x[1])):
        # Суммируем free_to_sell и promised по каждому товару
        by_offer = defaultdict(lambda: {"free": 0, "promised": 0, "name": ""})
        for r in items:
            oid, name, free, _, _, promised = r[2], r[3], r[4], r[5], r[6], r[7]
            by_offer[oid]["free"] += free
            by_offer[oid]["promised"] += promised
            if not by_offer[oid]["name"]:
                by_offer[oid]["name"] = name

        wh_total_free = sum(v["free"] for v in by_offer.values())
        wh_total_promised = sum(v["promised"] for v in by_offer.values())
        grand_total_free += wh_total_free
        grand_total_promised += wh_total_promised

        # Имя склада: короткая версия
        wh_short = wh_name.replace("_РФЦ", "").replace("_", " ").title()
        print(f"  🏭 *{wh_short}* — в продаже {wh_total_free}шт, обещано {wh_total_promised}шт")

        # Товары на складе (сортируем по free_to_sell, берём топ)
        sorted_offers = sorted(by_offer.items(), key=lambda x: -x[1]["free"])
        for oid, vals in sorted_offers[:8]:  # макс 8 строк на склад
            name_short = vals["name"][:40]
            parts = []
            if vals["free"]:
                parts.append(f"доступно {vals['free']}")
            if vals["promised"]:
                parts.append(f"обещано {vals['promised']}")
            if parts:
                print(f"    `{oid}` {name_short} — {'; '.join(parts)}")

        if len(sorted_offers) > 8:
            print(f"    ... и ещё {len(sorted_offers) - 8} позиций")

    print(f"  *Итого: {grand_total_free}шт в продаже, "
          f"{grand_total_promised}шт обещано на {len(warehouses)} складах*")
    print()

# --- 2. ТОВАРЫ С НУЛЕВЫМИ ОСТАТКАМИ ---
zero_rows = ch.query("""
    SELECT account_id, offer_id, product_name
    FROM mp_analytics.raw_ozon_stocks_v2
    WHERE (account_id, snapshot_ts) IN (
        SELECT account_id, max(snapshot_ts)
        FROM mp_analytics.raw_ozon_stocks_v2
        GROUP BY account_id
    )
    GROUP BY account_id, offer_id, product_name
    HAVING sum(free_to_sell) = 0
    ORDER BY account_id, offer_id
""").result_rows

if zero_rows:
    print("🔴 *Товары с нулевым остатком (нужна поставка)*")
    by_acc_zero = defaultdict(list)
    for r in zero_rows:
        by_acc_zero[r[0]].append(r)
    for acc, items in sorted(by_acc_zero.items()):
        label = "АЙМО" if "aimo" in acc.lower() else "ИП"
        names = [f"`{r[1]}` {r[2][:30]}" for r in items]
        print(f"  {label}: {', '.join(names)}")
    print()

# --- 3. ПРОДАЖИ ЗА НЕДЕЛЮ ---
sales = ch.query("""
    SELECT account_id, sum(ordered_units) as units, sum(revenue) as rev
    FROM mp_analytics.raw_ozon_analytics_daily
    WHERE day >= today() - 7
    GROUP BY account_id
    ORDER BY account_id
""").result_rows

if sales:
    print("📈 *Продажи Ozon за неделю*")
    for r in sales:
        label = "АЙМО" if "aimo" in r[0].lower() else "ИП"
        print(f"  {label}: {r[1]} шт на {r[2]:,.0f}₽")
    print()

# --- 4. ТОВАРЫ СО ШТРИХКОДАМИ ---
barcodes = ch.query("""
    SELECT account_id, count() as cnt
    FROM mp_analytics.raw_ozon_barcodes
    WHERE toDate(ingested_at) >= today()
    GROUP BY account_id
""").result_rows

if barcodes:
    print("🏷 *Штрихкоды загружены*")
    for r in barcodes:
        label = "АЙМО" if "aimo" in r[0].lower() else "ИП"
        print(f"  {label}: {r[1]} штрихкодов")

print()
print("---")
print("🔄 *Следующий шаг:* формирование поставок на неделю")
