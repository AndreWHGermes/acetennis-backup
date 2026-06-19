# Android Crash Diagnosis (Xiaomi/MIUI + Vosk)

## Symptoms

- App STARTS (notification visible, Flutter UI loads)
- App CRASHES shortly after activation (no logs visible to user)
- Xiaomi shows: "В приложении произошел сбой" / "App has crashed"
- No Java/Kotlin exception in logs (crash is native/SIGSEGV)

## Most Likely Causes (ordered by probability)

### 1. Vosk model not found or corrupted

**Scenario:** User deleted old app install (removing model from filesDir). New APK doesn't bundle model (too big). Vosk `Model()` constructor receives empty/invalid path → native SIGSEGV → app disappears.

**Diagnosis:**
- Check `filesDir/model-ru/` exists: `adb shell ls -la /data/data/com.hermes.voice/files/model-ru/`
- Check model file sizes: `final.mdl` should be ~16 MB, `final.ie` ~9.5 MB
- If directory missing or empty → model not deployed

**Fix:** Implement ModelService that downloads model ZIP at first launch (see SKILL.md).

### 2. Race condition: `audioRecord.read()` vs `audioRecord.release()`

**Scenario:** User presses "Выключить" → `stopAll()` on main thread calls `audioRecord.release()` while coroutine on `Dispatchers.IO` is blocked in `audioRecord.read()`. After release, `read()` throws `IllegalStateException`. No try-catch in `mainLoop()` → unhandled exception in coroutine → crash.

**Hidden danger:** `CoroutineScope(Dispatchers.IO + SupervisorJob())` has NO `CoroutineExceptionHandler`. Unhandled exceptions in child coroutines propagate to `UncaughtExceptionHandler` → app crash.

**Fix:**
```kotlin
// In mainLoop(), wrap read():
try {
    bytesRead = audioRecord?.read(audioBuffer, 0, bufferSize) ?: -1
} catch (e: Exception) {
    if (!stopRequested) {
        sendLog("audioRecord.read() error: ${e.message}")
    }
    delay(10)
    continue
}
```

### 3. `setState()` after widget dispose

**Scenario:** Native event arrives (via MethodChannel) AFTER `HomeScreen.dispose()` has been called. `onStateChanged` callback calls `setState()` → Flutter throws error → crash.

**Fix:** Add `if (!mounted) return;` before EVERY `setState()` in callbacks:
```dart
_recorder.onStateChanged = (state) {
  if (!mounted) return;  // ← CRITICAL
  setState(() => _recState = state);
};
```

### 4. MIUI-specific: Microphone blocked by permission manager

**Scenario:** `RECORD_AUDIO` permission is granted, but MIUI's security center blocks microphone access for apps with "Autostart" disabled or "Battery saver" enabled.

**Symptoms:** `audioRecord.startRecording()` throws `IllegalStateException` despite `checkSelfPermission(RECORD_AUDIO) == PERMISSION_GRANTED`.

**Fix:** 
```kotlin
// Wrap startRecording() in try-catch:
try {
    audioRecord?.startRecording()
} catch (e: Exception) {
    sendToFlutter("onMicError", "MIUI blocked microphone: ${e.message}")
    return@launch
}
```

### 5. MIUI-specific: Foreground service killed

**Scenario:** MIUI aggressively manages foreground services. Even with `FOREGROUND_SERVICE_MICROPHONE` in manifest, MIUI may kill the service after a few seconds.

**Symptoms:** App runs briefly then disappears. Notification may briefly appear.

**Fix:** Guide user to enable "Autostart" in MIUI settings → App permissions → Autostart → enable for Hermes Voice.

## Diagnostic Checklist

Before blaming code, verify these on the user's device:

- [ ] Is `filesDir/model-ru/` present? (`adb shell ls -la /data/data/com.hermes.voice/files/model-ru/`)
- [ ] Is model complete? (`final.mdl` ~16 MB, `final.ie` ~9.5 MB)
- [ ] Does app crash on first launch only? → model download issue
- [ ] Does app crash on every "Включить" press? → race condition
- [ ] Does app crash after being in background? → foreground service killed
- [ ] Is Autostart enabled in MIUI settings?
- [ ] Is battery optimization disabled for the app?
