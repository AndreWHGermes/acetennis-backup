#!/bin/bash
# Infrastructure Monitor — проверка целостности системы
# Запуск: */5 * * * * /bin/bash /opt/data/scripts/infrastructure_monitor.sh

LOG_FILE="/opt/data/state/infrastructure_monitor.log"
STATE_DIR="/opt/data/state"
PROFILES_DIR="/opt/data/profiles"
ERRORS=0

echo "[$(date -Iseconds)] Infrastructure Monitor: старт" >> "$LOG_FILE"

# Проверка профилей
for profile in critic synthesizer scout rlm-analyst copywriter designer keeper chief-programmer master-keys cto; do
    if [ ! -f "$PROFILES_DIR/$profile/SOUL.md" ]; then
        echo "⚠️ Профиль $profile отсутствует" | tee -a "$LOG_FILE"
        ERRORS=$((ERRORS + 1))
    fi
done

# Проверка state-файлов
for file in project_state.json opportunities.json agent_performance.json system_events.log failed_tasks.json; do
    if [ ! -f "$STATE_DIR/$file" ]; then
        echo "⚠️ Файл $file отсутствует" | tee -a "$LOG_FILE"
        ERRORS=$((ERRORS + 1))
    fi
done

# Проверка доступности state.db
if [ ! -f "/opt/data/state.db" ]; then
    echo "⚠️ state.db отсутствует" | tee -a "$LOG_FILE"
    ERRORS=$((ERRORS + 1))
fi

# Проверка secure-vault
if [ ! -f "/opt/data/secure-vault/README.md" ]; then
    echo "⚠️ secure-vault недоступен" | tee -a "$LOG_FILE"
    ERRORS=$((ERRORS + 1))
fi

# Проверка бэкапов
BACKUP_DIR="/opt/data/backups"
if [ -d "$BACKUP_DIR" ]; then
    RECENT_BACKUPS=$(find "$BACKUP_DIR" -name "state.db.*" -mtime -1 2>/dev/null | wc -l)
    if [ "$RECENT_BACKUPS" -eq 0 ]; then
        echo "⚠️ Нет свежих бэкапов state.db за последние 24ч" | tee -a "$LOG_FILE"
        ERRORS=$((ERRORS + 1))
    fi
fi

# Итог
if [ "$ERRORS" -eq 0 ]; then
    echo "✅ Infrastructure Monitor: всё в порядке" >> "$LOG_FILE"
else
    echo "🔴 Infrastructure Monitor: $ERRORS проблем(ы)" >> "$LOG_FILE"
fi

# Ограничение лога (последние 100 строк)
tail -100 "$LOG_FILE" > "${LOG_FILE}.tmp" && mv "${LOG_FILE}.tmp" "$LOG_FILE"
