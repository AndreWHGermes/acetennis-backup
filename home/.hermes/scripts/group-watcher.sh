#!/bin/bash
# Демон-наблюдатель супергруппы
# Проверяет логи gateway на наличие входящих сообщений из супергруппы
# и выдаёт сводку за последние N минут

MINUTES=${1:-5}
SINCE=$(date -d "$MINUTES minutes ago" '+%Y-%m-%d %H:%M:%S')

echo "🔍 Отчёт наблюдателя супергруппы за последние $MINUTES мин (с $SINCE)"
echo ""

# Проверяем gateway логи
GW_LOG="/opt/data/logs/gateway.log"
if [ -f "$GW_LOG" ]; then
    echo "📋 Сообщения из супергруппы (-1003989022466):"
    grep "inbound message" "$GW_LOG" 2>/dev/null | grep "\-1003989022466" | while read line; do
        ts=$(echo "$line" | awk '{print $1, $2}')
        if [[ "$ts" > "$SINCE" ]] || [[ "$ts" == "$SINCE" ]]; then
            user=$(echo "$line" | grep -oP 'user=\K[^ ]+' || echo "?")
            chat=$(echo "$line" | grep -oP 'chat=\K[^ ]+' || echo "?")
            topic=$(echo "$line" | grep -oP 'msg=' || echo "no msg")
            echo "  ⏰ $ts | Пользователь: $user | Чат: $chat"
        fi
    done
    
    echo ""
    echo "📋 Сообщения из личного диалога (399924132):"
    grep "inbound message" "$GW_LOG" 2>/dev/null | grep "399924132" | while read line; do
        ts=$(echo "$line" | awk '{print $1, $2}')
        if [[ "$ts" > "$SINCE" ]] || [[ "$ts" == "$SINCE" ]]; then
            user=$(echo "$line" | grep -oP 'user=\K[^ ]+' || echo "?")
            echo "  ⏰ $ts | $user"
        fi
    done
else
    echo "❌ Лог gateway не найден"
fi

echo ""
echo "📊 Статус gateway:"
if pgrep -f "gateway run" > /dev/null 2>&1; then
    PID=$(pgrep -f "gateway run" | head -1)
    RSS=$(ps -o rss= -p $PID 2>/dev/null | awk '{printf "%.0f MB", $1/1024}')
    echo "  ✅ Работает (PID $PID, RAM: $RSS)"
else
    echo "  ❌ НЕ РАБОТАЕТ!"
fi

echo ""
echo "📊 Активные сессии:"
if [ -f "/opt/data/sessions/sessions.json" ]; then
    python3 -c '
import json
with open("/opt/data/sessions/sessions.json") as f:
    d = json.load(f)
for key, sess in d.items():
    chat_id = sess.get("origin",{}).get("chat_id","?")
    thread = sess.get("origin",{}).get("thread_id","-")
    user = sess.get("origin",{}).get("user_name","?")
    active = "✅" if not sess.get("suspended", True) else "❌"
    sid = sess.get("session_id","?")[:20]
    print(f"  {active} {chat_id}:{thread} | {user} | {sid}")
' 2>/dev/null
fi
