# BormoStats Instance Configuration

## Access
| Параметр | Значение |
|----------|----------|
| URL | http://bormo.91.132.57.16.nip.io/ui/ |
| Basic Auth | `admin` / `password` |
| Backend health | http://bormo.91.132.57.16.nip.io/health → `{"status":"ok"}` |
| ClickHouse | `mp_analytics`, пользователь `analytics_app` |

## Architecture
```
bormo.91.132.57.16.nip.io:80  (Хост nginx, /etc/nginx/sites-enabled/bormo)
  → proxy_pass 127.0.0.1:8101  (docker-proxy)
    → bormostats-proxy-1:8080  (nginx:1.27.5-alpine, Basic Auth)
      → bormostats-backend-1:8000  (uvicorn FastAPI)
```

- **Хост nginx** (порт 80) — проксирует bormo.nip.io → 127.0.0.1:8101 без Basic Auth
- **Proxy контейнер** (bormostats-proxy-1, nginx alpine, порт 8101→8080) — **единственный** слой Basic Auth, защищает /ui/
- **Backend** (bormostats-backend-1, FastAPI) — отвечает на /health (200 без auth), /ready (401 без ADMIN_API_KEY)
- **Worker** (bormostats-worker-1) — Celery с очередями `etl,wb,ozon,competitor,automation`
- **Beat** (bormostats-beat-1) — Celery Beat, управляет периодическими задачами
- **ClickHouse** (bormostats-clickhouse-1) — порт 18123 (HTTP на хосте)
- **Redis** (bormostats-redis-1) — брокер Celery
- **Metabase** (bormostats-metabase-1) — порт 13000

## Docker Host
| Параметр | Значение |
|----------|----------|
| Host IP | 172.17.0.1 |
| SSH | `ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1` |
| Проект | `/opt/bormostats/` |
| Docker Compose | `/opt/bormostats/infra/docker/docker-compose.yml` |
| .env | `/opt/bormostats/.env` |

## Vault Keys (marketplace)

Все marketplace-ключи сохранены в vault_hermes (http://127.0.0.1:8766):

| Имя в vault | Описание | Источник |
|-------------|----------|----------|
| `wb_aimo` | Wildberries — ООО Аймо (JWT 416 char) | От Андрея 2026-07-06 |
| `wb_ip` | Wildberries — ИП Вишня (JWT 416 char) | Из локального .env |
| `ozon_aimo_cid` | Ozon — Аймо Client ID (2404214) | С Docker хоста |
| `ozon_aimo_key` | Ozon — Аймо API Key (36 char) | С Docker хоста |
| `ozon_aimo_perf_cid` | Ozon — Аймо Performance API Client ID | С Docker хоста |
| `ozon_aimo_perf_key` | Ozon — Аймо Performance API Key | С Docker хоста |
| `ozon_ip_cid` | Ozon — ИП Client ID (4413392) | С Docker хоста |
| `ozon_ip_key` | Ozon — ИП API Key (36 char) | С Docker хоста |
| `ozon_ip_perf_cid` | Ozon — ИП Performance API Client ID | С Docker хоста |
| `ozon_ip_perf_key` | Ozon — ИП Performance API Key | С Docker хоста |
| `wb_account_1` (legacy) | WB — ООО Аймо (старое имя) | Совместимость |
| `wb_account_2` (legacy) | WB — ИП Вишня (старое имя) | Совместимость |

## Multi-Account: текущий статус (2026-07-06)

**Celery воркеры собирают данные только с 1-го кабинета** для каждой площадки:
- WB: `_wb_client()` читает глобальный `WB_TOKEN_STATISTICS` (сейчас = Аймо)
- Ozon: `_ozon_client()` читает глобальные `OZON_CLIENT_ID` / `OZON_API_KEY`

Per-account токены (`WB_ACCOUNT_1_TOKEN`, `WB_ACCOUNT_2_TOKEN`, `OZON_ACCOUNT_1_*`, `OZON_ACCOUNT_2_*`) прописаны в .env, но не используются воркерами. `beat_schedule.py` содержит одну задачу на тип, без итерации по аккаунтам.

Данные в ClickHouse (2026-07-06):
| Аккаунт | Выручка (30д) | Продажи |
|---------|:-------------:|:-------:|
| Ozon Аймо | 2 545 838 ₽ | 2 545 |
| Ozon ИП | 563 396 ₽ | 627 |
| WB Аймо | 169 613 ₽ | 354 |
| WB ИП | 169 613 ₽ | 354 (дубликат) |

WB Аймо и ИП одинаковы из-за использования одного `WB_TOKEN_STATISTICS`. После переключения токена на Аймо — данные Аймо будут коллектиться корректно, ИП требует доработки мультиаккаунтности.

## Known Issues & Fixes

### "Too many open files" (Errno 24)
**Симптом:** Backend unhealthy, ClickHouse connection fails with "Too many open files"
**Фикс:**
1. `sysctl -w fs.file-max=500000` — системный лимит
2. `docker restart bormostats-clickhouse-1` — сброс подключений ClickHouse
3. `docker restart bormostats-backend-1` — переподключение бэкенда
4. Добавить `ulimits: nofile: 65536` в docker-compose для backend и clickhouse

### Backend 401 for /ready and /ui/
Нормальное поведение: `/ready` требует Basic Auth (от nginx proxy), `/ui/` — защищён Basic Auth.
Пароль для Basic Auth: `admin` / `password` (не BormoStats2026!).
Проверка без auth: `curl -s http://localhost:8101/health` (всегда 200).

### Proxy container missing from docker ps
Бывает, если docker ps ищет через grep — проверяй полный вывод `docker ps -a`. Прокси-контейнер называется `bormostats-proxy-1`.
