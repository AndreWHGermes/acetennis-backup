---
name: system-resilience
description: >-
  Prevent and diagnose system overloads on Linux/Docker hosts. Covers container
  resource limits, load guard systems, zombie Swarm service cleanup, crash
  diagnostics, and runaway-process detection. Designed for agent containers
  that share a host with other workloads.
tags:
  - docker
  - cpu
  - load
  - crash
  - swarm
  - limits
  - watchdog
---

# System Resilience — защита от перегрузок и падений

## Когда использовать

- Система упала / контейнер перезапустился — нужно понять почему
- Высокая нагрузка CPU (load average > 3-4 на 4 ядра)
- Docker daemon жрёт CPU
- Нужно поставить лимиты на контейнер, чтобы не сожрал весь хост
- Висят «зомби-сервисы», которые постоянно перезапускаются

## TL;DR — что проверить первым делом

### Контейнер без лимитов?
```bash
ssh host docker inspect <container> --format '{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}'
# 0 0 = нет лимитов!
```

### Есть Swarm-сервисы, которые постоянно падают?
```bash
ssh host docker service ls  # ищём 0/1 или 0/2 реплики
ssh host docker service ps <name> --format '{{.Name}} {{.CurrentState}} {{.Error}}'
```

### systemd-udevd или dockerd едят CPU?
```bash
ssh host ps aux | grep -E 'udevd|dockerd'
```

## Фаза 1: Диагностика причины перегрузки

### Проверка лимитов контейнера
Контейнер без CPU-лимита может занять все ядра хоста:
```bash
# Внутри контейнера
cat /sys/fs/cgroup/cpu.max
# Если "max 100000" — лимита НЕТ

# С хоста
docker inspect <container> --format '{{json .HostConfig}}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'CPUs={d.get(\"NanoCpus\",0)/1e9} Mem={d.get(\"Memory\",0)/1024/1024} MB')"
```

### Источники высокой нагрузки (по убыванию вероятности)

1. **Docker Swarm «зомби»** — сервисы с 0 реплик, постоянно пытающиеся перезапуститься
   - Признак: dockerd > 20% CPU, `docker service ls` показывает 0/1 реплики
   - Каждая неудачная попытка перезапуска — всплеск CPU
2. **systemd-udevd в цикле** — обработчик устройств зациклился (обычно из-за кривого udev-правила)
3. **s6-supervised gateway профили** — постоянно работающие Hermes профили (chief-programmer, rlm-analyst, business-assistant, growth-agent), каждый жрёт ~50% CPU и ~120MB RAM. Признак: `ps aux | grep "[h]ermes.*-p.*gateway"`, проверка `/run/service/gateway-*`. **Решение:** заменить run-скрипт на заглушку `sleep 86400`, см. раздел «s6-супервизируемые gateway профили».
4. **Много параллельных сессий агента** — каждая сессия использует Python + API-вызовы
5. **Docker daemon overhead** — Swarm raft consensus, перебалансировка

### Как найти зомби-сервисы
```bash
# Список всех сервисов
docker service ls

# Детали конкретного (статус + ошибка)
docker service ps <name> --format '{{.Name}} {{.CurrentState}} {{.Error}}'

# Если ошибка "invalid mount config" или "pull access denied"
# и сервис пытается перезапускаться каждые 5-10 секунд — это зомби
```

## Фаза 2: Применение ресурсных лимитов

### На ходу (без перезапуска)
```bash
# CPU limit (2.5 из 4 ядер)
docker update --cpus="2.5" <container>

# Memory limit (ВАЖНО: memory + memory-swap ОДНИМ ВЫЗОВОМ)
docker update --memory="6G" --memory-swap="6G" <container>
```

**PITFALL:** Memory limit нельзя поставить отдельно от memory-swap. Ошибка:
```
Error: Memory limit should be smaller than already set memoryswap limit
```
Решение: всегда ставь `--memory` и `--memory-swap` одним вызовом.

### В docker-compose.yml
```yaml
services:
  gateway:
    deploy:
      resources:
        limits:
          cpus: "2.5"
          memory: 6G
        reservations:
          cpus: "0.5"
          memory: 2G
```

### Правило большого пальца
На 4-ядерном VPS: контейнеру агента не больше **2.5 CPU**, чтобы у хоста всегда было минимум 1 ядро на систему + другие контейнеры.

## Фаза 3: Load Guard — защита от перегрузки

