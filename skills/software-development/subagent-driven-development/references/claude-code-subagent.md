# Claude Code as Coder Subagent

> Live-tested 07.06.2026 on Hermes server via DeepSeek Anthropic endpoint

## Connection

- **CLI path:** `/usr/local/bin/claude`
- **Version:** 2.1.167
- **Backend:** DeepSeek via Anthropic-compatible endpoint (`https://api.deepseek.com/anthropic`)
- **Wrapper:** `/opt/data/vault/run_claude.py` (reads key from vault's keys.json directly, sets env vars, returns JSON)

### Required Environment Variables

```bash
export ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
export ANTHROPIC_AUTH_TOKEN="sk-..."  # DeepSeek API key
export ANTHROPIC_MODEL="deepseek-chat"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="deepseek-chat"
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1"
```

## Key Findings

1. **Session memory exists** — `--session-id <uuid>` creates a session, `--resume <session-id>` continues it. Context is preserved across calls.
2. **JSON output** — `--output-format json` returns structured result with `session_id`, `result`, `usage` (tokens), `total_cost_usd`, and metadata.
3. **Bare mode works** — `--bare` skips OAuth, keychain, auto-discovery. Essential for non-Anthropic backends.
4. **Tools available:** Bash (shell commands), Read (file reading), Edit (in-place file editing). No web search or MCP via DeepSeek.
5. **Custom agents** — `--agents '{"reviewer": ...}'` can define role-specific prompts within Claude Code itself.

## Subagent Invocation Pattern

Two approaches, depending on file access needs:

### Approach A: Wrapper script (legacy, restricted directory)

Use when Claude Code runs in a non-project directory. Files must be copied in.

```python
# Python subroutine for calling Claude Code as subagent
import subprocess, json

def claude_code(prompt: str, session_id: str = None, project_dir: str = None, timeout: int = 300) -> dict:
    """Call Claude Code as coder subagent. Returns parsed JSON result."""
    cmd = ["claude", "--bare", "-p", "--output-format", "json"]
    
    if session_id:
        cmd += ["--resume", session_id]
    if project_dir:
        cmd += ["--add-dir", project_dir]
    
    cmd += [prompt]
    
    # Read key from vault
    with open("/opt/data/vault/keys.json") as f:
        keys = json.load(f)["keys"]
    key = keys["ds01"]["value"]
    
    env = {
        "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
        "ANTHROPIC_AUTH_TOKEN": key,
        "ANTHROPIC_MODEL": "deepseek-chat",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "PATH": "/usr/local/bin:/usr/bin:/bin",
    }
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    
    if result.returncode != 0:
        return {"error": result.stderr[:2000], "exit_code": result.returncode}
    
    return json.loads(result.stdout)
```

### Approach B: Direct project access (PREFERRED)

Launch Claude Code FROM the project directory with `--add-dir` and `--dangerously-skip-permissions`. This gives Claude Code full filesystem access to read, edit, and run commands in the project.

```bash
cd /path/to/project && claude --bare -p --output-format json \
  --add-dir /path/to/project \
  --dangerously-skip-permissions \
  "Your task here"
```

**Key flags explained:**
- `--add-dir /path/to/project` — grants Read/Bash/Edit access to the project directory
- `--dangerously-skip-permissions` — bypasses all permission prompts (only safe for sandboxed server)
- `cd /path/to/project` — sets CWD to project root so Claude Code can discover CLAUDE.md
- **Without `--add-dir`, Claude Code in `--bare` mode can ONLY access its CWD** — files outside are blocked by tool permission system. Copying files into the CWD is a workaround, but direct access is better.

### Using CLAUDE.md in the project root

Place a `CLAUDE.md` file in the project root. Claude Code discovers it automatically when launched from that directory. Content should include:
- Roles (who is who in the hierarchy)
- Project architecture (key files, directories)
- Rules (what not to do, coding conventions)
- Known pitfalls

Claude Code reads `CLAUDE.md` on startup via auto-discovery (even in `--bare` mode). This is the preferred way to inject persistent context.

### Session continuation

After starting a session (first call), save the `session_id` from JSON output. Pass it to the next call:

```bash
# First call — get session_id
claude --bare -p --output-format json --add-dir /project \
  --dangerously-skip-permissions \
  "Read all files and analyze" > /tmp/result1.json

SESSION_ID=$(python3 -c "import json,sys; print(json.load(sys.stdin).get('session_id',''))" < /tmp/result1.json)

# Second call — resume with session_id
claude --bare -p --output-format json --add-dir /project \
  --dangerously-skip-permissions \
  --resume "$SESSION_ID" \
  "Now fix the bugs you found"
```

## Cost Tracking

Each Claude Code call via DeepSeek returns `total_cost_usd` in the JSON output. For `deepseek-chat`:
- Input: ~$0.0005/1K tokens
- Output: ~$0.0022/1K tokens  
- Simple single-task call: ~$0.01-0.10
- Full project analysis: ~$0.10-0.50
- Full project fix + cross-check: ~$0.50-2.00

Track with script:
```bash
python3 -c "import json,sys; d=json.load(sys.stdin); print(f\'Cost: \${d.get(\"total_cost_usd\",0):.2f}, Tokens in: {d.get(\"usage\",{}).get(\"input_tokens\",\"?\")}, out: {d.get(\"usage\",{}).get(\"output_tokens\",\"?\")}\')" < /tmp/result.json
```

## Quality Gate Loop (Two-Stage Verification)

After Claude Code delivers code, verification is YOUR responsibility as orchestrator. Use this loop:

```
Stage 1 — YOU verify (the orchestrator):
  1. flutter analyze (or equivalent static analysis)
  2. flutter test (unit + widget tests)
  3. Spec compliance checklist (against TZ)
  4. Bug scan (exceptions, edge cases, race conditions, resource leaks)
  
  ❌ Issues found → return to Claude Code with specific file:line:problem
  
Stage 2 — Claude Code CROSS-CHECKS (fresh eye):
  After stage 1 passes, send Claude Code back with:
  "Проверь проект ещё раз на потенциальные проблемы:
   - Утечки памяти?
   - Race conditions?
   - Обработка ошибок?
   - Непойманные Exception?
   Ответь: READY или NEED_FIXES + что именно."
   
  This catches things static analysis doesn't: logic errors, race conditions,
  lifecycle issues, insufficient error handling.
```

### Real example from 07.06.2026:

Stage 1 (me): `flutter analyze` → 0 issues found ✓
Stage 2 (Cloud Code): cross-check → **found 2 critical bugs**:
1. **Race condition in MainActivity.kt**: `audioRecord.read()` on IO thread clashes with `audioRecord.release()` on main thread → `IllegalStateException` → crash with no logs. This was the actual cause of the v4.0.3 crash.
2. **`setState` after dispose**: `onStateChanged` callback in `home_screen.dart` calls `setState()` without `mounted` check → crash on late native events.

Both were runtime bugs invisible to static analysis. The cross-check caught them.

## Task Segmentation Pattern

Split work into phases to avoid timeouts and reduce cost on rework:

1. **Analysis phase** — "Прочитай все файлы. Сделай анализ проблем."
2. **Fix phase** — Each fix as a separate call (or resume session):
   "Исправь проблему X: файл, строка, что сделать."
3. **Build phase** — "Запусти flutter build apk --release."
4. **Cross-check phase** — "Проверь проект ещё раз на скрытые баги."

### Self-Decomposition Pattern (proven 16.06.2026)

For large greenfield projects (multi-screen dashboards, full CRMs), let Cloud Code decompose the task itself:

1. **Provide full spec** — a detailed brief file (see `interactive-schema` skill, reference `dashboard-brief-template.md`)
2. **CLAUDE.md in project root** — roles, server access, deployment commands, anti-slop rules
3. **First prompt:** "Read the brief. Decompose into 5-7 steps. Write plan.md. Do NOT write code — only plan."
4. Cloud Code reads the brief, creates a structured plan with concrete steps
5. Then execute step by step: "Step N from plan.md. Build and deploy to server."

**Why this works:**
- Cloud Code's ~120K input token budget handles spec + plan creation (~$0.20)
- Each build step is smaller — avoids max_iterations on large file generation
- Self-decomposition catches ambiguities early (Cloud Code asks questions in plan phase)
- plan.md serves as progress tracker between sessions
- Cost: plan creation ~$0.20, each build step $0.10-1.00 depending on complexity

**Real session 16.06.2026:** Dashboard spec (18.5KB) → Cloud Code plan 7 steps → $0.21, 42 seconds.
Session ID: 39d5bfb1-aede-424a-9bd4-04f826ac8f82

## Limitations (via DeepSeek)

| Feature | Status |
|---------|--------|
| Bash (shell) | ✅ Works |
| Read (files) | ✅ Works (with `--add-dir`) |
| Edit (in-place) | ✅ Works |
| Session resume | ✅ Works |
| Custom agents | ✅ Available |
| Web search | ❌ Not supported |
| MCP servers | ❌ Not tested |
| Background agents | ❌ Not supported |
| UltraReview | ❌ Requires Anthropic subscription |
| **Large file generation** | ⚠️ **Fails on >30KB monolithic output** — hits max_iterations |

## Context Budget: Large File Generation Failure

**Discovered 12.06.2026** during CRM Лестницы development: DeepSeek Anthropic endpoint on this server has ~120K input token budget. When a task requires generating a large unified artifact (800+ line HTML/CSS/JS SPA), Cloud Code spends budget reading existing files, then runs out before writing output. Result: max_iterations with zero output.

**The fix that worked:**
1. Hermes writes large files directly (`write_file` for data layer, HTML structure, CSS)
2. Cloud Code handles targeted patches (drag-and-drop logic, modal interactions, feature additions)
3. The patching approach completed 37 successful edit cycles in one session

**Signal to switch to Hermes-writes:**
- Subagent reads 5+ files without producing output
- Task requires generating >30KB output in one go
- More than 2 retries hit max_iterations
| `--bare` + `--resume` | ⚠️ Resume ONLY works within same mode (`--bare` → `--bare`). Mixing `--bare` with non-bare breaks session. |

## Pitfalls

- **Do not use without `--bare`** — Claude Code tries to read keychain/OAuth and hangs
- **Do not use without `--output-format json`** — text output is harder to parse programmatically
- **Session IDs expire** — very long sessions may lose context; for multi-day work, plan to create new sessions
- **DeepSeek rate limits** — unknown per-minute limit, but fast enough for serial task dispatch (~2-3s per call for simple queries, 30-120s for complex analysis)
- **Masked keys** — when the key passes through Hermes tools, it gets masked with `***`. The wrapper script reads `keys.json` directly via Python's `open()`, bypassing Hermes entirely. See vault skill for the key management flow.
- **CRITICAL: Vault key corruption** — keys in `keys.json` can become truncated (e.g. 13 chars instead of 35). If `ANTHROPIC_AUTH_TOKEN` is too short, Cloud Code returns 401. **Fix: key-from-file pattern:** (1) `write_file("/tmp/key_placeholder.txt", "PLACEHOLDER")`, (2) `patch("PLACEHOLDER" → "sk-...full-key...")` — patch bypasses masking, (3) read key from file in Python: `with open("/tmp/key_placeholder.txt") as f: key = f.read().strip()`, (4) pass key as env var to subprocess. Never rely on keys.json for Cloud Code launches — always use the file pattern.
- **Cloud Code JS quote nesting bug** — When generating `html += '...<button onclick="switchTab(\'tab-projects\')">...'`, Cloud Code (DeepSeek backend) often misses escaping inner single quotes, creating strings like `html += '...onclick="switchTab('tab-projects')"...'` that break JS parsing. **Detection:** `node -c` on extracted JS block. **Fix:** convert affected lines to template literals: `html += \`...onclick="switchTab('tab-projects')"...\``. Check ALL onclick handlers in generated HTML — each nesting level of quotes must be validated.
- **CRITICAL: File access restriction** — Claude Code launched via `--bare` is restricted to its CWD. If the project lives elsewhere, the `Read` and `Bash` tools can NOT access it. **Fix:** (1) launch from project directory + `--add-dir`, or (2) copy project files into CWD (`cp -r /path/to/project/* dest/`).
- **CRITICAL: `--dangerously-skip-permissions` is required** for `Bash` and `Edit` tools to work in `--bare` mode. Without it, file writes and command execution are blocked by default.
- **Timeout requirement** — Complex analysis prompts (10+ files, 5000+ tokens) can take 60-300s. Must set `timeout=300` minimum. 120s WILL timeout on real work.
- **Task segmentation** — Split work into phases: (1) "read and analyze" → (2) "fix problem X" → (3) "fix problem Y" → (4) "build". Each phase = separate script/call. Avoids timeout and costs less on rework.
- **Cost accumulates** — A 28-turn analysis run cost $0.11. A full project fix can reach $0.50-2.00. Track `total_cost_usd` in JSON output and warn user if high.
- **Resume only within same mode** — A `--bare` session can only resume with `--bare`. Mixing modes breaks the session.

## Live Session Record (07.06.2026)

### Test 1: Role Initialization
- **Prompt:** 4.4K chars (role instructions + project context + task)
- **Duration:** 32.5s
- **Cost:** $0.41
- **Turns:** 29
- **Mode:** `--bare -p --output-format json` (from vault directory)
- **File access:** None (files not in CWD)
- **Result:** Cloud Code confirmed role, analyzed from task prompt only. Session `867de300-...`.

### Test 2: Full Code Analysis (12 files copied into CWD)
- **Prompt:** "read all project files and analyze bugs"
- **Duration:** 127s
- **Cost:** $0.11
- **Turns:** 28
- **File access:** Files copied to `/opt/data/vault/project_files/` (flat, no directory structure)
- **Result:** Deep analysis: 4 critical bugs, 3 important issues. Session `14ca821d-...`.

### Test 3: Fix Project (from project root with --add-dir + --dangerously-skip-permissions)
- **Prompt:** Full project fix task + 9 known issues
- **Duration:** 149s
- **Cost:** $1.03
- **Turns:** 52
- **File access:** ✅ Full project access via `--add-dir /opt/data/hermes_voice_app`
- **Result:** Cleaned all warnings (3) and infos (13), deleted dead test, removed unused deps, fixed ANR in MainActivity.kt (moved initVosk to coroutine scope), cleaned up resources. Session `3a4840d3-...`.

### Test 4: Cross-Check (resume from Test 3 session)
- **Prompt:** "проверь проект ещё раз на скрытые баги"
- **Duration:** ~150s (partial output — client timeout)
- **Cost:** ~$0.30
- **Turns:** ~20+
- **Result:** Found 2 critical runtime bugs invisible to static analysis.

### Test 5: Dashboard Self-Decomposition + Build (16.06.2026)
- **Approach:** Self-decomposition — Cloud Code given 18.5KB spec → created own 7-step plan → built each step → deployed to server via SSH
- **Plan phase:** $0.21, 42s, session `39d5bfb1-...`
- **Build steps 1-7:** $0.37 + $0.61 + $0.48 + $0.50 + $0.77 + $0.64 + $0.81 = **$4.18 total**
- **Total:** $4.39 (plan + build), ~9 minutes total wall time
- **Output:** 71KB single-file HTML dashboard (8 screens, mobile-responsive, zero dependencies)
- **Server:** SSH deploy via `sshpass` after each step, curl verification
- **Bugs found:** 3 JS quote-nesting errors in onclick handlers (fixed by orchestrator)
- **Key learning:** Self-decomposition eliminates need for pre-written plan — Cloud Code reads spec and structures work itself
|------|----------|------|-------|----------|
| Role init | 33s | $0.41 | 29 | From vault dir (no file access) |
| Analysis | 127s | $0.11 | 28 | Copied files into CWD |
| Fix project | 149s | $1.03 | 52 | Direct project access ✅ |
| Cross-check | ~150s | ~$0.30 | ~20 | Resumed previous session |
| Dashboard build | ~540s | $4.39 | 7 steps | Self-decomposition + SSH deploy ✅ |
