---
name: computer-use-setup
description: Computer Use для Windows ПК. Голосовое управление, визуальный контроль экрана, мышь и клавиатура. Использовать готовые решения, без самодельных туннелей.
---

# Computer Use — голосовое управление Windows ПК

## Окружение
- **ПК пользователя:** Windows 10 19044.5247, 1366x768, Python 3.13.0, USB-микрофон
- **Сервер:** Linux, Европа, DeepSeek API
- **VPN:** Happ (Германия). QUIC/UDP заблокированы. Telegram только через VPN.
- **Порты сервера:** 443 открыт, 5000+ заблокированы провайдером
- **MSI-установщики НЕ работают** на ПК пользователя — только pip

## Текущая рабочая архитектура

**Голос → микрофон → speech_recognition (Google, ru-RU) → Open Interpreter → DeepSeek API → Windows**

Проверено и работает:
- `pip install speechrecognition pyaudio pyttsx3 open-interpreter` на Windows
- Open Interpreter 0.4.3 с `interpreter.llm.model = "deepseek/deepseek-chat"`
- `interpreter.chat("открой калькулятор")` — открывает calc.exe через PowerShell
- `interpreter.chat("открой youtube")` — открывает Firefox/Edge с YouTube
- speech_recognition распознаёт русскую речь (energy_threshold ~4000, dynamic_energy_threshold=True)

## Конфигурация скрипта (проверено рабочее)

```python
import speech_recognition as sr
from interpreter import interpreter

interpreter.llm.model = "deepseek/deepseek-chat"
interpreter.llm.api_key = "sk-49e...01b1"  # полный ключ
interpreter.llm.api_base = "https://api.deepseek.com"
interpreter.auto_run = True

r = sr.Recognizer()
mic = sr.Microphone()
r.energy_threshold = 4000
r.dynamic_energy_threshold = True
r.pause_threshold = 0.8

with mic as source:
    r.adjust_for_ambient_noise(source, duration=1)
```

## Проверка микрофона (подбор device_index)

speech_recognition видит много копий одного микрофона через list_microphone_names(). Не все работают. Системный (default) часто не слышит.

**Методика поиска рабочего индекса:**

```python
import speech_recognition as sr
r = sr.Recognizer()
for i, name in enumerate(sr.Microphone.list_microphone_names()):
    print(i, name)
```

Затем поочерёдно тестировать. Признак рабочего индекса — он не даёт WaitTimeoutError при listen().

Известный рабочий индекс: **device_index=18** (Logitech USB Headset, уровень шума ~816, гораздо ниже чем index 8 с шумом ~10203). Индексы могут плавать между перезагрузками.

## Агенты для ПК (готовые решения)

### Open Interpreter (проверено, работает)
- `pip install open-interpreter` (0.4.3)
- DeepSeek: `interpreter.llm.model = "deepseek/deepseek-chat"`, `interpreter.llm.api_key = "..."`, `interpreter.llm.api_base = "https://api.deepseek.com"`
- `interpreter.auto_run = True`, `interpreter.chat("открой калькулятор")` → работает
- **Недостаток:** OI отвечает сам, я на сервере не вижу выполнение в реальном времени

### Claude Code + DeepSeek
Claude Code Terminal CLI officially supports third-party providers:
- https://code.claude.com/docs/en/overview → "The Terminal CLI and VS Code also support third-party providers"
- Переменная: `ANTHROPIC_CUSTOM_MODEL_OPTIONS`
- Формат: `deepseek-chat:openai:https://api.deepseek.com/v1:API_KEY`
- Использование: `set ANTHROPIC_CUSTOM_MODEL_OPTIONS=deepseek-chat:openai:https://api.deepseek.com/v1:sk-...` затем `claude -p "prompt"`
- Установка: `npm install -g @anthropic-ai/claude-code`
- Проверено: версия 2.1.165 установлена за 4 секунды
- **Примечание:** Claude Code требует подписки Claude или API ключ Anthropic для активации некоторых функций; проверено что `ANTHROPIC_CUSTOM_MODEL_OPTIONS` официально документирован

**Pitfall — Claude Code-generated Shell Scripts May Contain Wrong Tokens:**
When Claude Code produces a build script (like `build_hermes.sh`), it may include a **test/placeholder bot token** that differs from the real one. Always:
1. Verify the token in the script against the real token from BotFather
2. Test with `curl https://api.telegram.org/bot<TOKEN>/getMe` before building
3. Never assume a token from a generated script is correct — especially when the script was made by a different agent (Claude Code vs Hermes)

