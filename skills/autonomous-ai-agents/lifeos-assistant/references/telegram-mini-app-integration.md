# Telegram Mini App Integration for LifeOS

## WebApp Button in Bot

The bot sends inline keyboard with WebApp URL:

```python
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(
        text="📊 Открыть дашборд LifeOS",
        url="http://91.132.57.16:7777"  # browser fallback
    )],
    [InlineKeyboardButton(
        text="📱 Mini App",
        web_app=WebAppInfo(url="http://91.132.57.16:7777")  # opens in Telegram
    )]
])
await message.answer("Текст", reply_markup=kb)
```

## HTML Side — Telegram WebApp API

At the bottom of `index.html`:

```javascript
// Эта секция выполняется только внутри Telegram WebView
const tg = window.Telegram?.WebApp;
if(tg) {
  tg.expand();                        // Развернуть на весь экран
  tg.ready();                         // Сигнал Telegram: приложение готово
  tg.enableClosingConfirmation();     // Предупреждение при закрытии
  tg.MainButton?.hide();             // Скрыть кнопку Telegrams
}
```

## ⚠️ HTTPS requirement

**Telegram не открывает Mini App по HTTP.** URL должен быть HTTPS.

Решение — Caddy reverse proxy с Let's Encrypt:

```
lifeos.yourapp.com {
    reverse_proxy localhost:7777
}
```

Пока HTTPS не настроен:
- **Browser:** ссылка работает (браузер предупредит о HTTP, но откроет)
- **Telegram WebView:** блокирует HTTP → не откроется

В боте давать две кнопки: `url` (браузер) + `web_app` (Telegram). Когда появится HTTPS — Mini App заработает автоматически.

## Auth model for Mini App

```python
# Backend проверка Telegram Init Data
import hmac, hashlib
from urllib.parse import parse_qs

BOT_TOKEN = "your_bot_token"

def verify_telegram_init(init_data: str) -> dict | None:
    """Проверяет подпись Telegram Init Data. Возвращает user dict или None"""
    params = dict(parse_qs(init_data))
    hash_check = params.pop('hash', [None])[0]
    if not hash_check:
        return None
    # Сортируем и собираем строку
    data_check = '\n'.join(f"{k}={v[0]}" for k, v in sorted(params.items()))
    secret = hmac.new(b'WebAppData', BOT_TOKEN.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()
    if expected != hash_check:
        return None
    return json.loads(params.get('user', [{}])[0])
```

## Bot message format (Markdown)

Use **real newlines** in strings, not `\n` escape sequences:

```python
# ✅ CORRECT — реальные переводы строк
msg = """line1
line2
line3"""
await message.answer(msg)

# ❌ WRONG — если `\n` превращается в `\\n` из-за патча
# Используйте одинарные кавычки с реальными \n или тройные кавычки
```

**Pitfall:** `patch` tool may double-escape `\n` to `\\n`. Always verify the rendered output with `python3 -c "print(repr(open('file.py').read()))"` after patching message strings.
