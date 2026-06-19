# Vosk Model Loading — Manual AssetManager Fix

## The Problem

`StorageService.unpack(applicationContext, "model-ru", "model-ru")` fails with:

```
Vosk ошибка: model-ru/uuid. Работаем в режиме PTT
```

**Root causes:**
1. Trimmed model (without `graph/`) **has no `uuid` file**
2. `StorageService` is designed for **ZIP archives** in assets, not raw directory trees
3. Even with full model, `StorageService` behavior varies across Vosk Android versions

## The Fix — Manual Copy via AssetManager

Replace `StorageService.unpack(..., onSuccess, onError)` with direct `AssetManager.list()` → `context.filesDir` copy, then synchronous `Model(path)` construction:

### Kotlin init code (working, v3.2.0+):

```kotlin
private fun initVosk() {
    val modelDir = File(applicationContext.filesDir, "model-ru")
    if (!modelDir.exists()) {
        copyAssetDirectory("model-ru", modelDir)
    }
    voskModel = Model(modelDir.absolutePath)
    voskRecognizer = Recognizer(voskModel, SAMPLE_RATE.toFloat(), WAKE_GRAMMAR)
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

### Changes from StorageService approach:

| Aspect | StorageService.unpack | Manual copy (this fix) |
|--------|----------------------|----------------------|
| Import | `org.vosk.android.StorageService` | None needed |
| Model location | assets as ZIP | assets as directory |
| Error handling | Callbacks (async) | Try/catch (sync) |
| uuid file | Required | Not required |
| Works with trimmed model | No | Yes |
| Threading | Background thread | Main thread (fast enough for 25 MB) |

## What Vosk Recognizer needs in assets/model-ru/

Minimum files for grammar mode (wake word only, ~25 MB):

```
model-ru/
├── am/           # Acoustic model files
├── conf/         # Configuration
└── ivector/      # Speaker adaptation vectors
```

**NOT needed** (remove for ~63 MB savings):
- `graph/` — FST files for full ASR, not used in grammar mode
- `uuid` file — not used by Model() constructor
- `README` — documentation

## Does Model() copy the files?

No — `Model(path)` references the model at `filesDir/model-ru/` in-place. The files stay on device after first copy. Subsequent app launches skip the copy (`if (!modelDir.exists())` check).
