# Создание супергруппы с форумом через Telethon

## Порядок действий

1. **Создать супергруппу** через user-аккаунт:
```python
from telethon.tl.functions.channels import CreateChannelRequest
result = await client(CreateChannelRequest(
    title="Бизнес-Машина",
    about="Описание группы",
    megagroup=True,
    forum=True  # Включает топики!
))
```

2. **Добавить бота** (для megagroups — InviteToChannelRequest, НЕ AddChatUserRequest):
```python
from telethon.tl.functions.channels import InviteToChannelRequest
bot = await client.get_entity("@BotUsername")
await client(InviteToChannelRequest(channel=group, users=[bot]))
```

3. **Сделать бота админом**:
```python
from telethon.tl.functions.channels import EditAdminRequest
from telethon.tl.types import ChatAdminRights
rights = ChatAdminRights(
    change_info=True, post_messages=True, edit_messages=True,
    delete_messages=True, ban_users=True, invite_users=True,
    pin_messages=True, add_admins=True, anonymous=False,
    manage_call=True, other=True, manage_topics=True
)
await client(EditAdminRequest(channel=group, user_id=bot, admin_rights=rights, rank="Оркестратор"))
```

4. **Создать топики** (ВАЖНО: `CreateForumTopicRequest` из `messages`, НЕ из `channels`):
```python
from telethon.tl.functions.messages import CreateForumTopicRequest
result = await client(CreateForumTopicRequest(
    peer=group,
    title="🧠 Исследования и аналитика",
    icon_color=0x6FB9F0
))
# ID топика: for update in result.updates: if hasattr(update, 'topic_id'): tid = update.topic_id
```

5. **Ссылки на топики**: `https://t.me/c/{GROUP_ID}/{TOPIC_ID}` (GROUP_ID без префикса -100)

## PITFALL: Неправильный тип запроса для megagroups

- `AddChatUserRequest` — для обычных групп (чат), НЕ работает для megagroups
- `InviteToChannelRequest` — правильный для megagroups (каналов/супергрупп)

## PITFALL: Неправильный модуль для CreateForumTopicRequest

- `telethon.tl.functions.channels.CreateForumTopicRequest` — НЕ существует
- `telethon.tl.functions.messages.CreateForumTopicRequest` — правильный (параметр `peer`, не `channel`)

## Формат Chat ID

- В Telethon: `group.id` = 3989457196 (число)
- Полный chat_id: `-1003989457196` (для allowed_chats в конфиге Hermes)
- Ссылка t.me: `https://t.me/c/3989457196/TOPIC_ID` (без -100!)
- Приглашение: `https://t.me/+INVITE_HASH`

## 2FA

Если на аккаунте облачный пароль — передавать при старте:
```python
client = TelegramClient(SESSION, API_ID, API_HASH)
await client.start(password="облачный_пароль")
```