Создай скрипт `load-guard.sh`, который проверяет текущую нагрузку и возвращает код:

```bash
# Пороги
CPU_LOAD_WARN=3.0    # load > 3 → жёлтый
CPU_LOAD_CRIT=5.0    # load > 5 → красный

LOAD_1=$(cat /proc/loadavg | awk '{print $1}')
HERMES_COUNT=$(ps aux | grep -c "[h]ermes.*gateway run")

# Возврат: 0=зелёный 1=жёлтый 2=красный
# JSON-вывод: {"level":"...","load_1m":...,"hermes_processes":...}
```

### Интеграция
- **system-maintenance.sh**: вызывает load-guard, при yellow/red пропускает некритичные задачи
- **cron**: добавить load-watchdog.sh (no_agent=true, каждые 5 мин) для пассивного мониторинга

## Фаза 4: Удаление зомби-сервисов

```bash
# Убедись что сервис не нужен (работающие аналоги есть)
docker service inspect <name> --format '{{.Spec.Name}} {{.Endpoint.Spec.Mode}}'

# Удали
docker service rm <name> <name2>
```

## Pitfalls

- **MemorySwap**: в Docker нельзя обновить memory без memory-swap — всегда ставь вместе
- **Swarm vs Compose**: Swarm-сервисы и Compose-контейнеры — разные сущности. `docker service ls` ≠ `docker ps`
- **Не путай нагрузку контейнера и хоста**: `docker stats` показывает только внутри контейнера
- **load average ≠ CPU%**: load 10 на 4 ядрах — очередь из 10 процессов, CPU может быть 60% (не 1000%)
- **После удаления Traefik/Swarm service**: проверь что Caddy/nginx перенастроены, иначе сайты могут отвечать пустотой
- **Docker daemon не запущен после ребута хоста — нет доступа из контейнера**: Из контейнера Hermes docker.sock не примонтирован, SSH ключи `~/.ssh/` обычно для GitHub, а не для хоста. **Косвенный диагноз:** Caddy отвечает (живёт на хосте вне Docker), но все Docker-сервисы таймаутятся. `who -b` показывает время ребута. Единственное решение — попросить пользователя поднять Docker на хосте (`systemctl start docker`). См. `references/host-reboot-docker-daemon-down.md`.

## Verification

После применения лимитов и удаления зомби:
```bash
# Проверить лимиты
docker inspect <c> --format '{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}'
ssh host cat /proc/loadavg
docker service ls | grep -c "0/"
ssh host ps aux | grep dockerd
```bash
# Проверить что сайты всё ещё работают (после удаления Swarm/Traefik!)
curl -sI http://example.com 2>/dev/null
# Если Content-Length: 0 — маршрутизация сломана, нужно обновить Caddy/nginx
```

## s6-супервизируемые gateway профили

s6 может запускать gateway разных профилей Hermes как постоянные демоны. Каждый такой процесс жрёт ~50% CPU и ~120MB RAM.

```bash
# Найти все gateway s6-сервисы
ls /run/service/ | grep gateway
ps aux | grep "[h]ermes.*-p.*gateway"
cat /run/service/gateway-<profile>/type  # longrun
```

**Проблема:** gateway профили (chief-programmer, rlm-analyst, business-assistant, growth-agent и др.) вызываются через delegate_task on-demand. Запуск их как перманентных демонов — ошибка.

**Решение:**
```bash
# 1. Заменить run-скрипт на заглушку
echo '#!/usr/bin/env bash
exec sleep 86400' > /run/service/gateway-<profile>/run
chmod +x /run/service/gateway-<profile>/run
# 2. Down-флаг
echo "down" > /run/service/gateway-<profile>/down
# 3. Убить процесс
kill -9 $(pgrep -f "hermes -p <profile> gateway" 2>/dev/null)
```

**Важно:** просто kill не поможет — s6 перезапустит. Только замена run-скрипта на sleep решает проблему. И не забудь пропатчить fixic.sh (check_s6_gateways).

## Фаза 0: Расследование перед перезапуском

**Правило:** Никогда не перезапускать процесс вслепую. При падении/зависании — сначала диагностика.

### Почему это важно

Пользователь явно сформулировал: «Стоп. Не запускай процессы — разберись в ситуации». Повторный запуск без расследования приводит к:
- Потере контекста (логи перезаписываются/s6 удаляет)
- Повторению той же ошибки
- Невозможности найти root cause

### Протокол «Стоп → Диагностика → Решение»

1. **СТОП** — не запускать процесс повторно
2. **Собрать данные:**
   - Логи процесса (`process log`, `tail`)
   - Код возврата: exit 137 = SIGKILL, 143 = SIGTERM, 1 = ошибка
   - Системные логи: `dmesg | grep -i kill`, `journalctl`, OOM killer
   - Ресурсы: `free -h`, `ulimit -n`, `df -h`
3. **Проанализировать:**
   - Что изменилось перед падением? (конфиги, код, окружение)
   - Есть ли бесконечные циклы? (daemon-потоки, `while True` без флага выхода)
   - Есть ли утечка ресурсов? (сокеты, file descriptors, aiohttp ClientSession на каждый запрос)
   - Работают ли связанные сервисы? (API, БД)
4. **Устранить причину** — патч кода, конфига, окружения
5. **Только после этого — перезапустить**

### Типовые причины зависания Telegram-ботов

| Симптом | Exit code | Вероятная причина |
|---------|-----------|-------------------|
| Процесс жив, но не отвечает | — | Бесконечный daemon-поток (retry loop, `while True` без условия выхода) |
| SIGKILL через 30-60 мин | 137 | Утечка file descriptors (новая aiohttp ClientSession на каждый запрос). Лимит `ulimit -n` = 1024 |
| SIGKILL без OOM killer в dmesg | 137 | Ручное `kill -9` из-за зависания процесса |
| ConnectionError на API | 1 | API недоступен (порт занят, auth required) |

## Пост-краш: проверка целостности системы

После падения контейнера обязательно проверить:

### Шаг 0: Был ли это рестарт хоста или только контейнера?

```bash
# Uptime контейнера
uptime

