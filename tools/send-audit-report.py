#!/opt/hermes/.venv/bin/python3
"""Send weekly audit report to Andrey via Telegram MTProto."""
import asyncio
import os
import sys

sys.path.insert(0, "/opt/data/pylib")

from telethon import TelegramClient

API_ID = 29627607
API_HASH = "31f56454685ca3c8b5ada285f8db7473"
REPORT_PATH = "/opt/data/reports/audit_2026-07-06.md"
TARGET_USER = 399924132  # Андрей
SESSION_NAME = "main"


async def main():
    client = TelegramClient(
        session=SESSION_NAME,
        api_id=API_ID,
        api_hash=API_HASH,
        timeout=30,
    )

    # client.session_path is set by the library; we override it
    client.session.filename = "/opt/data/telegram-sessions/main.session"

    await client.connect()
    if not await client.is_user_authorized():
        print("❌ Not authorized — session file may need re-auth")
        return

    me = await client.get_me()
    print(f"✅ Logged in as: {me.first_name} (@{me.username})", flush=True)

    # Build report
    report = (
        "🏛️ **Еженедельный аудит системы** — 06.07.2026\n\n"
        "🏆 **Лучшие цепочки:**\n"
        "• KITAS SEO сайт (БА→Scout→Designer→Copy→Chief→Critic→Synth) — 4.8 (0 запусков)\n"
        "• Padel School — 4.0 (1 запуск)\n\n"
        "⚠️ **Проблемные агенты (деградация):**\n"
        "• business-assistant — 4.6\n"
        "• designer — 4.8\n"
        "• scout — 4.8\n\n"
        "📚 База знаний: 0 уроков\n\n"
        "📂 **Golden Reference Library:**\n"
        "• sites/ — 9 записей ✅\n"
        "• architectures/ — пусто ❌\n"
        "• texts/ — пусто ❌\n"
        "• cases/ — пусто ❌\n"
        "• analytics/ — пусто ❌\n"
        "• premium-home-references/ — пусто ❌\n"
        "• ux/ — пусто ❌\n\n"
        "💡 **Рекомендации:**\n"
        "• Создать Learning Task для business-assistant, scout, designer\n"
        "• Пополнить Golden Library: architectures, texts, cases, analytics, premium-home, ux\n"
        "• Запросить Scout о новых технологиях"
    )

    msg = await client.send_message(TARGET_USER, report)
    print(f"✅ Report sent to Andrey, message_id={msg.id}", flush=True)
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
