# Docker Watchdog — Известные Проблемы и Решения

**Дата:** 2026-06-23
**Источник:** Сессия диагностики server-watchdog на acetennis.ru

## Проблема: Load Average Показывает Хост, а не Контейнер

`/proc/loadavg` внутри Docker-контейнера отражает нагрузку **всего хоста**, а не только этого контейнера. Это особенность ядра Linux — load average не изолирован по namespace.

### Симптомы на acetennis.ru

| Метрика | Значение | Вывод |
|---------|----------|-------|
| Load average (1-min) | 6.29 — 7.39 | ❌ Высокий |
| CPU idle | 93% | ✅ Низкая загрузка |
| IOWait | 0% | ✅ Нет дискового ожидания |
| D-state процессы | 0 | ✅ Нет блокировок |
| RAM | 2.3/7.9 GB (30%) | ✅ Норма |
| Диск | 80% | ✅ Норма |

**Вывод:** Watchdog бил ложную тревогу — хост под нагрузкой от других контейнеров, но сам Hermes работал нормально.

### Исправление для no_agent watchdog скрипта

Вместо хостового loadavg используйте cgroup CPU metrics:

```bash
#!/bin/bash
# 🖥️ Server Watchdog — v2 (Docker-aware)
set -euo pipefail

DISK_THRESHOLD=90
MEM_THRESHOLD=90

# ─── Реальная CPU загрузка контейнера через cgroup ───
CGROUP_USAGE_BEFORE=$(cat /sys/fs/cgroup/cpu/cpuacct.usage 2>/dev/null || echo 0)
sleep 1
CGROUP_USAGE_AFTER=$(cat /sys/fs/cgroup/cpu/cpuacct.usage 2>/dev/null || echo 0)

if [ "$CGROUP_USAGE_BEFORE" != "0" ] && [ "$CGROUP_USAGE_AFTER" != "0" ]; then
  DELTA=$(( CGROUP_USAGE_AFTER - CGROUP_USAGE_BEFORE ))  # nanoseconds
  # CPU % за 1 секунду на 1 ядро
  CPU_PCT=$(echo "scale=1; $DELTA / 10000000" | bc 2>/dev/null || echo 0)
  CORES=$(nproc)
  echo "🧠 CPU контейнера: ${CPU_PCT}% (из $CORES ядер)"
fi

# ─── Или упрощённо: CPU % процессов внутри контейнера ───
HERMES_CPU=$(ps aux | grep '[h]ermes gateway' | awk '{sum+=$3} END {print sum}')
echo "🔧 Hermes gateway CPU: ${HERMES_CPU:-0}%"

# ─── Проверка диска ───
DISK_USAGE=$(df / | awk 'NR==2 {gsub(/%/,""); print $5}')
if [ "$DISK_USAGE" -ge "$DISK_THRESHOLD" ]; then
  echo "⚠️ ДИСК: ${DISK_USAGE}% занято (порог: ${DISK_THRESHOLD}%)"
fi

# ─── Проверка памяти ───
MEM_TOTAL=$(free -m | awk '/^Mem:/ {print $2}')
MEM_USED=$(free -m | awk '/^Mem:/ {print $3}')
MEM_PCT=$(( MEM_USED * 100 / MEM_TOTAL ))
if [ "$MEM_PCT" -ge "$MEM_THRESHOLD" ]; then
  echo "⚠️ ПАМЯТЬ: ${MEM_PCT}% занято (${MEM_USED}MB / ${MEM_TOTAL}MB, порог: ${MEM_THRESHOLD}%)"
fi

# ─── Docker-контейнеры (только если доступен) ───
if command -v docker &>/dev/null && docker info &>/dev/null 2>&1; then
  RESTARTING=$(docker ps -a --filter "status=restarting" --format '{{.Names}}' 2>/dev/null || true)
  if [ -n "$RESTARTING" ]; then
    echo "🔄 Перезапускающиеся контейнеры:"
    echo "$RESTARTING" | sed 's/^/  - /'
  fi
  DEAD=$(docker ps -a --filter "status=dead" --format '{{.Names}}' 2>/dev/null || true)
  if [ -n "$DEAD" ]; then
    echo "💀 Мёртвые контейнеры:"
    echo "$DEAD" | sed 's/^/  - /'
  fi
fi

# ─── Время работы ───
UPTIME_SEC=$(awk '{print int($1)}' /proc/uptime 2>/dev/null || echo 0)
if [ "$UPTIME_SEC" -lt 300 ]; then
  echo "🔄 Сервер перезагружен: $(uptime -s 2>/dev/null || echo 'неизвестно')"
fi

exit 0
```

## Проблема: Docker CLI недоступен внутри контейнера

Hermes внутри Docker-контейнера не может выполнять `docker ps`, если не подмонтирован `/var/run/docker.sock`.

**Симптом:** Команды docker молча падают, скрипт не сообщает об ошибке (из-за `2>/dev/null || true`).

**Решение:** 
1. Проверять доступность Docker перед вызовом: `docker info &>/dev/null 2>&1`
2. Если нужно управлять хостовыми контейнерами — подмонтировать Docker socket при старте контейнера:
   ```yaml
   volumes:
     - /var/run/docker.sock:/var/run/docker.sock
   ```
3. Или использовать SSH-доступ к хосту (если настроены ключи)
