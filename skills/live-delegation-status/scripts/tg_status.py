#!/usr/bin/env python3
"""
Telegram live status messenger for delegation progress.
Usage:
  tg_status.py <chat_id> send <text> [cancel:<id>]   -> MSGID:123
  tg_status.py <chat_id> edit <text> <msg_id>         -> OK
  tg_status.py <chat_id> poll <msg_id>                -> runs until killed (5min max)
  tg_status.py <chat_id> done <msg_id> <sec>          -> ✅ Done
  tg_status.py <chat_id> delete <msg_id>              -> OK
  tg_status.py <chat_id> addbtn <msg_id> <cancel:id>  -> adds cancel button
"""
import re, urllib.request, urllib.parse, json, sys, time

token = None
with open('/opt/data/.env') as f:
    for line in f:
        line = line.strip()
        if 'TELEGRAM_BOT_TOKEN' in line:
            eq = line.find('=')
            if eq > 0:
                token = line[eq+1:]
                break
if not token:
    sys.exit(1)

chat_id = sys.argv[1]
action = sys.argv[2]

text_parts = []; msg_id = None; cancel_id = None
for i, arg in enumerate(sys.argv[3:], start=3):
    if arg.startswith('cancel:'):
        cancel_id = arg.split(':', 1)[1]
    elif arg.isdigit() and i == len(sys.argv) - 1:
        msg_id = arg
    else:
        text_parts.append(arg)
text = ' '.join(text_parts)

api = "https://api.telegram.org/bot" + token

def tg_call(method, params):
    url = api + "/" + method
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data)
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        return {"ok": False, "error": body}

if action == "send":
    payload = {'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML', 'disable_notification': True}
    if cancel_id:
        payload['reply_markup'] = json.dumps({"inline_keyboard": [[{"text": "❌ Отменить", "callback_data": f"cancel:{cancel_id}"}]]})
    result = tg_call("sendMessage", payload)
    print("MSGID:" + str(result['result']['message_id']) if result.get('ok') else "FAIL")
    if not result.get('ok'): sys.exit(1)

elif action == "addbtn" and msg_id and cancel_id:
    payload = {'chat_id': chat_id, 'message_id': int(msg_id),
        'reply_markup': json.dumps({"inline_keyboard": [[{"text": "❌ Отменить", "callback_data": f"cancel:{cancel_id}"}]]})}
    result = tg_call("editMessageReplyMarkup", payload)
    print("OK" if result.get('ok') else "FAIL")

elif action == "edit" and msg_id:
    result = tg_call("editMessageText", {'chat_id': chat_id, 'message_id': int(msg_id), 'text': text, 'parse_mode': 'HTML'})
    print("OK" if result.get('ok') else "FAIL")

elif action == "delete" and msg_id:
    result = tg_call("deleteMessage", {'chat_id': chat_id, 'message_id': int(msg_id)})
    print("DELETED" if result.get('ok') else "FAIL")

elif action == "poll" and msg_id:
    start = time.time(); mid = int(msg_id)
    frames = ["⏳ Ждём.", "⏳ Ждём..", "⏳ Ждём..."]
    idx = 0; deadline = time.time() + 600
    while time.time() < deadline:
        elapsed = int(time.time() - start)
        status_text = f"<b>{frames[idx % 3]}</b> ({elapsed}с)"
        tg_call("editMessageText", {'chat_id': chat_id, 'message_id': mid, 'text': status_text, 'parse_mode': 'HTML'})
        idx += 1; time.sleep(2)

elif action == "done" and len(sys.argv) > 4 and msg_id:
    elapsed_sec = int(sys.argv[4]) if sys.argv[4].isdigit() else 0
    result = tg_call("editMessageText", {'chat_id': chat_id, 'message_id': int(msg_id), 'text': f"✅ Готово! ({elapsed_sec}с)", 'parse_mode': 'HTML'})
    print("OK" if result.get('ok') else "FAIL")
