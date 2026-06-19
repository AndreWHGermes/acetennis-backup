# Building Flutter APK on Hermes Server (Linux, Debian 13)

Full workflow to set up Flutter + Android SDK on the Hermes server and build an APK without Android Studio.

## Prerequisites

```bash
# 1. Install Java (OpenJDK) — needs root/sudo
sudo apt-get update && sudo apt-get install -y openjdk-21-jdk-headless
java -version
# → openjdk version "21.0.11"

# 2. Install Flutter SDK (no root needed)
cd /opt/data
curl -LO https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.29.2-stable.tar.xz
tar xf flutter_linux_3.29.2-stable.tar.xz
export PATH="/opt/data/flutter/bin:$PATH"
flutter config --no-analytics
flutter doctor
# → Flutter (Channel stable, 3.29.2)

# 3. Install Android command-line tools (no root needed)
cd /opt/data
curl -LO https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
unzip -q commandlinetools-linux-11076708_latest.zip
# Structure must be: android-sdk/cmdline-tools/latest/bin/sdkmanager
mkdir -p android-sdk/cmdline-tools
mv cmdline-tools android-sdk/cmdline-tools/latest

# 4. Install SDK platform + build tools
export ANDROID_HOME="/opt/data/android-sdk"
export ANDROID_SDK_ROOT="/opt/data/android-sdk"
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --sdk_root=$ANDROID_HOME \
  "platforms;android-34" "build-tools;34.0.0"

# 5. Accept licenses
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --sdk_root=$ANDROID_HOME --licenses

# 6. Configure Flutter
flutter config --android-sdk $ANDROID_HOME
```
\n## Building Release APK\n\n```bash\nexport PATH="/opt/data/flutter/bin:$PATH"\nexport ANDROID_HOME="/opt/data/android-sdk"\n\ncd /opt/data/hermes_voice_app\n\n# Debug (fast, ~87 MB)\nflutter build apk --debug\n\n# Release (slower, ~20 MB) — smaller, for actual installation\nflutter build apk --release\n```\n\nOutput: `build/app/outputs/flutter-apk/app-release.apk`

## Android Manifest Permissions

```xml
<uses-permission android:name="android.permission.RECORD_AUDIO"/>
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
<uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
<uses-permission android:name="android.permission.FOREGROUND_SERVICE_MICROPHONE"/>
```

## Key Files

- `android/app/build.gradle.kts` — set `minSdk = 21`, `targetSdk = 34`
- `android/app/src/main/AndroidManifest.xml` — add permissions + label "Hermes Voice"
- `lib/config.dart` — BOT_TOKEN, CHAT_ID, VERSION, update URLs

## Known Issues

- `adb` binary is missing (not available on server) — this is fine, adb is only needed for `flutter run` on a connected device, not for `flutter build apk`
- First build is slow because Gradle downloads dependencies
- Debug APK is unsigned, but fine for personal installation
