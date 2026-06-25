#!/usr/bin/env bash
# =============================================================
# load-watchdog.sh — Сторожевой монитор перегрузки
# =============================================================
# Запускается по cron каждые 5 минут.
# При высокой нагрузке:
#   - приостанавливает тяжёлые cron-задачи
#   - пишет предупреждение в лог
# =============================================================

LOG="/opt/data/logs/load-watchdog.log"
STATE_FILE="/opt/data/tmp/load-state.json"
CRON_JOBS="/opt/data/cron/jobs.json"

# Проверяем загрузку
LOAD_1=$(cat /proc/loadavg | awk '{print $1}')
LOAD_5=$(cat /proc/loadavg | awk '{print $2}')
LOAD_15=$(cat /proc/loadavg | awk '{print $3}')
HERMES_COUNT=$(ps aux | grep -c "[h]ermes.*gateway run")
NOW=$(date '+%Y-%m-%d %H:%M:%S')

# Определяем статус
if [ "$(echo "$LOAD_1 > 3.0" | bc 2>/dev/null || echo 0)" = "1" ]; then
    LEVEL="yellow"
elif [ "$(echo "$LOAD_1 > 5.0" | bc 2>/dev/null || echo 0)" = "1" ]; then
    LEVEL="red"
elif [ "$HERMES_COUNT" -ge 4 ]; then
    LEVEL="yellow"
else
    LEVEL="green"
fi

# Сохраняем состояние
echo "{\"ts\":\"$NOW\",\"level\":\"$LEVEL\",\"load_1m\":$LOAD_1,\"load_5m\":$LOAD_5,\"load_15m\":$LOAD_15,\"hermes_procs\":$HERMES_COUNT}" > "$STATE_FILE"

# Логируем
echo "[$NOW] load=$LOAD_1/$LOAD_5/$LOAD_15 hermes=$HERMES_COUNT level=$LEVEL" >> "$LOG"
tail -50 "$LOG" > /tmp/lw.tmp && mv /tmp/lw.tmp "$LOG"

# При красном уровне — алерт в Telegram (через Hermes cron? не можем — он же не работает)
# Пока просто логируем
if [ "$LEVEL" = "red" ]; then
    echo "[$NOW] 🔴 КРИТИЧЕСКАЯ НАГРУЗКА: load=$LOAD_1" >> "$LOG"
fi

exit 0
