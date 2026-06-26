#!/usr/bin/env python3
"""Telegram MTProto авторизация с ручным управлением."""
import sys
import os
import asyncio
import re
from pyrogram import Client
from pyrogram.enums import SentCodeType

async def auth_account(name, api_id, api_hash, phone, force_sms=True):
    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)
    session_path = os.path.join(workdir, name)

    print(f"📂 Сессия: {session_path}.session")
    print(f"📞 Номер: {phone}")
    print()

    app = Client(
        session_path,
        api_id=api_id,
        api_hash=api_hash,
        workdir=workdir,
        in_memory=False
    )

    await app.connect()

    try:
        # Проверяем, может уже авторизованы
        if await app.get_me():
            me = await app.get_me()
            print(f"✅ Уже авторизован как {me.first_name} (@{me.username})")
            return True
    except:
        pass

    # Отправляем код
    try:
        sent = await app.send_code(phone)
    except Exception as e:
        print(f"❌ Ошибка отправки кода: {e}")
        await app.disconnect()
        return False

    method = str(sent.type)
    print(f"📨 Код отправлен через: {method}")
    
    if force_sms and "app" in method.lower():
        print("🔄 Пытаемся переключить на SMS...")
        try:
            sent = await app.resend_code(phone, sent.phone_code_hash)
            method = str(sent.type)
            print(f"📨 Теперь код отправлен через: {method}")
        except Exception as e:
            print(f"⚠️ Не удалось переключить: {e}")
    
    print()
    print(f"⏳ Ожидаю код из {'SMS' if 'sms' in method.lower() else 'Telegram'}...")
    print(f"📝 Напиши код:")
    
    # Читаем код из stdin
    code = sys.stdin.readline().strip()
    if not code:
        print("❌ Код не введён")
        await app.disconnect()
        return False
    
    print(f"✅ Код получен, проверяю...")
    
    try:
        await app.sign_in(phone, sent.phone_code_hash, code)
    except Exception as e:
        err_str = str(e)
        if "SESSION_PASSWORD_NEEDED" in err_str:
            print("❌ Требуется 2FA пароль!")
            print("📝 Введи облачный пароль:")
            password = sys.stdin.readline().strip()
            if password:
                from pyrogram.errors import PasswordHashInvalid
                try:
                    await app.check_password(password)
                except PasswordHashInvalid:
                    print("❌ Неверный пароль 2FA")
                    await app.disconnect()
                    return False
            else:
                print("❌ Пароль не введён")
                await app.disconnect()
                return False
        elif "PHONE_CODE_INVALID" in err_str:
            print("❌ Неверный код. Попробуй ещё раз или запроси новый")
            await app.disconnect()
            return False
        elif "PHONE_CODE_EXPIRED" in err_str:
            print("❌ Код истёк. Запроси новый")
            await app.disconnect()
            return False
        else:
            print(f"❌ Ошибка: {err_str}")
            await app.disconnect()
            return False

    # Успех
    me = await app.get_me()
    print(f"\n✅ **УСПЕШНО** — аккаунт авторизован!")
    print(f"   ID: {me.id}")
    print(f"   Имя: {me.first_name} {me.last_name or ''}")
    print(f"   Username: @{me.username}" if me.username else "   Username: —")
    print(f"   Номер: {me.phone_number}")
    print(f"   Premium: {'да' if me.is_premium else 'нет'}")
    print(f"\n📁 Сессия сохранена: {session_path}.session")

    await app.disconnect()
    return True

async def main():
    if len(sys.argv) < 4:
        print("Использование: tg-auth-cli.py <name> <api_id> <api_hash>")
        sys.exit(1)
    
    name = sys.argv[1]
    api_id = int(sys.argv[2])
    api_hash = sys.argv[3]
    print(f"🔑 api_id={api_id}  api_hash={api_hash[:8]}...")
    print("📞 Введи номер телефона (в формате +7XXXXXXXXXX):", flush=True)
    phone = sys.stdin.readline().strip()
    if not phone:
        print("❌ Номер не введён")
        sys.exit(1)
    
    success = await auth_account(name, api_id, api_hash, phone)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
