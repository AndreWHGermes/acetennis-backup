# Voice Mode Switching Architecture (v1.0.6+)

## Problem
The app and the assistant both poll `getUpdates` on the same bot → HTTP 409 Conflict.

## Solution: Two-Bot Architecture

```
┌──────────────────────────┐
│       User's Phone       │
│  Hermes Voice App v1.0.6 │
│                          │
│  [Включить] → sendText   │
│    "ГОЛОСОВОЙ РЕЖИМ ВКЛ" │
│    to @hermvois_bot      │
│                          │
│  Voice replies received  │
│  from @hermvois_bot      │
└──────┬───────────────────┘
       │ @hermvois_bot
       ▼
┌──────────────────────────┐
│     Hermes Agent         │
│     (Server)             │
│                          │
│  Polls BOTH bots:        │
│  - @GermesMCP_bot (chat) │
│  - @hermvois_bot (voice) │
│                          │
│  Sees "ГОЛОСОВОЙ РЕЖИМ   │
│  ВКЛ" on voice bot →     │
│  switches to voice mode: │
│  all voice replies go to │
│  @hermvois_bot           │
│                          │
│  Sees "ГОЛОСОВОЙ РЕЖИМ   │
│  ВЫКЛ" → back to text    │
└──────────────────────────┘
```

## Voice Mode Rules

From user's explicit instructions (05.06.2026):
- "В этом режиме тебе нельзя давать никакие команды ссылки ты именно общаешься голосом"
- "Чтобы было понятно без различных кодов без формул именно голосовой текст"
- Two ways to enter: (1) app button → @hermvois_bot, (2) user asks in chat → @GermesMCP_bot

## Implementation Details

### App side (config.dart)
```dart
static String get botToken => '8887199277:AAEA...';  // @hermvois_bot only
static String get chatId => '399924132';
```

### App side (home_screen.dart, _toggleActive)
```dart
// On "Включить" — sends to both bots:
_telegram.sendText('ГОЛОСОВОЙ РЕЖИМ ВКЛ');
_telegram.sendStatusToMainBot('ГОЛОСОВОЙ РЕЖИМ ВКЛ');

// On "Выключить":
_telegram.sendText('ГОЛОСОВОЙ РЕЖИМ ВЫКЛ');
_telegram.sendStatusToMainBot('ГОЛОСОВОЙ РЕЖИМ ВЫКЛ');
```

### App side (telegram_service.dart)
```dart
Future<bool> sendStatusToMainBot(String text) async {
  final mainUrl = 'https://api.telegram.org/bot${Config.mainBotToken}';
  final url = Uri.parse('$mainUrl/sendMessage');
  final response = await http.post(url, ...);
  return response.statusCode == 200;
}
```

### Server side
- Assistant polls @hermvois_bot for status messages (background `voice_mode_listener.py`)
- Assistant polls @GermesMCP_bot for normal conversation (default)
- Background listener polls @hermvois_bot with 30s long-poll, writes `voice_mode_active.txt` flag on `ГОЛОСОВОЙ РЕЖИМ ВКЛ`, removes on `ВЫКЛ`
- **Fallback:** status also arrives on @GermesMCP_bot if @hermvois_bot polling is blocked (409)
