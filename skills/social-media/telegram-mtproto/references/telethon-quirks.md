# Telethon quirks & особенности

## Telethon 1.44+ требует CodeSettings()

```python
from telethon.tl.types import CodeSettings
result = await client(SendCodeRequest(phone, api_id, api_hash, CodeSettings()))
```

Без `CodeSettings()` — `missing 1 required positional argument: 'settings'`.

## QR-код авторизация

Доступна в Telethon через `client.qr_login()`:
```python
qr_login = await client.qr_login()
# qr_login.url — ссылка для генерации QR
await qr_login.wait()  # ждёт сканирования (до ~5 минут по умолчанию)
```

Требуется `qrcode` и `Pillow` для сохранения PNG.

## Session файл несовместим с Pyrogram

Telethon использует свой формат SQLite session. Pyrogram — другой. При смене библиотеки — удалять старый session-файл:
```bash
rm -f /opt/data/telegram-sessions/*.session
```

## Сессия без auth_key

Если в SQLite таблице `sessions` колонка `auth_key` равна `None` — сессия не авторизована. Нужно повторить `sign_in()` или `qr_login()`.
