#!/bin/bash
# Event Sourcing — логирование всех системных событий
# Использование: /bin/bash /opt/data/scripts/log_event.sh event_type entity_type entity_id '{"key":"value"}'
# Пример: /bin/bash /opt/data/scripts/log_event.sh status_change project stairs_crm '{"from":"development","to":"production"}'

EVENT_TYPE=$1
ENTITY_TYPE=$2
ENTITY_ID=$3
PAYLOAD=${4:-"{}"}
TIMESTAMP=$(date -Iseconds)
LOG_FILE="/opt/data/state/system_events.log"

if [ -z "$EVENT_TYPE" ] || [ -z "$ENTITY_TYPE" ] || [ -z "$ENTITY_ID" ]; then
    echo "❌ Использование: $0 event_type entity_type entity_id [payload_json]"
    exit 1
fi

# Экранируем кавычки в payload
PAYLOAD=$(echo "$PAYLOAD" | sed 's/"/\\"/g')

ENTRY="{\"event_type\":\"$EVENT_TYPE\",\"entity_type\":\"$ENTITY_TYPE\",\"entity_id\":\"$ENTITY_ID\",\"payload\":$PAYLOAD,\"created_at\":\"$TIMESTAMP\"}"

# Добавляем в лог
if [ -f "$LOG_FILE" ] && [ "$(wc -c < "$LOG_FILE")" -gt 0 ]; then
    # Вставляем перед закрывающей ]
    sed -i "s/\]$/,\n$ENTRY\n]/" "$LOG_FILE"
else
    echo "[$ENTRY]" > "$LOG_FILE"
fi

echo "✅ Событие записано: $EVENT_TYPE / $ENTITY_TYPE / $ENTITY_ID"
