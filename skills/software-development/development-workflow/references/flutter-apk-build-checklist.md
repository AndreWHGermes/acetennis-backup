# Flutter APK Build Checklist (Hermes Voice App)

## Pre-Build

- [ ] `pkill -f GradleDaemon` — kill stale daemon to free RAM
- [ ] Check `export GRADLE_OPTS="-Xmx2g -Dorg.gradle.daemon=false"` — without this, daemon OOMs on 3.8GB server
- [ ] Verify `android/gradle.properties` has `org.gradle.jvmargs=-Xmx2g`
- [ ] Check `compileSdk` = 35, `minSdk` = 23 (or whatever target)
- [ ] Bump version:
  - `pubspec.yaml`: `version: X.Y.Z+N`
  - `lib/config.dart`: `appVersion = 'X.Y.Z'`
  - `android/app/build.gradle.kts`: `versionCode = N`, `versionName = "X.Y.Z"`

## Build

```bash
cd /opt/data/hermes_voice_app
export PATH="/opt/data/flutter/bin:$PATH"
export ANDROID_HOME=/opt/data/android-sdk
export GRADLE_OPTS="-Xmx2g -Dorg.gradle.daemon=false"
flutter build apk --release
```

- Output: `build/app/outputs/flutter-apk/app-release.apk` (~22 MB)
- Typical build time: 5-8 minutes (Gradle cold start ~3 min, compilation ~3 min)
- If timeout: use `background=true` with `notify_on_complete=true`

## Post-Build

- [ ] `ls -lh app-release.apk` — confirm size
- [ ] Send via Telegram: `send_message(message: "MEDIA:/path/to/app-release.apk")`
- [ ] User downloads directly from Telegram (not via WordPress — simpler)

## Auto-Update Flow (after first install)

1. Upload new APK + update JSON manifest
2. User opens app → sees "Доступно обновление" dialog
3. User taps "Установить" → app downloads APK → system installer opens
4. No Telegram delivery needed for subsequent updates

## WordPress Upload (fallback, only when APK >50 MB)

1. Package APK as ZIP: `python3 -c "import zipfile; z=zipfile.ZipFile('app.zip','w',zipfile.ZIP_DEFLATED); z.write('app-release.apk','HermesVoice.apk')"`
2. Upload via XML-RPC:
```python
proxy = ServerProxy("http://gptconnect.tw1.ru/xmlrpc.php")
data = {'name': 'HermesVoice-vX.Y.Z.zip', 'type': 'application/zip',
        'bits': base64.b64encode(open('app.zip','rb').read()).decode(), 'overwrite': True}
result = proxy.wp.uploadFile(1, "admin", WP_PASS, data)
```

## Gradle OOM on Low-RAM Servers

**This server (4GB RAM) reliably OOM-kills Gradle during Flutter builds.** Attempted mitigations:

| Attempt | Settings | Result |
|---------|----------|--------|
| Default (Xmx2g) | `org.gradle.jvmargs=-Xmx2g` | ❌ Daemon killed |
| Xmx1024 | `-Xmx1024m -XX:MaxMetaspaceSize=256m` | ❌ Metaspace OOM |
| Xmx768 + SerialGC | `-Xmx768m -XX:+UseSerialGC`, daemon=false, only arm64 | ❌ Daemon killed (8m 32s) |

**Root cause:** Kotlin + AGP + Java 21 need ~2-3GB minimum. 4GB server with other services leaves ~1.8GB free — insufficient.

**Definitive solution: GitHub Actions CI/CD** (see `references/github-actions-flutter-build.md`):
- GitHub runner: 2-core, **7GB RAM**, 14GB SSD — plenty for Flutter
- Free tier: 2000 min/month (~200 builds)
- Workflow: push tag → auto-build APK → upload artifact

### Emergency manual delivery (when CI isn't set up)

Send the LAST WORKING APK via Telegram MEDIA (not built on this server — use a cached/previously-built APK). Do NOT attempt multiple Gradle builds on this server — each attempt wastes ~8 minutes and consumes swap.
