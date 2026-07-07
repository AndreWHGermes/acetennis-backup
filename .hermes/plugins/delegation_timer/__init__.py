"""
Delegation Watcher — Hermes plugin (v1.3.0).

Показывает живой таймер в Telegram при делегировании задач агентам.
Обновляет статус-сообщение каждые ~3 секунды.
Содержит inline-кнопку ❌ Отмена для отмены делегирования.
При нажатии Отмена — агент реально прерывается через interrupt_subagent().
"""
from __future__ import annotations
import json
import logging
import os
import sys
import threading
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)
_DEBUG_LOG = "/tmp/hermes_watcher_debug.log"


def _dbg(msg: str) -> None:
    try:
        with open(_DEBUG_LOG, "a") as f:
            f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
        print(f"[delegation-watcher] {msg}", file=sys.stderr, flush=True)
    except Exception:
        print(f"[delegation-watcher] {msg}", file=sys.stderr, flush=True)


_active: Dict[str, dict] = {}
_lock = threading.Lock()
_callback_map: Dict[str, str] = {}
_callback_lock = threading.Lock()
CALLBACK_PREFIX = "cancel_del_"


def _get_bot_token() -> str:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    if not token:
        env_path = "/opt/data/.env"
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if "TELEGRAM_BOT_TOKEN" in line:
                        eq = line.find("=")
                        if eq > 0:
                            token = line[eq + 1:]
                            break
    return token


def _tg_call(method: str, params: dict) -> dict:
    token = _get_bot_token()
    if not token:
        return {"ok": False, "error": "no token"}
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        logger.debug("Telegram API call %s failed: %s", method, e)
        return {"ok": False, "error": str(e)}


def _cancel_keyboard(child_session_id: str) -> str:
    callback_data = f"{CALLBACK_PREFIX}{child_session_id}"
    with _callback_lock:
        _callback_map[callback_data] = child_session_id
    return json.dumps({
        "inline_keyboard": [
            [{"text": "❌ Отмена", "callback_data": callback_data}]
        ]
    })


def _parse_chat_info(session_key: str) -> Optional[dict]:
    parts = session_key.split(":")
    if len(parts) < 5 or parts[0] != "agent" or parts[1] != "main":
        return None
    result = {"platform": parts[2], "chat_type": parts[3], "chat_id": parts[4]}
    if parts[3] == "thread" and len(parts) > 5:
        result["thread_id"] = parts[5]
    elif parts[3] == "dm" and len(parts) > 5:
        result["thread_id"] = parts[5]
    return result


def _interrupt_subagent(subagent_id: str) -> bool:
    """Try to interrupt a running subagent by its subagent_id."""
    try:
        from tools.delegate_tool import interrupt_subagent as _do_interrupt
        return _do_interrupt(subagent_id)
    except ImportError:
        _dbg(f"interrupt_subagent: cannot import from tools.delegate_tool")
        return False
    except Exception as e:
        _dbg(f"interrupt_subagent: error: {e}")
        return False


def _timer_updater(child_session_id: str) -> None:
    msg_templates = [
        "⏳ Агент анализирует задачу...",
        "⏳ Агент работает над задачей...",
        "⏳ Продолжаем ждать агента...",
    ]
    while True:
        with _lock:
            info = _active.get(child_session_id)
            if not info or info.get("status") != "running":
                return
            chat_id = info["chat_id"]
            message_id = info["message_id"]
        elapsed = int(time.time() - info["start_time"])
        if elapsed < 3:
            text = "⏳ Передаю задачу..."
        elif elapsed < 10:
            text = msg_templates[0]
        elif elapsed < 30:
            text = msg_templates[1]
        else:
            text = msg_templates[2]
        el_str = _format_elapsed(elapsed)
        text = f"{text} ({el_str})"
        _tg_call("editMessageText", {
            "chat_id": chat_id, "message_id": message_id,
            "text": text, "parse_mode": "HTML",
            "reply_markup": _cancel_keyboard(child_session_id),
        })
        for _ in range(3):
            time.sleep(1)
            with _lock:
                if child_session_id not in _active:
                    return
                if _active[child_session_id].get("status") != "running":
                    return


