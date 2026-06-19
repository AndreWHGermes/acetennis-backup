# Andrey's Workflow Reference

## Communication Style
- Russian speaker, uses emoji
- Wants REPORTS not raw subagent dialog
- Values analysis over blind execution
- Prefers concise reports with clear status
- Wants call counts per subagent

## Three-Tier Hierarchy
```
Andrey (Заказчик) → Hermes (Оркестратор) → Subagents (Разработчики)
```
- Andrey does NOT talk to subagents directly
- All communication through Hermes
- Hermes plans, dispatches, reviews, and reports

## Report Format
```
═══════════════════════════════════════
🤖 ОТЧЁТ: Topic
═══════════════════════════════════════

📌 Тема: [one-line summary]
📋 Задача: [what was tasked]
💬 Обсуждено: [key points]
⚡ Решения: [decisions made]
▶️ Статус: [working / waiting / done]

───────── Следующий шаг ─────────────
[what happens next]
═══════════════════════════════════════
```

## Call Count Report
After any subagent work, include a summary block:
```
🔹 [Subagent Name]:
   • Delegations: N
   • API calls: N
   • Duration: X min
   • Прогонов: N
```
"Прогонов" = number of dispatch rounds before passing results.

## Parallel Dispatch Rules
- Independent tech stacks → parallel (Flutter + PHP + HTML)
- Same codebase → sequential with review
- Each subagent gets COMPLETE TZ in context (self-contained)
- Always verify results yourself: run analyze/lint/check

## Voice App Architecture v7.0
Full architecture document is in session memory. Key facts:
- App speaks directly to server (not Telegram API)
- Auth: 4-digit one-time code, user sends /link XXXX in Telegram
- App sends WAV to POST /voice/api/send → server proxies to Telegram → Hermes responds → server returns OGG
- Server: PHP on gptconnect.tw1.ru, SQLite db
- Wake word "Гермес" via Google SpeechRecognizer
- Recording via AudioRecord, PCM→WAV

## Known Problems
1. Flutter APK build on 4GB RAM server → Gradle OOM consistently.
   - Solutions: GitHub Actions (7GB RAM) or build on Windows PC
   - Workaround: pkill -f GradleDaemon, Xmx768m, SerialGC, arm64-only — still fails on Metaspace
2. Telegram API blocked on phone in Russia → must go through server proxy
3. Vosk JNA crashes on Android 14+ → switched to SpeechRecognizer
4. Porcupine blocked by reCAPTCHA → cannot get AccessKey
5. WordPress blocks .apk uploads → .zip workaround or direct MEDIA send

## GitHub Integration
- Andrey's GitHub: AndrewWHGermes
- Token: gh01 (in Vault), scopes=repo,workflow, no expiration
- Repo: Hermes-MCP
- To push: use `https://x-access-token:{token}@github.com/AndrewWHGermes/Hermes-MCP.git`
- Token is masked by Hermes security — use Vault API or env vars to pass

## Stair Bot Status
- Bot: @Stairsmaster_bot (token renewed, working)
- Running as background process, PID tracked
- Mini-app needs nginx:8081 — not installed in container
- Config in /opt/data/stair_bot/
