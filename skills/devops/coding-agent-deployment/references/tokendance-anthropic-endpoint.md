# TokenDance (EastAI) — Anthropic API через Python (не Claude Code)

## 🚨 Breaking Change: Claude Code v2.1.195+ blocked

**Claude Code (начиная с версии 2.1.x) НЕ работает с TokenDance.** Anthropic заблокировал
неофициальные провайдеры. При попытке подключения:

```
There's an issue with the selected model (claude-opus-4-6).
It may not exist or you may not have access to it.
```

Попытки обойти через `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`,
`--settings JSON`, `--bare` — все приводят к этой ошибке. Claude Code проверяет
модель через внутренний механизм верификации, несовместимый со сторонними прокси.

**Единственный рабочий способ** — прямой вызов API TokenDance через Python с Anthropic-форматом.

---

## Overview

TokenDance (EastAI, `token.eastai.com`) предоставляет **Anthropic-совместимый Messages API** —
даже несмотря на то, что основной API у них OpenAI-формата. Это позволяет вызывать
Claude Opus/Sonnet/Haiku напрямую без подписки Anthropic.

## 🎯 Quick Start — Рабочий вызов Opus 4.6

```python
import urllib.request, json, ssl

with open('/opt/data/.td_key') as f:
    key = f.read().strip()

req = urllib.request.Request('https://token.eastai.com/v1/messages',
    data=json.dumps({
        'model': 'claude-opus-4-6',
        'max_tokens': 4096,
        'thinking': {'type': 'disabled'},          # обязательно! иначе пустой ответ
        'messages': [
            {'role': 'user', 'content': 'Твой промт здесь'}
        ]
    }).encode(),
    headers={
        'Authorization': f'Bearer {key}',
        'Content-Type': 'application/json',
        'anthropic-version': '2023-06-01'
    })
resp = urllib.request.urlopen(req, timeout=120, context=ssl.create_default_context())
data = json.loads(resp.read())

# Извлечение текста ответа
for block in data.get('content', []):
    if block.get('type') == 'text':
        print(block['text'])
```

## 🔑 Ключ

| Параметр | Значение |
|----------|----------|
| Файл | `/opt/data/.td_key` |
| Длина | 51 символ |
| Префикс | `sk-4tk...` |
| Группа | `yunzhou` (Claude, Gemini) |

## 📡 Эндпоинты

| Эндпоинт | Формат | Статус |
|----------|--------|--------|
| `https://token.eastai.com/v1` | Anthropic (messages) | ✅ **Работает** |
| `https://token.eastai.com/v1` | OpenAI (chat/completions) | ✅ Работает |
| `https://api.tokendance.io/v1` | Anthropic | ⚠️ SSL issues, не использовать |

**Питфол:** `api.tokendance.io` — НЕ резолвится DNS корректно. Всегда используй `token.eastai.com`.

## 🧠 Доступные модели (группа yunzhou)

| Модель | Цена ($/1M in / out) | Назначение |
|--------|----------------------|------------|
| `claude-haiku-4-5-20251001` | $1 / $5 | Быстрые задачи |
| `claude-sonnet-4-6` | $3 / $15 | Баланс |
| `claude-sonnet-4-5-20250929` | $3 / $15 | Баланс |
| `claude-opus-4-6` | $5 / $25 | **Архитектура, код-ревью** |
| `claude-opus-4-7` | $5 / $25 |  |
| `claude-opus-4-8` | $5 / $25 |  |
| `claude-fable-5` | $10 / $50 | Топ |

## ⚠️ Critical: `thinking` block

Opus-модели по умолчанию включают thinking mode. В ответ приходит пустой `text`:
```json
{"type": "thinking", "thinking": "..."}, {"type": "text", "text": ""}
```

**Решение:** всегда передавай `'thinking': {'type': 'disabled'}` в теле запроса.

## 📦 Большие промты (>100KB)

TokenDance может отваливаться по 504 на больших запросах. Стратегии:

1. **Разбить на 2-3 части** и отправить последовательно (сливать результаты)
2. **Использовать streaming** (`stream: true` в параметрах)
3. **Для особо больших** — использовать DeepSeek (native 128K контекст, без таймаутов)

## 🚫 Что НЕ работает (прямое подключение)

| Метод | Результат |
|-------|-----------|
| `ANTHROPIC_BASE_URL` + Claude Code | ❌ `model not found` |
| `ANTHROPIC_AUTH_TOKEN` + Claude Code | ❌ та же ошибка |
| `--settings` JSON custom provider | ❌ |
| `--bare` mode | ❌ |
| `api.tokendance.io` URL | ❌ SSL EOF |

