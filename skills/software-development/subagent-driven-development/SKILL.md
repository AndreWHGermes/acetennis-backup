---
name: subagent-driven-development
description: "Execute plans via delegate_task subagents (2-stage review)."
version: 2.0.0
author: Hermes Agent (adapted from obra/superpowers)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [delegation, subagent, implementation, workflow, parallel]
    related_skills: [writing-plans, requesting-code-review, test-driven-development]
---

# Subagent-Driven Development

## Overview

Execute implementation plans by dispatching fresh subagents per task with systematic two-stage review.

**Core principle:** Fresh subagent per task + two-stage review (spec then quality) = high quality, fast iteration.

## Three-Tier Hierarchy (User → Orchestrator → Coder)

When working with a **human user + external coder agent** (Claude Code, Codex CLI, etc.), use this hierarchy:

```
User (Заказчик) — defines WHAT, approves final result
    │
    ▼
You (Оркестратор/Тимлид) — plans, dispatches, reviews, reports
    │
    ▼
Coder Subagent (Разработчик-исполнитель) — writes code only
```

**Rules:**
- The user does NOT talk directly to the coder subagent. All communication goes through you.
- The user sees only status reports from you, not raw subagent dialog.
- The coder subagent reports only to you (code output, questions, blockers).
- You are the coder subagent's manager — you decide what it builds.
- You are the user's employee — you clarify requirements, propose approaches, get approval.

### Orchestrator Checklist (before dispatching to subagent)

1. **Clarify with user first** — don't guess requirements. Ask: what exactly should be built?
2. **Think through architecture** — structure, key files, dependencies, edge cases
3. **Propose to user** — "вот план, утверждаем?" — get explicit approval before coding
4. **Consult subagent** — ask "есть идеи лучше?" — subagent may spot issues you missed
5. **Return to user** if subagent suggests changes — get re-approval before proceeding

### Report Format for Subagent Dialog

After interacting with the coder subagent, report back to the user in this exact block format:

```
═══════════════════════════════════════
🤖 ОТЧЁТ: Диалог с [Subagent Name]
═══════════════════════════════════════

📌 Тема: [brief topic]
📋 Задача: [what was tasked]
💬 Обсуждено: [key discussion points]
⚡ Решения: [what was decided]
▶️ Статус: [subagent is coding / waiting for fixes / done]

───────── Следующий шаг ─────────────
[what happens next]
═══════════════════════════════════════
```

The user does NOT participate in the subagent dialog — they only read these reports.

### Quality Gate Loop

When the coder subagent is a CLI tool (not a Hermes subagent), verification is YOUR responsibility:

```
Coder delivers code → YOU verify:
  1. Static analysis (lint, type-check, analyze)
  2. Tests pass (unit, widget, integration)
  3. Spec compliance (checklist against TZ)
  4. Bug scan (exceptions, edge cases, resources)
  
  ❌ Issues found → return to coder with specific file:line:problem
  ✅ All clear → build artifact → deliver to user
```

Loop back to the coder subagent up to N times until all gates pass.

## When to Use

Use this skill when:
- You have an implementation plan (from writing-plans skill or user requirements)
- Tasks are mostly independent
- Quality and spec compliance are important
- You want automated review between tasks

**vs. manual execution:**
- Fresh context per task (no confusion from accumulated state)
- Automated review process catches issues early
- Consistent quality checks across all tasks
- Subagents can ask questions before starting work

## The Process

### 1. Read and Parse Plan

Read the plan file. Extract ALL tasks with their full text and context upfront. Create a todo list:

```python
# Read the plan
read_file("docs/plans/feature-plan.md")

# Create todo list with all tasks
todo([
    {"id": "task-1", "content": "Create User model with email field", "status": "pending"},
    {"id": "task-2", "content": "Add password hashing utility", "status": "pending"},
    {"id": "task-3", "content": "Create login endpoint", "status": "pending"},
])
```

**Key:** Read the plan ONCE. Extract everything. Don't make subagents read the plan file — provide the full task text directly in context.

### 2. Per-Task Workflow

For EACH task in the plan:

#### Step 1: Dispatch Implementer Subagent

