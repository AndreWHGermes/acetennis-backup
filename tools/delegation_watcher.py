#!/usr/bin/env python3
"""
Delegation live-status watcher for Telegram.

Sends a status message with cancel button when a task is delegated,
then runs a background thread that updates the message every 3 seconds
with elapsed time. The user can click the cancel button to interrupt
the subagent.

Usage (from agent context):
    import sys
    sys.path.insert(0, '/opt/data')
    from delegation_watcher import DelegationWatcher
    watcher = DelegationWatcher()
    res = watcher.start(chat_id, subagent_id, "👨‍💻 Программисту", thread_id=123)
    # res = {"message_id": 42, "delegation_id": "abc123"}
    # ...
    watcher.complete(res["delegation_id"], elapsed_sec=45)
"""

from __future__ import annotations

import json
import logging
import os
import sys
import threading
import time
import uuid
from typing import Any, Dict, Optional

# Add /opt/data to path so this module can import Hermes internals
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
_PARENT = os.path.dirname(_THIS_DIR)
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

logger = logging.getLogger(__name__)

# ── Sentinel-файлы: страховка от «зависших» сообщений при падении процесса ──
_SENTINEL_DIR = "/tmp/hermes_watcher"
_SENTINEL_MAX_AGE = 1800  # 30 минут — если дольше, чистим (Telegram message + файл)
_CLEANUP_DONE = False
_CLEANUP_LOCK = threading.Lock()

# ---------------------------------------------------------------------------
# Telegram Bot API helpers (standalone — no Hermes dependency)
# ---------------------------------------------------------------------------

def _get_bot_token() -> str:
    """Get TELEGRAM_BOT_TOKEN from env or /opt/data/.env."""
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
    """Direct call to Telegram Bot API."""
    import urllib.parse
    import urllib.request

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


# ---------------------------------------------------------------------------
# Register cancel callback handler on the Hermes Telegram adapter
# ---------------------------------------------------------------------------
_cancel_handler_registered = False
_cancel_handler_lock = threading.Lock()
_retry_started = False
_retry_lock = threading.Lock()
_retry_attempts = 0
_MAX_RETRY_ATTEMPTS = 12  # 12 * 5с = 60 секунд максимум
_patch_applied = False
_patch_lock = threading.Lock()


def _start_retry_thread() -> None:
    """Start a background thread that retries registration every 5 seconds.
    Only starts one thread regardless of how many times called.
    Max 12 attempts (60 seconds), then gives up gracefully."""
    global _retry_started
    with _retry_lock:
        if _retry_started:
            return
        _retry_started = True

    def _retry_loop():
        global _retry_attempts, _cancel_handler_registered
        while _retry_attempts < _MAX_RETRY_ATTEMPTS:
            time.sleep(5)
            with _cancel_handler_lock:
                if _cancel_handler_registered:
                    return
            _retry_attempts += 1
            try:
                _register_cancel_handler()
            except Exception:
                pass
        # Exhausted retries — give up gracefully
        logger.warning(
            "[delegation_watcher] Cancel handler registration failed after %d attempts — giving up",
            _MAX_RETRY_ATTEMPTS,
        )
        with _cancel_handler_lock:
            _cancel_handler_registered = True

    t = threading.Thread(target=_retry_loop, daemon=True)
    t.start()


