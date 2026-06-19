# Vosk Model Copy Issue — model-ru/uuid

## Error
```
Vosk ошибка: model-ru/uuid. Работаем в режиме PTT
```

## Root Cause
`StorageService.unpack(applicationContext, "model-ru", "model-ru")` expects:
1. A ZIP file at `assets/model-ru.zip`
2. OR model files in `assets/model-ru/` with a `uuid` verification file

When we trimmed the Vosk model (removed `graph/` directory, ~63 MB), the `uuid` file was not present in the asset directory. `StorageService` silently fails without the uuid check.

## Affected Model
- **Model:** vosk-model-small-ru-0.22
- **Source:** https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip
- **Trimmed to:** `am/`, `conf/`, `ivector/`, `README` (25 MB)
- **Removed:** `graph/` (~63 MB) — not needed for grammar mode wake word detection

## Directory Structure (post-trim, in assets)
```
model-ru/
├── README              (660 bytes)
├── am/                 (acoustic model)
│   └── ... files
├── conf/               (configuration)
│   └── ... files
└── ivector/            (i-vector extractor)
    └── ... files
```

## Fix
Replace `StorageService.unpack()` with manual `AssetManager.list()` → `FileOutputStream` copy as shown in the skill's Vosk section.

## Verification
After fix, the model directory at `filesDir/model-ru/` should have the same structure as above. Log shows:
```
📁 Модель скопирована: /data/data/com.hermes.hermes_voice_app/files/model-ru
✅ Vosk готов (grammar mode: 'гермес')
```
