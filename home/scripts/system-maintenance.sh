#!/bin/bash
# 🛠️ System Maintenance — объединённый скрипт обслуживания сервера
# no_agent = true, запуск каждые 10 минут
# Выполняет задачи ТОЛЬКО когда сервер свободен
# Заменяет: infrastructure-monitor + recovery-worker + andre-stair-watchdog

set -euo pipefail

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================
LOAD_MAX=3.0           # Порог нагрузки для некритичных задач
HERMES_CPU_MAX=10      # Порог CPU Hermes (если выше — сессия активна)
STAIR_PORT=8770        # Порт слушателя лестниц
LOG_FILE="/opt/data/state/system-maintenance.log"
STATE_DIR="/opt/data/state"
PROFILES_DIR="/opt/data/profiles"
FAILED_FILE="$STATE_DIR/failed_tasks.json"
BACKUP_DIR="/opt/data/backups"

# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================
log() { echo "[$(date -Iseconds)] $*"; }

# ============================================================
# ФАЗА 1: LOAD GUARD — решаем, можно ли работать
# ============================================================
log "=== System Maintenance ==="

LOAD=$(cat /proc/loadavg | awk '{print $1}')
LOAD_INT=${LOAD%.*}
HERMES_CPU=$(ps aux | grep "hermes gateway" | grep -v grep | awk '{print $3}' | head -1 || echo "0")

IS_BUSY=false
IS_CRITICAL=false

# Проверка нагрузки CPU
if [ "$LOAD_INT" -ge 3 ]; then
    IS_BUSY=true
    log "⚠️  Нагрузка CPU: $LOAD — пропускаем некритичные задачи"
fi

# Проверка активности Hermes (идёт разговор)
if command -v bc &>/dev/null; then
    HERMES_CPU_INT=${HERMES_CPU%.*}
    if [ "${HERMES_CPU_INT:-0}" -ge "$HERMES_CPU_MAX" ]; then
        IS_BUSY=true
        log "💬 Hermes активен (CPU: ${HERMES_CPU}%) — пропускаем некритичные задачи"
    fi
fi

# ============================================================
# ФАЗА 2: КРИТИЧНЫЕ ПРОВЕРКИ (всегда, даже при высокой нагрузке)
# ============================================================
log "--- Критичные проверки ---"

# 1. Stair Watchdog — проверка порта 8770
if timeout 3 bash -c "echo > /dev/tcp/localhost/$STAIR_PORT" 2>/dev/null; then
    log "✅ Stair listener (порт $STAIR_PORT) — жив"
else
    log "🔴 Stair listener (порт $STAIR_PORT) — НЕ ОТВЕЧАЕТ"
    # Пробуем перезапустить
    if [ -f "/opt/data/scripts/start-andre-listener.sh" ]; then
        log "🔄 Перезапускаю..."
        bash /opt/data/scripts/start-andre-listener.sh 2>&1 | while IFS= read -r line; do log "  $line"; done
    else
        log "❌ Скрипт /opt/data/scripts/start-andre-listener.sh отсутствует — нужна ручная установка"
    fi
fi

# 2. Диск — критичное заполнение
DISK_USAGE=$(df / | awk 'NR==2 {gsub(/%/,""); print $5}')
if [ "$DISK_USAGE" -ge 95 ]; then
    log "🔴 ДИСК: ${DISK_USAGE}% — КРИТИЧНО!"
    IS_CRITICAL=true
elif [ "$DISK_USAGE" -ge 85 ]; then
    log "⚠️  ДИСК: ${DISK_USAGE}% — скоро заполнится"
elif [ "$DISK_USAGE" -ge 75 ]; then
    log "ℹ️  ДИСК: ${DISK_USAGE}% — в норме"
fi

# 3. Docker — мёртвые/перезапускающиеся контейнеры (всегда)
if command -v docker &>/dev/null; then
    DEAD_CONTAINERS=$(docker ps -a --filter "status=dead" --format '{{.Names}}' 2>/dev/null || true)
    if [ -n "$DEAD_CONTAINERS" ]; then
        log "💀 Мёртвые контейнеры: $(echo "$DEAD_CONTAINERS" | tr '\n' ' ')"
        IS_CRITICAL=true
    fi
    
    RESTARTING_CONTAINERS=$(docker ps -a --filter "status=restarting" --format '{{.Names}}' 2>/dev/null || true)
    if [ -n "$RESTARTING_CONTAINERS" ]; then
        log "🔄 Перезапускаются: $(echo "$RESTARTING_CONTAINERS" | tr '\n' ' ')"
        IS_CRITICAL=true
    fi
