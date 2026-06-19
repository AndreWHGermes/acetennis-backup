# Wake Word Engine Evolution — Hermes Voice App

Full history of wake word engine decisions during Session 2026-06-07.

## Decision Tree

```
Vosk (original, JNA-based)
  └─ ❌ Crashed on Xiaomi Android 14: UnsatisfiedLinkError (JNA peer field ID)
  └─ Fix: Vosk 0.3.47→0.3.75 + JNA 5.13.0→5.18.1@aar
    └─ flutter analyze ✅, but real device ❌ same crash
    └─ Conclusion: JNA fundamentally broken on this device's ART

Porcupine (replacement, no JNA)
  └─ Build.gradle: ai.picovoice:porcupine-android:3.0.2
  └─ Code: Porcupine.create(keywords=setOf(Keywords.JARVIS))
  └─ flutter analyze ✅, APK 23 MB
  └─ ❌ AccessKey required: initialization crashes with "Failed to parse AccessKey"
  └─ Picovoice registration blocked by reCAPTCHA in browser automation

Google SpeechRecognizer (final, built-in Android)
  └─ No dependencies, no keys, no models
  └─ android.speech.SpeechRecognizer — part of Android SDK
  └─ Cyclic restart pattern (SpeechRecognizer stops after each result)
  └─ ✅ Works on real device — wake word "Гермес" detected
  └─ ❌ ERROR_NO_MATCH (11) on background noise — normal, just restart
  └─ APK 21 MB (smallest yet)
```

## Key Lessons

1. **JNA on Android 14+ is unreliable for voice apps** — `peer field ID` bug persists across JNA 5.16+ versions on certain devices. No guaranteed fix.
2. **Porcupine AccessKey is a hard blocker** — cannot be obtained programmatically (reCAPTCHA blocks browser automation). User must register manually.
3. **Google SpeechRecognizer is the ultimate fallback** — works on all Android devices, no setup, but requires cyclic restart pattern and doesn't actually "wake" — it continuously transcribes and you filter for the wake word.
4. **SpeechRecognizer + AudioRecord dual engine** — SpeechRecognizer for wake word detection, AudioRecord for command recording after trigger. This is the pattern that finally works.

## Real Device Test Log (v6.0.0 - Porcupine on Xiaomi)

```
[PORCUPINE] Porcupine не загружен: Initialization failed:
  [0] Picovoice Error (code 0000006F)
  [1] Failed to parse AccessKey YOUR_PICOVOICE_ACCESS_KEY
```

## Real Device Test Log (v6.1.0 - SpeechRecognizer on Xiaomi)

```
[TG] Telegram: токен = 46 символов
[NAT] 📝 Распознано: "гермес как слышно пришли тест"
[NAT] 🎯 Wake word 'Гермес' обнаружен!
[SPEECH] 🔴 Записываю команду...
[NAT] ⚠️ SpeechRecognizer: Неизвестная ошибка (11)
```

The ERROR_NO_MATCH (11) fires because SpeechRecognizer shuts down after detecting the wake word. The command recording via AudioRecord then runs, but the cyclic restart needs a small delay (`Handler.postDelayed` at 100ms) to avoid IllegalStateException.
