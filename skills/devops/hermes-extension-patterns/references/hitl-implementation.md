# HITL Implementation: Telegram Inline Keyboard

Full implementation of Human In The Loop for Hermes Agent via Telegram inline buttons.

## Script: /opt/data/scripts/hitl_send.py

```python
#!/usr/bin/env python3
import json, os, sys, requests, datetime

CONFIG_PATH = "/opt/data/.env"
OPPORTUNITIES_PATH = "/opt/data/state/opportunities.json"

def get_bot_token():
    """Get bot token from config.yaml"""
    with open("/opt/data/config.yaml") as f:
        for line in f:
            if "bot_token:" in line:
                return line.split(":")[-1].strip().strip('"').strip("'")
    return None

def send_hitl(opportunity_title, opportunity_desc, score, chat_id="399924132"):
    token = get_bot_token()
    if not token or token == "***":
        return False
    
    message = (
        f"🤖 **HITL: Требуется подтверждение**\n\n"
        f"📌 **{opportunity_title}**\n{opportunity_desc}\n\n"
        f"📊 Opportunity Score: **{score}/100**\n\n"
        f"⚠️ Требуется твоё решение:"
    )
    
    reply_markup = json.dumps({
        "inline_keyboard": [
            [{"text": "✅ Утвердить", "callback_data": f"hitl_approve_{score}"},
             {"text": "❌ Отклонить", "callback_data": f"hitl_reject_{score}"}],
            [{"text": "🔍 Детали", "callback_data": f"hitl_details_{score}"}]
        ]
    })
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown", "reply_markup": reply_markup}
    
    try:
        resp = requests.post(url, json=payload, timeout=10)
        return resp.status_code == 200
    except Exception as e:
        print(f"HITL error: {e}")
        return False

def record_opportunity(title, desc, score, opp_type="update"):
    os.makedirs(os.path.dirname(OPPORTUNITIES_PATH), exist_ok=True)
    data = {"opportunities": []}
    if os.path.exists(OPPORTUNITIES_PATH):
        with open(OPPORTUNITIES_PATH) as f:
            data = json.load(f)
    
    entry = {
        "id": f"opp_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "title": title, "description": desc, "score": score,
        "type": opp_type, "status": "proposed",
        "created_at": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "hitl_sent": False
    }
    data["opportunities"].append(entry)
    with open(OPPORTUNITIES_PATH, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return entry

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 hitl_send.py <title> <description> <score> [type]")
        sys.exit(1)
    title = sys.argv[1]
    desc = sys.argv[2]
    score = int(sys.argv[3])
    opp_type = sys.argv[4] if len(sys.argv) > 4 else "update"
    entry = record_opportunity(title, desc, score, opp_type)
    send_hitl(title, desc, score)
```

## Usage

```bash
# Create HITL request for an update
python3 /opt/data/scripts/hitl_send.py \
  "DeepSeek V5 released" \
  "Новая версия DeepSeek V5 с улучшенным reasoning" \
  85 \
  update
```

## Integration with Scout

When Scout discovers an update with Opportunity Score > 60:
1. Record in `opportunities.json` with status 'proposed'
2. If type is 'update' — trigger HITL via hitl_send.py
3. Wait for user approval via Telegram buttons

## Callback Handling

The Telegram bot needs to handle `callback_query` updates:

```python
# In the bot's webhook handler:
if update.callback_query:
    data = update.callback_query.data  # e.g. "hitl_approve_85"
    action, result, score = data.split('_')
    if result == 'approve':
        # Update opportunity status to 'approved'
        # Execute the update
        pass
    elif result == 'reject':
        # Update opportunity status to 'rejected'
        pass
```

Note: Hermes Gateway doesn't natively handle inline keyboard callbacks as of v0.15.1. The callback handling needs to be implemented separately (via a small Flask/FastAPI webhook or a polling script).
