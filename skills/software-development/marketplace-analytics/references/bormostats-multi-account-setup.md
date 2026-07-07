# BormoStats Multi-Account Setup

Как расширить BormoStats с одного набора ключей до N магазинов (например, 2 Ozon + 2 WB для разных юрлиц).

## Архитектура: `__all__` iteration (implemented 2026-07-06)

Вместо per-account задач в beat_schedule и отдельного `api_clients.py` — используется **единый флаг `__all__`** в `WB_ACCOUNT_ID` / `OZON_ACCOUNT_ID`, при котором каждая задача итерирует по всем обнаруженным аккаунтам:

```
.env:
  WB_ACCOUNT_ID=__all__
  OZON_ACCOUNT_ID=__all__

→ workers/app/accounts.py (discover_wb_accounts / discover_ozon_accounts)
→ workers/app/tasks/wb_collect.py (_resolve_wb_accounts) — итерация по аккаунтам
→ workers/app/tasks/ozon_collect.py (_resolve_ozon_accounts) — итерация по аккаунтам
→ beat_schedule.py — без изменений (одна задача на тип, но она пробегает все аккаунты)
```

Преимущества:
- Не нужно менять `beat_schedule.py` — одна задача на тип
- Не нужен отдельный `api_clients.py` — функции `_resolve_*_accounts()` живут в самих задачах
- Обратная совместимость: если `WB_ACCOUNT_ID` != `__all__`, используется глобальный `WB_TOKEN_STATISTICS`
- Lock'и и watermarks работают per-account внутри одной задачи

## Проблема (решена)

BormoStats имеет единые env-переменные `OZON_CLIENT_ID`, `OZON_API_KEY`, `WB_TOKEN_STATISTICS` — один магазин на площадку. Для 4+ магазинов нужно доработать код.

### Как было

Функция `_wb_client()` в `workers/app/tasks/wb_collect.py` читает только глобальный `WB_TOKEN_STATISTICS`:

```python
def _wb_client() -> WbApiClient | None:
    statistics_token = os.getenv("WB_TOKEN_STATISTICS", "")
    ...
    return WbApiClient(statistics_token=statistics_token)
```

Все Celery-задачи вызывают `_wb_client()` — каждый аккаунт использует один и тот же ключ. `account_id` — просто label в ClickHouse, а не разный источник данных.

То же с Ozon: `_ozon_client()` читает глобальные `OZON_CLIENT_ID`/`OZON_API_KEY`.

### Detection (быстрая проверка)

Сравнить последние 12 символов всех WB токенов:

```bash
python3 -c "
with open('.env') as f:
    for line in f:
        line = line.strip()
        if line.startswith('WB_') and '=' in line:
            k, v = line.split('=', 1)
            if len(v) > 10: print(f'{k:35s} ...{v[-12:]}')
"
```

Если `WB_TOKEN_STATISTICS` совпадает с любым `WB_ACCOUNT_N_TOKEN` — данные дублируются.

## Реализация: `__all__` iteration pattern

### 1. `workers/app/tasks/wb_collect.py` — helpers

```python
ALL_ACCOUNTS_FLAG = "__all__"

def _wb_for_token(token: str) -> WbApiClient | None:
    if not token:
        return None
    return WbApiClient(statistics_token=token)

def _resolve_wb_accounts(account_id: str) -> list[tuple[str, str]]:
    """Return list of (account_id, token) to iterate over.

    If account_id == __all__ → all discovered accounts.
    Otherwise → just that one account using global token.
    """
    if account_id == ALL_ACCOUNTS_FLAG:
        accounts = discover_wb_accounts()
        if not accounts:
            return []
        return [(a["id"], a["statistics_token"]) for a in accounts]
    # Single account — use global token
    token = os.getenv("WB_TOKEN_STATISTICS", "") or os.getenv("WB_STATISTICS_API_KEY", "")
    if not token:
        return []
    return [(account_id, token)]
```

### 2. Каждая задача — обёртка с `_resolve_*_accounts()`

```python
@shared_task(name="tasks.wb_collect.wb_sales_incremental")
def wb_sales_incremental(account_id: str = WB_ACCOUNT_ID) -> dict[str, Any]:
    results = []
    for aid, token in _resolve_wb_accounts(account_id):
        wb = _wb_for_token(token)
        if wb is None:
            continue
        def fetch(watermark):
            return wb.sales_since(watermark)
        r = wrap_task(collect_incremental, ..., account_id=aid, ...)
        results.append(r)
    return {"status": "success", "accounts": results} if results else {"status": "skipped"}
```

### 3. `.env` — флаг для всех аккаунтов

```ini
WB_ACCOUNT_ID=__all__
OZON_ACCOUNT_ID=__all__
```

### 4. Формат env-переменных для аккаунтов

```ini
# Ozon Account 1: ООО Аймо
OZON_ACCOUNT_1_ID=ozon_aimo
OZON_ACCOUNT_1_TITLE=Аймо (Ozon)
OZON_ACCOUNT_1_CLIENT_ID=2404214
OZON_ACCOUNT_1_API_KEY=...
OZON_ACCOUNT_1_PERF_CLIENT_ID=...
OZON_ACCOUNT_1_PERF_API_KEY=...

# Ozon Account 2: ИП
OZON_ACCOUNT_2_ID=ozon_ip
OZON_ACCOUNT_2_TITLE=ИП (Ozon)
OZON_ACCOUNT_2_CLIENT_ID=4413392
OZON_ACCOUNT_2_API_KEY=...
OZON_ACCOUNT_2_PERF_CLIENT_ID=...
OZON_ACCOUNT_2_PERF_API_KEY=...

# WB Account 1: ООО Аймо
WB_ACCOUNT_1_ID=wb_aimo
WB_ACCOUNT_1_TITLE=Аймо (WB)
WB_ACCOUNT_1_TOKEN=eyJhbGci...

# WB Account 2: ИП
WB_ACCOUNT_2_ID=wb_ip
WB_ACCOUNT_2_TITLE=ИП (WB)
WB_ACCOUNT_2_TOKEN=eyJhbGci...
```

