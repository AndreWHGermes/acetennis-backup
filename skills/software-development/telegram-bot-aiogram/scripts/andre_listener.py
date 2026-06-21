#!/usr/bin/env python3
"""
Telegram User Account Listener (@AndreStair)
Listens for new private messages in real-time via Telethon event system.
Runs as a background daemon on port 8770 for health checks.
Outputs JSON events to stdout (pipe to andre_reactor.py).
"""

import asyncio
import json
import os
import logging
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger('andre-listener')

SESSION_PATH = "/opt/data/telegram_user_andrey"
API_ID = 27665061
API_HASH = "d342d81185ca4402c848418aa13ea12b"

latest_events = []
server_started = False

from telethon import TelegramClient, events
from telethon.tl.types import Message

async def handle_new_message(event, client):
    global latest_events
    
    msg = event.message
    if not isinstance(msg, Message):
        return
    if msg.out:  # Skip our own messages
        return
    
    sender = await msg.get_sender()
    sender_id = sender.id if sender else 0
    
    # Skip Telegram service
    if sender_id in (777000,):
        return
    
    # Only private messages (users, not groups/channels)
    if not hasattr(sender, 'first_name'):
        return
    
    sender_name = f"{sender.first_name or ''} {sender.last_name or ''}".strip()
    sender_username = f"@{sender.username}" if hasattr(sender, 'username') and sender.username else ""
    msg_text = msg.text or ""
    
    event_data = {
        "type": "private",
        "sender_name": sender_name,
        "sender_username": sender_username,
        "sender_id": sender_id,
        "text": msg_text[:500],
        "msg_id": msg.id,
        "date": str(msg.date),
    }
    
    log.info(f"📩 New message from {sender_name} ({sender_username}): {msg_text[:80]}")
    
    # Store for HTTP health endpoint
    latest_events.insert(0, event_data)
    latest_events = latest_events[:20]
    
    # Output JSON line to stdout (piped to reactor)
    print(json.dumps(event_data, ensure_ascii=False), flush=True)

async def run_listener():
    global server_started
    
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        log.error("NOT_AUTHORIZED — session invalid")
        return
    
    me = await client.get_me()
    log.info(f"✅ @{me.username} listener started (ID: {me.id})")
    
    @client.on(events.NewMessage)
    async def handler(event):
        await handle_new_message(event, client)
    
    server_started = True
    await client.run_until_disconnected()

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        status = {
            "status": "running" if server_started else "starting",
            "latest_events": latest_events[:5],
            "events_count": len(latest_events),
        }
        self.wfile.write(json.dumps(status, ensure_ascii=False).encode())

def run_http_server():
    HTTPServer(('127.0.0.1', 8770), HealthHandler).serve_forever()

if __name__ == "__main__":
    Thread(target=run_http_server, daemon=True).start()
    try:
        asyncio.run(run_listener())
    except KeyboardInterrupt:
        log.info("Listener stopped")
