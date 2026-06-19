# Telethon: создание супергруппы с топиками и ботом-админом

Проверенный паттерн для создания Telegram-супергруппы с включённым форумом, добавления бота как администратора и создания топиков.

## Полный скрипт

```python
import asyncio
from telethon import TelegramClient
from telethon.tl.functions.channels import CreateChannelRequest, InviteToChannelRequest, EditAdminRequest
from telethon.tl.functions.messages import CreateForumTopicRequest, ExportChatInviteRequest
from telethon.tl.types import ChatAdminRights
from telethon.errors import FloodWaitError

API_ID = 29627607
API_HASH = "31f56454685ca3c8b5ada285f8db7473"
SESSION = "/opt/data/main_account"  # путь к .session файлу
BOT_USERNAME = "@YourBot"

async def main():
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.start()
    
    # 1. Создать супергруппу с форумом
    result = await client(CreateChannelRequest(
        title="Название группы",
        about="Описание группы",
        megagroup=True,
        forum=True  # Включает топики
    ))
    
    # Извлечь созданную группу из updates
    group = None
    for update in result.updates:
        if hasattr(update, 'channel_id'):
            group = await client.get_entity(update.channel_id)
            break
    
    chat_id = str(group.id)  # Без префикса -100
    full_chat_id = f"-100{chat_id}"  # Полный ID
    
    # 2. Создать пригласительную ссылку
    invite = await client(ExportChatInviteRequest(peer=group, title="Main"))
    print(f"Invite: {invite.link}")
    
    # 3. Добавить бота (InviteToChannelRequest для megagroups!)
    bot = await client.get_entity(BOT_USERNAME)
    await client(InviteToChannelRequest(channel=group, users=[bot]))
    
    # 4. Сделать бота админом
    await client(EditAdminRequest(
        channel=group,
        user_id=bot,
        admin_rights=ChatAdminRights(
            change_info=True, post_messages=True, edit_messages=True,
            delete_messages=True, ban_users=True, invite_users=True,
            pin_messages=True, add_admins=True, manage_call=True,
            other=True, manage_topics=True
        ),
        rank="Оркестратор"
    ))
    
    # 5. Создать топики
    topics = ["Топик 1", "Топик 2", "Топик 3"]
    for name in topics:
        try:
            result = await client(CreateForumTopicRequest(
                peer=group,
                title=name,
                icon_color=0x6FB9F0
            ))
            # Извлечь topic_id
            topic_id = None
            for update in result.updates:
                if hasattr(update, 'topic_id'):
                    topic_id = update.topic_id
            print(f"Topic [{topic_id}]: {name}")
            await asyncio.sleep(3)  # Rate limit
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds + 1)
    
    # Формат ссылки на топик:
    # https://t.me/c/GROUP_ID_WITHOUT_MINUS100/TOPIC_ID
    print(f"Link: https://t.me/c/{chat_id}/{topic_id}")
    
    await client.disconnect()

asyncio.run(main())
```

## Ключевые моменты

1. **InviteToChannelRequest**, не AddChatUserRequest — для megagroups (каналов)
2. **CreateForumTopicRequest** — из `telethon.tl.functions.messages`, не `channels`
3. **Формат ссылки на топик**: `https://t.me/c/{group_id}/{topic_id}` где group_id **без** префикса -100
4. **Rate limit**: 3 секунды между созданием топиков во избежание FloodWaitError
5. **Сессия**: использовать существующий `.session` файл (не создавать заново)

## Интеграция с gateway

После создания группы — добавить ID в `allowed_chats` конфига:

```yaml
telegram:
  allowed_chats: '-1003989457196'
```

## Проверено

- Telethon 1.43.2, Python 3.10
- Основной аккаунт @mrAndrez (kosmostar app)
- Создана группа Бизнес-Машина (-1003989457196) с 9 топиками
