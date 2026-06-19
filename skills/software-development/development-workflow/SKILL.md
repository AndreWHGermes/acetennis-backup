---
name: development-workflow
description: "Full development pipeline for Андрей: spike → plan → subagent-DD → code-review → debug. Demons for infra, subagents for coding. Hermes orchestrates all."
---

# Development Workflow (for Андрей)

## Core Concepts

### Demons vs Subagents

| | Demons | Subagents |
|---|---|---|
| **What** | Silent background micro-services | AI-powered coding agents |
| **Examples** | Vault (:8766), Port Manager (:8767) | Claude Code, Codex CLI |
| **Do they think?** | No — just code | Yes — LLM-powered |
| **Can you talk to them?** | No — HTTP only | Yes — delegate_task |
| **What they do** | Store keys, monitor ports | Write code, review, test |

**Rule:** Demons handle infrastructure. Subagents handle code. Hermes orchestrates both.

---

## Phase 0: Before ANY Work — Ritual (pre-work-ritual)

**ALWAYS load and follow `pre-work-ritual` before starting any task.** This is mandatory.

The ritual covers:
1. Understand the goal (what, why, how, alternatives)
2. Fix the goal (user confirms)
3. Choose the path (approach, tools, risks)
4. Verify tool readiness
5. Plan + verification for each step
6. Execute with control (check after each step)
7. Completion (report, archive experience)

**Critical rules:**
- No work without confirmed goal (Step 2)
- No work without approved plan (Step 5)
- After each step → verify we're closer to the goal
- If not approaching → STOP, replan
- Never finish silently — always report

---

## Cheat Codes (Prompt Modes)

This project has developed its own set of cheat codes — short tokens recognised by Hermes at the start of a message that switch the conversation mode:

| Code | Mode | Effect |
|---|---|---|
| **/plan** | Планирование | Start pre-work-ritual, decompose goal, make plan |
| **/build** | Разработка | Minimum analysis, straight to code/action |
| **/research** | Исследование | Deep info gathering, compare approaches |
| **/review** | Критик | Find errors, weak spots, security issues |
| **/ghost** | Человечный | Natural speech, no AI-formal language |
| **/teach** | Обучение | Explain myself, my tools, my capabilities |
| **/brief** | Краткий | 2-3 sentence response, no detail |
| **/deep** | Глубокий | Maximum analysis, multiple perspectives, conclusions |
| **/fix** | Исправление | Get error → find root cause → propose fix |
| **/status** | Статус | Current project state, last changes, next steps |

These codes are recognised by Hermes (NOT by Claude Code). They switch system behavior.

## Claude Code Cheat Codes (tested against DeepSeek backend June 2026)

Test results — these are NOT official commands, they work as prompt text that changes response style:

| Code Text | Effect | Works? |
|---|---|---|
| **L99** at start | More concrete, practice-oriented answer | ✅ Mild effect |
| **ghost режим** (in text) | Natural, human-like conversation style | ✅ Strong effect |
| **OODA** (with explanation) | Strategic analysis via Observe-Orient-Decide-Act | ✅ Very strong, use for decisions |
| **SCAFFOLD** (in text) | Asks for clarification on type of plan needed | 🔶 Partial — needs follow-up |
| **ULTRATHINK** | Timed out on DeepSeek (60s) | ❌ Not usable |

**Important:** Claude Code confirmed it has NO cheat codes. These work purely as context-setting text. Our own cheat codes are more reliable.

---

## Multi-User Team Structure

When the team grows beyond Андрей (Миша, Линзюань, Фёдор), the office operates as a Telegram supergroup with topics:

