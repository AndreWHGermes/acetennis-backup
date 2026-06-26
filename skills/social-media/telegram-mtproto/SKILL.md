---
name: telegram-mtproto
description: >-
  Подключение личных Telegram-аккаунтов (MTProto, не ботов) к Hermes для
  постинга в каналы, чтения групп, управления подписками и мониторинга.
  api_id/api_hash с my.telegram.org. Pyrogram (основной) + Telethon
  (запасной, лучше контроль над способом отправки кода).
tags:
  - telegram
  - mtproto
  - pyrogram
  - telethon
  - user-account
  - social-media
  - messaging
triggers:
  - подключи телеграм
  - telegram аккаунт
  - telegram user api
  - mtproto telegram
  - pyrogram telegram
  - личный аккаунт telegram
  - постить в телеграм
  - авторизуй телеграм
  - код подтверждения телеграм
  - mtproto настройка
  - telethon авторизация
  - код отправлен через app
  - все способы исчерпаны telegram
  - session file incompatible telethon pyrogram
---

## Absorbed: telegram-mtproto-auth, telegram-client-automation

The sibling skills `telegram-mtproto-auth` (devops) and `telegram-client-automation` (social-media) have been absorbed into this skill. Their key content (QR auth troubleshooting, multi-account session management, known issues) is already covered here. Their reference files have been moved to this skill's references/ directory.

---

# Telegram MTProto — подключение личных аккаунтов

## Зачем

Позволяет Hermes работать с Telegram **от имени пользователя** (не через Bot API):
- 📝 Постить в любые каналы и группы от имени владельца аккаунта
- 👥 Читать все диалоги, каналы, супергруппы
- 🔄 Управлять подписками
- 📢 Мониторинг каналов
- 📊 Сбор данных из групп и каналов

## Что нужно от пользователя

1. **api_id** и **api_hash** — получить на https://my.telegram.org/apps
   - Нужно подтверждение через Telegram-код (заходить с телефона)
   - api_id — число (например 12345678)
   - api_hash — строка букв и цифр (например `4a3b2c1d...`)
   - Одной пары api_id/api_hash достаточно для **обоих** аккаунтов

2. **Номер телефона** каждого аккаунта

3. **Код из SMS** — одноразово при первой авторизации каждого аккаунта

## Установка

```bash
# Pyrogram (основной вариант)
uv pip install pyrogram tgcrypto

# Telethon (запасной — лучше контроль над отправкой кода)
uv pip install telethon
```

- `pyrogram` — основная MTProto-библиотека, проще API
- `tgcrypto` — ускорение шифрования (опционально, но желательно)
- `telethon` — альтернатива, лучше контроль над способом отправки кода (SMS/Call/App)

### Telethon v1.44+ — важное изменение API

В Telethon 1.44+ `SendCodeRequest` требует дополнительный параметр `settings`:
```python
from telethon.tl.types import CodeSettings
result = await client(SendCodeRequest(phone, api_id, api_hash, CodeSettings()))
```
Без `CodeSettings()` вызов упадёт с `missing 1 required positional argument: 'settings'`.

## Два подхода к авторизации

Есть два способа авторизовать аккаунт:

1. **«Быстрый» (Pyrogram встроенный)** — скрипт использует `async with app:` → Pyrogram сам запрашивает номер → код → пароль (если есть). Проще, но меньше контроля — нельзя переключить способ отправки кода.
2. **«Ручной» (низкоуровневый)** — `app.connect()` + `app.send_code()` + `app.sign_in()`. Полный контроль над каждым шагом, можно обработать 2FA, переключить APP→SMS, отловить конкретные ошибки.

**Рекомендуется использовать ручной подход** для контроля над процессом.

## Процесс подключения

### 0. Установить библиотеки

```bash
cd /opt/data
uv pip install pyrogram tgcrypto telethon
```

