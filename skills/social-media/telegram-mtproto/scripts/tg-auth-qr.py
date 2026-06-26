#!/usr/bin/env python3
"""QR-код авторизация Telegram — когда код не приходит.
Запуск: uv run python3 scripts/tg-auth-qr.py <main|second>
Выводит: QR (.png) + tg://login token — отправлять пользователю ОБА варианта."""
import sys, os, asyncio
from telethon import TelegramClient
import qrcode

API_IDS = {"main": 29627607, "second": 27665061}
API_HASHES = {"main": "31f56454685ca3c8b5ada285f8db7473", "second": "d342d81185ca4402c848418aa13ea12b"}

async def go():
    name = sys.argv[1] if len(sys.argv) > 1 else "main"
    if name not in API_IDS:
        print(f"❌ Неизвестный аккаунт: {name}")
        print(f"   Доступны: {', '.join(API_IDS.keys())}")
        sys.exit(1)

    api_id = API_IDS[name]
    api_hash = API_HASHES[name]
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)

    client = TelegramClient(f"{workdir}/{name}", api_id, api_hash)
    await client.connect()

    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"✅ УЖЕ АВТОРИЗОВАН: {me.first_name} @{me.username or '—'}")
        return

    qr_login = await client.qr_login()

    # Генерируем QR как PNG
    img = qrcode.make(qr_login.url)
    qr_path = f"{workdir}/{name}_qr.png"
    img.save(qr_path)

    print(f"📱 QR-код: {qr_path}")
    print(f"MEDIA_PATH:{qr_path}")
    print()
    print("🔗 TG.LOGIN TOKEN (отправить пользователю текстом):")
    print(qr_login.url)
    print()
    print("📱 Открой Telegram → Настройки → Устройства → Сканировать QR")
    print("   ИЛИ: скопируй tg:// ссылку → вставь в браузер → нажми Да")
    print()
    print("⏳ Жду до 3 минут...")

    try:
        await asyncio.wait_for(qr_login.wait(), timeout=180)
        me = await client.get_me()
        print(f"\n✅ УСПЕХ! {me.first_name} | ID: {me.id} | @{me.username or '—'}")
    except asyncio.TimeoutError:
        print("\n❌ Таймаут 3 мин — токен истёк. Запусти заново для свежего QR.")

    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(go())
