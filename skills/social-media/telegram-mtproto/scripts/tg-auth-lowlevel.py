#!/usr/bin/env python3
"""Telegram MTProto — низкоуровневая авторизация с ручным контролем.

Запускать ТОЛЬКО с pty=true (background + process submit).
Поддерживает: APP→SMS переключение, 2FA пароль, все коды ошибок.

Использование:
    uv run python3 tg-auth-lowlevel.py <name> <api_id> <api_hash>
    
    name     — имя сессии (напр. main, secondary)
    api_id   — из my.telegram.org
    api_hash — из my.telegram.org
"""
import sys
import os
import asyncio
from pyrogram import Client


async def run():
    name = sys.argv[1] if len(sys.argv) > 1 else "tg_account"
    api_id = int(sys.argv[2]) if len(sys.argv) > 2 else None
    api_hash = sys.argv[3] if len(sys.argv) > 3 else None

    if not api_id or not api_hash:
        print("❌ Использование: uv run python3 tg-auth-lowlevel.py <name> <api_id> <api_hash>")
        sys.exit(1)

    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)

    print(f"📂 Аккаунт: {name}")
    print(f"📁 Сессия: {workdir}/{name}.session")
    print(f"🔑 api_id={api_id}", flush=True)

    app = Client(
        name,
        api_id=api_id,
        api_hash=api_hash,
        workdir=workdir,
        in_memory=False,
    )

    await app.connect()

    # Проверка — может уже авторизован
    try:
        me = await app.get_me()
        print(f"✅ УЖЕ АВТОРИЗОВАН!")
        print(f"   ID: {me.id}")
        print(f"   Имя: {me.first_name}")
        print(f"   Username: @{me.username}" if me.username else "   Username: —")
        await app.disconnect()
        return
    except Exception:
        pass

    # Запрашиваем номер
    print("📞 Введи номер телефона (в формате +7XXXXXXXXXX):", flush=True)
    phone = sys.stdin.readline().strip()
    if not phone:
        print("❌ Номер не введён")
        await app.disconnect()
        sys.exit(1)

    # Отправляем код
    try:
        sent = await app.send_code(phone)
    except Exception as e:
        err = str(e)
        if "PHONE_NUMBER_INVALID" in err:
            print(f"❌ Неверный номер: {phone}")
        elif "FLOOD_WAIT" in err:
            import re
            m = re.search(r'(\d+)', err)
            wait = m.group(1) if m else "?"
            print(f"❌ Флуд-контроль: подожди {wait} секунд")
        else:
            print(f"❌ Ошибка: {err}")
        await app.disconnect()
        sys.exit(1)

    method = str(sent.type)
    print(f"📨 Код отправлен через: {method}")

    # Если код ушёл в Telegram App — пробуем переключить на SMS
    if "app" in method.lower():
        print("🔄 Пробую переключить на SMS...")
        try:
            sent = await app.resend_code(phone, sent.phone_code_hash)
            print(f"📨 Теперь код отправлен через: {sent.type}")
        except Exception as e:
            print(f"⚠️ Не вышло переключить: {e}")
            print(f"   Код придёт в Telegram App (проверь уведомления)")

    delivery = 'SMS' if 'sms' in str(sent.type).lower() else 'Telegram App'
    print(f"⏳ Введи код из {delivery}:", flush=True)
    code = sys.stdin.readline().strip()
    if not code:
        print("❌ Код не введён")
        await app.disconnect()
        sys.exit(1)

    # Пытаемся войти
    try:
        await app.sign_in(phone, sent.phone_code_hash, code)
    except Exception as e:
        err = str(e)
        if "SESSION_PASSWORD_NEEDED" in err:
            print("❌ Требуется 2FA пароль!")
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
            print(f"❌ Ошибка: {err}")
            await app.disconnect()
            sys.exit(1)

    # Успех
    me = await app.get_me()
    print(f"\n✅ УСПЕШНО! Аккаунт авторизован!")
    print(f"   ID: {me.id}")
    print(f"   Имя: {me.first_name} {me.last_name or ''}".strip())
    print(f"   Username: @{me.username}" if me.username else "   Username: —")
    print(f"   Номер: {me.phone_number}")
    print(f"   Premium: {'да' if me.is_premium else 'нет'}")
    print(f"\n📁 Сессия: {workdir}/{name}.session")

    await app.disconnect()


if __name__ == "__main__":
    asyncio.run(run())