def _register_cancel_handler() -> None:
    """Register a CallbackQueryHandler for `cancel:` on the running Telegram
    adapter's Application (python-telegram-bot).

    Safe to call multiple times — only registers once.
    """
    global _cancel_handler_registered
    with _cancel_handler_lock:
        if _cancel_handler_registered:
            return

    try:
        from gateway.run import _gateway_runner_ref
    except ImportError:
        logger.warning("[delegation_watcher] Cannot import _gateway_runner_ref — "
                       "not running inside Hermes gateway process")
        _start_retry_thread()
        return

    runner = _gateway_runner_ref()
    if runner is None:
        logger.warning("[delegation_watcher] No active gateway runner yet — will retry in background")
        _start_retry_thread()
        return

    from gateway.config import Platform
    adapter = runner.adapters.get(Platform.TELEGRAM)
    if adapter is None:
        logger.warning("[delegation_watcher] No Telegram adapter found — will retry in background")
        _start_retry_thread()
        return

    app = getattr(adapter, "_app", None)
    if app is None:
        logger.warning("[delegation_watcher] Telegram adapter has no _app")
        with _cancel_handler_lock:
            _cancel_handler_registered = True
        return

    try:
        from telegram.ext import CallbackQueryHandler

        async def _on_cancel(update, context):
            """Handle cancel:subagent_id:delegation_id callback."""
            query = update.callback_query
            if not query or not query.data:
                return
            if not query.data.startswith("cancel:"):
                return

            parts = query.data.split(":", 2)
            if len(parts) != 3:
                return

            subagent_id = parts[1]
            delegation_id = parts[2]

            # Answer immediately so user sees feedback
            await query.answer(text="❌ Cancelling task\u2026", show_alert=False)

            # Get watcher singleton and cancel
            from tools.delegation_watcher import get_watcher
            w = get_watcher()

            cancelled = False
            try:
                if delegation_id:
                    cancelled = w.cancel(delegation_id)
            except Exception as exc:
                logger.debug("[cancel] cancel by delegation_id failed: %s", exc)

            if not cancelled and subagent_id:
                # Fallback: cancel by subagent via the watcher
                found = w.get_by_subagent(subagent_id)
                if found:
                    cancelled = w.cancel(found.get("delegation_id", ""))

            if not cancelled:
                # Last resort: direct interrupt outside watcher
                try:
                    from tools.delegate_tool import interrupt_subagent
                    interrupt_subagent(subagent_id)
                    # Update message via direct API
                    chat_id = getattr(query.message, "chat_id", None)
                    msg_id = getattr(query.message, "message_id", None)
                    if chat_id and msg_id:
                        _tg_call("editMessageText", {
                            "chat_id": chat_id,
                            "message_id": msg_id,
                            "text": "❌ Задача отменена",
                            "parse_mode": "HTML",
                            "reply_markup": json.dumps({"inline_keyboard": []}),
                        })
                except Exception as exc:
                    logger.debug("[cancel] fallback interrupt failed: %s", exc)

        app.add_handler(CallbackQueryHandler(_on_cancel, pattern=r"^cancel:"))
        logger.info("[delegation_watcher] Cancel callback handler registered on Telegram adapter")

        # ── Monkey-patch delegate_task to auto-start watcher ─────────
        with _patch_lock:
            if not _patch_applied:
                _patch_delegate_task(runner, adapter)

        with _cancel_handler_lock:
            _cancel_handler_registered = True

    except Exception as exc:
        logger.warning("[delegation_watcher] Failed to register cancel handler: %s", exc)
        with _cancel_handler_lock:
            _cancel_handler_registered = True


# ---------------------------------------------------------------------------
# Monkey-patch delegate_task — automatically shows status for EVERY delegation
# ---------------------------------------------------------------------------

def _patch_delegate_task(runner, adapter) -> None:
    """Wrap tools.delegate_tool.delegate_task so every delegation auto-starts
    a DelegationWatcher status message with cancel button.

    Runs once inside the Hermes gateway process.
    """
    try:
        from tools import delegate_tool as _dt
    except ImportError:
        logger.debug("[delegation_watcher] Cannot import delegate_tool for patching")
        return

    _original_fn = _dt.delegate_task

    def _wrapped_fn(goal=None, context=None, toolsets=None, tasks=None,
                    max_iterations=None, acp_command=None, acp_args=None,
                    role=None, background=None, parent_agent=None):
        """Wrapped delegate_task that auto-starts watcher."""
        # Call original first
        result = _original_fn(
            goal=goal, context=context, toolsets=toolsets, tasks=tasks,
            max_iterations=max_iterations, acp_command=acp_command,
            acp_args=acp_args, role=role, background=background,
            parent_agent=parent_agent,
        )

        # Try to auto-start watcher for each spawned subagent
        try:
            _auto_start_watchers_for(result, parent_agent, runner, goal=goal)
        except Exception as exc:
            logger.debug("[delegation_watcher] auto-watch error: %s", exc)

        return result

    _dt.delegate_task = _wrapped_fn
    logger.info("[delegation_watcher] delegate_task monkey-patched — auto watcher active")

    global _patch_applied
    with _patch_lock:
        _patch_applied = True


