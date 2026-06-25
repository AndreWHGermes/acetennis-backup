#!/usr/bin/env bash
# =============================================================
# load-guard.sh — Защита от перегрузки Hermes контейнера
# =============================================================
# Запускается перед любыми тяжёлыми операциями:
#   if ! /opt/data/scripts/load-guard.sh; then
#     echo "Система перегружена, жду..."
#     exit 1
#   fi
# =============================================================

set -e

# Пороги срабатывания
CPU_LOAD_WARN=3.0      # Load average > 3.0 → жёлтый режим
CPU_LOAD_CRIT=5.0      # Load average > 5.0 → красный, не запускать
HERMES_PROC_WARN=3     # Больше 3 процессов Hermes gateway → жёлтый
HERMES_PROC_CRIT=5     # Больше 5 → красный

# 1. CPU load average (1 min)
LOAD_1=$(cat /proc/loadavg | awk '{print $1}')
LOAD_FLOAT=$(echo "$LOAD_1" | cut -d. -f1)

# 2. Количество процессов Hermes gateway
HERMES_COUNT=$(ps aux | grep -c "[h]ermes.*gateway run")

# 3. Количество активных bash-сессий (признак работы)
ACTIVE_SHELLS=$(ps aux | grep -c "[b]ash.*hermes-snap")

# === Решение ===
LEVEL="green"
REASON=""

if [ "$LOAD_FLOAT" -ge "$(echo $CPU_LOAD_CRIT | cut -d. -f1)" ]; then
    LEVEL="red"
    REASON="CPU load $LOAD_1 > crit $CPU_LOAD_CRIT"
elif [ "$HERMES_COUNT" -ge "$HERMES_PROC_CRIT" ]; then
    LEVEL="red"
    REASON="$HERMES_COUNT Hermes gateways > crit $HERMES_PROC_CRIT"
elif [ "$LOAD_FLOAT" -ge "$(echo $CPU_LOAD_WARN | cut -d. -f1)" ]; then
    LEVEL="yellow"
    REASON="CPU load $LOAD_1 > warn $CPU_LOAD_WARN"
elif [ "$HERMES_COUNT" -ge "$HERMES_PROC_WARN" ]; then
    LEVEL="yellow"
    REASON="$HERMES_COUNT Hermes gateways > warn $HERMES_PROC_WARN"
fi

# Вывод JSON для машинной обработки
echo "{\"level\":\"$LEVEL\",\"load_1m\":$LOAD_1,\"hermes_processes\":$HERMES_COUNT,\"active_shells\":$ACTIVE_SHELLS,\"reason\":\"$REASON\"}"

# Код возврата:
# 0 = зелёный — можно работать
# 1 = жёлтый — можно, но осторожно
# 2 = красный — стоп, система перегружена
case "$LEVEL" in
    green)  exit 0 ;;
    yellow) exit 1 ;;
    red)    exit 2 ;;
esac
