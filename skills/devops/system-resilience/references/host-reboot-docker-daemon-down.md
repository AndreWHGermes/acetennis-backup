# Хост перезагрузился, Docker daemon не стартанул (27 июня 2026)

**Контекст:** VPS на хостинге (Ubuntu 22.04) перезагрузился. Hermes контейнер поднялся, Docker daemon на хосте — нет.

**Симптом:** Все сайты таймаутятся, Caddy отвечает 301 → HTTPS, но бэкенды молчат.

## Хронология

| Событие | Время | 
|---------|-------|
| Boot хоста | 2026-06-27 02:52 UTC |
| Hermes запущен | 2026-06-27 02:52 UTC (uptime 3:42) |
| Обнаружено | 2026-06-27 ~06:35 UTC |

## Диагностика

### Шаг 1: uptime и who -b

```bash
uptime
# → 3:42  — контейнер недавно стартанул
who -b
# → system boot Jun 27 02:52  — хост перезагружался
```

Если `uptime` контейнера ≈ времени с `who -b` — был ребут хоста, а не просто рестарт контейнера.

### Шаг 2: Docker daemon

```bash
docker ps -a 2>/dev/null
# → Cannot connect to the Docker daemon at unix:///var/run/docker.sock. 
#   Is the docker daemon running?
```

**Важно:** внутри контейнера Hermes нет docker.sock (не примонтирован). SSH ключи в `~/.ssh/` могут не подходить к хосту (они для GitHub, не для SSH). Если нет доступа к хосту — диагноз ставится косвенно.

### Шаг 3: Проверка сервисов снаружи

Если Docker не отвечает — все Docker-контейнеры упали. Проверить можно через HTTP:

```bash
# Caddy (на хосте, не в Docker) — должен отвечать
curl -s -o /dev/null -w "%{http_code}" http://acetennis.ru
# → 301 OK — Caddy жив

# Docker-сервисы — все таймаут
curl -s --connect-timeout 3 http://acetennis.ru:8088
# → timeout (нет контейнера)
curl -s --connect-timeout 3 http://acetennis.ru:8095
# → timeout (нет контейнера)
```

**Диагноз:** Caddy работает на хосте, все Docker-сервисы упали → Docker daemon не запущен.

### Шаг 4: Внутренние сервисы контейнера

Проверить, что Hermes infrastructure жива:

```bash
# YoNote MCP
ps aux | grep yonote | grep -v grep
# → /usr/local/bin/node ... yonote-dist/index.js — работает (PID 308)

# Cron
python3 -c "import json; data=json.load(open('/opt/data/cron/jobs.json')); print(f'Jobs: {len(data.get(\"jobs\",[]))}', [j.get('last_status','') for j in data.get('jobs',[]) if j.get('enabled')][:5])"

# RAG (ChromaDB) — обычно не в Docker, но мог упасть после ребута
curl -s http://localhost:8769/health
# → timeout — RAG тоже упал, нужно перезапустить
```

### Шаг 5: Логи краша

```bash
# Лог gateway — последние строки покажут, когда он стартанул
tail -5 /opt/data/logs/gateway.log
# → 2026-06-27 02:53:19 — старт после ребута

# Сообщения от других пользователей могут прояснить причину
grep "inbound message" /opt/data/logs/gateway.log | tail -5
# → может быть: "Сервер у нас падал" / "причина на стороне хостинга"
# Команда могла уже всё обсудить в супергруппе
```

### Шаг 6: Системные метрики

```bash
df -h /     # диск
free -h     # RAM
cat /proc/loadavg  # нагрузка
ps aux | grep -c "[h]ermes"  # процессы Hermes
```

## Что делать

1. **Поднять Docker на хосте:** `ssh root@host "systemctl start docker"` (или `service docker start`)
2. **После старта Docker** — все контейнеры с `restart: unless-stopped` поднимутся сами
3. **Проверить RAG (ChromaDB):** если он не в Docker — перезапустить скриптом
4. **Проверить сайты:** `curl -sI http://acetennis.ru:8088` и т.д.
5. **Проверить cron:** `python3 -c "import json; data=json.load(open('/opt/data/cron/jobs.json')); [print(j['name'], j['last_status']) for j in data['jobs']]"`

## Важные выводы

1. **Docker daemon не всегда стартует после ребута хоста** — зависит от конфигурации systemd и состояния хоста
2. **Из контейнера Hermes нет доступа к хостовому Docker** — это архитектурное ограничение
3. **Caddy работает на хосте напрямую** (не в Docker) — поэтому он выживает при ребуте
4. **Все остальные сервисы в Docker** — падают при ребуте хоста
5. **Проверка gateway.log даёт ответ быстрее глубокого расследования** — другие пользователи могли уже обсудить причину
