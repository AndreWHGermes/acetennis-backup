# Cloudflare Tunnel — HTTPS for Telegram Mini App

## When to use
Telegram Mini App / WebApp requires HTTPS. If user has no domain or doesn't want to expose their domain:

- **User (Андрей):** has spbstairs.info but refuses to link it to Telegram
- **Solution:** Cloudflare quick tunnel (trycloudflare.com) — disposable random URL, no account needed

## Install
```bash
curl -sL https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o ~/.local/bin/cloudflared
chmod +x ~/.local/bin/cloudflared
```

## Run (quick tunnel)
```bash
cloudflared tunnel --url http://localhost:PORT --no-autoupdate
```

URL appears in logs, or find via:
```bash
curl -sL http://localhost:20241/metrics | grep -i trycloudflare
```

## Integration with bot code
```python
DASHBOARD_URL = "https://RANDOM-NAME.trycloudflare.com"

# Menu button
await bot.set_chat_menu_button(
    menu_button=MenuButtonWebApp(
        text="📊 LifeOS",
        web_app=WebAppInfo(url=DASHBOARD_URL)
    )
)

# Inline button in /start
kb = types.InlineKeyboardMarkup(inline_keyboard=[
    [types.InlineKeyboardButton(
        text="📊 Открыть дашборд",
        web_app=types.WebAppInfo(url=DASHBOARD_URL)  # NOT url="http://..."
    )]
])
```

## Key points
- No registration, no account, no domain
- URL changes every restart (disposable — feature, not bug for discreet users)
- Valid HTTPS (Let's Encrypt via Cloudflare)
- Zero exposed ports on the server
- Kill/restart freely

## For persistent URL
```bash
cloudflared tunnel login  # needs Cloudflare account
cloudflared tunnel create lifeos
cloudflared tunnel route dns lifeos lifeos.yourdomain.com
```

## Pitfalls
- Quick tunnel URL changes on restart — user must accept this or set up persistent tunnel
- Rate limit on Telegram API: don't call setChatMenuButton more than once per startup
- Use `exec .venv/bin/python -u main.py` to avoid extra shell wrapper process
