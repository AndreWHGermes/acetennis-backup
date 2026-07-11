# Telegram Forum Topics API — отправка сообщений в топики

Супергруппа Бизнес-Машины: `-1003989457196` (forum = true)

## Формат ссылок

`https://t.me/c/3989457196/{thread_id}`

## Отправка в топик (Bot API)

### POST `sendMessage`

```json
{
  "chat_id": "-1003989457196",
  "message_thread_id": <THREAD_ID>,
  "text": "Сообщение"
}
```

### Особенности

| Сценарий | message_thread_id | Поведение |
|----------|:-----------------:|-----------|
| Главный чат (Генерал) | **не указывать** | Сообщение уходит в общий поток. Топик `1` в Telegram API **не существует** как thread для групповых чатов |
| Любой другой топик | ID топика (строка из `thread_id`) | Уходит в соответствующую ветку |
| Ошибка | указать `1` | `400 Bad Request: message thread not found` |

### Требования

- Бот должен быть **участником супергруппы**
- Бот должен иметь права на отправку в группах (`can_send_messages: true`)
- Топики должны быть включены (`is_forum: true`)

## Telegram Bot SDK (python-telegram-bot)

```python
# Для топика с thread_id
await context.bot.send_message(
    chat_id=CHAT_ID,
    text="текст",
    message_thread_id=THREAD_ID
)

# Для Главного (Генерал) — без thread_id
await context.bot.send_message(
    chat_id=CHAT_ID,
    text="текст"
)
```

## Полезные эндпоинты

| Endpoint | Что даёт |
|----------|----------|
| `getChat?chat_id=-1003989457196` | Инфо о группе: title, is_forum, permissions |
| `sendMessage` с `message_thread_id` | Отправка в топик |
| Без `message_thread_id` | Отправка в генерал |
