# Отправка сообщения в конкретный Telegram топик/тред

Когда нужно отправить сообщение НЕ в текущий чат, а в конкретный топик (thread) в группе — используй Telegram Bot API напрямую через Python.

## Формат t.me ссылки

`https://t.me/c/3989457196/931`
- `3989457196` → chat_id = `-1003989457196` (добавить `-100` в начале)
- `931` → `message_thread_id`

## Python-код для отправки

```python
import urllib.request, urllib.parse, json

# Токен брать из окружения или .env
token = os.environ.get('TELEGRAM_BOT_TOKEN', '')

chat_id = "-1003989457196"     # группа с -100 префиксом
thread_id = 931                # номер топика из ссылки

message = "Текст сообщения"

data = urllib.parse.urlencode({
    'chat_id': chat_id,
    'text': message,
    'message_thread_id': thread_id,
    'parse_mode': 'Markdown'
}).encode()

req = urllib.request.Request(
    f'https://api.telegram.org/bot{token}/sendMessage',
    data=data,
    headers={'Content-Type': 'application/x-www-form-urlencoded'}
)

resp = urllib.request.urlopen(req, timeout=15)
result = json.loads(resp.read())
if result.get('ok'):
    print(f"Sent! message_id={result['result']['message_id']}")
else:
    print(f"API error: {result}")
```

## Важные детали

- **message_thread_id** — обязателен для отправки в топик. Без него сообщение уйдёт в общий чат
- **parse_mode** — `Markdown` работает (если настроен в конфиге Hermes)
- **Токен** — брать из `TELEGRAM_BOT_TOKEN` в `.env` файле
- **chat_id** — всегда с префиксом `-100` для супергрупп
- **Content-Type** — `application/x-www-form-urlencoded` (не JSON)

## Когда использовать

- Нужно отправить сообщение в топик, где раньше общался
- Сообщение от имени бота вне обычного потока ответов
- Уведомление в другой чат/топик