# Когда перезагружался хост
who -b

# Работает ли Docker daemon (после рестарта хоста он часто не стартует)
docker ps -a 2>/dev/null || echo "Docker daemon не запущен — нужно поднять на хосте"
```

Если `who -b` показывает время в пределах последних часов — хост перезагружался, и Docker мог не стартануть автоматически. Это причина, а не следствие.

### Шаг 1: Что говорят логи о самом падении

```bash
# Gateway лог — последние строки перед падением
tail -50 /opt/data/logs/gateway.log

# Diagnostic логи (пишутся при SIGTERM от s6)
cat /opt/data/logs/gateway-shutdown-diag.log 2>/dev/null
cat /opt/data/logs/gateway-exit-diag.log 2>/dev/null

# Load watchdog (если есть)
tail -20 /opt/data/logs/load-watchdog.log 2>/dev/null
```

**Важно:** если падение было на стороне хостинга, в gateway.log могут быть сообщения от других пользователей, которые уже всё выяснили и обсудили. Проверь последние сообщения в gateway.log — они покажут, знает ли команда о причине. Полный пример такого кейса — см. `references/host-reboot-docker-daemon-down.md`.

### Каскадный эффект переполненного диска (97%+)

Когда диск заполняется до 97%+, падения выглядят неочевидно — ошибки идут каскадом через разные подсистемы:

1. **Первичная причина:** диск полон → SQLite не может писать WAL
2. **Симптом в gateway.log:** `sqlite3.OperationalError: disk I/O error` (kanban, state.db)
3. **Вторичные симптомы:**
   - `model provider failed after retries` — API-вызовы к LLM падают, т.к. сессия не может сохранить контекст
   - `Transient agent failure` — гейтвей пытается сохранить сообщение, но не может
   - `Skipping transcript persistence for context-overflow failure` — сессия застревает в цикле
4. **Пользователь видит:** «Не отвечает», «Ошибка 502», «⚠️ The model provider failed»

**Лечение (в порядке действий):**

1. Освободить диск (см. `server-cleanup` skill)
2. Перезапустить гейтвей (`s6-supervise/service-manager` или `hermes gateway run --replace`)
3. Восстановить «залипшие» сессии (см. раздел «Восстановление залипшей сессии после краша» выше)
4. Проверить что Cron-задачи не застряли с `disk I/O error`

**Ключевой урок:** Ошибка модели ≠ проблема с моделью. При падении API всегда проверяй диск в первую очередь (`df -h`).

### База данных (state.db)
```bash
# Размер и целостность
ls -la /opt/data/state.db*