**Pyrogram vs Telethon:** обе установлены. Telethon рекомендуется для авторизации (лучше контроль над способом отправки кода). Pyrogram — для повседневных операций после авторизации.

### 1. Скрипт с хардкоженными аккаунтами (рекомендуемый подход)

Для нескольких аккаунтов удобнее хранить данные прямо в скрипте:

```python
# /opt/data/tools/tg-auth-simple.py
PHONES = {"main": "+79214089990", "second": "+79956238286"}
API_IDS = {"main": 29627607, "second": 27665061}
API_HASHES = {"main": "31f56454685ca3c8b5ada285f8db7473", "second": "d342d81185ca4402c848418aa13ea12b"}
```

Запуск: `uv run python3 tools/tg-auth-simple.py main` (Telethon)

### 2. «Быстрый» скрипт (Pyrogram встроенный)

Скрипт для авторизации — `scripts/tg-auth.py` (устарел — не рекомендован).

### 3. «Ручной» скрипт (Pyrogram низкоуровневый)

Скрипт для авторизации — `scripts/tg-auth-lowlevel.py`.

### 4. Скрипт через Telethon (когда Pyrogram не может переключить на SMS)

Скрипт для авторизации — `scripts/tg-auth-telethon.py`.

### 4. Скрипт через QR-код (когда SMS/APP/call не работают)

**Лучший способ, когда код не приходит.** Пользователь сканирует QR камерой телефона — авторизация без кода.

Файл: `scripts/tg-auth-qr.py`

```bash
uv run python3 scripts/tg-auth-qr.py main
```

Скрипт генерирует QR → сохраняет PNG → отправляется пользователю через MEDIA:
```
MEDIA:/opt/data/telegram-sessions/main_qr.png
```

Пользователь: Telegram → Настройки → Устройства → Сканировать QR.

Требуется: `uv pip install qrcode Pillow`

### 5. Авторизовать аккаунт (через PTY, обязательно)

**ВАЖНО: НЕ запускать в обычном foreground!** Pyrogram/Telethon запрашивают ввод интерактивно. Запускать только через background + pty=true + process submit.

**Для Pyrogram (основной подход):**

```bash
cd /opt/data && uv run python3 scripts/tg-auth.py <name> <api_id> <api_hash>
```

**Для Telethon (когда Pyrogram не может переключить на SMS):**

```bash
cd /opt/data && uv run python3 scripts/tg-auth-telethon.py <name>
```

### 5. Сохранить данные в vault

```bash
python3 /opt/data/scripts/vault.py save --id tg_account_main \
  --value '{"phone":"+79214089990","session_file":"/opt/data/telegram-sessions/main.session","api_id":12345678}' \
  --description "Основной Telegram аккаунт (MTProto)" \
  --type mtproto_session
```

### 6. Проверить работу

```python
from pyrogram import Client
import asyncio

async def test():
    async with Client("main", workdir="/opt/data/telegram-sessions") as app:
        me = await app.get_me()
        dialogs = []
        async for d in app.get_dialogs(limit=5):
            dialogs.append(d.chat.title or d.chat.first_name or str(d.chat.id))
        print(f"✅ Аккаунт: {me.first_name} (@{me.username})")
        print(f"📋 Последние диалоги: {dialogs}")

asyncio.run(test())
```

## Типовые операции

### Постинг в канал/группу

```python
from pyrogram import Client
import asyncio

async def post():
    async with Client("main", workdir="/opt/data/telegram-sessions") as app:
        msg = await app.send_message(
            chat_id="@channel_username",
            text="Текст сообщения"
        )
        print(f"✅ Отправлено, message_id={msg.id}")

asyncio.run(post())
```

### Чтение сообщений из канала

```python
from pyrogram import Client
import asyncio

async def read():
    async with Client("main", workdir="/opt/data/telegram-sessions") as app:
        async for msg in app.get_chat_history("@channel_username", limit=10):
            print(f"[{msg.date}] {msg.text or '[media]'}")

asyncio.run(read())
```

