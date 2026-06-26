#!/usr/bin/env python3
"""Telegram MTProto авторизация через Telethon с разными способами."""
import sys
import os
import asyncio
from telethon import TelegramClient
from telethon.errors import *
from telethon.tl.functions.auth import ResendCodeRequest, SendCodeRequest, CheckPasswordRequest
from telethon.tl.types.auth import SentCode, SentCodeTypeSms, SentCodeTypeCall, SentCodeTypeApp
from telethon.tl.types import CodeSettings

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

async def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "main"
    
    if name not in PHONES:
        print(f"❌ Нет такого: {name}. Доступны: {', '.join(PHONES.keys())}")
        sys.exit(1)
    
    phone = PHONES[name]
    api_id = API_IDS[name]
    api_hash = API_HASHES[name]
    
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)
    
    print(f"📂 Аккаунт: {name}")
    print(f"📞 Номер: {phone}")
    print(f"🔑 api_id={api_id}  api_hash={api_hash[:8]}...")
    
    client = TelegramClient(f"{workdir}/{name}", api_id, api_hash)
    await client.connect()
    
    # Проверка: может уже авторизован
    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"\n✅ **УЖЕ АВТОРИЗОВАН!** {me.first_name} (@{me.username})")
        await client.disconnect()
        return
    
    print("\n📤 Отправляю код...")
    
    try:
        result = await client(SendCodeRequest(phone, api_id, api_hash, CodeSettings()))
    except PhoneNumberInvalidError:
        print("❌ Неверный номер телефона")
        await client.disconnect()
        sys.exit(1)
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        await client.disconnect()
        sys.exit(1)
    
    sent_type = type(result.type).__name__
    print(f"📨 Тип отправки: {sent_type}")
    
    # Если через APP — пробуем SMS и звонок по очереди
    attempts = 0
    while isinstance(result.type, SentCodeTypeApp) and attempts < 2:
        attempts += 1
        print(f"🔄 Попытка {attempts}: переключаю на другой способ...")
        try:
            result = await client(ResendCodeRequest(phone, result.phone_code_hash))
            sent_type = type(result.type).__name__
            print(f"📨 Теперь: {sent_type}")
        except Exception as e:
            print(f"⚠️ Не удалось переключить: {e}")
            break
    
    # Если через APP так и осталось — пробуем звонок
    if isinstance(result.type, SentCodeTypeApp):
        print("📞 Код только внутри Telegram. Пробую запросить звонок...")
        try:
            result = await client(ResendCodeRequest(phone, result.phone_code_hash))
            sent_type = type(result.type).__name__
            print(f"📨 Теперь: {sent_type}")
        except:
            pass
    
    method = "SMS" if isinstance(result.type, SentCodeTypeSms) else \
             "звонок (позвонит робот)" if isinstance(result.type, SentCodeTypeCall) else \
             "Telegram App" if isinstance(result.type, SentCodeTypeApp) else "другой"
    
    print(f"\n⏳ Ожидаю код ({method})...")
    print("📝 Напиши код цифрами:")
    
    code = sys.stdin.readline().strip()
    if not code:
        print("❌ Код не введён")
        await client.disconnect()
        sys.exit(1)
    
    # Пробуем войти с кодом
    try:
        await client.sign_in(phone=phone, code=code, phone_code_hash=result.phone_code_hash)
    except SessionPasswordNeededError:
        print("🔐 Требуется 2FA пароль!")
        print("📝 Введи облачный пароль:")
        pwd = sys.stdin.readline().strip()
        if pwd:
            try:
                await client(CheckPasswordRequest(pwd))
            except PasswordHashInvalidError:
                print("❌ Неверный пароль")
                await client.disconnect()
                sys.exit(1)
        else:
            print("❌ Пароль не введён")
            await client.disconnect()
            sys.exit(1)
    except PhoneCodeInvalidError:
        print("❌ Неверный код")
        await client.disconnect()
        sys.exit(1)
    except PhoneCodeExpiredError:
        print("❌ Код истёк, нужен новый")
        await client.disconnect()
        sys.exit(1)
    except Exception as e:
        print(f"❌ Ошибка входа: {e}")
        await client.disconnect()
        sys.exit(1)
    
    # Успех
    me = await client.get_me()
    print(f"\n✅ **УСПЕШНО!**")
    print(f"   ID: {me.id}")
    print(f"   Имя: {me.first_name} {me.last_name or ''}")
    print(f"   Username: @{me.username}" if me.username else "   Username: —")
    print(f"   📁 Сессия: {workdir}/{name}.session")
    
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