# FTS5 индексы (могут не перестроиться после краша)
python3 -c "import sqlite3; db=sqlite3.connect('/opt/data/state.db'); c=db.cursor(); c.execute('SELECT count(*) FROM messages_fts_data'); print(f'FTS5 entries: {c.fetchone()[0]}')"
# Если 0 — поиск по сессиям не работает, но данные в messages целы

# Количество сессий и сообщений
python3 -c "import sqlite3; db=sqlite3.connect('/opt/data/state.db'); c=db.cursor(); c.execute('SELECT count(*) FROM sessions'); print(f'Sessions: {c.fetchone()[0]}'); c.execute('SELECT count(*) FROM messages'); print(f'Messages: {c.fetchone()[0]}')"
```

### Профили агентов
```bash
# Все SOUL.md на месте
find /opt/data/profiles -name "SOUL.md" -not -path "*/cache/*" | sort
# Все профили с ненулевым размером
for p in /opt/data/profiles/*/; do echo "$(basename $p): $(stat -c%s "$p/SOUL.md" 2>/dev/null || echo 0) bytes"; done
```

### Сейф ключей
```bash
python3 -c "import json; d=json.load(open('/opt/data/vault/keys.json')); print(f'Keys: {len(d.get(\"keys\",{}))}')"
```

### Проверка Docker daemon

После хостовой перезагрузки Docker часто не стартует автоматически:

```bash
# Внутри контейнера (если есть docker.sock)
docker ps -a 2>/dev/null

# С хоста через SSH
ssh root@host "docker ps -a --format 'table {{.Names}}\t{{.Status}}'"
```

Если Docker daemon не запущен — все контейнеры (WordPress, сайты, базы) упали. Поднять: `ssh root@host "systemctl start docker"`.

### Cron-задачи
```bash
# Проверить какие с ошибками
python3 -c "import json; data=json.load(open('/opt/data/cron/jobs.json')); [print(j.get('name',''), j.get('last_status','')) for j in data.get('jobs',[]) if j.get('last_status') == 'error']"
```

### Восстановление «залипшей» сессии после краша (context-overflow loop)

После переполнения диска или жёсткого краша гейтвея сессия может войти в бесконечный цикл: каждое новое сообщение в топике падает с `"Skipping transcript persistence for context-overflow failure"`. Гейтвей не может сохранить контекст, агент не отвечает, сессия заблокирована.

**Причина:** Сессия осталась с `resume_pending: true` и `resume_reason: restart_interrupted`, но контекст раздут (1.2+ MB дампов) и не помещается в transcript. Каждая попытка ответить обваливается, гейтвей падает в тот же цикл.

**Признаки в гейтвей-логах:**
```
Skipping transcript persistence for context-overflow failure in session <id> to prevent session growth loop.
```

**Восстановление:**

1. **Проверить состояние сессии:**
```bash
python3 -c "
import json
with open('/opt/data/sessions/sessions.json') as f:
    data = json.load(f)
# Найти по chat_id:thread_id
key = 'agent:main:telegram:group:-1003989457196:7295'
if key in data:
    s = data[key]
    print(f'session_id: {s.get(\"session_id\")}')
    print(f'resume_pending: {s.get(\"resume_pending\")}')
    print(f'resume_reason: {s.get(\"resume_reason\")}')
    print(f'expiry_finalized: {s.get(\"expiry_finalized\")}')
    print(f'suspended: {s.get(\"suspended\")}')
    print(f'last_prompt_tokens: {s.get(\"last_prompt_tokens\")}')
"
```

2. **Отметить сессию как завершённую (expired + suspended):**
```python
import json
with open('/opt/data/sessions/sessions.json') as f:
    data = json.load(f)
key = 'agent:main:telegram:group:-1003989457196:7295'
if key in data:
    data[key]['expiry_finalized'] = True
    data[key]['suspended'] = True
    data[key]['resume_pending'] = False
with open('/opt/data/sessions/sessions.json', 'w') as f:
    json.dump(data, f, indent=2)
```

3. **Удалить дампы «залипшей» сессии:**
```bash
# Найти их:
ls -lh /opt/data/sessions/request_dump_<session_id>_*.json
# Удалить:
rm -f /opt/data/sessions/request_dump_<session_id>_*.json
```

4. **Результат:** При следующем сообщении в топике стартует **новая чистая сессия**. Данные предыдущего диалога (state.db, session_search) не теряются — сбрасывается только активная сессия в памяти.

**Pitfall:** Не удаляй весь `sessions.json` — только конкретную залипшую запись (или отметь её как expired). В `sessions.json` живут и другие активные сессии.
