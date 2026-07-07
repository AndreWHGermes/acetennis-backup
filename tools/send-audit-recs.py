#!/opt/hermes/.venv/bin/python3
"""Send audit recommendations follow-up to Andrey via Telegram Bot API."""
import os, sys, requests

# Read token from .env
with open('/opt/data/.env') as f:
    for line in f:
        line = line.strip()
        if line.startswith('TELEGRAM_BOT_TOKEN='):
            token = line.split('=', 1)[1]
            break
    else:
        print("❌ Token not found")
        sys.exit(1)

TARGET_USER = 399924132  # Андрей

msg = (
    "📋 **Еженедельный аудит — Рекомендации**\n\n"
    "⚠️ **3 открытых Learning Task** уже неделю ждут действий:\n"
    "• LT-0001: business-assistant (качество 4.6) — требуется обучение\n"
    "• LT-0002: designer (качество 4.8) — требуется доработка визуальных решений\n"
    "• LT-0003: scout (качество 4.8) — требуется улучшение анализа трендов\n\n"
    "🎯 **Предлагаю запустить обучение** для этих агентов — LT созданы ещё 29.06\n\n"
    "📂 **Golden Reference Library требует наполнения:**\n"
    "• architectures/ — 0 записей\n"
    "• texts/ — 0 записей\n"
    "• cases/ — 0 записей\n"
    "• analytics/ — 0 записей\n"
    "• premium-home-references/ — 0 записей\n"
    "• ux/ — 0 записей\n"
    "✅ sites/ — 9 записей (единственная заполненная категория)\n\n"
    "🎯 **Предлагаю:** запустить Scout на пополнение Golden Library\n\n"
    "Ответь на это сообщение, чтобы дать команду."
)

url = f"https://api.telegram.org/bot{token}/sendMessage"
payload = {
    "chat_id": TARGET_USER,
    "text": msg,
    "parse_mode": "Markdown"
}

try:
    resp = requests.post(url, json=payload, timeout=15)
    if resp.status_code == 200:
        print(f"✅ Recommendations sent, message_id={resp.json()['result']['message_id']}")
    else:
        print(f"❌ API error: {resp.status_code} {resp.text}")
except Exception as e:
    print(f"❌ Error: {e}")
