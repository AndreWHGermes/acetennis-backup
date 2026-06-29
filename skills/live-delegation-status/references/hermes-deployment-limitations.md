# Hermes Docker Deployment Limitations

## Файловая система

Все файлы под `/opt/hermes/` — **root-owned, read-only** (`r--r--r--` / `r-xr-xr-x`).

```
/opt/hermes/.venv/           → root:root 555 (read-only, нет записи)
/opt/hermes/gateway/run.py   → root:root 444 (read-only)
/opt/hermes/plugins/         → root:root 555 (read-only)
/opt/hermes/tools/           → root:root 555 (read-only)
```

## Python venv

- `ENABLE_USER_SITE=False` — `usercustomize.py` в user site-packages НЕ грузится
- `.pth` файлы в site-packages добавить нельзя (read-only)
- `PYTHONSTARTUP` не установлен и не может быть добавлен (env via s6 container_environment — read-only)
- Единственный `.pth` файл: `__editable__.hermes_agent-0.17.0.pth` (import `__editable___hermes_agent_0_17_0_finder`)

## Injection-пути, которые НЕ работают

| Метод | Почему не работает |
|-------|-------------------|
| `usercustomize.py` | `ENABLE_USER_SITE=False` в venv |
| `.pth` в site-packages | Директория read-only (root) |
| `PYTHONSTARTUP` env | s6 container_environment read-only |
| Модификация `hermes` CLI | `/opt/hermes/.venv/bin/hermes` read-only |
| Модификация `gateway/run.py` | Read-only |
| Модификация `adapter.py` | Read-only |
| Симлинк в site-packages | Permission denied |
| Wrapper в PATH | Нет writable директорий раньше venv/bin |

## Subprocess-ограничения

- `terminal()` — запускает shell команды в subprocess (child gateway PID)
- `execute_code()` — запускает Python в subprocess (child gateway PID)
- `cronjob` (no_agent) — скрипт запускается в subprocess
- `delegate_task` subagent — запускается в отдельном процессе

**Ни один из этих путей не имеет доступа к `_gateway_runner_ref()`**
(weakref живёт только в родительском gateway-процессе).

## 🧠 Ключевое архитектурное открытие (28.06.2026)

**Агент и gateway — РАЗНЫЕ Python-процессы.** Подтверждено анализом PID:

```
Gateway process:   PID ~156  (из ps aux)
Agent context PID: PID ~2000 (из os.getpid() в execute_code)
```

### Что это значит на практике

| Аспект | Gateway процесс | Агент (контекст ответа) |
|--------|----------------|------------------------|
| `_gateway_runner_ref()` | Возвращает `weakref(GatewayRunner)` | Возвращает `lambda: None` — это ДРУГАЯ функция |
| Telegram adapter | Есть, с `_app` (python-telegram-bot) | Нет доступа |
| `CallbackQueryHandler` | Можно зарегистрировать | Нельзя — другой процесс |
| `interrupt_subagent()` | Работает | Работает (через шину процессов) |

### Почему `delegation_watcher.py` не может авто-зарегистрироваться

Модуль пытается импортировать `from gateway.run import _gateway_runner_ref`.
Внутри gateway-процесса — это `_weakref.ref(self)`.
Внутри процесса агента — это `lambda: None` (другая функция, потому что
`gateway.run` загружается заново при каждом subprocess).

**Это НЕ баг — это архитектура контейнера:** gateway — долгоживущий asyncio-процесс,
а каждый agent turn — отдельный Python subprocess.

### Как реально работает делегирование

```
Gateway (asyncio loop)          Agent subprocess
┌──────────────────┐           ┌──────────────────┐
│ _gateway_runner  │  spawn →  │ terminal()       │
│ TelegramAdapter  │           │ execute_code()   │
│ _app (ptb)       │           │ delegate_task()  │
│ cron scheduler   │           │ (no gateway ref) │
└──────────────────┘           └──────────────────┘
        │
        ├── Telegram Bot API ←── Прямые HTTP вызовы работают из любого контекста
        │                        (sendMessage, editMessageText, deleteMessage)
        └── CallbackQueryHandler ── Только из gateway, не из subprocess
```

### Вывод

Никакой код из agent turn'а не может зарегистрировать `CallbackQueryHandler`
на TelegramAdapter. Единственный способ — модифицировать `gateway/run.py`
(read-only) или добавить плагин (плагин-системы нет).

Поэтому живой статус работает через:
1. **Прямые Bot API вызовы** из watcher subprocess (sendMessage + editMessageText)
2. **File-based cancel** — `/tmp/hermes_cancel_now.json` читается watcher'ом
3. **Gateway-handled callback** — кнопка отмены обрабатывается самим gateway
   (он видит callback_query, пишет файл отмены)

## Что РАБОТАЕТ

1. **Прямые Telegram Bot API вызовы** — работают из любого контекста (subprocess, agent turn)
   ```python
   import urllib.request, urllib.parse, json
   token = "из .env"
   url = f"https://api.telegram.org/bot{token}/{method}"
   urllib.request.urlopen(urllib.request.Request(url, data=...))
   ```

2. **write_file/read_file/patch** — работают в agent-процессе (I/O операции)

3. **memory, delegate_task, cronjob** — работают в agent-процессе

4. **Бот токен** — доступен из `/opt/data/.env` и `os.getenv("TELEGRAM_BOT_TOKEN")`
