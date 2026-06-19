# Backend Proxy — Architecture & Fallback

## Current Architecture (v3.1)

The app uses **direct Telegram Bot API** communication — the bot token is in config.dart inside the APK.

```
Phone → api.telegram.org/bot<TOKEN>/sendVoice → @hermvois_bot
Phone ← api.telegram.org/bot<TOKEN>/getUpdates ← @hermvois_bot
```

## Why Not Proxy (current blocker)

The FastAPI proxy (`server/proxy.py`) was built and deployed on port 8765, but the server provider **blocks ports >1024** behind a Caddy reverse proxy that we cannot reconfigure. Running it on port 80 or 443 conflicts with Caddy.

## Future Proxy Setup (when needed)

If the proxy becomes necessary (e.g., for production security):

1. **Via subdomain + Caddy:** Configure Caddy to reverse-proxy `hermes.acetennis.ru` → `localhost:8765`
2. **Via port 80 if Caddy is removed:** Not recommended since Caddy handles HTTPS

Until then, the token stays in config.dart.

## What The Proxy Does

```
Phone → POST /api/send_voice (WAV) → proxy.py → Telegram Bot API
Phone → GET  /api/get_updates       → proxy.py → Telegram Bot API (long-polling)
```

The proxy keeps the `BOT_TOKEN` in `.env` on the server — never shipped in APK.

## How to Switch Back to Proxy

1. In `config.dart`: set `proxyUrl` to the working URL
2. Replace `telegram_service.dart` import with `proxy_service.dart` in `home_screen.dart`
3. Rebuild APK

The two services are API-compatible (same method signatures), so switching is a 2-line change.
