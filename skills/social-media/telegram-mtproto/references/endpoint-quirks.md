# Telegram Client Endpoint Quirks

## DC (Data Center) карта

Production MTProto endpoints:

| DC | Host | Port |
|---|---|---|
| 1 | 149.154.175.50 | 443 |
| 2 (основной) | 149.154.167.50 | 443 |
| 3 | 149.154.175.100 | 443 |
| 4 | 149.154.167.91 | 443 |
| 5 | 91.108.56.100 | 443 |

Telethon/Pyrogram выбирают DC автоматически.

## Код отправки: типы `sent_code.type`

| Тип | Как приходит | Когда срабатывает |
|---|---|---|
| `SentCodeTypeApp` | Уведомление в Telegram на другом устройстве | Есть активные сессии |
| `SentCodeTypeSms` | SMS на телефон | Нет активных сессий или впервые |
| `SentCodeTypeCall` | Звонок, робот диктует | После исчерпания SMS/APP |
| `SentCodeTypeFlashCall` | Пропущенный вызов (последние 2 цифры = код) | Настраивается отдельно |

## CodeSettings параметры

Параметры `CodeSettings()` для управления отправкой:

```python
CodeSettings(
    allow_flashcall=True,   # разрешить флеш-звонок
    current_number=False,   # True = номер на этом устройстве
    allow_app_hash=True,    # разрешить APP с хешем
    app_sandbox=False       # песочница для тестов
)
```

На практике Telegram может игнорировать эти настройки — он решает сам, какой способ использовать.
