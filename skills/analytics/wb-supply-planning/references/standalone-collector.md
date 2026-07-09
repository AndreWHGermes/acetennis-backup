# Standalone WB Old API Stock Collector

## Назначение
Собирает остатки со всех складов WB через старый API (`GET /api/v1/supplier/stocks`) и вставляет в `raw_wb_stocks_old_api`.

Используется как `no_agent` Hermes cron, т.к. Celery beat в контейнере read-only.

## Расположение
- **Регулярный запуск**: Hermes cron `wb-stocks-old-api-hourly` (каждый час в :55, no_agent)
- **Скрипт**: `~/.hermes/scripts/wb_stocks_collector.py`
- **На хосте**: `/opt/data/scripts/wb_stocks_collector.py`

## Принцип работы

Скрипт pipe'ится в Docker-контейнер через SSH:
```bash
cat ~/.hermes/scripts/wb_stocks_collector.py | \
  ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@172.17.0.1 \
  "docker exec -i bormostats-worker-1 python3"
```

## Почему не Celery beat

Контейнер `bormostats-worker-1` имеет `read-only rootfs`:
- `docker cp` не работает
- Celery beat schedule (`beat_schedule.py`) встроен в образ
- Единственный способ запускать периодические задачи — вне контейнера, через Hermes cron (no_agent) + pipe скрипта в `docker exec -i`

## Установка

Если скрипт потерялся или нужно восстановить:
```bash
cp /opt/data/scripts/wb_stocks_collector.py ~/.hermes/scripts/
chmod +x ~/.hermes/scripts/wb_stocks_collector.py
```

Создать cron:
```bash
# В Hermes:
cronjob action=create name="wb-stocks-old-api-hourly" \
  schedule="55 * * * *" \
  script="wb_stocks_collector.py" \
  no_agent=True
```

## Зависимости

Скрипт выполняется **внутри** контейнера `bormostats-worker-1`, где есть:
- `httpx` — для API-запросов к WB
- `clickhouse_connect` — для вставки в ClickHouse
- Доступ к env-переменным (токены WB через `WB_ACCOUNT_{N}_TOKEN`)

## Формат данных

WB API возвращает массив объектов:
```json
{
  "lastChangeDate": "...",
  "warehouseName": "Электросталь",
  "supplierArticle": "YR4RL8P03",
  "nmId": 288504056,
  "barcode": "2041947922725",
  "quantity": 570,
  "inWayToClient": 0,
  "inWayFromClient": 0,
  "quantityFull": 570,
  "category": "салфетки",
  "subject": "Салфетки бумажные"
}
```

ClickHouse таблица `raw_wb_stocks_old_api`:
- snapshot_ts, account_id, warehouse_name, supplier_article, nm_id, barcode
- quantity, in_way_to_client, in_way_from_client, quantity_full
- category, subject, payload

## Проверка работоспособности

```bash
# Запустить вручную
cat ~/.hermes/scripts/wb_stocks_collector.py | \
  ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i bormostats-worker-1 python3"

# Проверить данные в ClickHouse
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec bormostats-clickhouse-1 clickhouse-client \
  -u analytics_app --password '...' -d mp_analytics \
  -q \"SELECT account_id, count(), sum(quantity) FROM raw_wb_stocks_old_api \
  WHERE toDate(snapshot_ts) >= today() GROUP BY account_id\""
```
