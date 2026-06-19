# Code Review Workflow: Claude Code as Independent Reviewer

When Flutter code isn't working (especially elusive bugs like polling failures, background services, or audio playback issues), use this workflow:

## The Pattern

1. **Hermes (me) writes the TZ + code** — one comprehensive .md file containing:
   - Full technical specification (architecture, data flow, expected behavior)
   - ALL source files (pubspec.yaml, config, main, screens, services, build.gradle)
   - Known issues (what works, what doesn't)
   - Specific questions for the reviewer

2. **User sends to Claude Code** (or any capable LLM) — asks it to:
   - "Check this code for bugs"
   - "Why does feature X not work?"
   - "Suggest fixes"

3. **Claude Code returns a diagnostic + fixed files** — either as a public artifact link or as one big .md file with all corrected source

4. **Hermes applies the fixes** — copies corrected files into the project, handles build issues (dependency conflicts, SDK versions, Android manifest merger), rebuilds and ships

## Why This Works

- Claude Code sees ALL files at once (cross-file bugs like wrong import, missing parameter, wrong API call)
- Claude Code knows Flutter/Dart API signatures precisely (no "stale knowledge" about method names)
- Claude Code catches subtle bugs: listener leaks, wrong comparison operators, missing lifecycle methods, incorrect Isolate patterns
- Hermes handles the integration: build environment quirks, Android SDK configuration, server-side deployment, user delivery

## When to Use

- App has a bug that survived 2+ fix attempts
- Cross-file issue (e.g., HomeScreen calls a method on TelegramService that doesn't exist)
- Need to add a new feature with third-party packages (dependency selection, version compatibility)
- Architecture decision (Isolate vs compute, foreground service setup, notification channels)
