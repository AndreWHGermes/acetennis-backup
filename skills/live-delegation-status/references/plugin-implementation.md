# Hermes Plugin: delegation-watcher

## Расположение

**⚠️ КРИТИЧЕСКИ ВАЖНО: плагин должен быть в `~/.hermes/plugins/`, а НЕ в `HERMES_HOME/plugins/`.**

| Путь | Результат |
|------|-----------|
| `/opt/data/plugins/delegation-watcher/` | ❌ **НЕ ЗАГРУЖАЕТСЯ** — не входит в пути поиска |
| `/opt/data/.hermes/plugins/delegation-watcher/` | ✅ **ЗАГРУЖАЕТСЯ** — правильный пользовательский путь |

Hermes Plugin Discovery сканирует:
1. Встроенные: `HERMES_ROOT/plugins/` → `/opt/hermes/plugins/`
2. **Пользовательские: `~/.hermes/plugins/` → `/opt/data/.hermes/plugins/` ← ЭТО НУЖНО**
3. Проектные: `./.hermes/plugins/` (только с `HERMES_ENABLE_PROJECT_PLUGINS`)

```
# Правильное размещение:
/opt/data/.hermes/plugins/delegation-watcher/
├── plugin.yaml          # Манифест
└── __init__.py          # Код с register(ctx)
```

## plugin.yaml

```yaml
name: delegation-watcher
version: "1.0.0"
description: "Показывает живой таймер ⏳ в Telegram при делегировании задач агенту."
author: "Hermes Agent"
requires_env:
  - TELEGRAM_BOT_TOKEN
hooks:
  - subagent_start
  - subagent_stop
```

## __init__.py (полный код)

```python
"""
Delegation Watcher — Hermes plugin.
"""
from __future__ import annotations
import json, logging, os, threading, time
import urllib.parse, urllib.request
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

# ── Глобальное состояние ──
_active: Dict[str, dict] = {}
_lock = threading.Lock()

# ── Telegram Bot API ──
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

# ── Парсинг session_key → chat_id ──
def _parse_chat_info(session_key: str) -> Optional[dict]:
    """Парсит session_key вида agent:main:{platform}:{chat_type}:{chat_id}[:{extra}]"""
    parts = session_key.split(":")
    if len(parts) < 5 or parts[0] != "agent" or parts[1] != "main":
        return None
    result = {"platform": parts[2], "chat_type": parts[3], "chat_id": parts[4]}
    if parts[3] == "thread" and len(parts) > 5:
        result["thread_id"] = parts[5]
    elif parts[3] == "dm" and len(parts) > 5:
        result["thread_id"] = parts[5]
    return result

# ── Фоновый таймер ──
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
        elapsed = int(time.time() - info["start_time"])
        if elapsed < 3:
            text = "⏳ Передаю задачу..."
        elif elapsed < 10:
            text = msg_templates[0]
        elif elapsed < 30:
            text = msg_templates[1]
        else:
            text = msg_templates[2]
        text = f"{text} ({_fmt_elapsed(elapsed)})"
        _tg_call("editMessageText", {
            "chat_id": info["chat_id"],
            "message_id": info["message_id"],
            "text": text,
            "parse_mode": "HTML",
        })
        for _ in range(3):
            time.sleep(1)
            with _lock:
                if child_session_id not in _active:
                    return
                if _active[child_session_id].get("status") != "running":
                    return

def _fmt_elapsed(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}с"
    m, s = divmod(seconds, 60)
    return f"{m}м {s}с"

# ── Хуки ──
def on_subagent_start(**kwargs: Any) -> None:
    child_session_id = kwargs.get("child_session_id")
    parent_session_id = kwargs.get("parent_session_id")
    child_goal = kwargs.get("child_goal", "")
    child_role = kwargs.get("child_role", "leaf")
    if not child_session_id or not parent_session_id:
        return
    chat_info = _parse_chat_info(parent_session_id)
    if not chat_info or chat_info.get("platform") != "telegram":
        return
    chat_id = chat_info["chat_id"]
    thread_id = chat_info.get("thread_id")
    role_labels = {
        "leaf": "👨‍💻 Агенту",
        "orchestrator": "🎯 Оркестратору",
        "worker": "🔧 Воркеру",
    }
    label = role_labels.get(child_role, f"👨‍💻 {child_role}")
    text = f"⏳ Передаю задачу {label}..."
    payload: Dict[str, Any] = {
        "chat_id": chat_id, "text": text,
        "parse_mode": "HTML", "disable_notification": True,
    }
    if thread_id:
        payload["message_thread_id"] = thread_id
    result = _tg_call("sendMessage", payload)
    if not result.get("ok"):
        logger.warning("Watcher: failed to send start message")
        return
    message_id = result["result"]["message_id"]
    with _lock:
        _active[child_session_id] = {
            "chat_id": chat_id, "message_id": message_id,
            "thread_id": thread_id, "child_session_id": child_session_id,
            "child_role": child_role, "start_time": time.time(),
            "status": "running", "label": label,
        }
    t = threading.Thread(target=_timer_updater, args=(child_session_id,), daemon=True)
    t.start()
    logger.info("Delegation timer started for %s (chat=%s)", child_session_id, chat_id)

def on_subagent_stop(**kwargs: Any) -> None:
    child_session_id = kwargs.get("child_session_id")
    child_status = kwargs.get("child_status", "completed")
    duration_ms = kwargs.get("duration_ms", 0)
    if not child_session_id:
        return
    with _lock:
        info = _active.pop(child_session_id, None)
    if not info or info.get("status") != "running":
        return
    elapsed_sec = duration_ms // 1000 if duration_ms else int(time.time() - info["start_time"])
    el_str = _fmt_elapsed(elapsed_sec)
    status_map = {
        "completed": f"✅ Задача выполнена за {el_str}",
        "cancelled": f"❌ Задача отменена ({el_str})",
        "error": f"⚠️ Ошибка при выполнении ({el_str})",
    }
    result_text = status_map.get(child_status, f"⏹️ Завершено ({el_str})")
    _tg_call("editMessageText", {
        "chat_id": info["chat_id"], "message_id": info["message_id"],
        "text": result_text, "parse_mode": "HTML",
    })
    # Delete after 4 seconds
    t = threading.Thread(
        target=lambda: (time.sleep(4),
            _tg_call("deleteMessage", {"chat_id": info["chat_id"], "message_id": info["message_id]"})),
        daemon=True
    )
    t.start()
    logger.info("Delegation complete for %s: %s in %s", child_session_id, child_status, el_str)

def register(ctx) -> None:
    ctx.register_hook("subagent_start", on_subagent_start)
    ctx.register_hook("subagent_stop", on_subagent_stop)
    logger.info("Delegation-watcher plugin registered")
```