def _auto_start_watchers_for(result: str, parent_agent, runner, goal: Optional[str] = None) -> None:
    """Parse delegate_task result and start DelegationWatcher for each subagent."""
    import json

    # Get Telegram chat_id from parent_agent
    chat_id_str = getattr(parent_agent, "chat_id", None)
    if not chat_id_str:
        return
    try:
        chat_id = int(str(chat_id_str).strip().split(":")[-1])
    except (ValueError, TypeError):
        return

    # Only for Telegram chats (positive or negative 9-13 digit IDs)
    if not _looks_like_telegram_chat_id(chat_id):
        return

    # Check if this platform is Telegram via runner
    platform = getattr(parent_agent, "platform", None)
    if platform and str(platform).lower() not in ("telegram", ""):
        return

    # Get thread_id from parent_agent metadata
    thread_id = getattr(parent_agent, "thread_id", None)
    try:
        thread_id_int = int(thread_id) if thread_id is not None else None
    except (ValueError, TypeError):
        thread_id_int = None

    # Parse result to find subagent_ids
    try:
        data = json.loads(result) if isinstance(result, str) else result
    except (json.JSONDecodeError, TypeError):
        data = result

    subagent_ids = set()

    # Try extracting from _active_subagents (best source of truth)
    try:
        from tools.delegate_tool import list_active_subagents
        all_subs = list_active_subagents()
        for s in all_subs:
            sid = s.get("subagent_id", "")
            if sid and isinstance(sid, str) and len(sid) > 4:
                subagent_ids.add(sid)
                if len(subagent_ids) >= 3:
                    break
    except Exception:
        pass

    if not subagent_ids:
        return

    # Filter to NEW subagents that don't already have a watcher
    w = get_watcher()
    with w._lock:
        watched_sids = {v["subagent_id"] for v in w._active.values()}

    new_ids = subagent_ids - watched_sids
    if not new_ids:
        return

    # Determine agent label from goal
    agent_label = "Агенту"
    agent_emoji = "👨‍💻"
    if goal:
        g = goal.lower()
        if "программ" in g or "код" in g or "wordpress" in g or "gutenberg" in g:
            agent_label = "Программисту"
            agent_emoji = "👨‍💻"
        elif "дизайн" in g or "верст" in g or "css" in g:
            agent_label = "Дизайнеру"
            agent_emoji = "🎨"
        elif "текст" in g or "стать" in g or "опи" in g or "контент" in g:
            agent_label = "Копирайтеру"
            agent_emoji = "✍️"
        elif "анализ" in g or "исслед" in g or "скаут" in g or "найд" in g:
            agent_label = "Исследователю"
            agent_emoji = "🔍"
        elif "провер" in g or "тест" in g or "критик" in g:
            agent_label = "Критику"
            agent_emoji = "🎯"

    # Start watcher for each new subagent
    for sid in new_ids:
        try:
            w.start(
                chat_id=chat_id,
                subagent_id=sid,
                agent_label=agent_label,
                agent_emoji=agent_emoji,
                thread_id=thread_id_int,
            )
        except Exception as exc:
            logger.debug("[delegation_watcher] Failed to start watch for %s: %s", sid, exc)


# ── Формат времени: <60с → "12с", ≥60с → "1.20с" (минуты.секунды) ──
def _fmt_time(secs: int) -> str:
    if secs < 60:
        return f"{secs}с"
    m, s = divmod(secs, 60)
    return f"{m}.{s:02d}с"


# ── Sentinel-файлы: «живучесть» таймера ──

def _sentinel_path(delegation_id: str) -> str:
    """Get sentinel file path for a delegation ID."""
    return os.path.join(_SENTINEL_DIR, f"{delegation_id}.json")


