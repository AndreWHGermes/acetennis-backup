#!/usr/bin/env python3
"""
HITL (Human In The Loop) — отправка запроса на подтверждение в Telegram.
Вызывается когда Скаут находит обновление и нужна команда Андрея.
"""
import json, os, sys, requests

CONFIG_PATH = "/opt/data/.env"
OPPORTUNITIES_PATH = "/opt/data/state/opportunities.json"

def get_bot_token():
    """Получить токен бота из config.yaml"""
    with open("/opt/data/config.yaml") as f:
        for line in f:
            if "bot_token:" in line:
                return line.split(":")[-1].strip().strip('"').strip("'")
    return None

def send_hitl(opportunity_title, opportunity_desc, score, chat_id="399924132"):
    """Отправить HITL-запрос в Telegram с кнопками"""
    token = get_bot_token()
    if not token or token == "***":
        # Попробуем из secure-vault
        print("⚠️ Токен не найден в config.yaml")
        return False
    
    message = (
        f"🤖 **HITL: Требуется подтверждение**\n\n"
        f"📌 **{opportunity_title}**\n"
        f"{opportunity_desc}\n\n"
        f"📊 Opportunity Score: **{score}/100**\n\n"
        f"⚠️ Требуется твоё решение:"
    )
    
    # Inline keyboard
    reply_markup = json.dumps({
        "inline_keyboard": [
            [
                {"text": "✅ Утвердить", "callback_data": f"hitl_approve_{score}"},
                {"text": "❌ Отклонить", "callback_data": f"hitl_reject_{score}"}
            ],
            [
                {"text": "🔍 Детали", "callback_data": f"hitl_details_{score}"}
            ]
        ]
    })
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
        "reply_markup": reply_markup
    }
    
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            print(f"✅ HITL отправлен: {opportunity_title}")
            return True
        else:
            print(f"❌ Ошибка HITL: {resp.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка HITL: {e}")
        return False

def record_opportunity(title, desc, score, opp_type="update"):
    """Записать opportunity в JSON"""
    import datetime
    os.makedirs(os.path.dirname(OPPORTUNITIES_PATH), exist_ok=True)
    
    data = {"opportunities": []}
    if os.path.exists(OPPORTUNITIES_PATH):
        with open(OPPORTUNITIES_PATH) as f:
            data = json.load(f)
    
    entry = {
        "id": f"opp_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "title": title,
        "description": desc,
        "score": score,
        "type": opp_type,
        "status": "proposed",
        "created_at": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "hitl_sent": False
    }
    data["opportunities"].append(entry)
    
    with open(OPPORTUNITIES_PATH, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Opportunity записана: {entry['id']}")
    return entry

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Использование: python3 hitl_send.py <title> <description> <score> [type]")
        sys.exit(1)
    
    title = sys.argv[1]
    desc = sys.argv[2]
    score = int(sys.argv[3])
    opp_type = sys.argv[4] if len(sys.argv) > 4 else "update"
    
    entry = record_opportunity(title, desc, score, opp_type)
    send_hitl(title, desc, score)
