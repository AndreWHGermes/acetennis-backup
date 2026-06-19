# Minimal Viable Hermes Voice App — v3.3.0

## Context

After sessions of feature creep (wake word config, chat targets, PTT, sliders, proxy), the user explicitly demanded a **bare minimum working app** for personal use only.

## What the user actually wants

> "Давай мы уйдем от этого функционала... сделаем хотя бы нормальный жизнеспособный продукт именно для меня лично."

Translation: "Let's drop this functionality... make a normal viable product just for me personally."

## The Minimal Set (v3.3.0)

| Feature | Status | Why |
|---------|--------|-----|
| Bot token in settings | ✅ KEPT | Security, user inputs it |
| Telegram ID in settings | ✅ KEPT | Which chat user is talking to |
| Wake word "гермес" | ✅ HARDCODED | No config needed |
| On/Off button | ✅ KEPT | Toggle microphone |
| Event log | ✅ KEPT | Debugging (now copyable via SelectableText) |
| Bot token hardcoded | ❌ REMOVED | v3.2.0+ moved to settings |
| Wake word config | ❌ REMOVED | User rejected |
| PTT button | ❌ REMOVED | Only voice activation |
| Chat targets list | ❌ REMOVED | One bot, one chat |
| Microphone sliders | ❌ REMOVED | Fixed defaults |
| Proxy URL field | ❌ REMOVED | Not needed |
| Version check button | ❌ REMOVED | Not needed |
| Playback settings | ❌ REMOVED | Fixed defaults |
| System settings | ❌ REMOVED | Fixed defaults |

## Files changed for minimal build

- `lib/services/settings_service.dart` — removed all fields except `botToken`, `myTelegramId`
- `lib/screens/settings_screen.dart` — from 610 lines to ~146 lines, only 2 input fields
- `lib/screens/home_screen.dart` — removed PTT, checkUpdate, simplified to core

## The Golden Rule

When user says **"для меня лично"**, ship the simplest thing:
- Hardcode user-specific values
- Settings = at most 2 fields
- No multi-tenant, no admin, no configuration switches
- One wake word, one bot, one chat
