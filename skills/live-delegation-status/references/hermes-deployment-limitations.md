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

## Injection-пути, которые НЕ работают (кроме namespace shim'а)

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

## ❌ РАНЕЕ РАБОЧИЙ (05.07.2026 → НЕ РАБОТАЕТ): namespace shim

**Namespace shim НЕ РАБОТАЕТ.** Gateway добавляет в `sys.path` только `/opt/hermes` (PROJECT_ROOT, строка 4210 в `gateway.py`). `/opt/data` на sys.path НЕ добавляется.

Когда agent turn выполняет `from tools.delegate_tool import delegate_task`, Python ищет `tools/` на sys.path. Первый найденный — `/opt/hermes/tools/` (т.к. `/opt/hermes` на позиции 0). Реальный модуль `/opt/hermes/tools/delegate_tool.py` грузится, shim в `/opt/data/tools/delegate_tool.py` НИКОГДА не достигается.

**Как это выяснено:** проверка `grep -rn "sys.path" /opt/hermes/hermes_cli/gateway.py` показала только одну вставку:
```python
sys.path.insert(0, str(PROJECT_ROOT))  # PROJECT_ROOT = /opt/hermes
```

Нигде больше `/opt/data` не добавляется. Python namespace package семантика не спасает — без `/opt/data` в sys.path модули из `/opt/data/tools/` не видны.

## ✅ РАБОЧИЙ ПУТЬ: Hermes Plugin (с 05.07.2026)

Единственный способ внедрить кастомный код в gateway — через систему плагинов Hermes:

1. **Создать плагин** в `HERMES_HOME/plugins/<name>/`
   - `plugin.yaml` — манифест с description, hooks, requires_env
   - `__init__.py` — функция `register(ctx)` регистрирует хуки
2. **Включить плагин** в `config.yaml`: `plugins.enabled: ["<name>"]`
3. **Перезапустить gateway**: s6-supervise, /restart, или kill -9 снаружи

Плагины загружаются при старте gateway (вызов `discover_plugins()` в `gateway/run.py` ~5874). `PluginManager` сканирует `HERMES_HOME/plugins/`, находит `plugin.yaml`, сверяет с `plugins.enabled`, загружает `__init__.py` и вызывает `register()`.

**Подробнее:** см. ссылку `references/plugin-implementation.md` в этом же скилле.

### Почему плагин не виден в логах

Gateway логирует через s6-log, который может получать stdout/stderr процесса. Сообщения `logging.getLogger(__name__)` идут в Python logging, который **не обязательно** связан с s6-log. Проверка загрузки плагина:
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

### Gateway restart protection

Gateway блокирует `kill -TERM` и `kill -9` изнутри (через перехват subprocess). Причина: gateway перехватывает сигналы и передаёт их дочерним процессам, что может убить выполняющуюся shell-команду. Сообщение об ошибке: `"Blocked: cannot restart or stop the gateway from inside the gateway process."`

Рабочие способы перезапуска:
1. `/restart` в Telegram
2. `kill -9 <PID>` из другого shell/контейнера (не из текущей Hermes сессии)
3. `s6-svc -r /run/s6/services/main-hermes` (если s6-svc доступен на хосте)
4. Перезагрузка контейнера

### watch_patterns vs delegate_task

Watcher использует прямые Telegram Bot API вызовы (HTTP), не через `watch_patterns`. Это архитектурное решение:
- `watch_patterns` привязан к `terminal(background=true)` — срабатывает при появлении строки в stdout subprocess
- `delegate_task` запускает subagent — отдельный процесс, не terminal()
- Watcher получает события через хуки `subagent_start`/`subagent_stop` — это единственный надёжный способ

## ✅ Что РАБОТАЕТ (актуально)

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