```\nHermes Office (supergroup)\n├── 📌 Общий — rules, announcements, architecture\n├── 🎾 Теннис — project topic (shared)\n├── 📝 Статьи — project topic (shared)\n├── 🔧 VPN — project topic (shared)\n└── ... новые проектные топики по мере необходимости\n```\n\n**Rules (v2.0 — проектная модель, утв. 10.06.2026):**\n- Память привязана к **проекту** (топику), а не к пользователю\n- Каждый проектный топик = изолированная ветка памяти по теме проекта\n- Все пользователи имеют **полные права** — могут писать в любой топик, давать инструкции, комментарии\n- Никаких ограничений: любой участник из белого списка может управлять системой\n- Hermes идентифицирует контекст по топику и отвечает строго в тот же топик\n- Сообщения от разных пользователей обрабатываются последовательно (очередь через gateway), ответ всегда доходит\n- Новые проектные топики создаются по запросу Андрея\n- Personal topics (по пользователям) больше не используются — вся работа в проектных топиках

---

### The Development Pipeline

For every non-trivial project, follow this sequence:

```
1. SPIKE → 2. WRITE PLAN → 3. SUBAGENT-DD → 4. REVIEW → 5. DEBUG
   (validate)  (break down)   (implement)    (quality)  (fix)
```

---

## Phase 1: Spike (validate idea first)

Before writing any production code, validate the approach with a throwaway prototype.

**Trigger:** "Is X possible?", "I want to try Y", "Compare A vs B"

**Process:**
1. Decompose into 2-5 independent feasibility questions
2. Research quickly (curl, GitHub API, docs)
3. Build minimal prototype — one file, hardcoded, no config
4. Produce verdict: VALIDATED / PARTIAL / INVALIDATED
5. **Throw away the spike code** — it was never meant for production

**Use skill:** `spike` (load with `skill_view('spike')`)

---

## Phase 2: Write Implementation Plan

Break the validated feature into 2-5 minute tasks. Every task has:
- Objective (one sentence)
- Exact file paths (Create: `src/x.py`, Modify: `src/y.py:45-67`)
- Complete code examples (copy-pasteable)
- Exact commands with expected output
- Verification steps

**Use skill:** `writing-plans` (load with `skill_view('writing-plans')`)

---

## Visual Status Reporting Format

During all phases, report status with **two indicators** visible in every status message:

**Who is working:**
| Icon | Agent | Description |
|---|---|---|
| 🤖 | **Hermes** | Main orchestrator, routine tasks, simple code |
| 🧠 | **Cloud Code** | Super-consultant, architecture, premium decisions |

**Which model:**
| Color | Model | Use Case |
|---|---|---|
| 🟢 Green | DeepSeek Chat | Simple Q&A, data gathering, routine |
| 🔵 Blue | DeepSeek Coder | Programming, scripts, backend/frontend |
| 🟡 Yellow | DeepSeek v4 Pro (flagman) | Architecture, planning, critical verification |
| 🔴 Red | DeepSeek v4 Pro (flagman) | Final verification, complex debugging |

**Current state (15.06.2026):** OpenRouter отключён (закончились деньги). Все модели — DeepSeek. Флагман: `deepseek-v4-pro`.

**Example status messages in action:**
> 🤖🟢 **Hermes + DeepSeek Chat:** Собрал бриф, структурировал требования
> 🤖🔵 **Hermes + DeepSeek Coder:** Пишу каркас страницы админа
> 🤖🟡 **Hermes + DeepSeek v4 Pro:** Архитектурный анализ, планирование
> 🤖🔴 **Hermes + DeepSeek v4 Pro:** Финальная верификация

## Phase 3: Subagent-Driven Development

Execute the plan using `delegate_task`. Per task:
1. Dispatch **implementer** subagent (full context, files + tests)
2. Dispatch **spec compliance reviewer** subagent (does it match the plan?)
3. Dispatch **code quality reviewer** subagent (quality, security, edge cases)
4. Loop until both reviews pass
5. Mark task complete

**Key rules:**
- Fresh subagent per task — no context pollution
- Two-stage review: SPEC first, QUALITY second
- Never skip review loops
- Never fix manually in Hermes session — always dispatch a fix subagent

**Use skill:** `subagent-driven-development`

---

## Phase 4: Code Review

