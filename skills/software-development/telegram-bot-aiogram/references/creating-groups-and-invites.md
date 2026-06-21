# Creating Groups and Invite Links via Telethon

Use a user account (not a bot) to create Telegram groups and generate invite links.

## Create a Group

`CreateChatRequest` takes a list of user entities. Include at least one other user — a group with only yourself won't work properly. The result is an `InvitedUsers` object with nested `Updates`.

```python
from telethon.tl.functions.messages import CreateChatRequest

# Get the second member entity
second_user = await client.get_entity('@SomeUsername')

# Create group
result = await client(CreateChatRequest(
    users=[second_user],
    title='Название группы'
))

# Extract chat_id from nested updates
# result.updates is an Updates object — iterate its .updates list
chat_id = None
for update in result.updates:
    if hasattr(update, 'participants'):
        chat_id = update.participants.chat_id
        break

print(f"Created group: {chat_id}")
```

**Pitfall:** `CreateChatRequest` returns `InvitedUsers.updates` which is an `Updates` object, NOT a list. Access `result.updates.updates` to iterate the list.

## Generate Invite Link

Use a **negative** chat ID to resolve the peer:

```python
from telethon.tl.functions.messages import ExportChatInviteRequest

chat = await client.get_entity(-5489016410)  # negative for chat peer
invite = await client(ExportChatInviteRequest(
    peer=chat,
    title='Описание ссылки'
))

print(invite.link)  # https://t.me/+XXXXXX
```

**Pitfall:** Passing a positive chat_id to `ExportChatInviteRequest` causes `ValueError: Could not find the input entity for PeerUser`. Always negate the ID for chats: `-chat_id`.

## Full Example

```python
import asyncio
from telethon import TelegramClient
from telethon.tl.functions.messages import CreateChatRequest, ExportChatInviteRequest

async def create_group_and_get_link(session_path, api_id, api_hash, 
                                     group_title, invite_title, second_user):
    client = TelegramClient(session_path, api_id, api_hash)
    await client.start()
    
    # 1. Get second user entity
    user = await client.get_entity(second_user)
    
    # 2. Create group
    result = await client(CreateChatRequest(users=[user], title=group_title))
    
    chat_id = None
    for update in result.updates:
        if hasattr(update, 'participants'):
            chat_id = update.participants.chat_id
    
    if not chat_id:
        raise RuntimeError("Could not find chat_id in CreateChatResult")
    
    print(f"Group created: {chat_id}")
    
    # 3. Create invite link
    chat = await client.get_entity(-chat_id)
    invite = await client(ExportChatInviteRequest(peer=chat, title=invite_title))
    
    print(f"Invite link: {invite.link}")
    
    await client.disconnect()
    return chat_id, invite.link
```

## Session Requirements

- Uses the **main account** session (session file must exist from prior auth)
- If `is_user_authorized()` returns False, re-auth with phone + code
- Cloud password (2FA) if enabled: pass it to `client.start(password='...')`
