> **DEPRECATED (June 2026):** Replaced by Variant A (Telegram Bot API voice loop).  
> See the parent skill's SKILL.md for current architecture. This file kept for reference only.

# G Vox Architecture Reference

## File Map

```
hermes-companion/
├── pubspec.yaml                    # speech_to_text, flutter_tts, http, shared_preferences
├── lib/
│   ├── main.dart                   # Entry point, SystemChrome portrait lock
│   ├── core/
│   │   ├── constants.dart          # AppConstants: colors, sizes, defaults, server URL
│   │   ├── config.dart             # AppConfig: SharedPreferences singleton
│   │   └── themes.dart             # AppTheme: dark theme config
│   ├── features/
│   │   ├── voice/
│   │   │   ├── voice_service.dart  # VoiceService (ChangeNotifier): start/stop/send
│   │   │   └── voice_screen.dart   # Main screen: mic button + status + log panel
│   │   ├── sync/
│   │   │   └── sync_service.dart   # HTTP POST to proxy server + message log
│   │   └── settings/
│   │       └── settings_screen.dart # Server URL, wake word, toggles
│   └── widgets/
│       ├── mic_button.dart         # Animated mic + pulse rings + thinking dots
│       ├── status_indicator.dart   # Status text + timer + counter
│       └── thinking_dots.dart      # Telegram-style "..." animation
├── android/app/src/main/
│   ├── AndroidManifest.xml         # Permissions: RECORD_AUDIO, INTERNET, CAMERA, GPS, VIBRATE
│   └── res/values/
│       ├── styles.xml              # LaunchTheme (splash bg: #1A1A2E)
│       └── colors.xml              # launch_background = #1A1A2E
├── android/
│   ├── build.gradle                # Android build config (compileSdk 34, minSdk 21)
│   ├── settings.gradle
│   └── gradle.properties
├── docs/BUILD_WINDOWS.md           # Build instructions
└── assets/.gitkeep
```

## UI States

| Component | idle | listening | processing | speaking |
|-----------|------|-----------|------------|----------|
| Mic icon | mic_off (grey) | mic (green) | hourglass_top (purple) | volume_up (blue) |
| Pulse rings | none | 2 expanding rings | 2 expanding rings | 2 expanding rings |
| Thinking dots | none | none | 3 staggered dots | none |
| Status text | "Нажми, чтобы включить" | "Слушаю... жду \"Гермес\"" | "Отправка..." | "Говорю..." |
| Status indicator | grey dot | green dot | purple dot | blue dot |
| Timer | hidden | visible | visible | visible |
| Counter | hidden | visible | visible | visible |

## Future Extensions

1. **Camera**: `permission_handler: ^11.0.0` + `image_picker: ^1.0.0` → send photo via HTTP POST to server
2. **GPS**: `geolocator: ^10.0.0` → add "Гермес, где я?" command
3. **Auto-update**: GitHub releases → check version on startup → download and install new APK
4. **Multi-user**: each G Vox instance sends `user_id`. Server routes to correct Telegram chat + keeps separate context
5. **WebSocket**: replace HTTP GET with persistent WebSocket for lower latency + server push notifications
6. **Windows Desktop**: same Flutter codebase with `flutter build windows`
