#!/bin/bash
# Read next batch of messages from group Замеры / клиенты БРО
# Runs every 4 hours, reads 200 messages each time
# Continues until all messages are read

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd /opt/data

STATE_FILE="$SCRIPT_DIR/.group_reader_state.json"
DATA_FILE="/opt/data/group_zamery.json"

# Check if data file exists
if [ ! -f "$DATA_FILE" ]; then
    echo "ERROR: Data file not found. Run initial analysis first."
    exit 1
fi

# Get the minimum message ID already read
MIN_ID=$(python3 -c "
import json
with open('$DATA_FILE') as f:
    data = json.load(f)
msgs = data['messages']
min_id = min(m['id'] for m in msgs)
print(min_id)
")

# Get group info
GROUP_ID="-1002410572008"
BATCH_SIZE=200

echo "📖 Чтение группы 'Замеры / клиенты БРО'"
echo "   Уже прочитано сообщений, минимальный ID: $MIN_ID"
echo "   Читаю следующие $BATCH_SIZE сообщений..."

cd /opt/data && python3 -c "
import asyncio, json, sys
from telethon import TelegramClient

api_id = 29627607
api_hash = '31f56454685ca3c8b5ada285f8db7473'

client = TelegramClient('main_account.session', api_id, api_hash)

async def main():
    await client.connect()
    if not await client.is_user_authorized():
        print('NOT_AUTHORIZED')
        return
    
    group_id = -1002410572008
    offset_id = $MIN_ID
    limit = $BATCH_SIZE
    
    with open('$DATA_FILE', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    existing = {m['id'] for m in data['messages']}
    batch = []
    count = 0
    
    async for msg in client.iter_messages(group_id, limit=limit, offset_id=offset_id, wait_time=2.0):
        if msg.id in existing:
            continue
        
        count += 1
        entry = {
            'id': msg.id,
            'date': msg.date.isoformat() if msg.date else None,
            'sender_id': msg.sender_id,
            'text': msg.text or '',
        }
        
        if msg.sender:
            name = f\"{msg.sender.first_name or ''} {getattr(msg.sender, 'last_name', '') or ''}\"
            entry['sender_name'] = name.strip()
        
        if msg.media:
            entry['has_media'] = True
            entry['media_type'] = type(msg.media).__name__
        
        batch.append(entry)
    
    data['messages'].extend(batch)
    data['total_messages'] = len(data['messages'])
    
    with open('$DATA_FILE', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    
    new_min = min(m['id'] for m in data['messages'])
    print(f'Добавлено: {len(batch)} сообщений')
    print(f'Всего в файле: {data[\"total_messages\"]}')
    print(f'Новый минимальный ID: {new_min}')
    
    # Check if we've reached the beginning
    if len(batch) < limit * 0.8:
        print('REACHED_BEGINNING')
    else:
        print('MORE_TO_READ')
    
    await client.disconnect()

asyncio.run(main())
" 2>&1