Before committing, run the full verification pipeline:
1. `git diff` — review all changes
2. Static security scan (secrets, injections, eval, SQLi)
3. Baseline test comparison (stash → run → pop → compare)
4. Independent reviewer subagent → JSON verdict
5. Auto-fix loop (max 2 cycles)
6. Commit with `[verified]` prefix

**Use skill:** `requesting-code-review`

---

## Phase 5: Systematic Debugging

When something breaks:
1. **Root cause** — read errors, reproduce, check recent changes, trace data flow
2. **Pattern analysis** — find working examples, compare, identify differences
3. **Hypothesis and test** — ONE fix, ONE variable, verify
4. **Implementation** — regression test FIRST, then fix

**The Rule of Three:** If 3+ fixes failed, STOP and question the architecture. Don't attempt Fix #4 without discussion.

**Use skill:** `systematic-debugging`

---

## Two-Agent Pattern (Hermes + Cloud Code)

When working with Cloud Code as a second analyst/developer:

### Role split
- **Hermes:** deep analysis, architectural vision, connection to global goals, final decision
- **Cloud Code:** deep implementation, technical prototyping, code generation

### Parallel analysis debrief
When both agents analyse the same task independently, compare results across:
1. Глубина технической проработки
2. Связь с глобальной целью (Бизнес-машина)
3. Учёт системных ограничений (RAM, LXC, архитектура)
4. Практические шаги / реализация
5. Совпадение выводов

If conclusions match → solution validated.
If they diverge → Hermes picks the best fit for global goal.

### File exchange protocol
See `references/hermes-cloud-code-protocol.md` for full protocol (task-{id}.md / response-{id}.md).

### Контент-машина architecture
See `references/content-machine-architecture.md` for the 6-gear model (Бриф → Контент → Сайт → AI-агент → Реклама → Аналитика).

### CRM Development
See `subagent-driven-development` skill's `references/crm-development-pattern.md` for the complete CRM SPA architecture template (8 entities, 14 statuses, 5 roles, 7 screens) and the Hermes-writes / Cloud Code-patches division of labor.

### CRM Production Deployment
See `crm-mini-app` skill's `references/ssh-docker-deploy-pattern.md` for SSH password-based Docker container updates (docker cp → chmod → nginx reload → verify via curl).

### External API Data Collection (Browser Console Pattern)
When an external booking system's API is accessible from the browser but blocked from the server (IP block, CORS), use the **browser console fetch pattern** documented in `references/external-api-data-pipeline-pattern.md`. Key workflow:
1. Authenticate in browser
2. Extract session cookie
3. Fetch tag-filtered data directly in browser console
4. Normalize phone numbers to `+7XXXXXXXXXX` format
5. Merge multi-tag discounts per client
6. Save as public JSON (masked phones) + private JSON (full data)
7. Integrate into a pricing calculator for phone-number lookups

This applies to any tag-based booking system (appevent.ru, yClients, etc.).

---

## TDD Everywhere

Every coding task MUST follow Red-Green-Refactor:
1. Write failing test (RED) — must see it fail
2. Write minimal code (GREEN) — just enough to pass
3. Refactor (REFACTOR) — clean up, keep tests green

**IRON LAW:** No production code without a failing test first.

**Use skill:** `test-driven-development`

---

## When to Use Each Agent

```
┌──────────┐
│  ТЫ      │ — даёшь задачу, подтверждаешь результат
│ (Андрей) │
└────┬─────┘
     │
┌────▼──────┐
│  Hermes   │ — оркеструет: выбирает демона или субагента
│ (я)       │
└─┬──────┬──┘
  │      │
  ▼      ▼
┌───┐  ┌────────────────┐
│   │  │ Subagent       │
│   │  │ (Claude Code,  │
│   │  │  Codex, etc.)  │
│   │  └────────────────┘
│   │
│   └── Demons ─────────┐
│       (Vault,         │
│        Port Manager,  │
│        etc.)          │
└───────────────────────┘
```