### Codex CLI (OpenAI, open-source)
- Установлен на ПК, версия 0.137.0
- Имеет плагин browser-use (включён). Sandbox elevated.
- **НЕ поддерживает сторонние API** — жёстко завязан на OpenAI websocket (wss://api.openai.com/v1/responses) и аутентификацию через chatgpt.com
- Provider deepseek в config.toml игнорируется — всё равно лезет на OpenAI
- **Вывод:** Codex CLI не подходит без OpenAI подписки

### Cursor (VS Code fork со встроенным AI)
- Уже стоит на ПК пользователя
- Поддерживает DeepSeek API через настройки провайдера
- Готовое IDE-решение, можно использовать для ручных задач

## Известные проблемы и решения

### Микрофон нестабилен
- WaitTimeoutError — не слышит тихие команды. Решение: повысить energy_threshold до 4000-5000 или найти правильный device_index
- Альтернатива: триггер по клавише (Enter → слушает)
- Голос в Telegram → распознаёт сервер → я вижу — это надёжнее чем прямой STT на ПК

### Open Interpreter перехватывает управление собой
- Когда вызываешь interpreter.chat() — OI отвечает САМ, я на сервере не вижу что он делает
- Решение: скрипт только слушает и шлёт текст на сервер, а я с сервера командую OI

### Нет прямого HTTP с ПК на сервер
- Порт 5000 на сервере заблокирован провайдером
- Альтернативы: Telegram API (бот → мой чат), Reverse SSH (если активен), WireGuard

## Предложение переноса задачи (правильный тон)

Когда сессия длится долго или время позднее, предлагай перенос **только** по шаблону:

> "Мы достаточно длительно работаем, задача оказалась сложнее. Может перенесём на завтра — с новыми силами разберёмся?"

**Никогда** не решай за пользователя что он устал или что ему пора спать. Не пиши "тебе пора отдохнуть", "предлагаю закончить на сегодня", "уже поздно". Пользователь сам знает когда ему отдыхать. Предлагай только перенос задачи, а не прекращение работы.

Признаки что НЕЛЬЗЯ предлагать перенос:
- Пользователь говорит что хочет закончить задачу сегодня
- Пользователь говорит что ещё есть силы
- Пользователь выразил раздражение на предыдущее предложение

## Соединение сервера и ПК (проверенные варианты)

### Через Telegram API (работает без портов)
Скрипт на ПК шлёт текст через bot.sendMessage → я вижу в Telegram и отвечаю в этой же сессии. Не требует открытых портов, работает через любой VPN.

### Open Interpreter (локально, без сервера)
Самый прямой путь на данный момент. OI работает на Windows, использует DeepSeek API напрямую. Я отдаю команды через написание скриптов, пользователь запускает их на ПК.

### WireGuard (VPN между ПК и сервером)
Если понадобится прямое HTTP — единственный рекомендованный способ. L3-соединение, не туннель. ПК и сервер видят друг друга как в одной сети.

## APK-доставка пользователю (flutter build → установка на телефон)

**Проверенный рабочий путь (сессия 05.06.2026):**

1. **Сборка:** `flutter build apk --release` → `build/app/outputs/flutter-apk/app-release.apk` (~20 MB)
2. **Доставка через Telegram:** `send_message` с аттачем `MEDIA:/path/to/app-release.apk` — файл доставляется в чат
3. **Проблема:** Google Play Protect блокирует установку самоподписанного APK

### Все неудавшиеся альтернативы доставки

| Метод | Результат | Причина |
|---|---|---|
| **Telegram Bot API upload** | ❌ APK 87 MB (debug) превышает лимит ~50 MB | Release APK 20 MB — проходит |
| **nginx на acetennis.ru/apk/** | ❌ HTTP → 308 Permanent Redirect → ERR_SSL_PROTOCOL_ERROR | Caddy на хостинге форсирует HTTPS; самоподписанный сертификат |
| **Отдельный HTTP-сервер на порту 8088** | ❌ Connection refused | Провайдер блокирует порты >1024 |
| **WordPress REST API медиа-загрузка** | ❌ 403 "not allowed to upload this file type" | WordPress блокирует .apk |
| **WordPress async-upload через admin** | ❌ 302 → файл не появляется | WordPress не принимает .apk |
| **Прямая ссылка http:// в Chrome** | ❌ Chrome сам редиректит на https:// | Даже при http:// в адресной строке |

### Решение: инструкция по обходу Google Play Protect

Чтобы установить APK, нужно:

1. Скачать APK из Telegram (нажать на файл → "Сохранить")
2. Открыть приложение "Файлы" → папка Downloads или Telegram → нажать на APK
3. Когда появится "Play Защита заблокировала" → **не нажимать OK**
4. Нажать **"Подробнее"** → должна появиться кнопка **"Всё равно установить"**
5. Если кнопки нет — временно отключить Play Защиту:
   - Google Play Market → иконка профиля → Play Защита → Настройки → выключить сканирование
6. После установки — включить обратно

### Планы на будущее: хостинг APK

- Домен пользователя `gptconnect.tw1.ru` (Timeweb, WordPress)
- .apk файлы блокируются WordPress на уровне REST API
- Альтернатива: FTP-доступ к Timeweb хостингу или загрузка через Timeweb файловый менеджер
- Или: через `acetennis.ru` если настроить Caddy пропускать /apk/ без редиректа

## Следующие шаги (по приоритету)

1. ✅ **Open Interpreter** — установлен, работает, открывает программы
2. ✅ **APK Android приложения** — собран, доставлен через Telegram, ждёт установки
3. 🔄 **Голосовой ввод** — speech_recognition работает, нужна стабилизация
4. ⏳ **Прямая связь** — передача распознанного текста мне на сервер (через Telegram или WireGuard)
5. ⏳ **Визуальный режим** — скриншоты + PyAutoGUI + vision

## Reference Files

This skill's `references/` directory contains:
- `voice-assistant-reference.md` — working voice assistant config and microphone setup
- `hermes-voice-app-build.md` — APK build + delivery to Android phone
- `server-health-automation.md` — cron jobs, health checks, cleanup, dual-listener, Telegram API access quirk

## Запрещённые подходы (история)
- Reverse SSH туннель через Putty (требует держать окно открытым)
- Ngrok, Cloudflare Tunnel, Bore, HTTP proxy (заблокированы провайдером/QUIC/UDP)
- Copy-paste скриптов через Telegram (не поддерживается)
- Любые самодельные туннели (архитектурная ошибка после 2+ попыток)
- Caddy на хостинге не настраивается изнутри контейнера (внешний reverse proxy)
