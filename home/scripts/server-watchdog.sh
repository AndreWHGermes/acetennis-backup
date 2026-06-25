#!/bin/bash
# 🖥️ Server Watchdog — проверка здоровья сервера
# Запускается каждые 10 минут через cron (no_agent)
# Тихий режим — пишет только при проблемах
# Умный режим — не дёргает, если сервер занят разговором

set -euo pipefail

# ─── Пороги ───
DISK_THRESHOLD=90
MEM_THRESHOLD=90
LOAD_THRESHOLD=4.0

HAS_ALERT=false
REPORT=""

# ─── Определяем, занят ли сервер ───
# 1. Активен ли Hermes (разговор идёт?)
HERMES_CPU=$(ps aux | grep "hermes gateway" | grep -v grep | awk '{print $3}' | head -1 || echo "0")
HERMES_CPU_INT=${HERMES_CPU%.*}
HERMES_BUSY=false
if [ "${HERMES_CPU_INT:-0}" -ge 10 ]; then
    HERMES_BUSY=true
fi

# 2. Есть ли активные shell-сессии (кто-то работает через SSH/терминал?)
ACTIVE_SHELLS=$(ps aux | grep -E "bash|sh|ssh" | grep -v grep | grep -v "s6-" | wc -l)
if [ "$ACTIVE_SHELLS" -gt 2 ]; then
    HERMES_BUSY=true
fi

# 3. Какой % CPU у самого активного процесса (если < 20% — системный шум, не проблема)
TOP_CPU=$(ps aux --sort=-%cpu | awk 'NR>1 && NR<4 && $3>0 {print $3; exit}')
TOP_CPU_INT=${TOP_CPU%.*}

# ─── Load Average ───
LOAD=$(uptime | awk -F'load average:' '{print $2}' | cut -d, -f1 | xargs)
LOAD_INT=${LOAD%.*}
LOAD_THRESHOLD_INT=${LOAD_THRESHOLD%.*}
if [ "$LOAD_INT" -ge "$LOAD_THRESHOLD_INT" ]; then
  # Если сервер занят разговором или топ-процесс жрёт < 20% — не паникуем
  if [ "$HERMES_BUSY" = true ] || { [ "${TOP_CPU_INT:-0}" -lt 20 ] && [ "${TOP_CPU_INT:-0}" -gt 0 ]; }; then
    :  # тишина — всё под контролем
  else
    HAS_ALERT=true
    REPORT+=$'⚠️ ВЫСОКАЯ НАГРУЗКА НА ПРОЦЕССОР\n'
    REPORT+=$"Загрузка: ${LOAD} (норма до ${LOAD_THRESHOLD})\n"
    REPORT+=$'Объяснение: процессор перегружен — задачи копятся в очереди, сервер работает на пределе.\n'
    CORES=$(nproc)
    REPORT+=$"У сервера ${CORES} ядра, сейчас в очереди стоит ${LOAD_INT} задач — почти в 3 раза больше нормы.\n"
    REPORT+=$'\n🔍 Кто грузит больше всего:\n'
    while IFS= read -r line; do
      REPORT+="  $line"$'\n'
    done < <(ps aux --sort=-%cpu | awk 'NR>1 && NR<5 {printf "  %s — %s (%s%% CPU)\n", $11, $NF, $3}')
    REPORT+=$'\n💡 Совет: проверь Traefik (если теннис не нужен — можно перезапустить) и systemd-udevd.\n'
  fi
fi

# ─── Диск ───
DISK_USAGE=$(df / | awk 'NR==2 {gsub(/%/,""); print $5}')
if [ "$DISK_USAGE" -ge "$DISK_THRESHOLD" ]; then
  HAS_ALERT=true
  REPORT+=$'⚠️ ДИСК ПОЧТИ ЗАКОНЧИЛСЯ\n'
  REPORT+=$"Занято: ${DISK_USAGE}% (порог: ${DISK_THRESHOLD}%)\n"
  REPORT+=$'Объяснение: на диске почти не осталось места. Это может сломать базы данных и Docker.\n'
  DISK_FREE=$(df -BG / | awk 'NR==2 {print $4}')
  REPORT+=$"Свободно: ${DISK_FREE}\n"
  REPORT+=$'💡 Совет: почисти старые Docker-образы и /tmp.\n'
