#!/opt/hermes/.venv/bin/python3
"""Send audit report via Telegram Bot API."""
import os, sys, json, requests

# Read token from .env
with open('/opt/data/.env') as f:
    for line in f:
        line = line.strip()
        if line.startswith('TELEGRAM_BOT_TOKEN='):
            token = line.split('=', 1)[1]
            break
    else:
        print("❌ Token not found in .env")
        sys.exit(1)

TARGET_USER = 399924132  # Андрей
REPORT_PATH = "/opt/data/reports/audit_2026-07-06.md"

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

url = f"https://api.telegram.org/bot{token}/sendMessage"
payload = {
    "chat_id": TARGET_USER,
    "text": report,
    "parse_mode": "Markdown"
}

try:
    resp = requests.post(url, json=payload, timeout=15)
    if resp.status_code == 200:
        print(f"✅ Report sent to Andrey, message_id={resp.json()['result']['message_id']}")
    else:
        print(f"❌ API error: {resp.status_code} {resp.text}")
except Exception as e:
    print(f"❌ Error: {e}")
