#!/bin/bash
# Recovery Worker — перезапуск упавших задач
# Запуск: */5 * * * * /bin/bash /opt/data/scripts/recovery_worker.sh

LOG_FILE="/opt/data/state/recovery_worker.log"
FAILED_FILE="/opt/data/state/failed_tasks.json"
MAX_RETRIES=3

echo "[$(date -Iseconds)] Recovery Worker: проверка failed_tasks..." >> "$LOG_FILE"

if [ ! -f "$FAILED_FILE" ]; then
    echo "Нет файла failed_tasks.json" >> "$LOG_FILE"
    exit 0
fi

# Читаем failed_tasks.json через Python
python3 -c "
import json, os, datetime

failed_path = '/opt/data/state/failed_tasks.json'
events_path = '/opt/data/state/system_events.log'

with open(failed_path) as f:
    data = json.load(f)

if not data.get('failed'):
    print('Нет упавших задач')
    exit(0)

active_failed = [t for t in data['failed'] if t.get('status') == 'failed']
print(f'Найдено {len(active_failed)} упавших задач')

for task in active_failed:
    retries = task.get('retries', 0)
    if retries >= $MAX_RETRIES:
        task['status'] = 'dead'
        print(f'  💀 {task.get(\"id\")}: превышен лимит попыток ({retries})')
        continue
    
    task['retries'] = retries + 1
    task['last_retry'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    task['status'] = 'retrying'
    print(f'  🔄 {task.get(\"id\")}: попытка {task[\"retries\"]}/$MAX_RETRIES')

with open(failed_path, 'w') as f:
    json.dump(data, f, indent=2)

# Логируем событие
os.system(f'/bin/bash /opt/data/scripts/log_event.sh recovery_check system failed_tasks \"{{\"count\":{len(active_failed)}}}\"')
" 2>&1 | tee -a "$LOG_FILE"
