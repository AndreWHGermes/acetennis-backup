#!/usr/bin/env python3
"""Telegram MTProto авторизация — номера телефонов захардкожены."""
import sys
import os
import asyncio
from pyrogram import Client

# Телефоны Андрея
PHONES = {
    "main": "+79214089990",
    "second": "+79956238286",
}

API_IDS = {
    "main": 29627607,
    "second": 27665061,
}

API_HASHES = {
    "main": "31f56454685ca3c8b5ada285f8db7473",
    "second": "d342d81185ca4402c848418aa13ea12b",
}

async def run():
    name = sys.argv[1] if len(sys.argv) > 1 else "main"
    
    if name not in PHONES:
        print(f"❌ Неизвестный аккаунт: {name}")
        print(f"   Доступны: {', '.join(PHONES.keys())}")
        sys.exit(1)
    
    phone = PHONES[name]
    api_id = API_IDS[name]
    api_hash = API_HASHES[name]
    
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)
    session_path = os.path.join(workdir, name)

    print(f"📂 Аккаунт: {name}")
    print(f"📞 Номер: {phone}")
    print(f"🔑 api_id={api_id}  api_hash={api_hash[:8]}...")
    print()

    app = Client(
        session_path,
        api_id=api_id,
        api_hash=api_hash,
        workdir=workdir,
        in_memory=False
    )

    await app.connect()

    # Проверка: может уже авторизован
    try:
        me = await app.get_me()
        print(f"✅ **УЖЕ АВТОРИЗОВАН!**")
        print(f"   ID: {me.id}")
        print(f"   Имя: {me.first_name}")
        print(f"   Username: @{me.username}" if me.username else "   Username: —")
        await app.disconnect()
        return
    except:
        pass

    # Отправляем код
    try:
        sent = await app.send_code(phone)
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        await app.disconnect()
        sys.exit(1)

    method = str(sent.type)
    print(f"📨 Код отправлен через: {method}")
    
    if "app" in method.lower():
        print("🔄 Пробую переключить на SMS...")
        try:
            sent = await app.resend_code(phone, sent.phone_code_hash)
            print(f"📨 Теперь: {sent.type}")
        except Exception as e:
            print(f"⚠️ Не вышло: {e}")
    
    print()
    print(f"⏳ Введи код из {'SMS' if 'sms' in str(sent.type).lower() else 'Telegram'}:")
    print("   (напиши код цифрами и Enter)", flush=True)
    
    code = sys.stdin.readline().strip()
    if not code:
        print("❌ Код не введён")
        await app.disconnect()
        sys.exit(1)
    
    try:
        await app.sign_in(phone, sent.phone_code_hash, code)
    except Exception as e:
        err = str(e)
        if "SESSION_PASSWORD_NEEDED" in err:
            print("❌ Нужен 2FA пароль!")
            print("⏳ Введи облачный пароль:", flush=True)
            pwd = sys.stdin.readline().strip()
            if pwd:
                try:
                    await app.check_password(pwd)
                except Exception as pe:
                    print(f"❌ Неверный пароль: {pe}")
                    await app.disconnect()
                    sys.exit(1)
            else:
                print("❌ Пароль не введён")
                await app.disconnect()
                sys.exit(1)
        elif "PHONE_CODE_INVALID" in err:
            print("❌ Неверный код")
            await app.disconnect()
            sys.exit(1)
        elif "PHONE_CODE_EXPIRED" in err:
            print("❌ Код истёк, запроси новый")
            await app.disconnect()
            sys.exit(1)
        else:
            print(f"❌ {err}")
            await app.disconnect()
            sys.exit(1)

    me = await app.get_me()
    print(f"\n✅ **УСПЕШНО!** Аккаунт авторизован!")
    print(f"   ID: {me.id}")
    print(f"   Имя: {me.first_name}")
    print(f"   Username: @{me.username}" if me.username else "   Username: —")
    print(f"   📁 Сессия: {session_path}.session")

    await app.disconnect()

if __name__ == "__main__":
    asyncio.run(run())
