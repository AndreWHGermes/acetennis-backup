# Добавление проекта мониторинга в Бизнес-Машину

Задача: пользователь даёт ссылку на Telegram-канал/чат для регулярного отслеживания новинок.

## Шаги

### 1. Изучить источник
Открыть канал через `browser_navigate` на `https://t.me/<username>`, прочитать название, описание, количество участников, автора.

### 2. Сохранить в память
```python
memory(action='add', target='memory', content='Проект «Название» — мониторинг ... Источники: 1. Канал @name (описание). Задача: отслеживать, передавать Скауту.')
```

### 3. Добавить в dashboard-data.json
Файл: `/opt/data/dashboard-data.json`, секция `products`:
```json
{
  "name": "Название проекта",
  "status": "active",
  "phase": "Мониторинг ...",
  "desc": "Канал @name (описание)",
  "category": "research",
  "progress": 10,
  "url": "https://t.me/name"
}
```

### 4. Создать реестр находок

Создать файл `/opt/data/innovation-watch.md` с таблицей источников и секцией «Находки». Скаут будет писать находки туда.

Файл `/opt/data/innovation-watch.md` — единый реестр для ВСЕХ источников мониторинга. При добавлении нового источника — обновить таблицу в реестре, а не плодить отдельные файлы.

### 5. Создать cron для Скаута
```python
cronjob(action='create', name='Скаут: мониторинг новинок',
  schedule='0 10,18 * * *',  # дважды в день
  deliver='telegram:399924132',
  skills=['scout'],
  prompt='Ты — Скаут. Мониторь каналы из реестра /opt/data/innovation-watch.md. Нашёл полезное → запиши туда же (дата, источник, суть, применимость). Если находок нет — молчи.')
```

### 3.5. Для ботов и каналов: сбор через личный аккаунт (Telethon)

**Предпочтительный способ** — подписаться на ВСЕ источники (каналы и боты) основным аккаунтом @mrAndrez и собирать единым скриптом. Это надёжнее чем браузер (Google блокирует headless-браузеры) и даёт доступ к закрытым постам.

**Единый скрипт-сборщик** — `/opt/data/scripts/innovation_collector.py`:

```python
#!/usr/bin/env python3
"""Собирает последние сообщения из всех отслеживаемых каналов/ботов"""
import asyncio
from pathlib import Path
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest

OUTPUT = Path('/opt/data/innovation-feed.md')
SESSION = '/opt/data/main_account.session'
API_ID = 29627607
API_HASH = '31f56454685ca3c8b5ada285f8db7473'

SOURCES = [
    ('@channel1', 'Описание канала 1'),
    ('@channel2', 'Описание канала 2'),
    ('@bot_username', 'Описание бота'),
]

async def main():
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        print("NOT_AUTHORIZED")
        return 1

    lines = [f'# 🆕 Лента новинок\n']
    for username, title in SOURCES:
        try:
            entity = await client.get_entity(username)
            messages = await client.get_messages(entity, limit=10)
            lines.append(f'## {title}\n{username} | {len(messages)} сообщений\n')
            for m in messages:
                if m.text:
                    lines.append(f'### {m.date.strftime("%d.%m.%Y %H:%M")}\n\n{m.text[:500]}\n\n---\n')
        except Exception as e:
            lines.append(f'## {title}\n❌ Ошибка: {e}\n\n')
    OUTPUT.write_text(''.join(lines))
    await client.disconnect()

asyncio.run(main())
```

**Подписка на все источники через личный аккаунт** — выполнить один раз через execute_code:

```python
import asyncio
from telethon import TelegramClient
from telethon.tl.functions.channels import JoinChannelRequest

async def main():
    client = TelegramClient('/opt/data/main_account.session', 29627607, '31f56454685ca3c8b5ada285f8db7473')
    await client.connect()
    # Для каналов:
    await client(JoinChannelRequest(channel='@channel_username'))
    # Для ботов:
    bot = await client.get_entity('@bot_username')
    await client.send_message(bot, '/start')
    await client.disconnect()
asyncio.run(main())
```

**Symlink для cron** — cron-задачи с `no_agent=true` требуют скрипт в `~/.hermes/scripts/`:
```bash
ln -sf /opt/data/scripts/innovation_collector.py ~/.hermes/scripts/innovation_collector.py
```

**Cron для автосбора** (каждые 3 часа, без LLM):
```python
cronjob(action='create', name='Сбор ленты новинок (все каналы)',
  schedule='0 */3 * * *',
  deliver='local',
  no_agent=True,
  script='innovation_collector.py')
```

**Обновить prompt Скаута** — указать единый файл `/opt/data/innovation-feed.md` как источник. Скаут читает его (не браузер) и анализирует на предмет полезного для Бизнес-Машины. Prompt должен включать: «Если находишь полезное → запиши в /opt/data/innovation-watch.md (дата, источник, суть, применимость). Отправь отчёт Андрею. Если пусто — молчи.»

### 6. Запустить коллектор
```bash
python3 /opt/data/scripts/collect-metrics.py
```

## При добавлении новых источников
Пользователь может дополнить проект новыми ссылками — добавить их в память (п.2), обновить `desc` в dashboard-data.json (п.3), и расширить prompt cron-задачи (п.4).

## Pitfalls
- **Telegram-каналы через браузер** — t.me показывает только публичные посты без авторизации. Для закрытых каналов нужен Telethon.
- **Telegram-боты через браузер** — боты (напр. @kbaranova_bot) показывают только «START BOT», сообщения не видны. Нужно чтобы основной аккаунт (@mrAndrez) подписался на бота, тогда читать через Telethon.
- **Коллектор перезаписывает products** — поле `products` должно быть в preservation list коллектора (`collect-metrics.py`), иначе при следующем тике обнулится.
- **Один реестр на все источники** — не плодить отдельные файлы под каждый источник. Всё в `/opt/data/innovation-watch.md`: таблица источников + находки с датами.