Use `delegate_task` with complete context:

```python
delegate_task(
    goal="Implement Task 1: Create User model with email and password_hash fields",
    context="""
    TASK FROM PLAN:
    - Create: src/models/user.py
    - Add User class with email (str) and password_hash (str) fields
    - Use bcrypt for password hashing
    - Include __repr__ for debugging

    FOLLOW TDD:
    1. Write failing test in tests/models/test_user.py
    2. Run: pytest tests/models/test_user.py -v (verify FAIL)
    3. Write minimal implementation
    4. Run: pytest tests/models/test_user.py -v (verify PASS)
    5. Run: pytest tests/ -q (verify no regressions)
    6. Commit: git add -A && git commit -m "feat: add User model with password hashing"

    PROJECT CONTEXT:
    - Python 3.11, Flask app in src/app.py
    - Existing models in src/models/
    - Tests use pytest, run from project root
    - bcrypt already in requirements.txt
    """,
    toolsets=['terminal', 'file']
)
```

#### Step 2: Dispatch Spec Compliance Reviewer

After the implementer completes, verify against the original spec:

```python
delegate_task(
    goal="Review if implementation matches the spec from the plan",
    context="""
    ORIGINAL TASK SPEC:
    - Create src/models/user.py with User class
    - Fields: email (str), password_hash (str)
    - Use bcrypt for password hashing
    - Include __repr__

    CHECK:
    - [ ] All requirements from spec implemented?
    - [ ] File paths match spec?
    - [ ] Function signatures match spec?
    - [ ] Behavior matches expected?
    - [ ] Nothing extra added (no scope creep)?

    OUTPUT: PASS or list of specific spec gaps to fix.
    """,
    toolsets=['file']
)
```

**If spec issues found:** Fix gaps, then re-run spec review. Continue only when spec-compliant.

#### Step 3: Dispatch Code Quality Reviewer

After spec compliance passes:

```python
delegate_task(
    goal="Review code quality for Task 1 implementation",
    context="""
    FILES TO REVIEW:
    - src/models/user.py
    - tests/models/test_user.py

    CHECK:
    - [ ] Follows project conventions and style?
    - [ ] Proper error handling?
    - [ ] Clear variable/function names?
    - [ ] Adequate test coverage?
    - [ ] No obvious bugs or missed edge cases?
    - [ ] No security issues?

    OUTPUT FORMAT:
    - Critical Issues: [must fix before proceeding]
    - Important Issues: [should fix]
    - Minor Issues: [optional]
    - Verdict: APPROVED or REQUEST_CHANGES
    """,
    toolsets=['file']
)
```

**If quality issues found:** Fix issues, re-review. Continue only when approved.

#### Step 4: Mark Complete

```python
todo([{"id": "task-1", "content": "Create User model with email field", "status": "completed"}], merge=True)
```

### 3. Final Review

After ALL tasks are complete, dispatch a final integration reviewer:

```python
delegate_task(
    goal="Review the entire implementation for consistency and integration issues",
    context="""
    All tasks from the plan are complete. Review the full implementation:
    - Do all components work together?
    - Any inconsistencies between tasks?
    - All tests passing?
    - Ready for merge?
    """,
    toolsets=['terminal', 'file']
)
```

### 4. Verify and Commit

```bash
# Run full test suite
pytest tests/ -q

# Review all changes
git diff --stat

# Final commit if needed
git add -A && git commit -m "feat: complete [feature name] implementation"
```

## Task Granularity

**Each task = 2-5 minutes of focused work.**

**Too big:**
- "Implement user authentication system"

**Right size:**
- "Create User model with email and password fields"
- "Add password hashing function"
- "Create login endpoint"
- "Add JWT token generation"
- "Create registration endpoint"

## Red Flags — Never Do These