### 5. Деплой изменений

```bash
# Синхронизировать файлы на Docker хост
cat workers/app/tasks/wb_collect.py | ssh root@172.17.0.1 "cat > /opt/bormostats/workers/app/tasks/wb_collect.py"
cat workers/app/tasks/ozon_collect.py | ssh root@172.17.0.1 "cat > /opt/bormostats/workers/app/tasks/ozon_collect.py"

# Обновить .env (добавить WB_ACCOUNT_ID=__all__, OZON_ACCOUNT_ID=__all__)
ssh root@172.17.0.1 "echo 'WB_ACCOUNT_ID=__all__' >> /opt/bormostats/.env"

# Пересобрать образ worker
ssh root@172.17.0.1 "cd /opt/bormostats/infra/docker && docker compose build worker"

# Перезапустить worker и beat
ssh root@172.17.0.1 "cd /opt/bormostats/infra/docker && docker compose up -d worker beat --force-recreate --no-deps"
```

### 6. Проверка что аккаунты обнаружены

```bash
ssh root@172.17.0.1 "docker exec -i bormostats-worker-1 python3" << 'EOF'
from app.accounts import discover_wb_accounts, discover_ozon_accounts
import json
wb = [{"id": a["id"], "title": a["title"]} for a in discover_wb_accounts()]
oz = [{"id": a["id"], "title": a["title"]} for a in discover_ozon_accounts()]
print("WB:", json.dumps(wb, ensure_ascii=False))
print("Ozon:", json.dumps(oz, ensure_ascii=False))
EOF
```

### 7. Ручной запуск задач (для теста)

```python
import app.utils.metrics_export as m
m.start_metrics_http_server = lambda role: None
m.detect_metrics_role = lambda: "caller"
from app.celery_app import celery_app
celery_app.send_task("tasks.wb_collect.wb_sales_incremental", args=("__all__",), queue="wb")
```

## Верификация данных

После того как задачи выполнились — проверить что данные разные для разных аккаунтов:

```sql
SELECT account_id, count() as c, round(sum(price_rub), 0) as revenue 
FROM raw_wb_sales GROUP BY account_id
```

Если revenue разные — мультиаккаунтность работает.

## Частые проблемы

| Симптом | Причина | Решение |
|---------|---------|---------|
| Worker не перезагрузился с новым кодом | Нужен `docker compose build worker` перед `up -d` | Выполнить build, затем recreate |
| `__all__` не работает, данные старые | `WB_ACCOUNT_ID` не в .env или не попал в контейнер | Проверить `docker exec worker-1 env \| grep WB_ACCOUNT_ID` |
| Аккаунты не обнаружены (`discover_wb_accounts()` пуст) | `WB_ACCOUNT_N_TOKEN` не заданы или с маской `***` | Проверить `/opt/bormostats/.env` — должны быть реальные токены |
| ClickHouse "Too many open files" | Лимит файловых дескрипторов исчерпан | `sysctl -w fs.file-max=500000`, `docker restart clickhouse` |
| Backend unhealthy после restart | ClickHouse недоступен из-за open files | Проверить `docker logs backend` на `Errno 24`. Перезапустить ClickHouse |
| Дашборд 401 Unauthorized | Пароль в .htpasswd не совпадает с ожидаемым | Проверить через curl: `curl -u admin:password http://host:8101/ui/` |

## ClickHouse — лимит открытых файлов

Рецидивирующая проблема. Проявление:
- Backend logs: `Errno 24: Too many open files`
- `/ready` endpoint → 503 Service Unavailable
- `/health` endpoint → 200 OK (backend жив, но не может соединиться с CH)

Фикс:
```bash
# Системный лимит (действует до перезагрузки)
sysctl -w fs.file-max=500000

# Перезапустить ClickHouse (сбрасывает все открытые соединения)
docker restart bormostats-clickhouse-1

# Подождать 10-15 секунд, проверить
docker exec bormostats-clickhouse-1 clickhouse-client -q "SELECT 1"
```

Постоянное решение: добавить `ulimits: nofile: 65536` в docker-compose.yml для ClickHouse и backend.

## Vault — хранение ключей

Все marketplace-ключи сохранять через vault HTTP API (http://127.0.0.1:8766):

```python
import json, urllib.request

def vault_save(name, value, desc, provider="", type_name="api_key"):
    payload = json.dumps({
        "name": name, "value": value,
        "meta": {"description": desc, "type": type_name, "provider": provider, "projects": ["bormostats"]},
        "status": "active",
    }).encode()
    req = urllib.request.Request("http://127.0.0.1:8766/save", data=payload,
                                  headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)

# Потом vault сам запишет в .env через /write_env
```

**ВАЖНО:** Не выводить ключи в чат. Использовать `execute_code` для записи через vault API.
Для новых токенов от пользователя — разбить на части, собрать в execute_code без print().