### Получение информации о группах

```python
from pyrogram import Client, enums
import asyncio

async def list_groups():
    async with Client("main", workdir="/opt/data/telegram-sessions") as app:
        async for dialog in app.get_dialogs():
            if dialog.chat.type in (enums.ChatType.GROUP, enums.ChatType.SUPERGROUP):
                print(f"👥 {dialog.chat.title} (id={dialog.chat.id})")

asyncio.run(list_groups())
```

## Структура файлов

```\n/opt/data/\n  telegram-sessions/         # session-файлы (.session)\n    main.session              # сессия основного аккаунта (Telethon)\n    second.session            # сессия вспомогательного аккаунта (Telethon)\n  tools/\n    tg-auth-simple.py         # авторизация (Telethon, хардкоженные данные аккаунтов)\n    tg-auth-telethon.py       # авторизация (Telethon)\n    tg-auth.py                # авторизация (Pyrogram быстрый, устарел)\n    tg-auth-lowlevel.py       # авторизация (Pyrogram ручной)\n  scripts/                    # старые скрипты (legacy)\n    tg-auth.py\n    tg-auth-lowlevel.py\n    tg-auth-telethon.py\n\n## Файлы навыка\n\n| Файл | Назначение |\n|------|-----------|\n| `scripts/tg-auth-simple.py` | **Рекомендуемый** скрипт авторизации (Telethon, данные внутри) |\n| `references/app-code-troubleshooting.md` | Диагностика проблемы «код через App, не SMS» |\n| `references/github-tools-overview.md` | Каталог Telegram-инструментов с GitHub |\n| `references/telethon-quirks.md` | Особенности Telethon |

## Безопасность

- Session-файлы — **аналог пароля**. Кто имеет .session — работает от имени аккаунта
- Хранить в `/opt/data/telegram-sessions/`
- api_id/api_hash хранить в vault
- Не коммитить session-файлы в Git
- При компрометации — завершить все сессии в Telegram Settings → Privacy & Security → Active Sessions

## Ресурсы

- **`references/github-tools-overview.md`** — каталог найденных на GitHub Telegram-инструментов (multi-account менеджеры, агрегаторы, userbot'ы, парсеры). Полезен при выборе готового решения вместо написания своего.
- **`references/app-code-troubleshooting.md`** — диагностика проблемы «код приходит в Telegram App, а не в SMS»
- **`references/telethon-quirks.md`** — особенности Telethon

## Pitfalls

- **Session-файлы теряются при переустановке контейнера** — после падения/перезапуска нужно авторизовываться заново
- **Session-файлы несовместимы между Pyrogram и Telethon** — файлы `.session` имеют разный внутренний формат. Если переключаешься между библиотеками — удали старую сессию: `rm -f /opt/data/telegram-sessions/имя.session*`
- **«Все способы отправки исчерпаны»** — если `ResendCodeRequest` возвращает ошибку `Returned when all available options for this type of number were already used (e.g. flash-call, then SMS, then this error...)` — это значит, что для этого номера уже были отправлены SMS и звонок (возможно, раньше), и Telegram больше не даёт переключить способ. Код может прийти ТОЛЬКО через уведомление в самом Telegram App (SentCodeType.APP). В этом случае **попробуй второй аккаунт** — для «свежего» номера коды приходят нормально.
- **Код из Telegram App (не SMS)** — Pyrogram/Telethon часто отправляет код через само приложение Telegram (SentCodeType.APP), а не SMS. Не просить пользователя проверять уведомления больше 1 раза — сразу предложить альтернативу.
- **id: 406 Not Acceptable при resend_code** — попытка переключить APP→SMS через `app.resend_code()` может вернуть `SEND_CODE_UNAVAILABLE`. Это нормально. В таком случае код уже отправлен через APP, и его можно ввести без переключения
- **PTY обязателен** — Pyrogram/Telethon запрашивают данные интерактивно. Запуск в foreground даёт `EOF when reading a line`. Всегда использовать background + pty=true + process submit
- **Cloud password (2FA)** — если стоит двухфакторка, нужно будет ввести пароль дополнительно
- **Номер телефона — строго без маскировки** — передавать номер строго в формате +7XXXXXXXXXX (например +79214089990). Маскированные номера (со звёздочками) вызывают PHONE_NUMBER_INVALID. **Особое внимание**: если номер сохранён в памяти с маской (например `+792****9990`), при копировании в tool call автоматически подставляется маска, а не реальный номер. Перепроверяй data-параметр process submit — он должен содержать цифры, не звёздочки.
- **UV-запуск** — все скрипты через `uv run python3`, т.к. библиотеки установлены через uv
- **Два номера — один api_id/api_hash** — одна пара api_id/api_hash работает для нескольких аккаунтов
- **Частые неудачные попытки → флуд-контроль** — после 3+ неудачных попыток авторизации (неверный код, session mismatch) Telegram может включить FLOOD_WAIT на 5-60 минут. Лучше убить процесс, подождать 2-3 минуты и попробовать заново, а не пытаться снова-снова.
- **Telethon 1.44+ требует CodeSettings()** — при использовании Telethon >1.44 не забыть про `CodeSettings()` в `SendCodeRequest`. Этот параметр обязателен, без него — `missing 1 required positional argument: 'settings'`.
- **Звонок (Call) не всегда возможен** — даже с `allow_flashcall=True` в CodeSettings, Telegram может не дать звонок, если APP уже использовался ранее. Не трать время на множественные попытки переключения — лучше перейти к QR-авторизации или другому аккаунту.
- **Не доставать пользователя повторными просьбами о коде** — если пользователь сказал «кода нет» или «нету года», НЕ просить его снова и снова проверять уведомления. Сразу предложить альтернативу: QR-код, tg://login ссылка, завершить другие сессии, попробовать другой аккаунт. Повторные просьбы раздражают.
- **QR-код — лучшая альтернатива, когда SMS/APP не работают** — если после 1-2 попыток код не пришёл, сразу переходи к QR-авторизации. Она не требует кода вообще — пользователь сканирует QR из Telegram (Настройки → Устройства → Сканировать QR). Использовать `client.qr_login()` из Telethon.
- **tg://login token — доставка QR когда MEDIA не показывается** — QR-изображение через MEDIA может не дойти до пользователя. В этом случае извлеки `qr_login.url` (формата `tg://login?token=...`) и отправь как обычную текстовую ссылку вместе с QR-картинкой. Отправляй ОБА варианта: MEDIA: с QR-изображением И tg:// ссылку текстом.
- **Фальшивый успех tg:// ссылки** — когда пользователь говорит «нажал» на `tg://login?token=...` ссылку в Telegram-чате, это НЕ означает что QR/токен был активирован. Telegram в чате открывает ссылку внутри себя, не запуская QR-сканирование. Единственный рабочий вариант: сказать пользователю «скопируй ссылку → открой Safari/Chrome → вставь в адресную строку → Telegram откроется и спросит "Войти в аккаунт?" → нажми Да». Или просто: Telegram → Настройки → Устройства → Сканировать QR с картинки.
- **QR-токен живёт ~3 минуты** — после генерации QR токен действителен ~3 минуты. По истечении — генерировать новый. Старый использовать нельзя.
- **Два телефона — два разных аккаунта** — когда у пользователя два телефона с разными номерами, QR для `main` нужно сканировать на телефоне с номером +79214089990, для `second` — на телефоне +79956238286. Пользователь может запутаться и сканировать не с того телефона.
- **MEDIA-изображения могут не доходить** — QR-картинка, отправленная через MEDIA: в ответе, может не отобразиться у пользователя. Всегда дублируй tg:// ссылкой текстом.
