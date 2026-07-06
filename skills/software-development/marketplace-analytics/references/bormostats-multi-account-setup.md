# BormoStats Multi-Account Setup

Как расширить BormoStats с одного набора ключей до N магазинов (например, 2 Ozon + 2 WB для разных юрлиц).

## Проблема

BormoStats имеет единые env-переменные `OZON_CLIENT_ID`, `OZON_API_KEY`, `WB_TOKEN_STATISTICS`, `WB_TOKEN_ANALYTICS` — один магазин на площадку.

Для 4+ магазинов (ООО Аймо × Ozon, ИП × Ozon, ООО Аймо × WB, ИП × WB) нужно доработать код.

## Архитектура расширения

Вместо модификации каждой Celery-задачи — добавить **слой обнаружения аккаунтов**:

```
.env (numbered env vars)
  → common/accounts.py (discovery)
    → common/api_clients.py (factory)
      → workers/app/tasks/wb_collect.py (per-account iteration)
      → workers/app/tasks/ozon_collect.py (per-account iteration)
        → workers/app/beat_schedule.py (per-account schedule entries)
```

## Шаги реализации

### 1. Создать `common/accounts.py`

```python
"""Account discovery from env vars using numbered prefixes:
  OZON_ACCOUNT_1_CLIENT_ID, OZON_ACCOUNT_1_API_KEY
  OZON_ACCOUNT_2_CLIENT_ID, OZON_ACCOUNT_2_API_KEY
  WB_ACCOUNT_1_TOKEN, WB_ACCOUNT_2_TOKEN
Falls back to legacy single-account vars (OZON_CLIENT_ID etc)."""

import os
from typing import Any

def discover_ozon_accounts() -> list[dict[str, Any]]:
    accounts = []
    for i in range(1, 20):
        prefix = f"OZON_ACCOUNT_{i}"
        cid = os.getenv(f"{prefix}_CLIENT_ID", "").strip()
        key = os.getenv(f"{prefix}_API_KEY", "").strip()
        if not cid or not key:
            if i == 1:
                continue
            break
        accounts.append({
            "id": os.getenv(f"{prefix}_ID", f"ozon_{i}"),
            "title": os.getenv(f"{prefix}_TITLE", f"Ozon {i}"),
            "client_id": cid,
            "api_key": key,
            "perf_api_key": os.getenv(f"{prefix}_PERF_API_KEY", key),
        })
    # Legacy fallback
    if not accounts:
        cid = os.getenv("OZON_CLIENT_ID", "").strip()
        key = os.getenv("OZON_API_KEY", "").strip()
        if cid and key:
            accounts.append({"id": os.getenv("OZON_ACCOUNT_ID", "default"), ...})
    return accounts

def discover_wb_accounts() -> list[dict[str, Any]]:
    # Same pattern — WB_ACCOUNT_1_TOKEN, WB_ACCOUNT_2_TOKEN
    ...
```

### 2. Создать `common/api_clients.py`

```python
from common.accounts import discover_ozon_accounts, discover_wb_accounts
from collectors.ozon.client import OzonApiClient
from collectors.wb.client import WbApiClient

def get_ozon_client(account_id: str) -> OzonApiClient | None:
    for acct in discover_ozon_accounts():
        if acct["id"] == account_id:
            return OzonApiClient(client_id=acct["client_id"], api_key=acct["api_key"])

def get_wb_client(account_id: str) -> WbApiClient | None:
    for acct in discover_wb_accounts():
        if acct["id"] == account_id:
            return WbApiClient(statistics_token=acct["statistics_token"], ...)
```

### 3. Изменить import + client factory в задачах

В `workers/app/tasks/wb_collect.py`:
```python
# Old: from collectors.wb.client import WbApiClient
#      def _wb_client(): ... (reads single env var)
# New: from common.api_clients import get_wb_client
```
Удалить старую функцию `_wb_client()`.
Заменить все `wb = _wb_client()` на `wb = get_wb_client(account_id)`.

То же самое для `ozon_collect.py`.

### 4. Обновить `workers/app/beat_schedule.py`

Добавить динамическую генерацию задач под каждый аккаунт:

