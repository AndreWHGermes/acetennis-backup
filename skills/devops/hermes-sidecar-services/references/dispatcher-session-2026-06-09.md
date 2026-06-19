# Dispatcher Session Record (2026-06-09)

## Problem

Когда Hermes занят в личном диалоге с CEO (Андрей), сообщения из супергруппы от других участников (Фёдор, Миша, Линьзуань) не получают ответа — агент просто не видит их, пока не закончит текущий разговор. Пользователи думают что бот завис.

## Solution: 3-компонентный демон-диспетчер

### Компоненты

**1. dispatcher.py — HTTP-сервер на :8769**
- Принимает `POST /incoming` с {chat_id, topic_id, user_id, user_name, text}
- Если Hermes busy (флаг `/tmp/hermes_busy`) — ставит в очередь (JSON `/tmp/hermes_queue.json`) и отправляет "⏳" в Telegram
- Если free — сохраняет в `/tmp/hermes_pending.json` для Hermes
- `POST /busy` — ставит флаг busy
- `POST /free` — снимает флаг и продвигает всё из queue в pending
- `GET /health` — статус: busy, queue_length, pending_length, vault_token
- `POST /clear` — очищает очередь

**2. gateway_watcher.py — лог-ридер (5s poll)**
- Читает **основной** gateway лог: `/opt/data/logs/gateways/default/gateway.log`
- Ищет строки с `chat=-1003989022466` (супергруппа) И не CEO (399924132)
- Извлекает user_id, user_name, topic_id, text из строки лога
- POST на dispatcher

**3. hermes_dispatcher.py — CLI-обёртка**
- `python3 hermes_dispatcher.py busy "причина"`
- `python3 hermes_dispatcher.py free`
- `python3 hermes_dispatcher.py status`
- `python3 hermes_dispatcher.py clear`

### Важные открытия

1. **watcher должен смотреть основной gateway**, не офисный. Офисный gateway (:8643) может не принимать входящие апдейты, если конфиг неверный. Основной gateway видит всё.

2. **`{}` (пустой dict) — falsy в Python.** `if data:` с `data={}` не отправляет Content-Type. Исправить: `has_data = data is not None`.

3. **Флаг busy пропадает при перезапуске dispatcher** — хранится в `/tmp`, который не переживает ребут.

4. **Telegram bot must be admin** with "Read all messages" toggle. `can_read_all_group_messages: true` в getMe — это capability, но реальный доступ даётся только правами админа.

### Cron @reboot

```
@reboot cd /opt/data/dispatcher && sleep 20 && python3 dispatcher.py 8769 > /dev/null 2>&1 &
@reboot sleep 25 && cd /opt/data/dispatcher && python3 gateway_watcher.py > /dev/null 2>&1 &
```

### File paths

- Dispatcher: `/opt/data/dispatcher/dispatcher.py`, `gateway_watcher.py`, `hermes_dispatcher.py`
- Queue: `/tmp/hermes_queue.json`
- Pending: `/tmp/hermes_pending.json`
- Busy flag: `/tmp/hermes_busy`
- Log: `/tmp/dispatcher.log`
- Positions: `/tmp/gateway_watcher_positions.json`