## ✅ Что РАБОТАЕТ: Python-прокси между Claude Code и TokenDance

**Claude Code можно заставить работать с TokenDance через локальный HTTP-прокси.** 
Прокси принимает Anthropic-формат от Claude Code, чистит поля, которые TokenDance не понимает
(`context_management`, `tool_choice`, `store`, `metadata`), и отправляет на TokenDance.

### Архитектура

```
Claude Code → http://127.0.0.1:8765 (прокси) → https://token.eastai.com/v1 (TokenDance)
```

### Прокси-сервер (td_proxy.py)

```python
#!/usr/bin/env python3
"""Прокси: Claude Code → TokenDance (claude-opus-4-6)."""
import json, urllib.request, ssl
from http.server import HTTPServer, BaseHTTPRequestHandler

TD_KEY = open('/opt/data/.td_key').read().strip()
TD_BASE = "https://token.eastai.com/v1"
# Поля, которые TokenDance НЕ принимает
STRIP_FIELDS = {"context_management", "tool_choice", "thinking", "store", "metadata"}

class Proxy(BaseHTTPRequestHandler):
    def do_GET(self):
        if "/models" in self.path:
            req = urllib.request.Request(f"{TD_BASE}/models",
                headers={"Authorization": f"Bearer {TD_KEY}", "anthropic-version": "2023-06-01"})
            resp = urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context())
            self._respond(200, resp.read())
    def do_POST(self):
        if "/messages" in self.path:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            cleaned = {k: v for k, v in body.items() if k not in STRIP_FIELDS}
            cleaned["stream"] = False  # urllib не умеет читать SSE поток
            req = urllib.request.Request(f"{TD_BASE}/messages",
                data=json.dumps(cleaned).encode(),
                headers={"Authorization": f"Bearer {TD_KEY}", "Content-Type": "application/json",
                         "anthropic-version": "2023-06-01"}, method="POST")
            resp = urllib.request.urlopen(req, timeout=300, context=ssl.create_default_context())
            self._respond(200, resp.read())
    def _respond(self, status, body, ctype="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("127.0.0.1", 8765), Proxy).serve_forever()
```

### Запуск Claude Code через прокси

```bash
# 1. Запустить прокси в фоне
python3 td_proxy.py &

# 2. Запустить Claude Code с прокси
export ANTHROPIC_BASE_URL="http://127.0.0.1:8765"
export ANTHROPIC_API_KEY="$(cat /opt/data/.td_key)"  # прокси использует свой ключ
export ANTHROPIC_MODEL="claude-opus-4-6"

/path/to/claude --print --bare --dangerously-skip-permissions "твой промт"
```

### Важные детали

| Параметр | Значение |
|----------|----------|
| Прокси порт | `8765` (свободный) |
| Ключ | Прокси читает `/opt/data/.td_key` сам, ANTHROPIC_API_KEY можно любой |
| Streaming | Отключён (`stream: false`) — urllib не поддерживает SSE |
| Модель | `claude-opus-4-6` (работает через прокси) |
| Таймаут | 300 секунд для больших промтов |
| Фильтрация | Удаляются `context_management`, `tool_choice`, `thinking`, `store`, `metadata` |

### Ограничения

- **Streaming не поддерживается** — прокси не умеет проксировать SSE-потоки. Для streaming
  используй прямой Python-вызов TokenDance (см. Quick Start выше).
- **Большие промты** — если ответ долгий, может сработать таймаут. Увеличь `timeout` в urllib.
- **Баланс TokenDance** — запросы списывают баланс. Проверяй остаток: при запросе баланс
  предварительно резервируется, и при недостатке средств возвращается 403.

### Подтверждение работы

Тест подтверждён: Claude Code v2.1.195 → прокси → TokenDance → claude-opus-4-6.
Ответ получен на русском языке, модель явно Opus-класса по качеству ответа.

## 📋 Проверка доступных моделей

```python
import urllib.request, json, ssl
with open('/opt/data/.td_key') as f:
    key = f.read().strip()
req = urllib.request.Request('https://token.eastai.com/v1/models',
    headers={'Authorization': f'Bearer {key}', 'anthropic-version': '2023-06-01'})
resp = urllib.request.urlopen(req, timeout=15, context=ssl.create_default_context())
data = json.loads(resp.read())
for m in data.get('data', []):
    if 'claude' in m['id']:
        print(f"{m['id']} — types: {m.get('supported_endpoint_types', [])}")
```

## 🔗 Связанное

- Ключ: `/opt/data/.td_key` (51 символ, права 600)
- Для vision используется `gemini-3-flash-preview` через тот же эндпоинт
- Для streaming-запросов нужна обработка SSE (см. `references/provider-compatibility.md`)
