# GPT Architectural Review — Hermes Voice App (June 2026)

Full text of the GPT-4o critique from session 06.06.2026. The user asked GPT to review the entire project after Claude Code's v2.0 rewrite.

## Rating: 7/10 (MVP, not production)

## What Was Done Well

1. **Isolate for Telegram polling** — correct architectural decision. UI never blocks.
2. **MethodChannel instead of `record` package** — AudioRecord is more stable on Linux CI/CD.
3. **sendVoice → sendDocument fallback** — reduces lost commands on API errors.
4. **Pre-trigger buffer** — `preTriggerBuffer` captures audio before trigger word. Same approach as Alexa/Google Assistant.

## Critical Problem 1: Wake Word NOT Working

The biggest architectural problem. `Mode.LISTENING` never transitions to `Mode.RECORDING` automatically. The comment in code says it all:

```kotlin
// Для MVP: переход в запись происходит ТОЛЬКО через PTT
```

Currently the app is a **Push-To-Talk Telegram client**, not a voice assistant. Full wake word requires Vosk.

## Critical Problem 2: Token in APK

```dart
static const String botToken = '8887199277:...';
```

Anyone can:
```bash
apktool d app.apk
grep -r "8887" app/
```

And grab the token in 30 seconds. Then they can read all messages, send commands, delete webhook, block the bot.

**Fix:** Backend proxy. App → API → Telegram. Token never ships in APK.

## Critical Problem 3: file Leak

`AudioService` creates `voice_*.ogg` on every play. `MainActivity` creates `cmd_*.wav` on every recording. Neither gets deleted. After a week of use, `/tmp` fills up.

**Fix:** `await File(filePath).delete()` after successful send. Cleanup CRON.

## Bug: `forcedRecording.not()` Logic Error

```kotlin
if (silenceDuration >= silenceTimeoutMs || forcedRecording.not())
```

When PTT is not used, `forcedRecording = false`, so `forcedRecording.not()` is `true`, and the condition triggers immediately on first silence check — recording terminates almost instantly.

Currently hidden because wake word doesn't work, so recording never starts. After adding real wake word, this will cause immediate recording abortion.

## Bug: No Spike Protection

Multiple rapid presses on "Включить" starts overlapping async sequences — multiple Isolates, multiple microphone streams.

**Fix:** `bool _isStarting = false` guard flag.

## Bug: No Network Recovery

Polling errors during WiFi loss have no:
- Exponential backoff (stuck at fixed 5s)
- Internet connectivity check before polling
- Auto-reconnect after long offline

**Fix:** 5s → 10s → 20s → 40s → 60s exponential backoff.

## Memory Issue: Recording Stores in RAM

```kotlin
val commandBuffer = mutableListOf<ShortArray>()
```

Entire recording stored in memory as Java objects. For 30-60 second recordings this creates many allocations.

**Fix:** Write directly to `FileOutputStream` during recording (real dictaphone pattern).

## Architecture Recommendation: State Machine

Replace flat controller structure with:

```
UI
 │
 HermesController
 │
 ├── RecorderService
 ├── WakeWordService
 ├── TelegramService
 ├── AudioService
 └── StateManager
```

Currently logic is spread across `HomeScreen`, `RecorderService`, `TelegramService`, and `MainActivity`. UI knows too much about internals.

## Priority Order for Fixes

**Critical:**
1. Remove token from APK
2. Implement real wake word
3. Fix `forcedRecording.not()`
4. Delete temp files after use

**Desirable:**
5. Switch to webhook instead of getUpdates
6. Add exponential backoff
7. Write audio directly to file during recording
8. State machine for modes

**Optimization:**
9. Vosk or Porcupine for offline wake word
10. Command queue + playback queue