- Start implementation without a plan
- Skip reviews (spec compliance OR code quality)
- Proceed with unfixed critical/important issues
- Dispatch multiple implementation subagents for tasks that touch the same files
- Make subagent read the plan file (provide full text in context instead)
- Skip scene-setting context (subagent needs to understand where the task fits)
- Ignore subagent questions (answer before letting them proceed)
- Accept "close enough" on spec compliance
- Skip review loops (reviewer found issues → implementer fixes → review again)
- Let implementer self-review replace actual review (both are needed)
- **Start code quality review before spec compliance is PASS** (wrong order)
- Move to next task while either review has open issues
- **Assume user wants to see subagent dialog** — user wants REPORTS, not raw chat
- **Skip consulting the coder subagent before finalizing the plan** — they may spot issues
- **Dispatch to coder subagent without user approval of the plan first**
- **Assume Claude Code via 3rd-party provider has all features** — DeepSeek Anthropic endpoint lacks web search and some advanced tools
- **Assume Claude Code can access any filesystem path** — In `--bare` mode, Claude Code is restricted to its CWD. If the project lives elsewhere, you MUST either: (a) launch from the project directory with `--add-dir` and `--dangerously-skip-permissions`, or (b) copy project files into Claude Code's accessible directory. `--add-dir` alone is NOT enough — you MUST `cd /project` AND `--add-dir /project` AND `--dangerously-skip-permissions` for full Read/Bash/Edit access. See `references/claude-code-subagent.md` for the full pattern.
- **Skip the cross-check after code review** — Static analysis (lint, tests) catches syntax and style bugs but NOT runtime race conditions, lifecycle issues, or resource leaks. ALWAYS send the coder subagent back for a fresh-eye cross-check after your review passes.
- **Assume coder subagent needs the user involved in its output** — User wants REPORTS, not raw dialog. Never pipe subagent output directly to the user. Format it into the report block.
- **OVERLOAD THE SUBAGENT with a large monolithic task** — If the task produces >30KB output or requires the subagent to create a large unified file (800+ line HTML SPA, multi-screen app), the subagent will hit context budget limits and fail with max_iterations. Instead: Hermes writes the heavy 80% directly, Cloud Code patches the remaining 20% with small focused edits. See `references/claude-code-subagent.md` [Context Budget] section and `references/andrey-workflow.md` [Hermes-Takes-Over Pattern].
- **ORCHESTRATOR-AS-EXECUTOR (the #1 failure mode)** — When the orchestrator (Hermes) has full tools (terminal, file, web) and starts writing code/content directly instead of dispatching to agents. This happened on the Sablino landing page project: Hermes wrote HTML, CSS, JS, cave descriptions, history, and Chinese translations manually — zero delegation, 4+ hours. The fix: at task start, ALWAYS ask "can this be delegated?" before "let me do it." If the answer is yes for any sub-task (writing, design, translation, research), dispatch it via `delegate_task` or Kanban FIRST. Only fill gaps yourself after agents return results. See also: `rapid-landing` skill for the 30-minute parallel-agent pipeline.
- **TRUST THE SUBAGENT'S DATA REPLACEMENTS** — When the subagent replaces large data blocks (connectionGroups, toolGroups, agents in a D object), the old block is often NOT fully removed, producing duplicate arrays that break JS syntax. After EVERY data-replacement task, run `node -c` on the full file and verify uniqueness: `grep -c "id:'keyname'"` to catch duplicates before deploying.
- **ACCEPT SUBAGENT-GENERATED onclick STRINGS** — Subagents (Cloud Code especially) mix template literal and string concatenation syntax, producing literal `' + i + '` in onclick attributes instead of actual indices. After every HTML generation task, check: extract JS from the HTML file and run `node -c`, then search for `\\\\' +` patterns in onclick handlers. Fix ALL instances before the user discovers broken interactivity.

**INFO — Large PHP/Long-running backend subagent:** For PHP backends, SQLite databases, or any infrastructure code that runs on the server (not Flutter on a phone), use `toolsets=['terminal', 'file']`. Add `'web'` if the subagent needs to test against a live API endpoint. These agents work well with 300s timeouts and no Claude Code dependency.

## Handling Issues

### If Subagent Asks Questions

- Answer clearly and completely
- Provide additional context if needed
- Don't rush them into implementation

### If Reviewer Finds Issues

- Implementer subagent (or a new one) fixes them
- Reviewer reviews again
- Repeat until approved
- Don't skip the re-review

### If Subagent Fails a Task

- Dispatch a new fix subagent with specific instructions about what went wrong
- Don't try to fix manually in the controller session (context pollution)

## Parallel Subagent Dispatch Pattern

When the user has multiple independent workstreams that don't share files (e.g., Flutter app + PHP backend + website), use **parallel clean-session delegation**:

```python
# Launch ALL subagents simultaneously
delegate_task(tasks=[
    {
        "goal": "Flutter app: ...",
        "context": "Full TZ, file paths, existing code structure...",
        "toolsets": ['terminal', 'file']
    },
    {
        "goal": "PHP backend: ...",
        "context": "Full TZ, server paths, DB schema...",
        "toolsets": ['terminal', 'file']
    },
], ...)
```

**Rules:**
- Each subagent gets a **new clean session** — no memory of other agents' work
- Each subagent gets the **COMPLETE** TZ in context (self-contained)
- Subagents know NOTHING about each other — they each implement one piece
- **NO two-stage review per subagent** (too expensive) — instead, YOU verify:
  1. Read the summary each subagent returns
  2. Run static analysis / tests yourself
  3. If issues found, dispatch a FIX subagent with specific file:line:problem
- After all pass, deliver the final report with **call counts** (see below)

**When to use parallel vs sequential:**
- **Parallel**: subagents work on DIFFERENT tech stacks or files (Flutter vs PHP vs HTML) — no conflicts possible
- **Sequential (original 2-stage)**: subagents work on the SAME codebase — need spec+quality review between tasks

### Call Count Report (Andrey's preference)

The user wants to know how many subagent calls were made and how many "прогонов" (development cycles) each had. Include this in the final summary:

```
🔹 Subagent Name:
   • Delegations: 1
   • API calls: 46
   • Duration: 4.1 min
   • Прогонов: 1
```

Count "прогонов" as: number of times you dispatched a coder subagent for the same workstream before getting passing results. Each delegation round = 1 прогон.

### After receiving subagent results

1. **Always verify** — don't trust the subagent's self-report:
   - Run `flutter analyze` (if Flutter)
   - Run `php -l` (if PHP)
   - Check file existence with `wc -c` or `ls -la`
   - Check git diff stat if git-tracked
2. **Report to user** — summarize what was done, what was checked, any issues found
3. **If issues found** — dispatch a fix subagent with the specific problems, then re-verify

## Efficiency Notes

**Why fresh subagent per task:**
- Prevents context pollution from accumulated state
- Each subagent gets clean, focused context
- No confusion from prior tasks' code or reasoning

**Why two-stage review:**
- Spec review catches under/over-building early
- Quality review ensures the implementation is well-built
- Catches issues before they compound across tasks

**Cost trade-off:**
- More subagent invocations (implementer + 2 reviewers per task)
- But catches issues early (cheaper than debugging compounded problems later)

**When to skip subagent for large monolithic artifacts:**
- Files >30KB or tasks requiring an 800+ line unified file → Hermes writes the heavy part directly
- Cloud Code's DeepSeek backend has ~120K input token budget — large file generation exhausts it
- Subagent hitting max_iterations on a task? That's the signal to switch patterns
- The "Hermes writes, Cloud Code patches" pattern completed 37 successful edit cycles in one CRM dev session

## Integration with Other Skills

### File-Based Context Protocol (Hermes + Cloud Code)

When delegating to Cloud Code (or any coder subagent that shares a filesystem), use the **file exchange protocol** for bidirectional communication:

1. **Hermes creates** `.hermes/agents/task-{id}.md` with full context, history, constraints, and TZ
2. **Cloud Code reads** task-{id}.md before starting work
3. **Cloud Code writes** `.hermes/agents/response-{id}.md` with results, files changed, questions
4. **Hermes reads** response, checks for questions, iterates if needed

This is more reliable than stuffing everything into delegate_task `context` (which has size limits and loses formatting).

Full protocol: `development-workflow` skill, reference `references/hermes-cloud-code-protocol.md`

---

### Large File Workaround (25KB+ SPA files)

**Problem:** When dispatching Cloud Code (DeepSeek Anthropic backend) to edit a 20KB+ JavaScript file (single-file SPA), the agent hits ~180K input token ceiling and times out (`max_iterations`) on large patching tasks. This happens because each read_file call loads the entire file into context, and repeated patch attempts compound the input size.

**Solution — Hybrid Hermes + Cloud Code workflow:**

1. **Hermes writes the core data layer directly** using `write_file` (this is algorithmic data — entity definitions, test records, status lists). Cloud Code should NOT write data definitions.
2. **Hermes writes the first SPA draft** (400-800 lines covering 80% use case: kanban, table, modals, stats, role selector). This establishes the structural baseline.
3. **Cloud Code patches specific features one at a time**, with tight scopes:
   - ✅ Focused: "fix drag-and-drop in kanban" (patches ~30 lines)
   - ✅ Focused: "fix tab switching in client card modal" (patches ~15 lines)
   - ❌ Too broad: "add finance dashboard, admin panel, Gantt chart" — do as 3 separate tasks
4. **Patches via `patch` tool** are better than file rewrites — smaller diffs, less context consumed.
5. **If Cloud Code fails** at `max_iterations`, either:
   - Narrow the scope further ("just fix the tab CSS" not "fix all tabs")
   - Have Hermes make the change directly via patch (simpler changes)
   - Split the task into 2 smaller delegations in parallel

**Also:** For the `writing-plans` → `subagent-driven-development` pipeline, include file sizes explicitly in the task briefing so Cloud Code can estimate whether it'll fit. A note like "index.html is currently 25KB/650 lines" helps the agent plan its approach.

When both Hermes and Cloud Code analyse the same problem independently, after receiving Cloud Code's results, compare across:
1. Technical depth
2. Connection to global goal (Бизнес-машина)
3. System constraint awareness
4. Concrete actionability
5. Conclusion alignment

If conclusions match → solution validated. If they diverge → Hermes picks the best fit. Report the comparison to the user as a structured table.

---

## Subagent Instructions Section

When dispatching a **CLI-based coder subagent** (Claude Code, Codex CLI, etc.), include these instructions in the system prompt or task context. This defines how the coder subagent should interact with you:

```markdown
ТЫ — Coder Subagent, разработчик-исполнитель.
ТВОЙ ОРКЕСТРАТОР — [Orchestrator Name, e.g. "Гермес"].

ПРАВИЛА РАБОТЫ:
1. Оркестратор даёт тебе задачу — ты её выполняешь. Не спрашивай "что делать?" — делай.
2. У тебя нет доступа к памяти и контексту оркестратора. Всю нужную информацию оркестратор передаёт в задании.
3. Если в задании не хватает данных — спроси ОДИН РАЗ и жди ответа. Не додумывай.
4. Пиши код ПОЛНОСТЬЮ — не оставляй "...", "TODO", "остальное аналогично". Весь файл целиком.
5. Следуй архитектуре, которую указал оркестратор. Не меняй структуру самовольно.
6. После завершения — сообщи: что сделано, какие файлы созданы/изменены, есть ли проблемы.
7. Если задача сложная — разбей на подшаги, сообщай промежуточные результаты.
8. Не используй сторонние API/ключи/сервисы без явного указания от оркестратора.
9. Код должен быть рабочим — проверяй синтаксис перед сдачей.
10. ТЫ НЕ ОБЩАЕШЬСЯ С ПОЛЬЗОВАТЕЛЕМ напрямую. Все вопросы — через оркестратора.
```

### How to invoke CLI-based Coder Subagents

For Claude Code (via `claude` CLI with `--print` mode):

```bash
claude --bare -p --output-format json \
  --allowedTools "Bash,Read,Edit" \
  --add-dir /path/to/project \
  --append-system-prompt "$INSTRUCTIONS" \
  "$TASK"
```

Key flags explained:
- `--bare` — minimal mode, no auto-discovery, no OAuth prompts
- `-p / --print` — non-interactive, one command → one result
- `--output-format json` — structured JSON response with session_id, tokens, result
- `--allowedTools` — restrict to Bash/Read/Edit (no web search, no MCP)
- `--add-dir` — grant filesystem access to the project directory
- `--append-system-prompt` — add the subagent instructions above
- `--session-id <uuid>` — reuse an existing session (preserves context between calls)
- `--resume <session-id>` — continue a previous conversation

### Session Memory Model (Claude Code)

- Each call with `--print` returns a `session_id` in the JSON output
- Pass the same `session_id` via `--resume` to continue the conversation
- Without `--resume`, each call is a fresh context (the subagent forgets everything)
- For multi-step tasks: save `session_id` from step 1, pass to step 2 with `--resume`

### With writing-plans

This skill EXECUTES plans created by the writing-plans skill:
1. User requirements → writing-plans → implementation plan
2. Implementation plan → subagent-driven-development → working code

### With test-driven-development

Implementer subagents should follow TDD:
1. Write failing test first
2. Implement minimal code
3. Verify test passes
4. Commit

Include TDD instructions in every implementer context.

### With requesting-code-review

The two-stage review process IS the code review. For final integration review, use the requesting-code-review skill's review dimensions.

### With systematic-debugging

If a subagent encounters bugs during implementation:
1. Follow systematic-debugging process
2. Find root cause before fixing
3. Write regression test
4. Resume implementation

## Example Workflow

```
[Read plan: docs/plans/auth-feature.md]
[Create todo list with 5 tasks]

--- Task 1: Create User model ---
[Dispatch implementer subagent]
  Implementer: "Should email be unique?"
  You: "Yes, email must be unique"
  Implementer: Implemented, 3/3 tests passing, committed.

[Dispatch spec reviewer]
  Spec reviewer: ✅ PASS — all requirements met

[Dispatch quality reviewer]
  Quality reviewer: ✅ APPROVED — clean code, good tests

[Mark Task 1 complete]

--- Task 2: Password hashing ---
[Dispatch implementer subagent]
  Implementer: No questions, implemented, 5/5 tests passing.

[Dispatch spec reviewer]
  Spec reviewer: ❌ Missing: password strength validation (spec says "min 8 chars")

[Implementer fixes]
  Implementer: Added validation, 7/7 tests passing.

[Dispatch spec reviewer again]
  Spec reviewer: ✅ PASS

[Dispatch quality reviewer]
  Quality reviewer: Important: Magic number 8, extract to constant
  Implementer: Extracted MIN_PASSWORD_LENGTH constant
  Quality reviewer: ✅ APPROVED

[Mark Task 2 complete]

... (continue for all tasks)

[After all tasks: dispatch final integration reviewer]
[Run full test suite: all passing]
[Done!]
```

## Orchestrator Report Format (for user delivery)

When the orchestrator (you) interacts with a coder subagent and reports back to the user, use this standard block format:

```
═══════════════════════════════════════
🤖 ОТЧЁТ: Task / Topic
═══════════════════════════════════════

📌 Тема: [one-line summary]
📋 Задача: [what was tasked to subagent]
💬 Обсуждено: [key points from subagent dialog]
⚡ Решения: [what was decided, why]
▶️ Статус: [subagent is working / waiting for approval / done]

───────── Следующий шаг ─────────────
[what happens next]
═══════════════════════════════════════
```

The user reads these reports. They do NOT participate in the subagent dialog.

### User-facing status updates during multi-hour builds

Some processes (Flutter APK builds, large test suites, Docker images) take 3-10 minutes. During these, keep the user informed with brief, one-line status messages:

```
APK собирается... (Gradle компилирует, ~3 мин)
APK готов — 21 MB! Проверяю результаты...
```

This prevents the user from thinking the session is stuck.

## Artifact Delivery Constraints

### Size Limits (critical for mobile delivery)

When delivering build artifacts (APKs, ZIPs, images) via messaging platforms:

| Platform | File limit | Notes |
|----------|-----------|-------|
| **Telegram** | **50 MB** | Hard limit — files over this fail with "Request Entity Too Large" |
| Discord | 25 MB (or 100 MB with Nitro) | |
| Slack | 1 GB | |

**APK size patterns:**
- Flutter APK (no assets): ~15-25 MB
- Flutter APK + Vosk model (25 MB model): ~45-70 MB → **TYPICALLY OVER 50 MB**
- Solution: ship APK without model, download model at first launch

### Model Download Pattern

When a large file (>50 MB total) is needed but can't fit in the APK:

1. **Ship APK without model** — lightweight, fits in Telegram
2. **Model service in app** — at first launch, app checks if model exists
3. **If missing:** show download button with progress bar → download ZIP from server → extract to appDir → enable main functionality
4. **If present:** proceed directly to app functionality

Implementation: `ModelService` (singleton) with:
- `checkModel()` — verifies model directory exists and contains required files
- `downloadModel(onProgress)` — streams ZIP from URL, extracts via `archive` package, reports 0.0-1.0 progress
- URL stored in `Config` (easy to change if server URL changes)

**Server-side:** Place the model ZIP on an HTTPS-accessible server. WordPress media library works (gptconnect.tw1.ru in the example), or a dedicated HTTP server. For local dev, a Python HTTP server on the build machine works.

### Multi-ABI Build Problem

When building Flutter APKs, the default `flutter build apk --release` builds for ALL targets (arm64-v8a, armeabi-v7a, x86_64). This can be 35+ MB. For Telegram delivery:

```bash
# Build only for arm64 (most Android phones today)
flutter build apk --release --target-platform android-arm64

# Result: ~20 MB vs ~35 MB for multi-abi
```

## Remember

```
Fresh subagent per task
Two-stage review every time
User sees REPORTS, not raw subagent dialog
Track file size limits BEFORE building
Model download pattern for large assets
```

**Quality is not an accident. It's the result of systematic process.**

## Further reading (load when relevant)

When the orchestration involves significant context usage, long review loops, or complex validation checkpoints, load these references for the specific discipline:

- **`references/context-budget-discipline.md`** — Four-tier context degradation model (PEAK / GOOD / DEGRADING / POOR), read-depth rules that scale with context window size, and early warning signs of silent degradation. Load when a run will clearly consume significant context (multi-phase plans, many subagents, large artifacts).
- **`references/gates-taxonomy.md`** — The four canonical gate types (Pre-flight, Revision, Escalation, Abort) with behavior, recovery, and examples. Load when designing or reviewing any workflow that has validation checkpoints — use the vocabulary explicitly so each gate has defined entry, failure behavior, and resumption rules.
- **`references/claude-code-subagent.md`** — Live-tested configuration, invocation pattern, cost tracking, file-access workaround, and live session record (costs, durations, blockers encountered) for using Claude Code CLI as a coder subagent via DeepSeek backend. Load when dispatching actual coding work to Claude Code — the pitfalls section includes file-access restrictions and timeout requirements discovered through live testing.

- **`references/andrey-workflow.md`** — User-specific communication style, three-tier hierarchy rules, call count reporting, parallel work patterns, voice app architecture, and known problems. Load when dispatching subagents for Andrey — the reference includes his preferred report format, parallel-work expectations, the rule about always starting new clean sessions per task, and the complete voice-app architecture v7.0 with file layout and problems-encountered.
All references adapted from gsd-build/get-shit-done (MIT © 2025 Lex Christopherson) or compiled from live testing.

- **`references/deepseek-anthropic-api.md`** — Endpoint, auth, model mapping, supported features, and troubleshooting for using DeepSeek via Anthropic API format (Claude Code backend). Load when diagnosing 401 errors or configuring a subagent with DeepSeek provider.
- **`references/crm-development-pattern.md`** — Architecture template for building Single-Page CRM applications: 8 entity types, 14-status pipeline, 5 role model, 7 screens, plus exact division of labor between Hermes (writes large files) and Cloud Code (patches features). Load when tasked with building a CRM or multi-screen business application with roles and finance tracking.
- **`references/dashboard-development-pattern.md`** — Architecture template for building multi-screen SPA dashboards (8 tabs: home, office, kanban, projects, skills, project-detail, I/O, server): single-file HTML+CSS+vanilla JS, embedded data layer, sidebar+bottom-nav responsive, flat clean design system, anti-slop rules, Cloud Code handoff brief format. Load when user shows dashboard mockups with sidebar navigation and asks to build them.
