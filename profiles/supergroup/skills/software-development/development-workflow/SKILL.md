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

```
Hermes Office (supergroup)
├── 📌 Общий — rules, announcements
├── 🧑 Андрей — personal topic
├── 👨 Миша — personal topic
├── 👩 Линзюань — personal topic
├── 👨 Фёдор — personal topic
├── 📱 Project X — project topic (shared)
└── 💡 Идеи — brainstorming topic
```

**Rules:**
- Each user has their own memory profile
- Personal topics: onboarding, learning about the user, personal tasks
- Project topics: all team members + Hermes, shared context
- New features/skills proposed in personal topics → escalate to general topic for team discussion
- Hermes identifies users by Telegram user_id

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
- Don't create multiple Telegram bots for a single app. This user (Андрей) explicitly rejected multi-bot setups after trying them. One bot handles everything: voice, text, notifications. No dual listeners, no bot-forwarding, no bot-per-feature. All in one chat. Clean up voice messages with `deleteMessage` instead of routing to a separate bot.
- Porcupine AccessKey cannot be obtained via automation. Picovoice registration requires reCAPTCHA that blocks browser automation. If the user needs a Porcupine AccessKey, they must register manually at console.picovoice.ai. Do NOT waste time trying to register programmatically.
- **Don't assume JNA fix works on all devices.** JNA 5.18.1@aar + Vosk 0.3.75 failed on Xiaomi Android 14. Google SpeechRecognizer (no deps) is the most reliable fallback for wake word detection.
- **Android wake word engine fallback chain:** When Vosk crashes (JNA) AND Porcupine is blocked (AccessKey requirement), the fallback is Android's built-in SpeechRecognizer. No dependencies, no keys, no models — but requires cyclic restart pattern and command recording via AudioRecord after wake word trigger.
- **Microphone stabilization for SpeechRecognizer:** Add anti-flood cooldown (3s) between wake word triggers, dynamic restart backoff (100ms→2s) on errors, and reset backoff on successful recognition. Without this, constant ERROR_NO_MATCH + quick restarts causes "бульканье" (rapid on/off chattering).
- **Auto-update architecture:** When implementing in-app updates for Flutter APK, remember: FileProvider is MANDATORY (Android 7+), WordPress blocks .json/.apk uploads, a lightweight Python HTTP server on a non-WordPress port is the simplest backend.