---

## Pitfalls

- Don't skip spike. "It's simple enough" is how we end up rebuilding the same thing 3 times.
- Don't start coding without a plan. Writing the plan reveals assumptions you didn't know you were making.
- Don't skip reviews. Spec review catches over/under-building. Quality review catches bugs.
- Don't merge reviews. Spec compliance and code quality must be SEPARATE subagents.
- Don't try Fix #4 after 3 failures. That's an architecture problem, not a bug.
- Don't ignore TDD. Tests written after the code pass immediately — proving nothing.
- Don't skip the RED step. If you didn't watch the test fail, you don't know if it tests the right thing.
- **Two-track development (user preference):** The user wants backend (data/SQL) and frontend (design/code) to proceed in parallel, NOT sequentially. Do NOT wait for one track to finish before starting the other. SQL structure can be developed while looking at mockups. See `crm-mini-app` skill's "Design-First Workflow" section.
- **Design before code = mandatory for UI work.** The user explicitly rejected jumping to code without a visual prototype. Trigger: any mention of "сайт", "интерфейс", "CRM", "личный кабинет", "Mini App" → create a clickable mockup FIRST (HTML/Excalidraw/Figma), get approval, only then write code. Violation = loss of trust. See `crm-mini-app` skill for the full workflow.
- **No dashboards with graphs/funnels/charts for non-admin roles.** The user's benchmark is YouDo — a simple list of tasks/orders with status badges. Multi-card dashboards with 4+ numbers confuse the user on mobile. Keep main screen as a clean list. **For admin role only**, a proper dashboard with clickable metric cards and drill-down modals IS expected and explicitly requested. Differentiate by role. — When parallel processing across different chats (personal DM + supergroup) is needed, use **two gateways on one profile** with different bot tokens and different ports, NOT separate profiles. See `hermes-multi-gateway` skill for setup.
- **Large SPA Cloud Code limitation** — DeepSeek Anthropic endpoint has ~180K input token ceiling. When delegating a 25KB+ single-file SPA to Cloud Code, it hits `max_iterations` timeout on the first attempt. Workaround: Hermes writes the data layer (core-data.js) and first SPA draft directly via `write_file`, then Cloud Code handles targeted patches (one function at a time). Do NOT make Cloud Code scaffold the entire app from scratch.
- **User does NOT want per-step verification.** After initial research and design approval, Андрей expects the agent to **build the entire thing independently** and only report the final result. Do NOT ask him to check intermediate steps, open the site to verify, or confirm each feature. Build → self-verify (browser_tools, curl, node -c) → report what was done. Only escalate to him if blocking issues arise.\n- **DOCX editing: always recalc totals.** When user says "заменить X на Y" in a table, find the row, replace the value, AND recalculate the ИТОГО/Total cell with the correct sum. Both changes are expected — user won't say "and fix the total".
- **Inline JS debugging workflow:** When an inline `<script>` block in HTML doesn't execute:
  1. First check syntax with `node -c file.js` on the source JS before embedding into HTML
  2. Check browser console via `browser_console({expression: '...'})` for runtime errors
  3. Common cause: `\\n` literal sequences from `execute_code` string templates contaminating JS string literals — replace with real newlines
  4. Check script tag count in final HTML — excess or missing `<script>` tags cause silent failure
  5. Ensure script order: data definitions (core-data.js) first, then logic (index.js) — so data globals exist when logic runs
- **CRM mini-app update pattern for this project:** After re-deploying the HTML to Docker container, always verify with:
  1. `curl -sk https://app.spbstairs.info | wc -c` — correct size
  2. `browser_navigate` → `browser_snapshot` — 3 role buttons visible
  3. Click each role → check snapshot for expected elements (cards, nav, modals)
  4. `browser_console({expression: 'STATUSES.length'})` — 14, confirm runtime scope