fi

# 4. Память — критичное заполнение
MEM_TOTAL=$(free -m | awk '/^Mem:/ {print $2}')
MEM_USED=$(free -m | awk '/^Mem:/ {print $3}')
MEM_PCT=$(( MEM_USED * 100 / MEM_TOTAL ))
SWAP_USED=$(free -m | awk '/^Swap:/ {print $3}')
if [ "$MEM_PCT" -ge 95 ]; then
    log "🔴 ПАМЯТЬ: ${MEM_PCT}% — КРИТИЧНО! Своп: ${SWAP_USED}MB"
    IS_CRITICAL=true
elif [ "$SWAP_USED" -gt 500 ]; then
    log "⚠️  Своп: ${SWAP_USED}MB — много, возможна нехватка RAM"
fi

# Если есть критичная проблема — прекращаем (чтобы не раздувать нагрузку)
if [ "$IS_CRITICAL" = true ]; then
    log "🔴 Есть критические проблемы — выхожу"
    log "=== Готово (критические проблемы) ==="
    exit 1
fi

# ============================================================
# ФАЗА 3: НЕКРИТИЧНЫЕ ЗАДАЧИ (только при низкой нагрузке)
# ============================================================
if [ "$IS_BUSY" = true ]; then
    log "⏭️  Сервер занят — некритичные задачи пропущены"
    log "=== Готово (пропуск по нагрузке) ==="
    exit 0
fi

log "--- Некритичные проверки (нагрузка ${LOAD}) ---"

# 5. Infrastructure check — профили
MISSING=0
for profile in critic synthesizer scout rlm-analyst copywriter designer keeper chief-programmer master-keys cto; do
    if [ ! -f "$PROFILES_DIR/$profile/SOUL.md" ]; then
        log "⚠️  Профиль $profile отсутствует"
        MISSING=$((MISSING + 1))
    fi
done
if [ "$MISSING" -eq 0 ]; then
    log "✅ Все профили на месте"
fi

# 6. State-файлы
MISSING=0
for file in project_state.json opportunities.json agent_performance.json system_events.log failed_tasks.json; do
    if [ ! -f "$STATE_DIR/$file" ]; then
        log "⚠️  State-файл $file отсутствует"
        MISSING=$((MISSING + 1))
    fi
done
if [ "$MISSING" -eq 0 ]; then
    log "✅ Все state-файлы на месте"
fi

# 7. Recovery Worker — проверка упавших задач
if [ -f "$FAILED_FILE" ]; then
    python3 -c "
import json, os
try:
    with open('$FAILED_FILE') as f:
        data = json.load(f)
    failed = [t for t in data.get('failed', []) if t.get('status') == 'failed']
    if failed:
        print(f'Упавших задач: {len(failed)}')
        for t in failed:
            print(f'  - {t.get(\"id\", \"?\")} (попыток: {t.get(\"retries\", 0)})')
        # Автоматически чистим dead-задачи старше 7 дней
        import datetime
        now = datetime.datetime.utcnow()
        old = [t for t in data.get('failed', []) if t.get('status') == 'dead' and t.get('last_retry')]
        cleaned = 0
        for t in old:
            try:
                d = datetime.datetime.strptime(t['last_retry'], '%Y-%m-%dT%H:%M:%SZ')
                if (now - d).days > 7:
                    data['failed'].remove(t)
                    cleaned += 1
            except: pass
        if cleaned:
            print(f'Очищено dead-задач старше 7 дней: {cleaned}')
            with open('$FAILED_FILE', 'w') as f:
                json.dump(data, f, indent=2)
    else:
        print('Нет упавших задач')
except Exception as e:
    print(f'Ошибка: {e}')
" 2>&1 | while IFS= read -r line; do log "  $line"; done
fi

# 8. Бэкапы
if [ -d "$BACKUP_DIR" ]; then
    RECENT=$(find "$BACKUP_DIR" -name "state.db.*" -mtime -1 2>/dev/null | wc -l)
    if [ "$RECENT" -eq 0 ]; then
        log "⚠️  Нет свежих бэкапов за 24ч"
    fi
fi

log "✅ System Maintenance: всё в порядке"
log "=== Готово ==="
