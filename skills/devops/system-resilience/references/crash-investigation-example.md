# Пример расследования падения системы (24 июня 2026)

**Контекст:** Hermes Agent в Docker-контейнере на VPS (4 vCPU AMD EPYC, 8GB RAM)
**Симптом:** Два падения — основное (25.8ч простоя) и ночное (6.7ч простоя)

## Хронология

| Событие | Время | Длительность |
|---|---|---|
| Большой сбой | 22.06 11:17 → 23.06 13:02 | 25.8ч |
| Средний сбой | 23.06 18:00 → 20:11 | 2.2ч |
| Ночное падение | 23.06 23:27 → 24.06 06:10 | 6.7ч |

## Симптомы в момент краша

- Load average **41-46** на 4 ядра (1150% utilisation)
- dockerd: **35% CPU** (постоянно, не падало)
- systemd-udevd: **12% CPU** + 6-8 children по 3-5% (зациклился)
- Контейнер Hermes убит по SIGTERM от s6-supervise
- Gateway не мог стартануть 3 попытки (двойной запуск PID 119)

## Ход расследования

### Шаг 1: Что показал `dmesg`?
```
dmesg | grep -i "oom\|kill\|panic\|error\|fault"
# Пусто — не OOM, чисто CPU-удушение
```

### Шаг 2: Анализ дампов shutdown-diag
Gateway пишет shutdown diagnostic при SIGTERM — это клад:
```
cat /opt/data/logs/gateway-shutdown-diag.log
```
Там видно loadavg прямо перед смертью (41.76) и состояние процессов.

### Шаг 3: Проверка лимитов контейнера
```bash
# Внутри контейнера:
cat /sys/fs/cgroup/cpu.max
# → "max 100000" — лимита НЕТ!
```
**Это первопричина:** контейнеру разрешено занять все 4 ядра хоста без ограничений.

### Шаг 4: Поиск зомби-сервисов
```bash
# С хоста:
docker service ls
# → acetennis_backend_app: 0/1 replicas
# → acetennis_backend_postgres: 0/1 replicas

docker service ps acetennis_backend_app --format '{{.Name}} {{.CurrentState}} {{.Error}}'
# → Повторяется каждые 5 секунд:
#   acetennis_backend_app.1 Rejected 2 seconds ago "invalid mount config..."
#   acetennis_backend_app.1 Rejected 7 seconds ago "invalid mount config..."
```

Два сервиса долбятся в закрытую дверь 24/7. Каждая попытка — всплеск CPU.
Docker daemon тратит 35% CPU на то, чтобы сказать «нет» и попробовать снова.

### Шаг 5: Что показали `docker stats`
```bash
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'
# → Все живые контейнеры (теннис, лестницы) используют 0-5% CPU
# → Проблема в dockerd, а не в контейнерах
```

### Шаг 6: Анализ времени простоя по БД
```bash
python3 -c "
import sqlite3, datetime
db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()
c.execute('SELECT started_at FROM sessions ORDER BY started_at')
rows = [r[0] for r in c.fetchall()]
prev = None
for r in rows:
    if prev and (r - prev) > 7200:
        gap_h = (r - prev) / 3600
        print(f'GAP {datetime.datetime.fromtimestamp(prev)} -> {datetime.datetime.fromtimestamp(r)} ({gap_h:.1f}h)')
    prev = r
db.close()
"
```

## Что было сделано (исправления)

### 1. Лимиты на контейнер (на ходу, без перезапуска)
```bash
docker update --cpus="2.5" hermes
docker update --memory="6G" --memory-swap="6G" hermes
```

### 2. Удаление зомби-сервисов
```bash
docker service rm acetennis_backend_app acetennis_backend_postgres
```

### 3. Скрипты защиты
- `load-guard.sh` — 3 уровня (green/yellow/red), интеграция в system-maintenance
- `load-watchdog.sh` — cron каждые 5 мин, no_agent=true, логирование в файл

### 4. Пост-краш проверка целостности
- state.db: 16MB, 198 сессий, 4466 сообщений — цела
- FTS5 индексы: пусты (0 записей) — проблема с SQLite сборкой
- Все 11 профилей агентов: SOUL.md на месте
- Сейф ключей: 14 ключей
- Cron: 13 задач, 2 удалено (скрипты не найдены), 3 с ошибками (починены)

## Результат

Load average упал с **12.38 → 6.21** за 30 секунд после удаления зомби-сервисов.
Полное восстановление нагрузки ожидается через 5-15 минут (падение 15-min load average).

## Важные выводы

1. **Отсутствие CPU-лимита** — главная причина уязвимости. Контейнер может занять хоть 100% хоста.
2. **Docker Swarm на одном хосте** — создаёт избыточную нагрузку (raft, reconciliation, сервисы).
   Лучше использовать docker-compose.
3. **systemd-udevd** — если ест >5% CPU, значит зациклилось udev-правило (проверить `udevadm monitor`).
4. **Сайты могут сломаться** после удаления Traefik/Swarm — всегда проверять `curl -sI`.
5. **FTS5 может не перестроиться** после краша — поиск по сессиям не работает, но данные в БД целы.
6. **Проверь gateway.log первым делом** — в нём видны последние сообщения пользователей. Если падение на стороне хостинга, команда могла уже обсудить причину в супергруппе, и это будет в логе. Пример: сообщение «Сервер у нас падал» с ответом «Насколько я знаю, эта причина была на стороне хостинга.» — сразу даёт ответ без глубокого расследования.