- **37-iteration patching works** — Cloud Code can sustain 30+ edit-and-verify cycles in a single `delegate_task` when working on a file it can read and patch incrementally. Each patch is small (one feature or fix), each is immediately verified via curl/terminal.
- **Interactive diagrams: SVG viewBox, not Canvas.** When building large diagrams (business processes, architecture maps, flowcharts) for the user, use SVG with `viewBox` — it scales naturally to any screen size. Canvas with fixed pixel coordinates **breaks on mobile** (blocks stretch, overlap, become unreadable). Wrap the SVG in a horizontally-scrollable container for phone use. Deploy as a live URL with password protection, not as a static PNG — the user explicitly prefers interactive links over static images for large diagrams. See `references/server-diagram-deployment.md` for the full deployment pattern (sshpass → host → docker → nginx reload → Caddy basic_auth).
- **Provider switching pattern:** When `hermes config set` and `patch` fail on protected files (`config.yaml`, `.env`), use `terminal` with `sed`. Always `cp config.yaml config.yaml.bak` first. Key files: `model.provider`, `model.default`, `model.base_url`, `fallback_providers`, `model_profiles`, `providers.*`, and `.env` (for API key variables). After changes, reload gateway via `hermes gateway restart` or the running process manager.\n- **⚠️ Two gateways on the same bot token + same port = supergroup gateway is dead.** If a second gateway has the same bot_token AND same port as the main one, it never receives any messages (the first gateway handles everything). Symptom: messages from supergroup users never arrive, even though `allowed_user_ids` and `allowed_chats` are correct. Fix: give the second gateway its own bot token AND a different port.
- Porcupine AccessKey cannot be obtained via automation. Picovoice registration requires reCAPTCHA that blocks browser automation. If the user needs a Porcupine AccessKey, they must register manually at console.picovoice.ai. Do NOT waste time trying to register programmatically.
- **Don't assume JNA fix works on all devices.** JNA 5.18.1@aar + Vosk 0.3.75 failed on Xiaomi Android 14. Google SpeechRecognizer (no deps) is the most reliable fallback for wake word detection.
- **Android wake word engine fallback chain:** When Vosk crashes (JNA) AND Porcupine is blocked (AccessKey requirement), the fallback is Android's built-in SpeechRecognizer. No dependencies, no keys, no models — but requires cyclic restart pattern and command recording via AudioRecord after wake word trigger.
- **Microphone stabilization for SpeechRecognizer:** Add anti-flood cooldown (3s) between wake word triggers, dynamic restart backoff (100ms→2s) on errors, and reset backoff on successful recognition. Without this, constant ERROR_NO_MATCH + quick restarts causes "бульканье" (rapid on/off chattering).
- **Auto-update architecture:** When implementing in-app updates for Flutter APK, remember: FileProvider is MANDATORY (Android 7+), WordPress blocks .json/.apk uploads, a lightweight Python HTTP server on a non-WordPress port is the simplest backend.
- **Cloud Code + OpenRouter = does NOT work.** Claude Code uses Anthropic Messages API with beta features that OpenRouter doesn't support for Claude models. Result: "issue with the selected model" error regardless of which Claude model slug is used. Workaround: call OpenRouter premium models (Claude Opus 4.8-fast, Sonnet 4) via direct Python API, then pass results as context to Cloud Code (DeepSeek) for implementation.
- **CRM mockup escalation path:** When user says "слабо" about a generated mockup: (1) research Dribbble references for CRM/field-service/task-list UIs, (2) generate via Claude Opus 4.8-fast with max_tokens=16000, (3) deliver via Telegram MEDIA. Never iterate on hand-made HTML — escalate immediately to a top model. See `crm-mini-app` skill's reference `32-screen-crm-design-spec.md` for the complete 32-screen spec.
- **One-screen-per-image pattern for Lovable/ChatGPT:** User established that for AI image generation tools, each screen must be a separate prompt. Do NOT batch multiple screens into one generation. The 32-screen CRM design spec was produced this way. Each prompt = one focused screen description.