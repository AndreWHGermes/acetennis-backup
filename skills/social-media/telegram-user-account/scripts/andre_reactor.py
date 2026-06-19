#!/usr/bin/env python3
"""
Reactor for @AndreStair — reads JSON events from stdin and reacts.
Decides per-sender: reply to Fedor, notify Andrey about others.
"""

import sys
import json
import subprocess
import os
import asyncio

SESSION_PATH = "/opt/data/telegram_user_andrey"
API_ID = 27665061
API_HASH = "d342d81185ca4402c848418aa13ea12b"
FEDOR_ID = 432117799
ANDREY_ID = 399924132

async def reply_to_fedor(text, sender_id, sender_name):
    """Generate Piper voice reply and send to Fedor. Then notify Andrey."""
    
    reply = ("Привет! Рад слышать. Я ИИ-ассистент, могу помогать по: "
             "CRM лестниц, документы, сайты, сервер. "
             "Что тебе нужно сделать?")
    
    voice_file = f"/tmp/voice_reply_{sender_id}.oga"
    
    result = subprocess.run(
        ["/opt/hermes/.venv/bin/piper",
         "--model", "/opt/data/cache/piper-voices/ru_RU-irina-medium.onnx",
         "--output_file", voice_file],
        input=reply.encode('utf-8'),
        capture_output=True, timeout=30
    )
    
    from telethon import TelegramClient
    from telethon.tl.types import PeerUser
    
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        print("NOT_AUTHORIZED", flush=True)
        return
    
    if os.path.exists(voice_file) and os.path.getsize(voice_file) > 0:
        await client.send_file(PeerUser(sender_id), voice_file, voice_note=True)
        print(f"  ✅ Voice reply sent to {sender_name}", flush=True)
    else:
        await client.send_message(PeerUser(sender_id), reply)
        print(f"  ✅ Text reply sent to {sender_name}", flush=True)
    
    # Notify Andrey
    notify = f"📩 Фёдор написал в @AndreStair: \"{text[:100]}\"\n✅ Я ответил голосовым."
    await client.send_message(PeerUser(ANDREY_ID), notify)
    print(f"  ✅ Andrey notified", flush=True)
    
    await client.disconnect()

async def notify_andrey(text, sender_name, sender_username, sender_id):
    """Notify Andrey about a message from an unknown sender."""
    from telethon import TelegramClient
    from telethon.tl.types import PeerUser
    
    uname = f" ({sender_username})" if sender_username else ""
    notify = f"📩 В @AndreStair написал {sender_name}{uname}: \"{text[:200]}\""
    
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()
    
    if await client.is_user_authorized():
        await client.send_message(PeerUser(ANDREY_ID), notify)
        print(f"  ✅ Andrey notified about {sender_name}", flush=True)
    
    await client.disconnect()

async def handle_event(event):
    sender_id = event.get("sender_id")
    sender_name = event.get("sender_name", "Unknown")
    sender_username = event.get("sender_username", "")
    text = event.get("text", "")
    
    print(f"⚡ Event from {sender_name} ({sender_username}): {text[:80]}", flush=True)
    
    if sender_id == FEDOR_ID:
        await reply_to_fedor(text, sender_id, sender_name)
    else:
        await notify_andrey(text, sender_name, sender_username, sender_id)

async def main():
    while True:
        line = sys.stdin.readline()
        if not line:
            await asyncio.sleep(0.5)
            continue
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
            await handle_event(event)
        except json.JSONDecodeError:
            continue

if __name__ == "__main__":
    asyncio.run(main())
