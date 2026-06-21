#!/usr/bin/env python3
"""Watcher for @AndreStair user account — monitors private messages and mentions."""

import asyncio
import os
import sys
import json
import datetime

SESSION_PATH = "/opt/data/telegram_user_andrey"
API_ID = 27665061
API_HASH = "d342d81185ca4402c848418aa13ea12b"
STATE_FILE = "/opt/data/andre_stair_watcher_state.json"

FEDOR_ID = 432117799
ANDREY_ID = 399924132

from telethon import TelegramClient, events
from telethon.tl.types import Message, PeerUser, PeerChat, PeerChannel

async def main():
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        print(json.dumps({"error": "NOT_AUTHORIZED"}))
        return
    
    me = await client.get_me()
    
    # Load state
    state = {}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            state = json.load(f)
    
    new_messages = []
    our_username = me.username or ""
    
    # Check recent dialogs
    async for dialog in client.iter_dialogs(limit=30):
        entity = dialog.entity
        dialog_id_str = str(dialog.id)
        last_known = state.get(dialog_id_str, 0)
        
        # Skip ourself
        if entity.id == me.id:
            continue
        
        # Determine if it's a private chat (user) or group/channel
        is_private = hasattr(entity, 'first_name')
        
        async for msg in client.iter_messages(entity, limit=5, min_id=last_known):
            if msg.out:
                continue
            if not isinstance(msg, Message):
                continue
            if msg.id <= last_known:
                continue
            
            # Get sender
            sender_id = msg.sender_id or 0
            
            # Skip service messages (777000 = Telegram)
            if sender_id in (777000, me.id):
                continue
            
            # Get sender info
            sender = await msg.get_sender() if msg.sender_id else None
            sender_name = "Unknown"
            sender_username = ""
            
            if sender:
                if hasattr(sender, 'first_name'):
                    sender_name = f"{sender.first_name or ''} {sender.last_name or ''}".strip()
                elif hasattr(sender, 'title'):
                    sender_name = sender.title or "Channel"
                else:
                    sender_name = str(sender.id)
                sender_username = f"@{sender.username}" if hasattr(sender, 'username') and sender.username else ""
                sender_id = sender.id
            
            # For groups: only report if it mentions our username
            msg_text = msg.text or ""
            mentioned = False
            if our_username and f"@{our_username}" in msg_text.lower():
                mentioned = True
            
            # Only report: private chats, or mentions
            if not (is_private or mentioned):
                continue
            
            new_messages.append({
                "type": "private" if is_private else "group_mention",
                "dialog_name": dialog.name or "Unknown",
                "dialog_id": dialog.id,
                "sender_name": sender_name,
                "sender_username": sender_username,
                "sender_id": sender_id,
                "text": msg_text[:300],
                "msg_id": msg.id,
                "date": str(msg.date),
            })
            
            if msg.id > last_known:
                last_known = msg.id
        
        if last_known > 0:
            state[dialog_id_str] = last_known
    
    # Save state
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)
    
    print(json.dumps(new_messages, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