fi

# ─── Память + Своп ───
MEM_TOTAL=$(free -m | awk '/^Mem:/ {print $2}')
MEM_USED=$(free -m | awk '/^Mem:/ {print $3}')
MEM_PCT=$(( MEM_USED * 100 / MEM_TOTAL ))
MEM_AVAIL=$(free -h | awk '/^Mem:/ {print $7}')
SWAP_USED=$(free -m | awk '/^Swap:/ {print $3}')
if [ "$MEM_PCT" -ge "$MEM_THRESHOLD" ]; then
  HAS_ALERT=true
  REPORT+=$'⚠️ ОПЕРАТИВНАЯ ПАМЯТЬ ПЕРЕПОЛНЕНА\n'
  REPORT+=$"Занято: ${MEM_PCT}% (${MEM_USED}MB / ${MEM_TOTAL}MB)\n"
  REPORT+=$'Объяснение: программам не хватает памяти, сервер начинает использовать жёсткий диск (своп), что сильно тормозит работу.\n'
  REPORT+=$"Свободно: ${MEM_AVAIL}\n"
  if [ "$SWAP_USED" -gt 0 ]; then
    REPORT+=$"💾 Своп: ${SWAP_USED}MB используется\n"
  fi
  REPORT+=$'💡 Совет: перезапусти тяжелые контейнеры или добавь swap.\n'
elif [ "$SWAP_USED" -gt 300 ]; then
  # Своп есть, но память ещё в норме — просто предупреждение
  HAS_ALERT=true
  REPORT+=$'💾 ИСПОЛЬЗУЕТСЯ СВОП\n'
  REPORT+=$"Своп: ${SWAP_USED}MB (память: ${MEM_PCT}% занято)\n"
  REPORT+=$'Объяснение: часть памяти ушла в своп. Когда программы обращаются к свопнутым страницам, сервер подтормаживает.\n'
  REPORT+=$'✅ Решение: добавить ещё 2-4 ГБ оперативной памяти.\n'
fi

# ─── Docker ───
if command -v docker &>/dev/null; then
  RESTARTING=$(docker ps -a --filter "status=restarting" --format '{{.Names}}' 2>/dev/null || true)
  if [ -n "$RESTARTING" ]; then
    HAS_ALERT=true
    REPORT+=$'🔄 КОНТЕЙНЕРЫ ПЕРЕЗАПУСКАЮТСЯ\n'
    REPORT+=$'Некоторые Docker-контейнеры не могут нормально запуститься:\n'
    REPORT+=$(echo "$RESTARTING" | sed 's/^/  - /')
    REPORT+=$'\n💡 Это признак ошибки в конфигурации или нехватки ресурсов.\n'
  fi
  DEAD=$(docker ps -a --filter "status=dead" --format '{{.Names}}' 2>/dev/null || true)
  if [ -n "$DEAD" ]; then
    HAS_ALERT=true
    REPORT+=$'💀 МЁРТВЫЕ КОНТЕЙНЕРЫ\n'
    REPORT+=$(echo "$DEAD" | sed 's/^/  - /')
    REPORT+=$'\n'
  fi
fi

# ─── Перезагрузка ───
UPTIME_SEC=$(awk '{print int($1)}' /proc/uptime 2>/dev/null || echo 0)
if [ "$UPTIME_SEC" -lt 300 ]; then
  HAS_ALERT=true
  REBOOT_TIME=$(uptime -s 2>/dev/null || echo 'неизвестно')
  REPORT+=$"🔄 Сервер только что перезагрузился: ${REBOOT_TIME}\n"
  REPORT+=$'Проверь что все сервисы запустились.\n'
fi

if [ "$HAS_ALERT" = true ]; then
  printf "%s" "$REPORT"
elif [ "$LOAD_INT" -ge "$LOAD_THRESHOLD_INT" ] && [ "$HERMES_BUSY" = true ]; then
  # Была небольшая заметка про нагрузку — не показываем
  exit 0
fi

exit 0
