# Hermes Voice App — Session Specification (2026-06-05)

Full functional specification agreed with the user during the session. Use as source of truth for implementation.

## Functional Requirements

1. **Install**: Download APK from Telegram → install on Android → icon on desktop
2. **UI**: Minimal. Green "Включить" button + Red "Выключить" button
3. **Activation**: Press green → app connects to Telegram Bot API → phone can be locked and put in pocket
4. **Microphone**: Listens continuously via earbuds/phone mic (system decides source)
5. **Wake word**: "Гермес" — when detected, record what follows
6. **Send**: Audio recording sent to Telegram chat as voice message (OGG), NOT as recognized text
7. **Receive**: App polls Telegram for new messages → when Hermes sends voice message → auto-play in earbuds
8. **Status signal**: On activation, send `[Голосовой режим активирован]` to chat — so Hermes knows to reply with voice
9. **Deactivation**: Press red "Выключить" button → stop listening

## Additional Features

10. **Instruction screen**: Collapsible "Как это работает?" section inside the app
11. **Auto-update**: On startup, check version at `91.132.57.16/voice-app/version.txt`, if newer → offer download + install
12. **Icon**: @hermvois_bot avatar — blue-helmeted superhero with wings (Hermes)
13. **Color scheme**: Telegram-style — white/grey background, green for on, red for off, Telegram blue for accents

## Technical Decisions

- **Why audio, not text**: User decided sending raw audio is FASTER than on-device STT (1-2s delay). Server runs faster-whisper.
- **Why Telegram API, not custom proxy**: Simplest architecture — no server to maintain, no tunnel, uses existing Hermes infrastructure.
- **Why two buttons not toggle**: User specifically wanted green "включить" and red "выключить" as separate buttons.
- **Why version on every build**: User explicitly expects version number increment with each new APK release, even minor bugfix iterations. Current: 1.0.3 after 4 builds.
- **Diagnostic-first testing**: When deploying a new build for testing, ALWAYS embed [DIAG] logging that sends debug messages to the same Telegram chat. This avoids needing Android Studio/logcat on the phone.
- **Why long-polling not webhook**: Android app can't run a public HTTPS server. Long-polling with timeout=30 is standard practice.

## User's Desktop State (context for voice app)

- PC has: Node.js v24.14.1, Python 3.13, npm 11.11, VS Code, Cursor, Codex CLI, Open Interpreter (working)
- Claude Code installed (v2.1.165) but not yet tested with DeepSeek endpoint
- Flutter SDK NOT on PC yet (need to download portable zip ~2GB)
- Working mic: Logitech USB Headset, device_index=18
- Claude Code + DeepSeek setup pending: ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic, ANTHROPIC_AUTH_TOKEN=sk-49e...01b1
- Architecture: Hermes (server) + Claude Code (PC agent) — need to build bridge between them