def _format_elapsed(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}с"
    m = seconds // 60
    s = seconds % 60
    return f"{m}м {s}с"


def _handle_cancel_callback(callback_data: str, chat_id: str,
                            message_id: int, callback_query_id: str) -> None:
    _dbg(f"Cancel callback: data={callback_data}")
    with _callback_lock:
        child_session_id = _callback_map.pop(callback_data, None)
    if not child_session_id:
        _tg_call("answerCallbackQuery", {
            "callback_query_id": callback_query_id,
            "text": "❌ Задача уже завершена", "show_alert": False,
        })
        return

    with _lock:
        info = _active.get(child_session_id)
        if not info:
            _tg_call("answerCallbackQuery", {
                "callback_query_id": callback_query_id,
                "text": "❌ Задача уже завершена", "show_alert": False,
            })
            return
        info["status"] = "cancelled"
        subagent_id = info.get("subagent_id")
        _active.pop(child_session_id, None)

    elapsed = int(time.time() - info["start_time"])
    el_str = _format_elapsed(elapsed)

    # Аcknowledge button press
    _tg_call("answerCallbackQuery", {
        "callback_query_id": callback_query_id,
        "text": "❌ Отменяю...", "show_alert": False,
    })

    # Edit message to show cancellation
    _tg_call("editMessageText", {
        "chat_id": chat_id, "message_id": message_id,
        "text": f"❌ Отменяю задачу...", "parse_mode": "HTML",
    })

    # 🔥 REAL INTERRUPT: stop the subagent
    if subagent_id:
        _dbg(f"Cancel: interrupting subagent_id={subagent_id}")
        interrupted = _interrupt_subagent(subagent_id)
        _dbg(f"Cancel: interrupt result={interrupted}")
    else:
        _dbg(f"Cancel: no subagent_id for {child_session_id}")

    # Final update
    _tg_call("editMessageText", {
        "chat_id": chat_id, "message_id": message_id,
        "text": f"❌ Задача отменена через {el_str}", "parse_mode": "HTML",
    })

    t = threading.Thread(
        target=_delayed_delete, args=(chat_id, message_id, 3), daemon=True
    )
    t.start()
    logger.info("User cancelled delegation %s (was running for %s)",
                child_session_id, el_str)


_chat_cache: Dict[str, dict] = {}
_chat_cache_lock = threading.Lock()


def on_pre_gateway_dispatch(**kwargs: Any) -> None:
    """Cache chat info + handle callback_query from Cancel button."""
    event = kwargs.get("event")
    if not event:
        return
    source = getattr(event, "source", None)

    # Handle callback_query
    if source is None:
        raw = getattr(event, "raw", None) or getattr(event, "_raw", None)
        if raw is None:
            return
        cq = (raw.get("callback_query") if isinstance(raw, dict)
              else getattr(raw, "callback_query", None))
        if not cq:
            return
        _dbg("pre_gateway_dispatch: callback_query detected")
        cq_data = (cq.get("data", "") if isinstance(cq, dict)
                   else getattr(cq, "data", ""))
        if not cq_data.startswith(CALLBACK_PREFIX):
            return
        if isinstance(cq, dict):
            msg = cq.get("message", {})
            chat = msg.get("chat", {})
            cb_chat_id = str(chat.get("id", ""))
            cb_msg_id = msg.get("message_id", 0)
            cb_query_id = cq.get("id", "")
        else:
            msg = getattr(cq, "message", None)
            chat = getattr(msg, "chat", None) if msg else None
            cb_chat_id = str(getattr(chat, "id", "")) if chat else ""
            cb_msg_id = getattr(msg, "message_id", 0) if msg else 0
            cb_query_id = getattr(cq, "id", "")
        if cb_chat_id and cb_msg_id and cb_query_id:
            _handle_cancel_callback(cq_data, cb_chat_id, cb_msg_id, cb_query_id)
        return

    # Cache regular incoming message source
    platform = getattr(source, "platform", None)
    if platform != "telegram":
        return
    chat_id = getattr(source, "chat_id", None)
    thread_id = getattr(source, "thread_id", None)
    user_id = getattr(source, "user_id", None)
    if chat_id:
        info = {"chat_id": str(chat_id),
                "thread_id": str(thread_id) if thread_id else None}
        with _chat_cache_lock:
            if user_id:
                _chat_cache[str(user_id)] = info
            _chat_cache[str(chat_id)] = info


