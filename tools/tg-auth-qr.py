#!/usr/bin/env python3
"""Telegram QR-авторизация — сканируешь QR и готово"""
import sys, os, asyncio
from telethon import TelegramClient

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
        print(f"УЖЕ АВТОРИЗОВАН: {me.first_name}")
        return
    
    # QR-авторизация
    print("Генерирую QR-код для авторизации...")
    print()
    
    # Сохраняем QR как PNG
    qr_path = f"/opt/data/telegram-sessions/{name}_qr.png"
    
    try:
        qr_login = await client.qr_login()
        # Рисуем QR в консоли
        print(qr_login.url)
        print()
        print("=" * 50)
        print("📱 ОТКРОЙ TELEGRAM НА ТЕЛЕФОНЕ")
        print("   Настройки → Устройства → Сканировать QR")
        print("   Или отсканируй QR-код камерой")
        print("=" * 50)
        print()
        
        # Ждём авторизацию
        await qr_login.wait()
        
        me = await client.get_me()
        print(f"\n✅ УСПЕХ! {me.first_name} | ID: {me.id} | @{me.username or '—'}")
        
    except Exception as e:
        print(f"Ошибка: {e}")
        # Пробуем сохранить QR как изображение
        try:
            import qrcode
            img = qrcode.make(qr_login.url)
            img.save(qr_path)
            print(f"QR сохранён: {qr_path}")
        except:
            print("qrcode не установлен, но ссылка выше")
    
    await client.disconnect()

asyncio.run(go())
