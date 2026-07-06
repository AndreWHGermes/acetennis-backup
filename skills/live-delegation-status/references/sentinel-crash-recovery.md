# Sentinel Crash Recovery — механизм

## Проблема

Watcher-сообщения с таймером в Telegram живут в daemon-потоке. Если процесс Hermes падает (SIGKILL, OOM, segfault, reboot), daemon-поток умирает мгновенно. Сообщение «⏳ Агент работает... (3.45с)» с кнопкой «❌ Отменить» остаётся в чате **навсегда** — мёртвое, не обновляется, кнопка не работает.

## Решение: Sentinel-файлы

Каждый watcher пишет файл-страж (sentinel). Пока процесс жив — файл обновляется каждые 10 секунд. При штатном завершении — файл удаляется. При краше — файл остаётся, и при следующем старте чистится.

### Как работает

```
start()
  → _write_sentinel(chat_id, message_id, delegation_id, thread_id)
  → пишет /tmp/hermes_watcher/<delegation_id>.json

_watcher_loop()
  → каждые 10 секунд: os.utime(path, None) → обновляет mtime

complete()
  → _tg_call("deleteMessage", ...) — удаляет сообщение из Telegram
  → _remove_sentinel(delegation_id) — удаляет файл

cancel()
  → _tg_call("editMessageText", ...) — меняет текст на «❌ Отменено» (НЕ удаляет!)
  → _remove_sentinel(delegation_id) — удаляет файл

timeout (10 мин)
  → _tg_call("deleteMessage", ...)
  → _remove_sentinel(delegation_id)

Hermes упал → daemon thread умер
  → файл /tmp/hermes_watcher/<id>.json остался

get_watcher() (при первом создании экземпляра)
  → _cleanup_stale_sentinels()
  → сканирует /tmp/hermes_watcher/*.json
  → для файлов с mtime > 30 мин:
    1. Читает JSON → chat_id, message_id
    2. _tg_call("deleteMessage", ...) — удаляет orphaned сообщение
    3. os.unlink(path) — удаляет файл
  → логирует: "Cleaned N orphaned timer messages"
```

### Константы

```python
_SENTINEL_DIR = "/tmp/hermes_watcher"
_SENTINEL_MAX_AGE = 1800  # 30 минут grace period
_HEARTBEAT_INTERVAL = 10  # обновляем mtime каждые 10 секунд
```

### Grace period = 30 минут

- Достаточно для перезапуска Hermes (процесс стартует за <10 секунд)
- Достаточно для перезагрузки сервера (обычно 1-5 минут)
- Не настолько долго, чтобы orphaned сообщение висело в чате часами

### Код

```python
def _write_sentinel(chat_id: int, message_id: int, delegation_id: str, thread_id=None):
    os.makedirs(_SENTINEL_DIR, exist_ok=True)
    with open(_sentinel_path(delegation_id), "w") as f:
        json.dump({
            "chat_id": chat_id,
            "message_id": message_id,
            "thread_id": thread_id,
            "delegation_id": delegation_id,
            "start_time": time.time(),
        }, f)

def _cleanup_stale_sentinels():
    # Runs once per process lifetime (guarded by _CLEANUP_DONE flag)
    for fname in os.listdir(_SENTINEL_DIR):
        if not fname.endswith(".json"): continue
        path = os.path.join(_SENTINEL_DIR, fname)
        age = now - os.path.getmtime(path)
        if age < 1800: continue  # skip recent
        data = json.load(open(path))
        _tg_call("deleteMessage", {"chat_id": data["chat_id"], "message_id": data["message_id"]})
        os.unlink(path)
```

### Heartbeat в watcher-цикле

```python
# В _watcher_loop, после обновления текста:
_now = time.time()
if _now - _last_heartbeat >= 10:
    _last_heartbeat = _now
    path = _sentinel_path(delegation_id)
    if os.path.exists(path):
        os.utime(path, None)  # обновляем mtime
```

### Проверка

```bash
# Смотрим активные sentinel-файлы:
ls -la /tmp/hermes_watcher/

# Если файл старше 30 минут — сообщение будет удалено при следующем get_watcher()
# Если файл свежий (< 30 мин) и процесс жив — всё ок
```