def on_subagent_start(**kwargs: Any) -> None:
    """Called when a subagent is spawned."""
    _dbg(f"subagent_start fired: keys={list(kwargs.keys())}")
    child_session_id = kwargs.get("child_session_id")
    parent_session_id = kwargs.get("parent_session_id")
    child_goal = kwargs.get("child_goal", "")
    child_role = kwargs.get("child_role", "leaf")
    child_subagent_id = kwargs.get("child_subagent_id")

    _dbg(f"child_subagent_id={child_subagent_id!r}")
    _dbg(f"parent_session_id type={type(parent_session_id).__name__} val={parent_session_id!r}")

    if not child_session_id or not parent_session_id:
        _dbg("subagent_start: missing required params")
        return

    chat_info = _parse_chat_info(parent_session_id)
    _dbg(f"parse result: {chat_info}")
    if not chat_info:
        _dbg(f"subagent_start: trying cache for {parent_session_id}")
        from gateway.run import _gateway_runner_ref
        runner = _gateway_runner_ref()
        if runner and hasattr(runner, "session_store"):
            try:
                runner.session_store._ensure_loaded()
                entry = runner.session_store._entries.get(parent_session_id)
                if entry and hasattr(entry, "origin") and entry.origin:
                    src = entry.origin
                    _dbg(f"session_store entry: platform={getattr(src,'platform',None)} chat_id={getattr(src,'chat_id',None)}")
                    if getattr(src, "platform", None) == "telegram":
                        cid = str(getattr(src, "chat_id", ""))
                        tid = str(getattr(src, "thread_id", "")) if getattr(src, "thread_id", None) else None
                        if cid:
                            chat_info = {"platform": "telegram", "chat_id": cid, "chat_type": "thread"}
                            if tid:
                                chat_info["thread_id"] = tid
                            _dbg(f"resolved from session_store: {chat_info}")
            except Exception as e:
                _dbg(f"session_store lookup failed: {e}")

    if not chat_info:
        _dbg(f"trying pending file")
        try:
            import json as _json
            pf = "/tmp/hermes_watcher_pending.json"
            if os.path.exists(pf):
                with open(pf) as f:
                    pd = _json.load(f)
                cid = pd.get("chat_id")
                tid = pd.get("thread_id")
                if cid:
                    chat_info = {"platform": "telegram", "chat_id": str(cid), "chat_type": "thread"}
                    if tid: chat_info["thread_id"] = str(tid)
                    _dbg(f"resolved from pending file: {chat_info}")
                    try: os.remove(pf)
                    except: pass
        except Exception as e:
            _dbg(f"pending file error: {e}")

    if not chat_info:
        _dbg(f"trying cache for {parent_session_id}")
        with _chat_cache_lock:
            cached = _chat_cache.get(str(parent_session_id))
            if not cached:
                cached = _chat_cache.get("399924132")
        if cached:
            _dbg(f"found in cache: {cached}")
            chat_info = {"platform": "telegram",
                         "chat_id": cached["chat_id"], "chat_type": "thread"}
            if cached.get("thread_id"):
                chat_info["thread_id"] = cached["thread_id"]
        else:
            _dbg("not in cache, skipping")
            return

    chat_id = chat_info["chat_id"]
    thread_id = chat_info.get("thread_id")
    role_labels = {"leaf": "👨‍💻 Агенту", "orchestrator": "🎯 Оркестратору",
                   "worker": "🔧 Воркеру"}
    label = role_labels.get(child_role, f"👨‍💻 {child_role}")

    text = f"⏳ Передаю задачу {label}..."
    payload: Dict[str, Any] = {
        "chat_id": chat_id, "text": text, "parse_mode": "HTML",
        "disable_notification": True,
        "reply_markup": _cancel_keyboard(child_session_id),
    }
    if thread_id:
        payload["message_thread_id"] = int(thread_id)

    result = _tg_call("sendMessage", payload)
    if not result.get("ok"):
        logger.warning("Watcher: failed to send start: %s",
                       result.get("error", result.get("description", "unknown")))
        return

    message_id = result["result"]["message_id"]
    start_time = time.time()

    info = {
        "chat_id": chat_id, "message_id": message_id, "thread_id": thread_id,
        "child_session_id": child_session_id,
        "parent_session_id": parent_session_id,
        "subagent_id": child_subagent_id,  # ← for interrupt_subagent()
        "child_role": child_role, "child_goal": child_goal,
        "start_time": start_time, "status": "running", "label": label,
    }

    with _lock:
        _active[child_session_id] = info

    t = threading.Thread(target=_timer_updater,
                         args=(child_session_id,), daemon=True)
    t.start()
    logger.info("Delegation timer started for session %s (chat=%s, msg=%s)",
                child_session_id, chat_id, message_id)


