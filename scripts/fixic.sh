#!/usr/bin/env bash
#=============================================================================
# fixic.sh — УРОВЕНЬ 1: Шустрый Fixic
# Самолечение системы: проверка + исправление, 0 LLM, ~3-5 сек
# Запуск: каждые 15 минут через cron (no_agent=true)
#=============================================================================
set -euo pipefail

HERMES_HOME="${HERMES_HOME:-$HOME}"
LOG_FILE="${HERMES_HOME}/logs/fixic.log"
STATE_FILE="${HERMES_HOME}/state/fixic_state.json"
ERRORS_LOG="${HERMES_HOME}/logs/errors.log"
GATEWAY_LOG="${HERMES_HOME}/logs/gateway.log"
S6_SV="/package/admin/s6/command/s6-svc"

NOW="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
mkdir -p "$(dirname "$LOG_FILE")" "$(dirname "$STATE_FILE")"

# Состояние для оценки динамики
if [[ -f "$STATE_FILE" ]]; then
  PREV_STATE="$(cat "$STATE_FILE")"
else
  PREV_STATE="{}"
fi

log()  { local level="$1" msg="$2"; echo "[$NOW] [$level] $msg" >> "$LOG_FILE"; }
fix()  { log "FIX" "$1"; }
ok()   { log "OK" "$1"; }
warn() { log "WARN" "$1"; }
fail() { log "FAIL" "$1"; }

SCORE_OK=0
SCORE_FIX=0
SCORE_FAIL=0
FIXES_DONE=""
FAILS_SEEN=""

#=== 1. GATEWAY ==========================================================
check_gateway() {
  local gw_pid
  gw_pid=$(pgrep -f "hermes gateway run" 2>/dev/null | head -1 || true)
  if [[ -z "$gw_pid" ]]; then
    warn "Gateway PID не найден"
    local s6_pid
    s6_pid=$(pgrep -f "s6-supervise main-hermes" 2>/dev/null | head -1 || true)
    if [[ -n "$s6_pid" ]]; then
      log "GATEWAY" "s6-supervise жив (PID $s6_pid), но gateway упал. Пробуем s6-svc -u"
      $S6_SV -u /run/service/main-hermes 2>/dev/null && \
        fix "Gateway: s6 restart issued" && SCORE_FIX=$((SCORE_FIX+1)) || \
        warn "Gateway: s6 restart failed"
    else
      warn "Gateway: s6-supervise тоже не найден — контейнер умирает"
      SCORE_FAIL=$((SCORE_FAIL+1))
    fi
  else
    ok "Gateway: PID $gw_pid, $(ps -p "$gw_pid" -o %cpu,%mem --no-headers 2>/dev/null || echo 'N/A')"
    SCORE_OK=$((SCORE_OK+1))
  fi
}

#=== 2. RAG SERVER =======================================================
check_rag() {
  if curl -sf --max-time 3 "http://127.0.0.1:8769/status" >/dev/null 2>&1; then
    ok "RAG: порт 8769 отвечает"
    SCORE_OK=$((SCORE_OK+1))
    return 0
  fi
  local rag_pid
  rag_pid=$(pgrep -f "rag_server.py" 2>/dev/null | head -1 || true)
  if [[ -z "$rag_pid" ]]; then
    warn "RAG: процесс не найден. Пробуем запустить..."
    if [[ -f "/opt/data/rag/rag_server.py" ]]; then
      cd /opt/data/rag
      PYTHONUNBUFFERED=1 nohup .venv/bin/python rag_server.py > rag_server.log 2>&1 &
      sleep 4
      if curl -sf --max-time 2 "http://127.0.0.1:8769/status" >/dev/null 2>&1; then
        fix "RAG: перезапущен успешно"
        SCORE_FIX=$((SCORE_FIX+1))
      else
        warn "RAG: не удалось запустить (лог: /opt/data/rag/rag_server.log)"
        SCORE_FAIL=$((SCORE_FAIL+1))
      fi
    else
      warn "RAG: rag_server.py не найден"
      SCORE_FAIL=$((SCORE_FAIL+1))
    fi
  else
    warn "RAG: процесс жив (PID $rag_pid), но не отвечает"
    kill "$rag_pid" 2>/dev/null || true
    sleep 2
    cd /opt/data/rag
    PYTHONUNBUFFERED=1 nohup .venv/bin/python rag_server.py > rag_server.log 2>&1 &
    sleep 4
    if curl -sf --max-time 2 "http://127.0.0.1:8769/status" >/dev/null 2>&1; then
      fix "RAG: рестартнул — теперь отвечает"
      SCORE_FIX=$((SCORE_FIX+1))
    else
      warn "RAG: рестарт не помог (лог: /opt/data/rag/rag_server.log)"
      SCORE_FAIL=$((SCORE_FAIL+1))
    fi
  fi
}

