# Iterative Build Methodology with Checklists

This user's build methodology (transcribed from Claude Code instructions):

## Core Principle — Verified micro-steps

Do NOT write entire files at once. Move in small verifiable steps:
1. Write code
2. Verify compilation (`flutter analyze` or `gradlew`)
3. Fix errors before next step
4. Commit the step
5. Next step

## System prompt rules for Hermes

1. NEVER write a whole file if it's > 100 lines — show structure, implement in parts
2. AFTER EACH CHANGE: `flutter analyze` (or `kotlinc` for .kt files)
3. If errors → fix BEFORE next step
4. Log: "✅ Step N complete, 0 errors"
5. Maintain context via `/opt/data/hermes/BUILD_STATE.md` — read at session start, update after each step
6. If something fails to compile after 2 attempts → STOP, describe problem, ask the user
7. Don't invent — use libraries from pubspec.yaml. Don't add deps without permission

## BUILD_STATE.md format

Create `/opt/data/hermes/BUILD_STATE.md` and keep it updated:

```markdown
# Project Name — Build State

## Current Status
- Stage: N / M
- Last step: [what was done]
- Next step: [what's next]

## Done ✅
- [x] done steps

## In Progress 🔄
- [ ] current step

## Remaining ⏳
- [ ] future steps

## Known Issues
- none

## Last Compiler Errors
- none
```

## 6-stage implementation order (voice app)

1. **Foundation** — pubspec.yaml + build.gradle.kts deps + `flutter pub get` → `flutter analyze` = 0 errors
2. **Models & Services** — pure Dart models (TelegramTarget) + SettingsService → `flutter analyze` = 0 errors
3. **Settings UI** — SettingsScreen + integrate into HomeScreen → `flutter run` (opens screen)
4. **Native Android** — Vosk model download + MainActivity.kt → `gradlew assembleDebug` = 0 errors
5. **Server Proxy** (if needed) — Python proxy → `curl health check`
6. **Integration** — Wire everything together → `flutter build apk`
