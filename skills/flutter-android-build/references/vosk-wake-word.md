# Vosk Wake Word Integration Reference

## Grammar mode vs Full ASR

### Grammar mode (RECOMMENDED for wake word)
- Uses `Recognizer(model, sampleRate, grammar)` with grammar JSON
- Vosk checks ONLY the specified word(s) — not full speech recognition
- Much faster (less CPU), lower latency
- Lower false positive rate
- No need for `graph/` FST files (remove them from model)

### Full ASR (not needed for wake word)
- Standard Vosk recognizer without grammar
- Requires `graph/HCLr.fst` and `graph/Gr.fst` (~63 MB)
- Use only if you need full transcription

## Model files needed for grammar mode

```
model-ru/
├── am/
│   └── final.mdl        <-- acoustic model (16 MB, REQUIRED)
├── conf/
│   └── mfcc.conf        <-- feature config (REQUIRED)
├── ivector/
│   └── final.ie         <-- i-vector extractor (optional, improves accuracy)
└── graph/               <-- NOT needed for grammar mode (63 MB, DELETE IT)
```

## CRITICAL: Where NOT to init Vosk

⚠️ **NEVER call initVosk() in configureFlutterEngine()**

```kotlin
// ❌ WILL CRASH APP ON STARTUP — do NOT do this:
override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
    initVosk()  // ← BAD! App will crash silently if model fails
}
```

**Why it crashes:**
- `configureFlutterEngine` runs early in the activity lifecycle — Flutter's MethodChannel infrastructure may not be ready yet
- `sendToFlutter()` / `sendLog()` can throw NPE or `FlutterJNI` errors
- If model copy fails (slow disk, permission issue, space), the uncaught exception kills the activity immediately
- **User sees: app opens → closes instantly** — no UI, no error message, no clue what's wrong
- The crash message is not visible to the user — they just see "App keeps stopping"

**Correct approach: lazy-init from Flutter side**
```kotlin
// In configureFlutterEngine — just register the channel, don't init Vosk
override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
    methodChannel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, CHANNEL)
    methodChannel!!.setMethodCallHandler { call, result ->
        when (call.method) {
            "initVosk" -> { initVosk(); result.success(null) }
            else -> result.notImplemented()
        }
    }
    // DO NOT call initVosk() here!
}
```

Flutter calls initVosk only when user presses "Enable":
```dart
// flutter code
Future<void> _activate() async {
  await _channel.invokeMethod('initVosk');  // safe — app is already running
  await _channel.invokeMethod('startListening');
}
```

## Vosk model initialization methods

### Method 1: StorageService.unpack (ZIP-based — DO NOT USE with raw files)

```kotlin
// Only works when model is bundled as a proper ZIP archive
StorageService.unpack(
    applicationContext,
    "model-ru",    // from assets/model-ru/
    "model-ru",    // destination: filesDir/model-ru/
    { model -> /* success */ },
    { error -> /* failure */ }
)
```

**⚠️ KNOWN FAILURE with raw assets files**

When model files are placed raw in `assets/model-ru/` (not in a ZIP), `StorageService.unpack()` fails with:
```
Vosk ошибка: model-ru/uuid
```
The error is cryptic — StorageService expects a different internal structure. **Do not use StorageService.unpack when files are extracted and placed directly in assets/.**

### Method 2: Manual AssetManager copy (RECOMMENDED for raw assets model)

This approach works reliably when model files are extracted and copied directly into `android/app/src/main/assets/model-ru/`:

```kotlin
private fun initVosk() {
    val modelDir = File(applicationContext.filesDir, "model-ru")
    if (!modelDir.exists()) {
        copyAssetDirectory("model-ru", modelDir)
    }

    voskModel = try { Model(modelDir.absolutePath) } catch (e: Exception) {
        sendLog("Vosk Model() error: ${e.message}")
        return
    }
    voskRecognizer = try { Recognizer(voskModel, 16000f, WAKE_GRAMMAR) } catch (e: Exception) {
        sendLog("Vosk Recognizer() error: ${e.message}")
        return
    }
    voskReady = true
}

private fun copyAssetDirectory(assetPath: String, targetDir: File) {
    targetDir.mkdirs()
    val assetManager = applicationContext.assets
    val entries = assetManager.list(assetPath) ?: emptyArray()
    for (entry in entries) {
        val childAssetPath = "$assetPath/$entry"
        val childTarget = File(targetDir, entry)
        if (assetManager.list(childAssetPath)?.isNotEmpty() == true) {
            copyAssetDirectory(childAssetPath, childTarget)
        } else {
            childTarget.createNewFile()
            assetManager.open(childAssetPath).use { input ->
                FileOutputStream(childTarget).use { output -> input.copyTo(output) }
            }
        }
    }
}
```

Benefits:
- Works with raw model files in `assets/model-ru/` (no ZIP needed)
- Only copies once — subsequent launches skip the copy
- Avoids the cryptic `model-ru/uuid` StorageService error
- No import needed for `org.vosk.android.StorageService`

## Error handling pattern

```kotlin
private fun initVosk() {
    try {
        // Manual copy + Model init
        voskReady = true
    } catch (e: Exception) {
        voskReady = false
        sendLog("Vosk unavailable: ${e.message}. Working in fallback mode.")
        // Fallback: energy-based detection or PTT only
    }
}
```

## Build dependencies

```kotlin
// build.gradle.kts (app level)
dependencies {
    implementation("com.alphacephei:vosk-android:0.3.47")
}
```

## Size breakdown

| Component | Size | Needed for grammar? |
|-----------|------|-------------------|
| full model zip | 45 MB | — |
| extracted model | 88 MB | — |
| am/ (final.mdl) | 16 MB | ✅ Yes |
| conf/ | 12 KB | ✅ Yes |
| ivector/ | 9.7 MB | ✅ Yes (recommended) |
| graph/ (FST files) | 63 MB | ❌ No — delete |
| **grammar-optimized** | **25 MB** | ✅ |

## Download URLs

- Russian small model: `https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip`
- All models list: `https://alphacephei.com/vosk/models`
- Documentation: `https://alphacephei.com/vosk/android`