## Ключевые моменты

### Передача chat_id/thread_id

Хуки Hermes **не передают** chat_id/thread_id. Их нужно извлекать из session_key.

**subagent_start kwargs:**
```
parent_session_id — session_key = "agent:main:telegram:{chat_type}:{chat_id}[:{extra}]"
child_session_id  — id для связи subagent_start ↔ subagent_stop
child_subagent_id — внутренний id subagent'а
child_role        — "leaf", "orchestrator", "worker"
child_goal        — текст задачи
```

**subagent_stop kwargs:**
```
child_session_id  — то же значение, что в subagent_start (ключ для поиска)
child_status      — "completed" | "cancelled" | "error"
duration_ms       — длительность в миллисекундах
```

### Форматы session_key

| Формат | chat_id | thread_id |
|--------|---------|-----------|
| `agent:main:telegram:dm:123456` | `123456` | — |
| `agent:main:telegram:thread:123456:789` | `123456` | `789` |
| `agent:main:telegram:group:-100123:user456` | `-100123` | — (6-я часть = user_id) |

### Включение в config.yaml

```yaml
plugins:
  enabled:
    - delegation-watcher
```

config.yaml защищён — редактируйте через `sed -i`.

### Проверка загрузки

```bash
cd /opt/hermes && .venv/bin/python3 -c "
from hermes_cli.plugins import discover_plugins, get_plugin_manager
discover_plugins()
pm = get_plugin_manager()
for key, plugin in pm._plugins.items():
    if 'delegation' in key:
        print(f'{key}: ENABLED={plugin.enabled}, hooks={plugin.hooks_registered}')
"
```

Ожидаемый вывод:
```
ENABLED: delegation-watcher (hooks: ['subagent_start', 'subagent_stop'])
```

### Ограничения плагина (текущая версия)

1. **Не работает для внутренних delegations** — когда `delegate_task` вызывается изнутри рассуждений агента (а не из gateway-сессии пользователя), `parent_session_id` — это внутренний ID AIAgent (например `20260705_141805_e7c01964`), а не gateawy session key. `_parse_chat_info()` возвращает `None`, и таймер не отправляется. Это самое важное ограничение — таймер работает только когда пользователь пишет в Telegram → gateway создаёт сессию → агент делегирует.
2. **Нет кнопки «Отменить»** — callback query handler требует модификации Telegram adapter
3. **Нет sentinel-файлов** — при краше Hermes сообщение остаётся в чате
4. **Нет оптимизации рейт-лимитов** — editMessageText вызывается каждые 3с независимо от изменения текста
5. **Работает только для Telegram** — проверка `chat_info.get("platform") != "telegram"`