```python
from common.accounts import discover_ozon_accounts, discover_wb_accounts

# ... base schedule (transforms, marts, maintenance) ...

# Per-account WB tasks
for acct in discover_wb_accounts():
    aid = acct["id"]
    _beat_schedule[f"wb_sales_incremental_{aid}"] = {
        "task": "tasks.wb_collect.wb_sales_incremental",
        "schedule": crontab(minute="*/15"),
        "args": (aid,),
    }
    # ... repeat for orders, stocks, funnel, backfills ...

# Per-account Ozon tasks
for acct in discover_ozon_accounts():
    aid = acct["id"]
    _beat_schedule[f"ozon_postings_incremental_{aid}"] = { ... }
```

### 5. Обновить `common/env_validation.py`

Сделать проверку marketplace-ключей гибкой:
- Если есть `OZON_ACCOUNT_1_CLIENT_ID` — пропустить проверку `OZON_CLIENT_ID`
- Аналогично для WB

### 6. Обновить `.env`

Формат:
```ini
# Ozon Account 1: ООО Аймо
OZON_ACCOUNT_1_ID=ozon_aimo
OZON_ACCOUNT_1_TITLE=Аймо (Ozon)
OZON_ACCOUNT_1_CLIENT_ID=2404214
OZON_ACCOUNT_1_API_KEY=4d7b13...

# Ozon Account 2: ИП
OZON_ACCOUNT_2_ID=ozon_ip
OZON_ACCOUNT_2_TITLE=ИП (Ozon)
OZON_ACCOUNT_2_CLIENT_ID=4413392
OZON_ACCOUNT_2_API_KEY=1c4746...

# WB Account 1: ООО Аймо
WB_ACCOUNT_1_ID=wb_aimo
WB_ACCOUNT_1_TITLE=Аймо (WB)
WB_ACCOUNT_1_TOKEN=eyJhbGci...

# WB Account 2: ИП
WB_ACCOUNT_2_ID=wb_ip
WB_ACCOUNT_2_TITLE=ИП (WB)
WB_ACCOUNT_2_TOKEN=eyJhbGci...
```

### 7. Скопировать `accounts.py` и `api_clients.py` для backend

Backend тоже использует `common.env_validation`, который импортирует `common.accounts`. Убедиться что `common/accounts.py` и `common/api_clients.py` доступны из PYTHONPATH бэкенда (`/app/common/` внутри контейнера).

## Известные ошибки и решения

| Ошибка | Причина | Решение |
|--------|---------|---------|
| `No module named 'app.accounts'` | accounts.py только в workers, а env_validation.py импортирует из backend | Скопировать в `common/accounts.py` (доступно обоим) и/или сделать lazy import |
| `analytics_app: Authentication failed` | ClickHouse user не создан или пароль не совпадает с .env | `CREATE USER analytics_app IDENTIFIED WITH sha256_password BY '...word'; GRANT ALL ON mp_analytics.* TO analytics_app` |
| `Multi-statements are not allowed` | Миграции ClickHouse содержат несколько SQL через `;`, HTTP endpoint не поддерживает | Использовать `clickhouse-client --multiquery` или запускать через Docker CLI |
| Worker/Beat restarting | Пустые или placeholder API-ключи | Проверить что WB_ACCOUNT_*_TOKEN и OZON_ACCOUNT_*_API_KEY — реальные значения |

## Port exposure

Для доступа к дашборду:
1. Убедиться что `BACKEND_HOST_PORT` в .env указывает на нужный порт (например, 8101)
2. Прокси-контейнер слушает этот порт и проксирует `/ui/` (фронтенд) и `/api/` (бэкенд)
3. Фронтенд React SPA должен быть собран: `cd frontend && npm install && npm run build`
4. В docker-compose.yml добавить volume: `../../frontend/dist:/usr/share/nginx/html/ui:ro` в сервис proxy
5. В nginx.conf настроить `location /ui/` с alias на статику

## Vault — хранение ключей

Все marketplace-ключи сохранять в `/opt/data/vault/keys.json` с метками:
- marketplace (ozon / wildberries)
- company (юрлицо)
- description (что за ключ)
- created_by (от кого получен)

Полные значения хранятся только в `.env` на сервере (root-only). В vault — ссылка на файл + ClientID/префикс для идентификации.
