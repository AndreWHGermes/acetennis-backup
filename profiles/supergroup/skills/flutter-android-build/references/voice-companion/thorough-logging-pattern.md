# Thorough Logging Pattern (v1.0.8+)

## Why

The app needs to diagnose why voice messages don't arrive, why `ГОЛОСОВОЙ РЕЖИМ ВКЛ` commands don't reach the assistant, and why HTTP requests fail. The original v1.0.3 diagnostic approach (sending `[DIAG]` text messages to Telegram) flooded the chat and hit rate limits. The v1.0.4 approach (20-line in-memory log) was too shallow.

## Solution: 100-line color-coded scrollable log

### Key design

1. **`_LogEntry` struct** — every log entry is a struct with `DateTime time`, `String message`, and sequential `int index`
2. **100-line circular buffer** — `_diagLog.insert(0, entry)` at position 0, `removeLast()` when >100
3. **Color-coded by message prefix** — `_logColor()` function maps emoji/prefix to color
4. **HTTP request-level detail** — each `getUpdates` call logs request + response with elapsed time
5. **Auto-scroll** — new entries appear at top (newest first)
6. **Clear button** — one-tap to clear the log

### Color scheme (`_logColor` function)

```dart
Color _logColor(String msg) {
  if (msg.contains('❌') || msg.contains('Ошибка')) return Color(0xFFFF6B6B);  // red
  if (msg.contains('✅') || msg.contains('Успех')) return Color(0xFF69DB7C);     // green
  if (msg.contains('📡') || msg.contains('📥') || msg.contains('poll')) return Color(0xFF74C0FC);  // blue
  if (msg.contains('📤')) return Color(0xFFFFD43B);      // yellow (sending)
  if (msg.contains('🎤')) return Color(0xFFDA77F2);      // purple (recording)
  if (msg.contains('💬')) return Color(0xFF63E6BE);      // teal (commands)
  if (msg.contains('🔊')) return Color(0xFFFF922B);      // orange (playback)
  if (msg.contains('⚠️')) return Color(0xFFFFD43B);     // yellow (warnings)
  if (msg.contains('🚀') || msg.contains('🔄')) return Color(0xFF74C0FC);  // blue (startup)
  if (msg.contains('🛑')) return Color(0xFFFF6B6B);     // red (shutdown)
  if (msg.contains('📊') || msg.contains('✅ Keep')) return Color(0xFF69DB7C);  // green (stats)
  return Colors.white70;  // default dim white
}
```

### Polling log messages (in Isolate)

Every `getUpdates` poll cycle produces two log entries:

```
📡 [poll#1] Запрос getUpdates (offset=0)
📥 [poll#1] Успех за 1234ms, обновлений: 3
```

Every 10th cycle also produces a keepalive:

```
✅ Keep-alive: цикл #10, прошло 250с
```

### Send log messages (in TelegramService)

Every `sendText`, `sendVoice`, `sendStatusToMainBot` produces:

```
📤 @hermvois_bot >> "ГОЛОСОВОЙ РЕЖИМ ВКЛ"
✅ Отправлено за 345ms (всего: 12)
```

Or on failure:

```
❌ HTTP 401 за 1234ms: {"ok":false,"error_code":401,...}
```

### Keepalive ping timer

When active, a `Timer.periodic(30s)` fires to show the app is alive:

```
💓 Пинг: приложение активно 23:18:05
```

### Shutdown statistics

When the user presses "Выключить", final stats are logged:

```
📊 Отправлено: 15 | Ошибок: 0 | Последняя: 2026-06-05T23:18:05
```

### `_LogEntry` struct

```dart
class _LogEntry {
  final DateTime time;
  final String message;
  final int index;
  const _LogEntry({
    required this.time,
    required this.message,
    required this.index,
  });
}
```

### Log panel UI (in home_screen.dart)

The log panel occupies the bottom ~40% of the screen with:
- "Лог событий (N)" header with clear button
- `ListView.builder` with color-coded monospace text
- Empty state with instructions
- Footer: green dot + version + "Активен" status

### Benefits

1. **No HTTP overhead** — log is purely in-memory, no API calls for diagnostics
2. **Real-time** — user sees events as they happen
3. **Color-coded at a glance** — green = working, red = broken, blue = polling alive
4. **Persistent across cycles** — survives individual poll failures
5. **100 entries deep** — enough to trace a full on→off cycle
6. **Shows when the last failure was** — helps distinguish transient vs persistent errors

## RecorderService Stub

Since `record` package conflicts on Linux build server, a stub recorder service maintains the API contract:

```dart
class RecorderService {
  static final RecorderService _instance = RecorderService._();
  factory RecorderService() => _instance;
  
  bool _isRecording = false;
  Function(String filePath)? onRecordingComplete;
  Function(String msg)? onDiag;
  
  bool get isRecording => _isRecording;
  
  Future<bool> startRecording() async {
    // Will use native Android MediaRecorder via MethodChannel
    // Currently a stub — logs the intent
    onDiag?.call('🎤 Запись начата');
    return true;
  }
  
  Future<String?> stopRecording() async {
    // Returns file path of recorded audio
    onDiag?.call('🎤 Запись остановлена');
    return null;  // stub
  }
}
```

When the native implementation is added, the `startRecording`/`stopRecording` methods will:
1. Call into `MainActivity.kt` via MethodChannel
2. Use Android's `MediaRecorder` with `AudioSource.MIC` and `OutputFormat.OGG`
3. Save to `getTemporaryDirectory()` 
4. Return the file path for `sendVoice()`