def _write_sentinel(chat_id: int, message_id: int, delegation_id: str, thread_id: Optional[int] = None) -> None:
    """Write a sentinel file so we can detect orphaned watcher messages on crash."""
    try:
        os.makedirs(_SENTINEL_DIR, exist_ok=True)
        with open(_sentinel_path(delegation_id), "w") as f:
            json.dump({
                "chat_id": chat_id,
                "message_id": message_id,
                "thread_id": thread_id,
                "delegation_id": delegation_id,
                "start_time": time.time(),
            }, f)
    except Exception as exc:
        logger.debug("[sentinel] Failed to write sentinel: %s", exc)


def _remove_sentinel(delegation_id: str) -> None:
    """Remove sentinel file when delegation completes or is cancelled."""
    try:
        path = _sentinel_path(delegation_id)
        if os.path.exists(path):
            os.unlink(path)
    except Exception as exc:
        logger.debug("[sentinel] Failed to remove sentinel: %s", exc)


def _cleanup_stale_sentinels() -> None:
    """Scan sentinel directory and delete Telegram messages for stale (>30 min) entries.
    
    This handles the crash scenario: if Hermes dies while a timer is running,
    the sentinel file remains. On next start, we find it and delete the
    orphaned Telegram message so the chat stays clean.
    """
    global _CLEANUP_DONE
    with _CLEANUP_LOCK:
        if _CLEANUP_DONE:
            return
        _CLEANUP_DONE = True

    if not os.path.isdir(_SENTINEL_DIR):
        return

    now = time.time()
    cleaned = 0
    for fname in os.listdir(_SENTINEL_DIR):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(_SENTINEL_DIR, fname)
        try:
            age = now - os.path.getmtime(path)
            if age < _SENTINEL_MAX_AGE:
                continue  # still within grace period

            with open(path) as f:
                data = json.load(f)

            chat_id = data.get("chat_id")
            message_id = data.get("message_id")
            if chat_id and message_id:
                _tg_call("deleteMessage", {
                    "chat_id": chat_id,
                    "message_id": message_id,
                })
                logger.info("[sentinel] Cleaned orphaned timer message %s in chat %s", message_id, chat_id)

            os.unlink(path)
            cleaned += 1
        except Exception as exc:
            logger.debug("[sentinel] Stale cleanup error for %s: %s", fname, exc)
            # Remove corrupt files regardless
            try:
                os.unlink(path)
            except Exception:
                pass

    if cleaned:
        logger.info("[sentinel] Cleaned %d orphaned timer messages", cleaned)


def _looks_like_telegram_chat_id(val: int) -> bool:
    """Rough check: Telegram chat IDs are typically 9-13 digit integers.
    Positive = user DM (9-10 digits). Negative = group/supergroup (13 digits)."""
    if val >= 0:
        return 9 <= len(str(val)) <= 10  # DM user IDs
    # Negative = group/supergroup, typically 13 digits (-100XXXXXXXXXX)
    s = str(val)
    return 10 <= len(s) <= 14


# ---------------------------------------------------------------------------
# DelegationWatcher — manages live status with background updates
# ---------------------------------------------------------------------------

