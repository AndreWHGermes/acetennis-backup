#!/usr/bin/env python3
"""
Universal status watcher for Hermes responses.
Shows timer message via Telegram Bot API (free, no LLM tokens).

Usage:
  python3 status_watcher.py start <chat_id> [thread_id] [subagent_id]
  python3 status_watcher.py stop <pid>

NO getUpdates polling — uses only sendMessage/editMessageText.
The main Hermes gateway handles callback_query (button press).
"""
import sys, json, os, time, threading

# --- Token ---
_token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
if not _token:
    _env = "/opt/data/.env"
    if os.path.exists(_env):
        with open(_env) as f:
            for line in f:
                line = line.strip()
                if "TELEGRAM_BOT_TOKEN" in line:
                    eq = line.find("=")
                    if eq > 0:
                        _token = line[eq+1:].strip()
                        break
if not _token:
    print("ERR:no_token")
    sys.exit(1)

API = "https://api.telegram.org/bot" + _token
CANCEL_REQ = "/tmp/hermes_cancel_now.json"

def tg(method, **kw):
    import urllib.request, urllib.parse
    try:
        r = urllib.request.urlopen(
            API + "/" + method,
            data=urllib.parse.urlencode(kw).encode(),
            timeout=10)
        return json.loads(r.read())
    except Exception as e:
        return {"ok": False, "error": str(e)}

# ── Формат времени: <60с → "12с", ≥60с → "1.20с" (минуты.секунды) ──
def _fmt_time(secs):
    if secs < 60:
        return f"{secs}с"
    m, s = divmod(secs, 60)
    return f"{m}.{s:02d}с"


def start_watcher(chat_id, thread_id=None, subagent_id=""):
    cid = int(chat_id)
    tid = int(thread_id) if thread_id else None
    sid = subagent_id or ""

    cancel_data = "cancel:" + sid
    kbd = json.dumps({"inline_keyboard": [[{
        "text": "Отменить задачу",
        "callback_data": cancel_data
    }]]})
    empty_kbd = json.dumps({"inline_keyboard": []})

    payload = {"chat_id": cid, "text": "Обрабатываю запрос...",
               "parse_mode": "HTML", "reply_markup": kbd}
    if tid: payload["message_thread_id"] = tid

    r = tg("sendMessage", **payload)
    if not r.get("ok"):
        print("FAIL:" + str(r))
        sys.exit(1)
    mid = r["result"]["message_id"]
    pid = os.getpid()

    with open(f"/tmp/hermes_watcher_{pid}.json", "w") as f:
        json.dump({"cid": cid, "mid": mid, "tid": tid,
                   "start": time.time(), "sid": sid}, f)

    print("OK:" + str(mid))
    sys.stdout.flush()

    # Update loop — NO getUpdates! Only editMessageText for timer.
    # The main Hermes gateway handles callback_query (button press).
    start = time.time()
    sf = f"/tmp/hermes_watcher_{pid}.stop"

    while True:
        if os.path.exists(sf):
            os.unlink(sf)
            _done(cid, mid, start, empty_kbd, pid)
            return
        el = int(time.time() - start)
        # Check if cancel was requested by main gateway
        if os.path.exists(CANCEL_REQ):
            _done(cid, mid, start, empty_kbd, pid)
            return
        tg("editMessageText", chat_id=cid, message_id=mid,
           text=chr(0x23f3) + " Обрабатываю... (" + _fmt_time(el) + ")",
           parse_mode="HTML", reply_markup=kbd)
        time.sleep(3)

def _done(cid, mid, start, empty_kbd, pid):
    tg("deleteMessage", chat_id=cid, message_id=mid)
    _cleanup(pid)

def _cleanup(pid):
    for f in [f"/tmp/hermes_watcher_{pid}.json",
              f"/tmp/hermes_watcher_{pid}.stop", CANCEL_REQ]:
        try: os.unlink(f)
        except: pass

def stop_watcher(pid):
    with open(f"/tmp/hermes_watcher_{pid}.stop", "w") as f:
        f.write("stop")
    print("OK:" + str(pid))

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else ""
    if a == "start":
        start_watcher(
            sys.argv[2] if len(sys.argv) > 2 else "",
            sys.argv[3] if len(sys.argv) > 3 else None,
            sys.argv[4] if len(sys.argv) > 4 else None)
    elif a == "stop":
        stop_watcher(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    else:
        print("Use: start <chat_id> [thread_id] [subagent_id] | stop <pid>")