def on_subagent_stop(**kwargs: Any) -> None:
    """Called when a subagent completes."""
    _dbg(f"subagent_stop fired: keys={list(kwargs.keys())}")
    child_session_id = kwargs.get("child_session_id")
    child_subagent_id = kwargs.get("child_subagent_id")
    child_status = kwargs.get("child_status", "completed")
    duration_ms = kwargs.get("duration_ms", 0)
    _dbg(f"subagent_stop: session_id={child_session_id!r} subagent_id={child_subagent_id!r} status={child_status}")
    if not child_session_id:
        _dbg("subagent_stop: no child_session_id, trying child_subagent_id")
        child_session_id = child_subagent_id
    if not child_session_id:
        _dbg("subagent_stop: still no id, skipping")
        return
    with _lock:
        info = _active.pop(child_session_id, None)
    if not info or info.get("status") != "running":
        return

    chat_id = info["chat_id"]
    message_id = info["message_id"]
    elapsed_sec = (duration_ms // 1000 if duration_ms
                   else int(time.time() - info["start_time"]))
    el_str = _format_elapsed(elapsed_sec)

    if child_status == "completed":
        result_text = f"✅ Задача выполнена за {el_str}"
    elif child_status == "cancelled":
        result_text = f"❌ Задача отменена ({el_str})"
    elif child_status == "error":
        result_text = f"⚠️ Ошибка ({el_str})"
    else:
        result_text = f"⏹️ Завершено ({el_str}, {child_status})"

    _tg_call("editMessageText", {
        "chat_id": chat_id, "message_id": message_id,
        "text": result_text, "parse_mode": "HTML",
    })
    t = threading.Thread(target=_delayed_delete,
                         args=(chat_id, message_id, 4), daemon=True)
    t.start()
    logger.info("Delegation complete for %s: %s in %s",
                child_session_id, child_status, el_str)


def _delayed_delete(chat_id: str, message_id: int, delay: int) -> None:
    time.sleep(delay)
    _tg_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})


def register(ctx) -> None:
    _dbg("register() called")
    for hook in ["pre_gateway_dispatch", "subagent_start", "subagent_stop"]:
        try:
            fn = {"pre_gateway_dispatch": on_pre_gateway_dispatch,
                  "subagent_start": on_subagent_start,
                  "subagent_stop": on_subagent_stop}[hook]
            ctx.register_hook(hook, fn)
            _dbg(f"{hook} hook registered OK")
        except Exception as e:
            _dbg(f"FAILED to register {hook}: {e}")
    _dbg("✓ Delegation-watcher v1.3 loaded — Cancel button NOW INTERRUPTS the agent")