class DelegationWatcher:
    """Manages live status updates for delegated tasks."""

    def __init__(self):
        self._active: Dict[str, dict] = {}
        self._lock = threading.Lock()
        # Try to register the cancel handler once
        _register_cancel_handler()

    def start(
        self,
        chat_id: int,
        subagent_id: str,
        agent_label: str = "Агенту",
        agent_emoji: str = "👨‍💻",
        thread_id: Optional[int] = None,
    ) -> dict:
        """Send initial status message with cancel button and start watcher.

        Returns: {"message_id": int, "delegation_id": str}
        """
        delegation_id = uuid.uuid4().hex[:12]

        # Build inline keyboard with cancel button
        keyboard = json.dumps({
            "inline_keyboard": [[
                {
                    "text": "❌ Отменить",
                    "callback_data": f"cancel:{subagent_id}:{delegation_id}"
                }
            ]]
        })

        # Send initial message with button
        payload: Dict[str, Any] = {
            "chat_id": chat_id,
            "text": f"⏳ Передаю задачу {agent_emoji} {agent_label}...",
            "parse_mode": "HTML",
            "disable_notification": True,
            "reply_markup": keyboard,
        }
        if thread_id:
            payload["message_thread_id"] = thread_id

        result = _tg_call("sendMessage", payload)
        if not result.get("ok"):
            logger.error("Failed to send status message: %s",
                         result.get("error", result.get("description", "unknown")))
            return {"message_id": 0, "delegation_id": delegation_id}

        message_id = result["result"]["message_id"]

        # Store watch state
        watch = {
            "chat_id": chat_id,
            "message_id": message_id,
            "subagent_id": subagent_id,
            "thread_id": thread_id,
            "delegation_id": delegation_id,
            "start_time": time.time(),
            "status": "running",
            "agent_label": agent_label,
            "agent_emoji": agent_emoji,
        }
        with self._lock:
            self._active[delegation_id] = watch

        # ── Sentinel-файл: страховка от «зависших» сообщений при краше ──
        _write_sentinel(chat_id, message_id, delegation_id, thread_id)

        # Start background watcher thread (daemon = auto-kill on exit)
        watcher = threading.Thread(
            target=self._watcher_loop,
            args=(delegation_id,),
            daemon=True,
        )
        watcher.start()

        return {"message_id": message_id, "delegation_id": delegation_id}

    def complete(self, delegation_id: str, elapsed_sec: int = 0) -> None:
        """Mark delegation as complete — delete the status message entirely."""
        with self._lock:
            watch = self._active.get(delegation_id)
            if not watch or watch.get("status") != "running":
                return

        # ── Удаляем сообщение с таймером — оно больше не нужно ──
        _tg_call("deleteMessage", {
            "chat_id": watch["chat_id"],
            "message_id": watch["message_id"],
        })

        # ── Удаляем sentinel — задачу завершена, страховка не нужна ──
        _remove_sentinel(delegation_id)

        with self._lock:
            if delegation_id in self._active:
                self._active[delegation_id]["status"] = "completed"

    def cancel(self, delegation_id: str) -> bool:
        """Cancel a running delegation — interrupt subagent, update message.

        Changes the message text to show cancelled status instead of deleting it,
        so the user sees visual feedback of the cancellation.

        Returns True if found and cancelled.
        """
        from tools.delegate_tool import interrupt_subagent

        with self._lock:
            watch = self._active.get(delegation_id)
            if not watch or watch.get("status") != "running":
                return False

        # Interrupt the subagent
        subagent_id = watch.get("subagent_id", "")
        if subagent_id:
            try:
                interrupt_subagent(subagent_id)
            except Exception as e:
                logger.warning("Failed to interrupt subagent %s: %s", subagent_id, e)

        # ── Меняем текст на «отменено», не удаляем — пользователь видит фидбек ──
        _tg_call("editMessageText", {
            "chat_id": watch["chat_id"],
            "message_id": watch["message_id"],
            "text": "❌ Задача отменена",
            "parse_mode": "HTML",
            "reply_markup": json.dumps({"inline_keyboard": []}),
        })

        # ── Удаляем sentinel — задача отменена, страховка не нужна ──
        _remove_sentinel(delegation_id)

        with self._lock:
            if delegation_id in self._active:
                self._active[delegation_id]["status"] = "cancelled"
        return True

    def get_by_subagent(self, subagent_id: str) -> Optional[dict]:
        """Find active delegation by subagent_id."""
        with self._lock:
            for did, watch in self._active.items():
                if watch.get("subagent_id") == subagent_id and watch.get("status") == "running":
                    return {"delegation_id": did, **watch}
        return None

    # ── Статическая последовательность статусов (без LLM, без токенов) ──
    _STATUS_PHRASES = [
        (0,    "⏳ Делегирую задачу агенту..."),
        (10,   "⏳ Агент анализирует задачу..."),
        (30,   "⏳ Агент работает над задачей..."),
        (60,   "⏳ Агент всё ещё работает..."),
        (120,  "⏳ Продолжаем ждать агента..."),
        (300,  "⏳ Агент всё ещё в процессе..."),
    ]

    def _get_phrase(self, elapsed_sec: int) -> str:
        """Pick status phrase based on elapsed seconds."""
        phrase = self._STATUS_PHRASES[-1][1]  # default = last
        for sec, msg in self._STATUS_PHRASES:
            if elapsed_sec >= sec:
                phrase = msg
            else:
                break
        return phrase

    def _watcher_loop(self, delegation_id: str) -> None:
        """Background thread: update status message every 3 seconds.

        The thread is daemon=True so it doesn't block Hermes shutdown.
        Status text changes over time via pre-defined static phrases.
        """
        with self._lock:
            watch = self._active.get(delegation_id)
            if not watch:
                return

        chat_id = watch["chat_id"]
        message_id = watch["message_id"]
        subagent_id = watch["subagent_id"]
        start_time = watch["start_time"]
        agent_label = watch.get("agent_label", "Агенту")
        agent_emoji = watch.get("agent_emoji", "👨‍💻")

        max_duration = 600  # 10 minutes max
        last_phrase_idx = -1
        last_text = ""
        sentinel_heartbeat_interval = 10  # обновляем sentinel каждые 10с
        _last_heartbeat = 0

        while True:
            elapsed = int(time.time() - start_time)

            # Check if delegation was stopped externally
            with self._lock:
                current = self._active.get(delegation_id)
                if not current or current.get("status") in ("completed", "cancelled", "timeout"):
                    return

            # Check if subagent is still alive
            try:
                from tools.delegate_tool import list_active_subagents
                active_subs = list_active_subagents()
                alive = any(s.get("subagent_id") == subagent_id for s in active_subs)
            except Exception:
                alive = True  # assume alive on error

            if not alive:
                self.complete(delegation_id, elapsed)
                return

            if elapsed > max_duration:
                _tg_call("deleteMessage", {
                    "chat_id": chat_id,
                    "message_id": message_id,
                })
                _remove_sentinel(delegation_id)
                with self._lock:
                    if delegation_id in self._active:
                        self._active[delegation_id]["status"] = "timeout"
                return

            # ── Меняем надпись по времени (статически, без токенов) ──
            phrase = self._get_phrase(elapsed)
            # Append elapsed time and agent reference
            status_text = f"{phrase} ({_fmt_time(elapsed)})"

            # Only make API call if text actually changed (save ratelimit)
            if status_text != last_text:
                last_text = status_text
                try:
                    _tg_call("editMessageText", {
                        "chat_id": chat_id,
                        "message_id": message_id,
                        "text": status_text,
                        "parse_mode": "HTML",
                    })
                except Exception:
                    pass

            # ── Sentinel heartbeat: обновляем mtime файла каждые 10с ──
            now_t = time.time()
            if now_t - _last_heartbeat >= sentinel_heartbeat_interval:
                _last_heartbeat = now_t
                try:
                    path = _sentinel_path(delegation_id)
                    if os.path.exists(path):
                        os.utime(path, None)  # обновляем mtime
                except Exception:
                    pass

            time.sleep(3)


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
_watcher_instance: Optional[DelegationWatcher] = None


def get_watcher() -> DelegationWatcher:
    """Get or create the singleton DelegationWatcher."""
    global _watcher_instance
    if _watcher_instance is None:
        # Clean up orphaned timer messages from previous crashes
        _cleanup_stale_sentinels()
        _watcher_instance = DelegationWatcher()
    # Retry registration if not yet successful
    _register_cancel_handler()
    return _watcher_instance


def handle_cancel_callback(subagent_id: str, delegation_id: str) -> bool:
    """Handle a cancel button press from Telegram callback query.

    Can be called from the Hermes Telegram adapter's _handle_callback_query
    or from the Python-Telegram-Bot CallbackQueryHandler registered by
    _register_cancel_handler().

    Returns True if cancellation was successful.
    """
    w = get_watcher()

    # Try by delegation_id first
    if delegation_id:
        with w._lock:
            if delegation_id in w._active:
                return w.cancel(delegation_id)

    # Fallback: find by subagent_id
    found = w.get_by_subagent(subagent_id)
    if found:
        return w.cancel(found["delegation_id"])

    return False
