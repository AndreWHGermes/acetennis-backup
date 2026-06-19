# Error Reference for Flutter Android Build

## 1. AAR metadata: core library desugaring required
```
Dependency ':flutter_local_notifications' requires core library desugaring to be enabled for :app.
```
**Fix:** Add `isCoreLibraryDesugaringEnabled = true` to compileOptions + desugar dependency.

## 2. Plugin requires higher SDK
```
Warning: The plugin audioplayers_android requires Android SDK version 35 or higher.
```
**Fix:** `compileSdk = 35`

## 3. AAPT: attribute not found
```
ERROR: .../ic_launcher_foreground.xml:37: AAPT: error: attribute android:cx not found.
```
**Fix:** Vector drawable does NOT support `cx`, `cy`, `r` as attributes. Replace `<circle>` with `<path>` arc:
```xml
<path android:fillColor="#FF4444"
    android:pathData="M-1,-42 A2,2 0 1,1 3,-42 A2,2 0 1,1 -1,-42 Z"/>
```

## 4. File too large for Telegram
Debug APK ~87 MB. Telegram file limit is ~50 MB.
**Fix:** Build release variant: `flutter build apk --release` (~20-30 MB).

## 5. nginx serves 404 despite file existing
**Problem:** WordPress intercepts via `try_files $uri $uri/ /index.php?$args`.
**Fix:** Add dedicated location block BEFORE the catch-all:
```
location /apk/ {
    alias /var/www/apk/;
    try_files $uri =404;
}
```
Note: location must be *inside* the `server { }` block, not after it.

## 6. `record` package v5.x fails on Linux build server

```
Because record_linux >=0.7.2 depends on record_platform_interface ^1.6.0
and no versions of record_linux match >0.7.2 <0.8.0.
```

**Problem:** The `record` package's Linux implementation (`record_linux-0.7.2`) has an incompatible API with `record_platform_interface-1.6.0` — `startStream` signature differs and `hasPermission` return type is wrong.

**This only happens on Linux build servers** — macOS/Windows builds are fine.

**Fixes:**
1. Remove `record` from pubspec.yaml + strip recording code (fastest)
2. Pin `record: ^4.0.0` (older API, builds cleanly)
3. Use `flutter_sound` instead (check compatibility first)
4. Build on Windows/macOS instead

## 7. nginx reload fails "invalid PID number"
**Fix:** Use `sudo service nginx reload` instead of `nginx -s reload` when running without systemd.

## 8. --split-per-abi conflicts with ndk abiFilters
```
Conflicting configuration : 'armeabi-v7a,...' in ndk abiFilters cannot be present when splits abi filters are set
```
**Fix:** Remove `ndk { abiFilters += ... }` block from defaultConfig when using `--split-per-abi`. These two features conflict in Gradle.

Without `--split-per-abi`: one universal APK (bigger, includes all ABIs).
With `--split-per-abi`: one APK per ABI (smaller, e.g. arm64-v8a APK = 35 MB vs universal = 76 MB).

## 9. Gradle OOM on server
**Fix:** Limit JVM heap. Create/create `~/.gradle/gradle.properties`:
```properties
org.gradle.jvmargs=-Xmx2g -XX:MaxMetaspaceSize=512m
```
Also kill daemon before each build:
```bash
pkill -f GradleDaemon
```

## 10. APK >50 MB exceeds Telegram limit
Telegram Bot API file limit: 50 MB.
**Solutions (in order of preference):**
1. Build with `--split-per-abi` — target architecture only (e.g. arm64-v8a = 35 MB)
2. Remove unused model components (Vosk graph/ saves 63 MB)
3. Use `.aab` (App Bundle) for Play Store distribution
