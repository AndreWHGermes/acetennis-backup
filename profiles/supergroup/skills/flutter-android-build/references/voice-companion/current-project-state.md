# Current Project State (June 2026)

## Project Location
- Server: `/opt/data/hermes_voice_app/`
- Android SDK: `/opt/data/android-sdk/` (platform 35, NDK 27.0.12077973)
- Flutter SDK: `/opt/data/flutter/bin/` (3.29.2)
- APK output: `build/app/outputs/flutter-apk/app-release.apk`

## APK Delivery
- User's phone gets APK via Telegram file send (MEDIA: tag) — release APK ~20 MB fits in 50 MB limit
- Fallback: `/var/www/apk/hermes_voice.apk` (= nginx at port 80, but Caddy redirects HTTP→HTTPS with self-signed cert)
- Version file: `/var/www/html/voice-app-version.txt` (content: `1.0.1`) — **needs root access** to update
- **Current version:** v1.0.5 (sent to Telegram)
- **Current bot:** @GermesMCP_bot (token stored in memory, verify with `getMe`)
- **Token location:** `lib/config.dart` — `botToken => '8751647587:AAHzz...'`

## What Works in v1.0.5
| Feature | Status |
|---------|--------|
| Green/Red buttons | ✅ Working |
| Sound effects (power on/off) | ✅ Working (rising/falling tone WAVs) |
| Poll for incoming voice messages | ✅ Working (Isolate-based, getUpdates long-poll 25s) |
| Play voice from Hermes | ✅ Working (audioplayers + AssetSource) |
| "Check Updates" button | ✅ Working (compares with version.txt) |
| **Correct bot token** | ✅ Fixed in v1.0.5 (was wrong in v1.0.4) |
| Microphone recording | ❌ Not implemented (record pkg incompatible on Linux build) |
| Wake word "Гермес" detection | ❌ Not implemented |
| Send voice to Telegram | ❌ Not implemented |
| Foreground service (background mode) | ❌ Not implemented (flutter_background_service API mismatch) |

## Current Files

### lib/config.dart
```dart
class Config {
  static String get botToken => '8751647587:AAHzz...';  // Hermes MCP bot @GermesMCP_bot
  static String get chatId => '399924132';          // Andrey's user ID
  static String get appVersion => '1.0.5';          // Bump on every build!
  static String get versionCheckUrl => 'https://acetennis.ru/voice-app-version.txt';
  static String get apkDownloadUrl => 'https://acetennis.ru/hermes_voice_app.apk';
  static String get triggerWord => 'гермес';
}
```

### lib/services/telegram_service.dart
- Singleton pattern (factory + private constructor)
- `startListening()` — long-poll loop every 2s
- **CRITICAL:** voice filter uses `message['chat']['id'] == Config.chatId` NOT `from['id']` — bot has different from.id
- `sendText()` — POST to sendMessage
- `sendVoice()` — MultipartRequest to sendVoice (not used yet, no recording)
- `checkUpdateUrl()` — GET `voice-app-version.txt`, returns version string

### lib/services/audio_service.dart
- Singleton pattern
- `playVoice(url)` — downloads OGG from Telegram file URL, writes to temp, plays with audioplayers

### lib/screens/home_screen.dart
- Gradient background (Telegram blue → dark)
- Green "Включить" + Red "Выключить" buttons
- Sound effects via `_playSfx()` helper + `_sfxPlayer`
- "Проверить обновления" OutlinedButton below toggle buttons
- Version text at bottom
- Info panel (collapsible) explaining how it works

### Assets
- `assets/sounds/power_on.wav` (26504 bytes, rising 400→800Hz, 0.3s)
- `assets/sounds/power_off.wav` (30912 bytes, falling 600→200Hz, 0.35s)

## Build Commands
```bash
export PATH="/opt/data/flutter/bin:$PATH"
export ANDROID_HOME="/opt/data/android-sdk"
export JAVA_TOOL_OPTIONS="-Xmx2g"
export GRADLE_OPTS="-Dorg.gradle.jvmargs=-Xmx2g -Dorg.gradle.daemon=false"
cd /opt/data/hermes_voice_app

# Kill old daemon to prevent OOM:
pkill -f GradleDaemon 2>/dev/null; sleep 2

flutter pub get && flutter build apk --release
# Output: build/app/outputs/flutter-apk/app-release.apk (~20.7 MB)
```
