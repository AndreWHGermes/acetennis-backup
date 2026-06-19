# Hermes Voice App — Flutter Android Build Reference

## Project Location
- **Server:** `/opt/data/hermes_voice_app/`
- **Debug APK:** `build/app/outputs/flutter-apk/app-debug.apk` (~87 MB)
- **Release APK:** `build/app/outputs/flutter-apk/app-release.apk` (~20 MB)

## Server Environment (для сборки APK)

```bash
# SDK
export ANDROID_HOME="/opt/data/android-sdk"
export PATH="/opt/data/flutter/bin:$PATH"

# Flutter 3.29.2
# Android SDK: platform 35, NDK 27.0.12077973, platform-tools 37.0.0
# OpenJDK 21
```

## Сборка

```bash
# Debug (быстрая, для теста)
flutter build apk --debug

# Release (оптимизированная, ~20-30 MB)
flutter build apk --release
```

## Ключевые файлы проекта

| Файл | Назначение |
|---|---|
| `lib/main.dart` | Entry point, инициализация TelegramService |
| `lib/telegram_service.dart` | Telegram Bot API: sendMessage, getUpdates, sendVoice, getFile |
| `lib/audio_service.dart` | Запись аудио (flutter_sound) + воспроизведение (audioplayers + path_provider) |
| `lib/screens/home_screen.dart` | Экран: зелёная кнопка "Включить"/красная "Выключить", stack trace |
| `android/app/build.gradle.kts` | compileSdk=35, minSdk=21, targetSdk=35, coreLibraryDesugaringEnabled |

## Проблемы при сборке и решения

### 1. compileSdk Version Mismatch
**Ошибка:** `uses-sdk:minSdkVersion 21 cannot be different from version 23 declared in library`
**Решение:** `compileSdk = 35` (было 34, но NDK 27 требует 35)

### 2. coreLibraryDesugaring
**Ошибка:** `Desugaring of unsigned_cases is not supported`
**Решение:** В `android/app/build.gradle.kts`:
```kotlin
compileOptions {
    coreLibraryDesugaringEnabled = true
    isCoreLibraryDesugaringEnabled = true  // оба варианта для надёжности
}
dependencies {
    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.4")
}
```

### 3. Vector Icon (ic_launcher_foreground.xml)
**Ошибка:** `Can't process attribute cx="50"` при сборке
**Решение:** Заменить circle+path на чистый path:
```xml
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#FFFFFF"
        android:pathData="M54,24 L84,84 L24,84 Z"/>
</vector>
```

### 4. Размер APK
- Debug: 87 MB (без оптимизации, включает все ABI + debug symbols)
- Release: 20 MB (сжатие, no symbols, split per ABI)
- Если нужно меньше: `--target-platform android-arm64` или `--split-per-abi`

## Telegram Bot API Endpoints (используемые в коде)

| Endpoint | Назначение |
|---|---|
| `getUpdates` | Получение новых сообщений (polling) |
| `sendMessage` | Отправка текстовых команд |
| `sendVoice` | Отправка аудиозаписей голоса |
| `getFile` | Получение file_path для скачивания медиа |

## Известные ограничения
- **TG Bot file limit:** ~50 MB. Debug APK (87 MB) не влезает, Release (~20 MB) — да.
- **Play Protect:** блокирует установку самоподписанного APK. Решение: нажать "Подробнее" → "Всё равно установить".
- **Wake word "Гермес":** пока не реализован — приложение шлёт "тест" при нажатии кнопки.
- **App auto-update:** должен проверять `http://91.132.57.16/version.txt` — сам файл пока не создан.
