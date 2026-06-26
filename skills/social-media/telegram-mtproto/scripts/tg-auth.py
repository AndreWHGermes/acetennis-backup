#!/usr/bin/env python3
"""Telegram MTProto авторизация через Pyrogram.
Использование: uv run python3 tg-auth.py <session_name> <api_id> <api_hash>

session_name — имя сессии (напр. main, secondary)
api_id — из my.telegram.org
api_hash — из my.telegram.org

Запускать с pty=true, так как Pyrogram запрашивает данные интерактивно."""
import sys
import os
import asyncio
from pyrogram import Client


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "tg_account"
    api_id = int(sys.argv[2]) if len(sys.argv) > 2 else None
    api_hash = sys.argv[3] if len(sys.argv) > 3 else None

    if not api_id or not api_hash:
        print("❌ Укажи api_id и api_hash: uv run python3 tg-auth.py <name> <api_id> <api_hash>")
        sys.exit(1)

    workdir = "/opt/data/telegram-sessions"
    os.makedirs(workdir, exist_ok=True)

    print(f"📂 Сессия: {workdir}/{name}.session")
    print(f"🔑 api_id={api_id}  api_hash={api_hash[:8]}...")

    app = Client(
        name,
        api_id=api_id,
        api_hash=api_hash,
        workdir=workdir,
        in_memory=False,
    )

    async def auth():
        async with app:
            me = await app.get_me()
            print(f"\n✅ **УСПЕШНО** — аккаунт авторизован!")
            print(f"   ID: {me.id}")
            print(f"   Имя: {me.first_name}")
            print(f"   Username: @{me.username}" if me.username else "   Username: не задан")
            print(f"   Номер: {me.phone_number}")
            print(f"   Premium: {'да' if me.is_premium else 'нет'}")
            print(f"\n📁 Сессия сохранена: {workdir}/{name}.session")

    try:
        asyncio.run(auth())
    except Exception as e:
        err = str(e)
        if "PHONE_NUMBER_INVALID" in err:
            print("❌ Неверный формат номера телефона")
        elif "PHONE_CODE_INVALID" in err:
            print("❌ Неверный код подтверждения")
        elif "SESSION_PASSWORD_NEEDED" in err:
            print("❌ Требуется пароль 2FA (облачный пароль)")
        elif "PHONE_CODE_EXPIRED" in err:
            print("❌ Код истёк, запроси новый")
        elif "FLOOD_WAIT" in err:
            import re
            m = re.search(r'(\d+)', err)
            wait = m.group(1) if m else "неизвестно"
            print(f"❌ Флуд-контроль: подожди {wait} секунд")
        else:
            print(f"❌ Ошибка: {err}")


if __name__ == "__main__":
    main()
