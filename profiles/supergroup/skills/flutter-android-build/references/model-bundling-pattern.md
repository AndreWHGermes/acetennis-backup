# Model Bundling Pattern

## Problem
Vosk wake-word model (vosk-model-small-ru-0.22, ~23 MB zipped) must be delivered to the user's phone. Telegram file limit is 50 MB. APK without model is ~34 MB. With model it's ~57 MB — exceeds Telegram limit.

## Solution: Bundle model ZIP in APK, deliver via WordPress

### Architecture
```
APK (57 MB) ──► WordPress XML-RPC ──► User downloads .zip from phone browser
                                        │
                                        ▼
                                  Rename .zip → .apk → install
                                        │
                                        ▼
                                  First launch: tap "📦 Распаковать модель"
                                        │
                                        ▼
                                  rootBundle.load('assets/vosk-model.zip')
                                        │
                                        ▼
                                  ZipDecoder().decodeBytes() → extract to filesDir
                                        │
                                        ▼
                                  Vosk loads from filesDir/model-ru/
```

### Files changed from download-based pattern

| File | Change |
|------|--------|
| `pubspec.yaml` | Add `assets/vosk-model.zip` to assets list |
| `assets/vosk-model.zip` | Copied from build server (24 MB) |
| `lib/services/model_service.dart` | Replace `downloadModel()` with `unpackBuiltinModel()` |
| `lib/screens/home_screen.dart` | Replace download button with unpack button |

### ModelService.unpackBuiltinModel() pattern
```dart
import 'dart:io';
import 'package:flutter/services.dart' show rootBundle;
import 'package:archive/archive.dart';

Future<String> unpackBuiltinModel() async {
  final appDir = await getApplicationDocumentsDirectory();
  final modelDir = Directory("${appDir.path}/model-ru");
  
  // 1. Load ZIP from APK assets
  final byteData = await rootBundle.load("assets/vosk-model.zip");
  final bytes = byteData.buffer.asUint8List(byteData.offsetInBytes, byteData.lengthInBytes);
  
  // 2. Write to temp file
  await File("${appDir.path}/vosk-model.zip").writeAsBytes(bytes);
  
  // 3. Extract
  final archive = ZipDecoder().decodeBytes(bytes);
  for (final entry in archive) {
    if (entry.isFile) {
      final file = File("${modelDir.path}/${entry.name}");
      await file.parent.create(recursive: true);
      await file.writeAsBytes(entry.content as List<int>);
    }
  }
  
  // 4. Cleanup
  await File("${appDir.path}/vosk-model.zip").delete();
}
```

### HomeScreen state changes

**State variables:**
- `_modelReady` (was checked via `ModelService().checkModel()`)
- `_isUnpacking` (replaces `_isDownloading`, `_downloadProgress`)

**Button states:**
1. Model not ready: "📦 Распаковать модель" → calls `_unpackModel()`
2. Unpacking in progress: "⏳ Распаковка модели..." (non-interactive)
3. Model ready: "Включить" (same as before)

### WordPress upload for large APK files

See `hosting-model-on-wordpress.md` and the SKILL.md WordPress delivery section for upload details.
