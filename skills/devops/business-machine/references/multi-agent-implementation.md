# Реальная реализация мультиагентной системы (18.06.2026)

## Инфраструктура

- Сервер: Linux 5.15, 4GB RAM, 79GB диск, 4GB swap
- Docker: контейнеры hermes-gateway (824MB RAM), acetennis-* (6 шт, ~482MB), stairs-* (3 шт, ~391MB)
- PostgreSQL: внутри acetennis-postgres (Docker), БД `business_machine`
- Доступ к БД: через SSH-туннель к хосту (функции `db_query`/`db_query_file` в `/opt/data/profiles/shared/db_config.sh`)

## Агенты (профили Hermes)

| Профиль | Путь | Режим | Cron |
|---------|------|-------|------|
| default (Гермес) | /opt/data/ | постоянно | — |
| master-keys | /opt/data/profiles/master-keys/ | cron | ежедневно 03:00 |
| keeper | /opt/data/profiles/keeper/ | cron | каждые 15 мин + ежедневно 04:00 + воскресенье 10:00 |
| scout | /opt/data/profiles/scout/ | cron | ежедневно 09:00 |
| chief-programmer | /opt/data/profiles/chief-programmer/ | по запросу | — |

SOUL.md в корне каждого профиля. Gateway у не-Гермес профилей остановлен — агенты общаются через Гермеса.

## База данных

7 таблиц в PostgreSQL `business_machine`:
- `projects` — проекты
- `tasks` — задачи
- `agents` — реестр агентов
- `agent_events` — очередь событий (Хранитель забирает WHERE processed=false)
- `metrics` — метрики проектов
- `finance` — доходы/расходы
- `skills_registry` — реестр навыков Шкафа

Подключение: `source /opt/data/profiles/shared/db_config.sh && db_query "SELECT ..."`  
**⚠️ Для cron-сессий `db_query()` непригодна** (глушит stderr, требует approval). Использовать сырой `sshpass` + динамический поиск контейнера — см. `references/keeper-cron-pitfalls.md`.

## Дашборд

URL: http://hermes.91.132.57.16.nip.io:8085/office/
Данные: `/var/www/dashboard/data.json` (на хосте)
Сбор метрик: `/opt/data/scripts/collect-metrics.py` (cron каждые 5 мин)
Статические поля в `dashboard-data.json`, динамические обновляются коллектором.

## Не-агенты

- **Server Watchdog:** `/opt/data/scripts/server-watchdog.sh`, cron каждые 5 мин, no_agent=true
- **Quality Gate:** `/opt/data/scripts/quality-gate.sh`, вызывается перед деплоем
- **Cloud Code:** `/opt/data/cloud-code/run.py`, инструмент программирования

## Навыки в Шкафу (skills_registry)

- Копирайтинг (active): `/opt/data/profiles/shared/prompts/copywriting.md`
- Дизайн (active): `/opt/data/profiles/shared/prompts/design.md`
- Рекламщик (proposed): заготовка на Этап 11
- CRM (active): протокол через PostgreSQL

## RAM-бюджет

- hermes-gateway: 824 MB (постоянно)
- Агенты по cron: ~200-300 MB временно при пробуждении
- Максимум одновременно: 1 агент + Гермес (~1.1 GB)
- Доступно: 1.7 GB → хватает с запасом
- Swap: 4 GB (почти не используется)
