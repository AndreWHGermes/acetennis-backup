# Andrey's Workflow Reference

## Andrey's Business Model: Partner Platform (not CRM)

**CRITICAL — this shapes ALL task design:**

Andrey is NOT a boss hiring employees. He is a **platform owner** building a **partner marketplace**. Every "user" in the system is a self-employed partner (ИП/самозанятый). Key constraints:

1. **Partners do NOT know each other** — manager, surveyor, manufacturer are isolated from each other
2. **Each partner sees only their slice** — their tasks, their clients (filtered by role), their commission percentage
3. **Manufacturer sees client contacts ONLY after contract signed**
4. **Finance visibility:** each partner sees ONLY their own commission, NOT total deal amount or other partners' cuts
5. **The "trade" mechanism** (future feature): manufacturer receives anonymous spec (no client name/price/contacts), quotes their price → system keeps the margin
6. **When designing any screen/feature**, ask: "Does this leak information one partner shouldn't see about another partner?"

### Implementation rules for the UI
- Admin's "Finances" page shows breakdown by ALL participants (only admin sees this)
- Manufacturer sees client name, phone, address ONLY from status 'contract' onwards
- In deal finance tab: non-admin users see a "Ваша доля (X%)" block showing ONLY their cut, not the full commission breakdown
- Profile page for each role shows: their clients, their earnings, their expected payments — NOTHING about other partners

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

## Iterative Block-by-Block Workflow (Andrey's Preferred Pattern)

Instead of dispatching a single large task to a subagent and waiting for everything, use this **iterative cycle**:

```
1. Hermes formulates ONE small block of work
2. Dispatches to Cloud Code (or other coder subagent)
3. Cloud Code writes/runs code for that block
4. Hermes verifies the result
5. Shows Andrey the result
6. Andrey gives feedback
7. Hermes incorporates feedback into the NEXT block's spec
8. Repeat
```

**Rules:**
- Each block = one functional feature (no more than that)
- Blocks are designed so they logically connect — each builds on the previous
- Cloud Code NEVER writes the entire file at once — builds incrementally
- Hermes manages the file on the server, Cloud Code only provides code snippets or edits
- After ALL blocks are done, Hermes integrates everything into the final artifact

**Why this pattern:**
- Andrey wants to see progress at each step, not wait for a massive deliverable
- Smaller blocks mean faster feedback loops
- Mistakes are caught early, before they compound
- Andrey can redirect at any point without losing all work

## Hermes-Takes-Over Pattern (when subagent fails on a large deliverable)

Cloud Code (especially via DeepSeek Anthropic endpoint with 120K input token budget) hits max_iterations on large monolithic outputs (800+ line HTML/CSS/JS multi-screen apps). When this happens:

1. **Don't keep retrying** — the subagent's context budget is exhausted by large file generation
2. **Hermes writes the heavy part directly** — use `write_file` for large JS data files, HTML structure, CSS. These are mechanical and don't need LLM reasoning
3. **Cloud Code handles focused edits** — drag-and-drop logic, modal interactions, bug fixes, small feature additions. These fit in its context window
4. **The pattern**: Hermes writes 80% of the code, Cloud Code patches the remaining 20% with targeted patch() calls

**Signals to switch from "delegate big" to "Hermes writes, Cloud Code patches":**
- Subagent hits max_iterations on a file > 30KB
- Subagent spends 5+ tool calls reading without producing output
- Task is a large unified artifact (HTML page, multi-screen SPA) rather than a modular piece

**Keep Cloud Code for:** focused logic patches, research, code reviews, small feature additions
**Keep for Hermes:** data layer creation, large HTML/CSS structure, test data, state management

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