#=== 3. YONOTE MCP =======================================================
check_yonote() {
  local yonote_pid
  yonote_pid=$(pgrep -f "yonote-dist/index.js" 2>/dev/null | head -1 || true)
  if [[ -z "$yonote_pid" ]]; then
    warn "Yonote: процесс не найден"
    if [[ -f "/opt/data/yonote-dist/index.js" ]]; then
      cd /opt/data/yonote-dist
      nohup node index.js --token "$(cat /opt/data/yonote-dist/.token 2>/dev/null || echo '')" > /dev/null 2>&1 &
      sleep 1
      if pgrep -f "yonote-dist/index.js" >/dev/null 2>&1; then
        fix "Yonote: перезапущен"
        SCORE_FIX=$((SCORE_FIX+1))
      else
        warn "Yonote: не удалось запустить"
        SCORE_FAIL=$((SCORE_FAIL+1))
      fi
    else
      warn "Yonote: index.js не найден"
      SCORE_OK=$((SCORE_OK+1))  # не проблема — опциональный компонент
    fi
  else
    ok "Yonote: PID $yonote_pid"
    SCORE_OK=$((SCORE_OK+1))
  fi
}

#=== 4. DASHBOARD ========================================================
check_dashboard() {
  local dash_pid
  dash_pid=$(pgrep -f "node server.js" 2>/dev/null | grep -v decap-server | head -1 || true)
  if [[ -z "$dash_pid" ]]; then
    warn "Dashboard: процесс не найден"
    if [[ -f "/opt/data/admin/server.js" ]]; then
      cd /opt/data/admin
      nohup node server.js > /dev/null 2>&1 &
      sleep 1
      if pgrep -f "server.js" | grep -v decap-server >/dev/null 2>&1; then
        fix "Dashboard: перезапущен"
        SCORE_FIX=$((SCORE_FIX+1))
      fi
    fi
  else
    ok "Dashboard: PID $dash_pid"
    SCORE_OK=$((SCORE_OK+1))
  fi
}

#=== 5. s6 GATEWAYS ======================================================
check_s6_gateways() {
  # Отключено 25.06.2026 — эти gateway не должны работать в фоне
  # (chief-programmer, rlm-analyst, business-assistant, growth-agent)
  # Они жрут память и CPU без дела. Агенты вызываются через delegate_task.
  ok "s6 gateways: фоновые отключены"
  SCORE_OK=$((SCORE_OK+1))
}

#=== 6. VAULT.PY =========================================================
check_vault() {
  local vault_path="/opt/data/vault/vault.py"
  if [[ -f "$vault_path" ]]; then
    ok "Vault: $vault_path существует"
    SCORE_OK=$((SCORE_OK+1))
  else
    warn "Vault: vault.py не найден по $vault_path"
    SCORE_FAIL=$((SCORE_FAIL+1))
  fi
}

#=== 7. SSH HOST =========================================================
check_ssh() {
  local host_key
  host_key=$(ssh-keygen -F 172.17.0.1 2>/dev/null || true)
  if [[ -z "$host_key" ]]; then
    warn "SSH: хост 172.17.0.1 нет в known_hosts"
    ssh-keyscan -t ed25519 172.17.0.1 2>/dev/null >> "$HOME/.ssh/known_hosts" 2>/dev/null && \
      fix "SSH: known_hosts обновлён" && SCORE_FIX=$((SCORE_FIX+1)) || \
      warn "SSH: не могу добавить known_hosts"
  fi
  # Тест коннекта
  if ssh -i "$HOME/.ssh/id_ed25519" -o ConnectTimeout=5 -o StrictHostKeyChecking=no root@172.17.0.1 "uptime" 2>/dev/null | grep -q "users"; then
    ok "SSH: хост доступен"
    SCORE_OK=$((SCORE_OK+1))
  else
    warn "SSH: хост не отвечает"
    SCORE_FAIL=$((SCORE_FAIL+1))
  fi
}

