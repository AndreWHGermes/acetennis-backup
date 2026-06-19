# Hermes TZ → Claude Code Collaboration Pattern

When Hermes (server agent) needs complex coding work, use this delegation pattern with Claude Code on the user's Windows PC.

## When to Use

- Task requires **native Android code** (Kotlin/Java, MethodChannel)
- **Multiple files** need coordinated changes (>3 files)
- Complex logic: audio recording, state machines, platform channels
- Claude Code's stronger coding ability justifies the extra round-trip

## The Pattern

```
Hermes (server)              User                    Claude Code (PC)
      │                       │                            │
      │  1. Write TZ spec     │                            │
      │─── HERMES_APP_TZ.md ──┤                            │
      │   (full architecture, │                            │
      │    current code,      │                            │
      │    problems, TZ)      │                            │
      │                       │  2. Send file to PC       │
      │                       │─── via Telegram MEDIA ────▶│
      │                       │                            │
      │                       │  3. Feed to Claude Code   │
      │                       │─── claude_deepseek.cmd ──▶│
      │                       │                            │
      │                       │  4. Claude works          │
      │                       │   (reads, codes, writes)  │
      │                       │                            │
      │                       │  5. Returns result         │
      │                       │◄─── V2_FULL.md ───────────│
      │                       │                            │
      │  6. Apply fixes       │                            │
      │  (patch files, fix    │                            │
      │   compile errors,     │                            │
      │   build APK)          │                            │
```

## TZ Spec Structure (`HERMES_VOICE_APP_TZ.md`)

The spec should be comprehensive but structured. Sections:

1. **Goal** — what the app/system does
2. **Architecture** — bot relationships, data flow diagram
3. **Current code** — all source files with line counts
4. **Problems** — what doesn't work (with CRITICAL/MEDIUM/LOW labels)
5. **What works** — ✅ items (so Claude doesn't re-break them)
6. **What to add** — tasks with P1/P2/P3 priorities
7. **Server/Hermes side** — what the server does (TTS, STT, dual poll)
8. **Environment** — Flutter SDK path, Android SDK, Gradle settings
9. **Version history** — builds and their changes
10. **What Claude Code should do** — specific asks

## Claude Code's Output Format (`HERMES_VOICE_APP_V2_FULL.md`)

Claude Code returns a **complete file dump** — every source file with full content, structured with clear boundaries:

```
═══════════════════════════════════════════════════
HERMES VOICE APP v2.0 — ПОЛНЫЙ КОД ПРОЕКТА
═══════════════════════════════════════════════════
...

═══════════════════════════════════════════════════
ФАЙЛ 1: pubspec.yaml
═══════════════════════════════════════════════════

content...

═══════════════════════════════════════════════════
ФАЙЛ 2: lib/config.dart
═══════════════════════════════════════════════════
...
```

## Hermes Applies Phase

After receiving the full code dump, Hermes must:

1. **Read each file** — compare with current code
2. **Check package names** — Claude Code may assume wrong `package` (e.g. `com.hermes.voice` vs actual `com.hermes.hermes_voice_app`)
3. **Fix compilation errors** — Claude Code may use:
   - Non-existent Flutter constants (e.g. `Colors.white20`)
   - Typo'd widget names (e.g. `AnimatedBuilder` instead of `AnimatedBuilder`)
   - Wrong `MultipartFile` API for the installed http version
4. **Add missing dependencies** — kotlinx-coroutines, minSdk bump, etc.
5. **Generate assets** — sound files (beep_start, beep_end)
6. **Build and test compilation**
7. **Deliver APK** via Telegram

## Known Claude Code Flutter Mistakes

These are compile errors Claude Code typically introduces:

| Error | Fix |
|-------|-----|
| `Colors.white20` | `Colors.white.withOpacity(0.2)` |
| `AnimatedBuilder` | `AnimatedBuilder` |
| `package com.hermes.voice` | `package com.hermes.hermes_voice_app` |
| `..headers['Content-Type']` on MultipartFile | `headers: {HttpHeaders.contentTypeHeader: mime}` in constructor |
| Missing kotlinx-coroutines | Add to build.gradle.kts dependencies |
| minSdk unchanged (stays 21) | Bump to 24 for AudioRecord |
