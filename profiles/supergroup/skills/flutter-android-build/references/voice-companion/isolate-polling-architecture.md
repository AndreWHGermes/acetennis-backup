# Isolate-Based Telegram Polling (v1.0.7+)

## Why Isolate?

Flutter's `http.get()` with long-poll timeout=25 seconds **blocks the event loop** if called directly in the UI isolate. The original v1.0.1-v1.0.3 code ran in regular async context causing UI freezes, slow button response, and Android ANR risk.

## Implementation (v1.0.7+)

### Architecture: Callback pattern with PollEvent objects

```
┌────────────────────┐     SendPort     ┌─────────────────────────┐
│   UI Isolate       │◄────────────────│  Polling Isolate        │
│   (main thread)    │  PollEvent       │  (_pollingIsolate)      │
│                    │                  │                         │
│  TelegramService   │                  │  while(true):           │
│  ────────────────  │                  │    GET getUpdates       │
│  onVoiceMessage(fn)│                  │    parse JSON           │
│  onCommand(fn)     │                  │    for each update:     │
│  onDiag(fn)        │                  │      PollEvent('voice') │
│  onPong(fn)        │                  │      PollEvent('text')  │
│                    │                  │      PollEvent('diag')  │
│  ReceivePort.listen│                  │      PollEvent('pong')  │
└────────────────────┘                  └─────────────────────────┘
```

### TelegramService (callback-based, no StreamController)

```dart
class TelegramService {
  static final TelegramService _instance = TelegramService._();
  factory TelegramService() => _instance;

  Isolate? _isolate;
  ReceivePort? _receivePort;
  StreamSubscription? _subscription;

  // Callbacks — UI layer sets these directly
  Function(String url)? onVoiceMessage;
  Function(String text)? onCommand;
  Function(String msg)? onDiag;
  Function(String msg)? onPong;
}
```

### PollEvent struct (simple, flat)

```dart
class PollEvent {
  final String type;  // 'voice' | 'text' | 'diag' | 'error' | 'pong'
  final String data;  // URL for voice, text content for text, message for diag/error/pong
  const PollEvent(this.type, this.data);
}
```

### Isolate spawn and message dispatch

```dart
Future<void> startListening() async {
  if (_isolate != null) return;
  _receivePort = ReceivePort();
  
  _isolate = await Isolate.spawn(_pollingIsolate, _PollParams(
    _baseUrl, Config.chatId, _receivePort!.sendPort,
  ));

  _subscription = _receivePort!.listen((message) {
    if (message is! PollEvent) return;
    switch (message.type) {
      case 'voice': onVoiceMessage?.call(message.data); break;
      case 'text':   onCommand?.call(message.data); break;
      case 'diag':   onDiag?.call(message.data); break;
      case 'pong':   onDiag?.call(message.data); break;
      case 'error':  onDiag?.call(message.data);
                     sendText('[ОШИБКА] ${message.data}'); break;
    }
  });
}
```

### PollParams (sent to Isolate at spawn)

```dart
class _PollParams {
  final String baseUrl;
  final String chatId;
  final SendPort sendPort;
  const _PollParams(this.baseUrl, this.chatId, this.sendPort);
}
```

### The polling function (runs in separate Isolate)

```dart
@pragma('vm:entry-point')
void _pollingIsolate(_PollParams params) async {
  int lastUpdateId = 0;
  int pollCycle = 0;

  params.sendPort.send(PollEvent('diag', '🚀 Isolate запущен, слушаю чат ${params.chatId}'));

  while (true) {
    pollCycle++;
    final cycleStart = DateTime.now();
    try {
      final url = Uri.parse(
        '${params.baseUrl}/getUpdates'
        '?offset=$lastUpdateId&timeout=25'
        '&allowed_updates=%5B%22message%22%5D',
      );

      params.sendPort.send(PollEvent('diag', '📡 [poll#$pollCycle] Запрос...'));
      final response = await http.get(url).timeout(const Duration(seconds: 30));
      final elapsed = DateTime.now().difference(cycleStart).inMilliseconds;

      if (response.statusCode != 200) { /* log + retry */ continue; }

      final data = jsonDecode(response.body);
      if (data['ok'] != true) { /* log + retry */ continue; }

      final updates = data['result'] as List;
      params.sendPort.send(PollEvent('diag', '📥 [poll#$pollCycle] Успех за ${elapsed}ms, обновлений: ${updates.length}'));

      // Keepalive every 10 cycles
      if (pollCycle % 10 == 0) {
        params.sendPort.send(PollEvent('pong', '✅ Keep-alive: цикл #$pollCycle'));
      }

      for (final update in updates) {
        lastUpdateId = (update['update_id'] as int) + 1;
        final message = update['message'];
        if (message == null) continue;

        final msgChatId = message['chat']?['id']?.toString() ?? '';
        if (msgChatId != params.chatId) continue;  // filter by CHAT, not sender!

        // Voice message → get download URL
        if (message['voice'] != null) {
          final fileId = message['voice']['file_id'] as String;
          final duration = message['voice']['duration'] ?? 0;
          params.sendPort.send(PollEvent('diag', '🎤 Голосовое ${duration}s'));
          final fileUrl = await _getFileUrl(params.baseUrl, fileId);
          if (fileUrl != null) {
            params.sendPort.send(PollEvent('voice', fileUrl));
          }
        }

        // Text command
        if (message['text'] != null) {
          final text = message['text'] as String;
          params.sendPort.send(PollEvent('text', text));
        }
      }
    } catch (e) {
      params.sendPort.send(PollEvent('error', 'Ошибка на #$pollCycle: $e'));
      await Future.delayed(const Duration(seconds: 3));
    }
  }
}
```

### GetFile URL helper (top-level function for Isolate)

```dart
Future<String?> _getFileUrl(String baseUrl, String fileId) async {
  try {
    final url = Uri.parse('$baseUrl/getFile?file_id=$fileId');
    final response = await http.get(url).timeout(const Duration(seconds: 10));
    if (response.statusCode != 200) return null;
    final data = jsonDecode(response.body);
    if (data['ok'] != true) return null;
    final filePath = data['result']['file_path'] as String;
    final token = baseUrl.replaceFirst('https://api.telegram.org/bot', '');
    return 'https://api.telegram.org/file/bot$token/$filePath';
  } catch (_) { return null; }
}
```

## Key Design Decisions

1. **Static top-level function** — `_pollingIsolate` and `_getFileUrl` must be top-level; `Isolate.spawn()` cannot take closures
2. **Timeout=25** — Telegram supports up to 30s for long-poll; 25s gives 5s buffer
3. **`allowed_updates=%5B%22message%22%5D`** — only request `message` updates, reduces bandwidth by filtering out `callback_query`, `inline_query`, `channel_post`, etc.
4. **`PollEvent` over StreamController** — simpler, no need for broadcast streams with one listener
5. **`fromId` NOT used for filtering** — compare `message['chat']['id']` instead of `message['from']['id']`. Chat ID and sender ID are different numbers!
6. **`Isolate.kill(priority: Isolate.immediate)`** — terminates the infinite loop instantly
7. **Callbacks instead of Stream** — `onVoiceMessage`, `onCommand`, `onDiag`, `onPong` are plain Dart function fields, set by UI layer