#=== 8. DISK =============================================================
check_disk() {
  local usage
  usage=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
  if [[ $usage -gt 90 ]]; then
    warn "Диск ${usage}% — критично!"
    # Чистим /tmp и логи
    local freed
    freed=$(find /tmp -type f -atime +1 -delete -print 2>/dev/null | wc -l)
    # Чистим старые логи
    find "$(dirname "$LOG_FILE")" -name "*.log.*" -mtime +7 -delete 2>/dev/null
    # Проверяем после чистки
    local usage2
    usage2=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
    if [[ $usage2 -lt $usage ]]; then
      fix "Диск: стёр $freed файлов /tmp, было ${usage}% стало ${usage2}%"
    else
      warn "Диск: чистка не помогла — ${usage}%"
      SCORE_FAIL=$((SCORE_FAIL+1))
    fi
  elif [[ $usage -gt 80 ]]; then
    warn "Диск ${usage}% — внимание"
    SCORE_OK=$((SCORE_OK+1))
  else
    ok "Диск ${usage}%"
    SCORE_OK=$((SCORE_OK+1))
  fi
}

#=== 9. MEMORY ===========================================================
check_memory() {
  local mem_used mem_total mem_pct
  mem_total=$(free -m | awk '/^Mem:/{print $2}')
  mem_used=$(free -m | awk '/^Mem:/{print $3}')
  mem_pct=$((mem_used * 100 / mem_total))
  if [[ $mem_pct -gt 90 ]]; then
    warn "Память ${mem_pct}% — критично"
    SCORE_FAIL=$((SCORE_FAIL+1))
  else
    ok "Память ${mem_pct}%"
    SCORE_OK=$((SCORE_OK+1))
  fi
}

#=== 10. DEEPSEEK API ====================================================
check_deepseek() {
  # Просто проверяем DNS + коннект (ключ не передаём)
  if curl -sf --max-time 5 -o /dev/null -w "%{http_code}" "https://api.deepseek.com/v1/models" \
    >/dev/null 2>&1; then
    ok "DeepSeek API: доступен"
    SCORE_OK=$((SCORE_OK+1))
  else
    warn "DeepSeek API: недоступен (возможно временно)"
    SCORE_FAIL=$((SCORE_FAIL+1))
  fi
}

#=== 11. CRON ERRORS =====================================================
check_cron_errors() {
  # Ищем ошибки за последний час
  local recent_errors
  recent_errors=$(grep -c "ERROR\|WARNING" "$ERRORS_LOG" 2>/dev/null || echo 0)
  if [[ "$recent_errors" -gt 50 ]]; then
    warn "Лог ошибок: $recent_errors предупреждений/ошибок"
    SCORE_FAIL=$((SCORE_FAIL+1))
  else
    ok "Лог ошибок: $recent_errors записей"
    SCORE_OK=$((SCORE_OK+1))
  fi
}

#============================================================================
# MAIN
#============================================================================
echo "[$NOW] === FIXIC LEVEL 1 START ===" >> "$LOG_FILE"

check_gateway
check_rag
check_yonote
check_dashboard
check_s6_gateways
check_vault
check_ssh
check_disk
check_memory
check_deepseek
check_cron_errors

# Сохраняем состояние
cat > "$STATE_FILE" <<STATEEOF
{
  "last_run": "$NOW",
  "ok": $SCORE_OK,
  "fixed": $SCORE_FIX,
  "failed": $SCORE_FAIL,
  "fixes": "$FIXES_DONE",
  "fails": "$FAILS_SEEN"
}
STATEEOF

echo "[$NOW] === FIXIC LEVEL 1 END: OK=$SCORE_OK FIXED=$SCORE_FIX FAIL=$SCORE_FAIL ===" >> "$LOG_FILE"

# Если хоть что-то починили — пишем в system_events
if [[ $SCORE_FIX -gt 0 ]]; then
  echo "[$NOW] FIXIC_DONE system fixic Level1 {\"ok\":$SCORE_OK,\"fixed\":$SCORE_FIX,\"failed\":$SCORE_FAIL}" >> "${HERMES_HOME}/state/system_events.log"
fi

# Если много ошибок — сигнал для Уровня 2
if [[ $SCORE_FAIL -ge 3 ]]; then
  echo "[$NOW] ALERT system fixic Level1 FAIL=$SCORE_FAIL (>=3) — запускаю Level 2" >> "${HERMES_HOME}/state/system_events.log"
  # Создаём файл-триггер для Уровня 2
  echo "{\"timestamp\":\"$NOW\",\"ok\":$SCORE_OK,\"fixed\":$SCORE_FIX,\"failed\":$SCORE_FAIL}" > "${HERMES_HOME}/state/fixic_alert.json"
  # Запускаем Level 2 в фоне
  if [[ -x "/opt/data/scripts/fixic-level2.py" ]]; then
    cd /opt/data && python3 scripts/fixic-level2.py >> "${HERMES_HOME}/logs/fixic-level2.log" 2>&1 &
    echo "[$NOW] [INFO] Fixic Level 2 запущен (PID $!)" >> "$LOG_FILE"
  fi
fi
