#!/usr/bin/env python3
"""QR-код авторизация Telegram"""
import sys, os, asyncio
from telethon import TelegramClient
import qrcode

API_IDS = {"main": 29627607, "second": 27665061}
API_HASHES = {"main": "31f56454685ca3c8b5ada285f8db7473", "second": "d342d81185ca4402c848418aa13ea12b"}

async def go():
    name = sys.argv[1]
    api_id = API_IDS[name]
    api_hash = API_HASHES[name]
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)
    
    client = TelegramClient(f"{workdir}/{name}", api_id, api_hash)
    await client.connect()
    
    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"✅ УЖЕ АВТОРИЗОВАН: {me.first_name}")
        return
    
    qr_login = await client.qr_login()
    
    # Генерируем QR как PNG
    img = qrcode.make(qr_login.url)
    qr_path = f"/opt/data/telegram-sessions/{name}_qr.png"
    img.save(qr_path)
    print(f"QR сохранён: {qr_path}")
    print(f"MEDIA_PATH:{qr_path}")
    print()
    print("📱 Открой Telegram → Настройки → Устройства → Сканировать QR")
    print("   Или просто наведи камеру на QR-код")
    
    # Ждём до 5 минут
    try:
        await asyncio.wait_for(qr_login.wait(), timeout=300)
        me = await client.get_me()
        print(f"\n✅ УСПЕХ! {me.first_name} | ID: {me.id}")
    except asyncio.TimeoutError:
        print("\n❌ Таймаут 5 минут — QR истёк")
    
    await client.disconnect()

asyncio.run(go())
