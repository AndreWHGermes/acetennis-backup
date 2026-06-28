#!/usr/bin/env python3
"""
Telegram live status messenger for delegation progress.
Usage:
  send:   tg_status.py <chat_id> send <text> [cancel:<id>]   -> MSGID:123
  edit:   tg_status.py <chat_id> edit <text> <msg_id>        -> OK
  poll:   tg_status.py <chat_id> poll <msg_id> [cancel:<id>] -> runs until killed
  done:   tg_status.py <chat_id> done <msg_id> <sec>         -> OK
  cancel: tg_status.py <chat_id> cancel <msg_id>             -> CANCELLED
  delete: tg_status.py <chat_id> delete <msg_id>             -> OK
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

# Parse args: cancel:X separated, last digit = msg_id, rest = text
text_parts = []
msg_id = None
cancel_id = None
for arg in sys.argv[3:]:
    if arg.startswith("cancel:"):
        cancel_id = arg.split(":", 1)[1]
    elif arg.isdigit():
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

def status_btn(cid=None):
    cid = cid or cancel_id or "unknown"
    return json.dumps({"inline_keyboard": [[
        {"text": "\u274C \u041E\u0442\u043C\u0435\u043D\u0438\u0442\u044C", "callback_data": f"cancel:{cid}"}
    ]]})

def clear_btn():
    return json.dumps({"inline_keyboard": []})

if action == "send":
    payload = {
        'chat_id': chat_id, 'text': text,
        'parse_mode': 'HTML', 'disable_notification': True
    }
    if cancel_id:
        payload['reply_markup'] = status_btn()
    result = tg_call("sendMessage", payload)
    if result.get('ok'):
        print("MSGID:" + str(result['result']['message_id']))
    else:
        sys.exit(1)

elif action == "edit" and msg_id:
    payload = {'chat_id': chat_id, 'message_id': int(msg_id), 'text': text, 'parse_mode': 'HTML'}
    if cancel_id:
        payload['reply_markup'] = status_btn()
    result = tg_call("editMessageText", payload)
    if result.get('ok'):
        print("OK")
    else:
        sys.exit(1)

elif action == "delete" and msg_id:
    result = tg_call("deleteMessage", {'chat_id': chat_id, 'message_id': int(msg_id)})
    if result.get('ok'):
        print("DELETED")
    else:
        sys.exit(1)

elif action == "poll" and msg_id:
    start = time.time()
    mid = int(msg_id)
    frames = ["\u23F3 \u0416\u0434\u0451\u043c.", "\u23F3 \u0416\u0434\u0451\u043c..", "\u23F3 \u0416\u0434\u0451\u043c..."]
    btn = status_btn()
    idx = 0
    deadline = time.time() + 600
    while time.time() < deadline:
        elapsed = int(time.time() - start)
        status_text = f"<b>{frames[idx % len(frames)]}</b> ({elapsed}\u0441)"
        tg_call("editMessageText", {
            'chat_id': chat_id, 'message_id': mid,
            'text': status_text, 'parse_mode': 'HTML', 'reply_markup': btn
        })
        idx += 1
        time.sleep(2)

elif action == "done" and msg_id:
    elapsed_sec = 0
    who = ""
    for arg in sys.argv[3:]:
        if arg.isdigit():
            elapsed_sec = int(arg)
        elif not arg.startswith("cancel:"):
            who = arg
    label = f" \u041F\u0435\u0440\u0435\u0434\u0430\u043D\u043E {who}" if who else ""
    result = tg_call("editMessageText", {
        'chat_id': chat_id, 'message_id': int(msg_id),
        'text': f"\u2705{label}! ({elapsed_sec}\u0441)",
        'parse_mode': 'HTML', 'reply_markup': clear_btn()
    })
    if result.get('ok'):
        print("OK")
    else:
        sys.exit(1)

elif action == "cancel" and msg_id:
    result = tg_call("editMessageText", {
        'chat_id': chat_id, 'message_id': int(msg_id),
        'text': "\u274C \u041E\u0442\u043C\u0435\u043D\u0435\u043D\u043E",
        'parse_mode': 'HTML', 'reply_markup': clear_btn()
    })
    if result.get('ok'):
        print("CANCELLED")
    else:
        sys.exit(1)
