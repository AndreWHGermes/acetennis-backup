---
name: system-audit
description: Systematically verify a multi-agent system against its specification. Check all layers — profiles, state files, scripts, cron jobs, agent docs, pipelines — and produce a structured delta report.
---

# System Audit

Systematically verify a running multi-agent system against its written specification. Use when a user provides an architecture spec and asks "check if everything matches".

## Three modes

`system-audit` has three modes depending on context:

- **Mode 1: Verification (spec-against-reality)** — use when the user provides a written spec/architecture and wants you to check if reality matches. Default mode.
- **Mode 2: Discovery audit** — use when the user asks for the opposite: "what do we have?" — an exploratory audit of all projects, services, and business processes from scratch, with no spec to verify against. Overrides the verification sequence with the discovery sequence below.
- **Mode 4: Independent strategic audit** — use when an external third party (ChatGPT, another LLM, external consultant) requests a full audit. Uses a 10-section framework (architecture, workflow graph, meta-agent, memory, tools, decision logic, self-assessment, observability, self-improvement, recommendations) with a maturity rating 1-10. See `references/independent-audit-framework.md`.

### Mode detection heuristics

| User asks | Mode |
|-----------|------|
| "проверь систему", "всё ли работает", "сверь со спецификацией", "verify against spec", "audit the system" | **Verification** — follow audit sequence |
| "посмотри что у нас есть", "исследуй инфраструктуру", "бизнес-аналитика", "как это всё работает вместе", "сделай аудит проектов", "business machine audit" | **Discovery** — follow discovery sequence |
| Ambiguous or no spec provided | **Discovery** |

---

## Healthcheck mode

Use when the user asks for a "полная проверка работоспособности" / "всё ли работает" / "healthcheck" / "диагностика". Runs through 11 fixed checkpoints. Each checkpoint gets a status marker.

**Status markers:**
- ✅ работает / всё хорошо
- ⚠️ есть нюанс / работает не полностью
- 🔴 не работает / отсутствует

### Healthcheck checkpoints

Execute each checkpoint in order, reporting status immediately:

**1. Agent profiles + SOUL.md**
- List all profiles: `ls /opt/data/profiles/`
- Read each profile's SOUL.md (`cat /opt/data/profiles/<name>/SOUL.md`)
- Check for: missing profiles, identical/overlapping roles (e.g., cto ≈ chief-programmer), doc rot (references to infrastructure that no longer exists), unintegrated migration annotations
- Report: count of profiles, any duplicates or errors

**1.5. Duplicate / runaway gateway processes**
- Count running gateway processes: `ps aux | grep -c 'hermes gateway run'`
- Expected: exactly 1 main gateway process
- If >1: flag 🔴 — duplicate gateways cause 100% CPU spin, Telegram "typing..." indicators, memory exhaustion
- Check for zombie s6-supervise processes of disabled gateways: `ps aux | grep s6-supervise | grep gateway-`
- Common cause: cron job or Fixic spawned a new gateway while the old one was still running
- Quick fix: kill the extra gateway by PID (the newer one runs at 100% CPU, the main at 2-5%)

**2. State files (readability AND writeability)**
- List: `ls -la /opt/data/state/`
- Files to check: `project_state.json`, `opportunities.json`, `agent_performance.json`, `system_events.log`, `failed_tasks.json`
- For each: exists? valid content? contains real data or just empty schema?
- **Critical**: test writeability — create a temp file, write to it, confirm content, delete it:
  ```bash
  echo '{"test":"ok"}' > /opt/data/state/_test_write.json && cat /opt/data/state/_test_write.json && rm /opt/data/state/_test_write.json
  ```

**3. Scripts (existence + executability)**
- List: `ls -la /opt/data/scripts/`
- Scripts to check: `hitl_send.py`, `infrastructure_monitor.sh`, `log_event.sh`, `recovery_worker.sh`, and any others present
- Check executability: `-rwx--x--x` = executable. `-rw-------` = not executable (may still work when called by bash/python directly)
- Cross-check against cron job script references — missing scripts are silent failures

**4. Cron jobs (activity + status)**
- List all: `cronjob(action='list')`
- For each job: status (ok/error/paused), last run time, next run time
- Flag: paused jobs (are they intentional or forgotten?), errored jobs (what broke?)
- **Script cross-reference**: For every job that has a `script` field, verify the file exists at the filesystem path. Missing scripts mean the job runs but silently does nothing — no alert, no delivery.

**5. HITL (Human In The Loop)**
- Check `hitl_send.py` exists and has working Telegram integration
- Script sends inline keyboard with ✅/❌ buttons
- Verify it can reach Telegram API (bot token presence, requests module)
- Note: hardcoded dependencies (requests) may not work from cron environment

**6. Event Sourcing**
- Check `system_events.log` has recent entries (not just the migration marker)
- Test: create an event and verify it's recorded:
  ```bash
  bash /opt/data/scripts/log_event.sh TEST_EVENT system diagnostics '{"source":"healthcheck"}'
  tail -3 /opt/data/state/system_events.log
  ```

**7. Recovery Queue**
- Check `failed_tasks.json` exists, is empty (good) or has entries
- Verify `recovery_worker.sh` runs without errors
- Note: if queue is always empty, the path through the system works OR recovery never gets exercised

**8. External API availability**
- Check which APIs the system depends on:
  - **DeepSeek** — is the model responding? (current session is the test)
  - **Replicate** — key configured? (needed by Designer)
  - **Яндекс.Wordstat** — key configured? (needed by Copywriter)
  - **GitHub API** — token available? (needed by Scout)
  - **Google Custom Search** — key configured? (for Scout's web search)
- Check key storage: secure-vault, config.yaml, or env vars
- Report each API with ✅/⚠️/🔴

**MCP subprocesses**: Check that MCP server processes (configured under `mcp.services` in config.yaml) are actually running. MCP servers like Yonote run as subprocesses of the gateway — verify with `ps aux | grep mcp\|node\|index.js` or similar based on the configured command. A missing MCP server means the corresponding toolset is silently unavailable.

**External domain accessibility**: For user's primary business domains known from memory, verify they resolve and respond:
```bash
curl -s -o /dev/null -w "%{http_code} in %{time_total}s\n" --max-time 10 https://<domain> 2>/dev/null
```
If no domains are stored in memory, skip this step with a note.

**9. State.DB integrity**
- Check `state.db`, `state.db-shm`, `state.db-wal` exist
- Check recent backup: `ls -la /opt/data/backups/state.db.*` — should be < 24h old
- Check if sessions are functional (current session proves this)

**9.5. Existing infrastructure monitor scripts (log-file-only pattern)**
- Some cron-based monitor scripts write results only to log files, not stdout. Example: `infrastructure_monitor.sh` uses `tee -a "$LOG_FILE"` and reports via `echo "…" >> "$LOG_FILE"`.
- These scripts may exit 0 with empty stdout — this is **not** a pass; you must check the log file.
- **Always verify** — run the script, then check its log:
  ```bash
  bash /opt/data/scripts/infrastructure_monitor.sh 2>&1
  tail -3 /opt/data/state/infrastructure_monitor.log
  ```
- If the log contains `⚠️` or `🔴` entries, investigate each flagged issue independently rather than trusting the exit code.

**10. Disk space + auto-cleanup**
- Check: `df -h /` and `free -h`
- Thresholds: disk < 80% = ✅, 80-90% = ⚠️, > 90% = 🔴
- Memory: < 80% used = ⚠️, > 90% = 🔴
- **Inodes**: `df -i /` — if IUse% > 80%, add to warning list (many small files can fill inodes before disk space)
- **Swap**: `free -h` (swap line) — if > 50% of swap is used, add to warning list (indicates actual memory pressure, not page cache)
- **Load avg vs CPU cores**: compare `uptime` load average to `nproc` core count. Load > 3× cores = high load (check runaway processes). Load < 0.5× cores = idle.
- **OOM killer**: `dmesg 2>/dev/null | grep -i 'oom\|out of memory\|killed process'` — any matches indicate killed processes and signal 🔴
- Check if cleanup cron is active (e.g., "Ежедневная уборка сервера")

### 11. Mission Control (Dashboard)
- Check env var: `echo ${HERMES_DASHBOARD:-unset}`
- If unset or false → ⚠️ или 🔴, recommend enabling
- If true → ✅

### ⚡ Post-crash forensic analysis

Use when a user reports "система упала вчера ночью" / "system was down last night" / "контейнер перезагрузился". Full workflow in `references/crash-forensic-analysis.md`.

**Quick triage (5 min):**

1. **Container boot log** — check for gaps: `cat /opt/data/logs/container-boot.log | grep -E 'started|registered' | tail -5`
2. **Shutdown diagnostic** — crash-time load avg: `grep loadavg /opt/data/logs/gateway-shutdown-diag.log | tail -3` — if >20 on 4-core, host was dying
3. **State DB integrity** — `PRAGMA integrity_check` must be "ok"
4. **Recovery files** — `ls -la /opt/data/state.db.recovered*` — empty files = DB survived cleanly
5. **Session gaps in state.db** — find periods >2h between sessions (indicates downtime)
6. **FTS5 index** — may have 0 rows after crash; check and rebuild if needed
7. **Cron job errors** — "Script not found" often means path mismatches after restart
8. **Container CPU cgroup check** — `cat /sys/fs/cgroup/cpu.max` — if "max 100000", container had NO CPU limit (common root cause)

**Root cause classification:**
- Load avg >30 + no OOM in dmesg = **CPU starvation** (host overwhelmed, s6 killed gateway)
- Exit code 137 on host = **Docker OOM kill**
- `hermes gateway restart` in ps tree = **manual restart triggered by agent session**
- `cpu.max = max 100000` + load > cores×5 = **no container CPU limits** — container consuming all host cores

**Phase 5 — Post-crash hardening** (prevent recurrence):
- Full workflow in `references/post-crash-hardening.md`
- Quick checklist:
  - `docker update --cpus="2.5" --memory="6G" --memory-swap="6G" hermes` — set CPU+RAM limits without restart
  - Install `/opt/data/scripts/load-guard.sh` — gates heavy ops behind load checks (green/yellow/red)
  - Add `load-watchdog.sh` as no_agent cron every 5 min — passive monitoring
  - Update `system-maintenance.sh` to use load-guard for task throttling
  - Fix broken cron jobs (missing scripts after restart)
  - On host: diagnose `systemd-udevd` if eating CPU (`journalctl -u systemd-udevd`, `udevadm monitor`)

### 12. Session & memory health (context loss)
- **Gateway agent cache idle-TTL**: `grep 'AGENT_CACHE_IDLE_TTL_SECS' /opt/hermes/gateway/run.py` — should be ≥86400 (24h). Default 3600 (1h) causes context loss on idle >1h.
- **state.db integrity**: `python3 -c "import sqlite3; c=sqlite3.connect('/opt/data/state.db'); print(c.execute('PRAGMA integrity_check').fetchone()[0]); c.close()"` — must be "ok"
- **state.db journal mode**: `python3 -c "import sqlite3; c=sqlite3.connect('/opt/data/state.db'); print(c.execute('PRAGMA journal_mode').fetchone()[0]); c.close()"` — should be "wal" (prevents corruption)
- **Docker OOM protection**: Check `docker inspect --format='{{.HostConfig.Memory}}' $(hostname)` from host — should be >0 (ideally 1G+)
- **Server reboot cron**: `ssh -i <key> root@<host> "crontab -l | grep reboot\|shutdown"` — flag automatic reboots (e.g. every 4h), they destroy session continuity
- **Multiple gateway restarts in 24h**: `grep 'signal=SIGTERM' /opt/data/logs/gateway.log | wc -l` — >3 indicates instability (OOM, cron reboot, s6 crash loop)

Each gets ✅/⚠️/🔴. Full diagnostic workflow in `references/session-memory-diagnosis.md`.

### Healthcheck output format

```markdown
## 📊 ПОЛНАЯ ПРОВЕРКА РАБОТОСПОСОБНОСТИ

### 1. Агенты (профили)
✅ Все N профилей созданы, SOUL.md валидны
⚠️ cto и chief-programmer дублируются (одинаковые SOUL.md)

### 2. State-файлы
✅ project_state.json — активный проект
✅ system_events.log — пишется, тест пройден
...

### 📊 ИТОГОВЫЙ ОТЧЁТ

**Общий статус: ⚠️ Требует донастройки**

✅ Зелёное (работает)
- Все N профилей созданы
- Все N state-файлов читаются/пишутся
...

⚠️ Жёлтое (нужно внимание)
- Дублирование ролей cto/chief-programmer
...

🔴 Красное (требует действий)
- Replicate API не настроен
- Mission Control выключен
...
```

---

## Audit sequence (Verification Mode)

Work through layers in this order — each layer depends on the previous one:

### 1. Profiles / Agents
- List all profiles: `ls /opt/data/profiles/`
- Cross-check with spec — every agent in the spec must have a profile dir
- Note any agents in filesystem that aren't in spec (orphans)

### 2. State Files
- List: `ls -la /opt/data/state/`
- Check each file's content, not just existence — a JSON can be valid but empty
- Key checks:
  - `project_state.json` — are there real projects or just schema?
  - `opportunities.json` — are there records or just a test entry?
  - `agent_performance.json` — do all agents have non-zero stats?
  - `system_events.log` — is it actually receiving events or just has the migration marker?
  - `failed_tasks.json` — empty = good, but confirm recovery worker can read it

### 3. Scripts
- List: `ls -la /opt/data/scripts/`
- Check executability: `test -x /path/to/script`
- **Critical cross-check**: compare cron job script references with filesystem — missing scripts are silent failures

### 4. Cron / Scheduled Jobs
- List all: `cronjob(action='list')`
- Check each job's status — `ok`, `error`, `paused`
- For errored jobs: are they missing scripts, missing deps, or genuinely broken?
- For paused jobs: is the pause intentional (legacy) or an oversight?
- Verify no_agent jobs have their scripts present

### 5. Agent SOUL.md / Instructions
- Read each agent's SOUL.md (`cat /opt/data/profiles/<name>/SOUL.md`)
- Check for **reference rot**: does the doc reference infrastructure that no longer exists? (e.g., PostgreSQL after migration to JSON files)
- Check for **role overlap**: do two agents have nearly identical instructions? (e.g., cto vs chief-programmer)
- Check for **new annotations**: are migration notes cleanly appended or properly integrated?

### 6. Pipelines (end-to-end)
- Verify one complete flow: trigger → pipeline → result
- Check HITL mechanism: does `hitl_send.py` exist and have working Telegram integration?
- Check recovery queue: create a test failure and verify `recovery_worker.sh` picks it up

---

## Discovery audit sequence (exploratory, no spec)

Use when the user asks for a ground-up audit: "what do we have?", "show me the business machine", "аудит проектов", "исследуй инфраструктуру как бизнес-процесс".

### Layer 1: Docker infrastructure

Connect to the Docker host (bypasses container-only visibility). Pattern:

```bash
ssh -i <key> -o StrictHostKeyChecking=no root@<host_ip> "docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'"
ssh -i <key> -o StrictHostKeyChecking=no root@<host_ip> "docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'"
ssh -i <key> -o StrictHostKeyChecking=no root@<host_ip> "docker network ls --format '{{.Name}} {{.Driver}} {{.Scope}}'"
```

Key questions:
- What container orchestrator is in use? (Docker Compose vs Swarm — check for overlay/ingress networks)
- Are there stopped containers taking up disk?
- What stacks exist? (look for `docker-compose.yml` / `compose.yaml` across the filesystem)

### Layer 2: Reverse proxy / domains

Find the reverse proxy and list all domains:

```bash
# Caddy
cat /etc/caddy/Caddyfile
# Or nginx
cat /etc/nginx/sites-enabled/*
```

Map every domain to its upstream (which container/port). This reveals all **public-facing business lines**.

### Layer 3: Business projects (domain-level analysis)

Group containers and domains into business projects:

| Project | Indicators |
|---------|------------|
| **Domain+subdomains** | Multiple subdomains pointing to same or related containers |
| **Docker stack** | Containers with shared name prefix (e.g., `stairs-*`) |
| **DB tech** | Project-specific database (MySQL, PostgreSQL) |
| **Stack type** | Full-stack (frontend+backend+DB) vs static site vs single service |

For each project, note:
- Purpose (CRM, landing, blog, admin panel, analytics)
- Technology stack
- Current status (running, stopped, staging vs production)
- Business value (revenue-generating, customer-facing, internal tool)

### Layer 4: AI/automation tools

Scan for AI and low-code tools beyond the agent itself:

- **NocoDB / Budibase / Airtable** — low-code databases and app builders
- **Screenshot-to-code** — design→code conversion
- **Telegram bots** — check for standalone bot scripts (`bot_dual.py`, etc.) in system dirs
- **MCP servers** — check Hermes config for MCP integrations (Yonote, etc.)
- **LLM inference** — local models (llama.cpp, vLLM) or API-based

### Layer 5: Hermes agent system audit

List all cron jobs: `cronjob(action='list')`

Categorize into:
- **Operational** (watchdog, cleanup, recovery, infrastructure monitor) — short cycle, no reasoning
- **Agentic** (runs under a profile — Scout, Keeper, Master-Keys, etc.) — reasoning-heavy, profile-based
- **Reports** (daily digest, weekly review, wiki update, finance collection) — information delivery
- **Paused/errored** — investigate why

List all skills: `skills_list()`

Audit agent profiles systematically:

1. **List all registered profiles**: `hermes profile list` — note which are registered vs just exist as directories
2. **Read each profile's SOUL.md** — verify it contains meaningful instructions, not placeholders
3. **Cross-reference with agent_performance.json** — profiles with 0 completed tasks are candidates for pipeline wiring
4. **Check for duplicate/overlapping agent roles** — two agents with nearly identical instructions (e.g. cto vs chief-programmer) cause role confusion
5. **Check for doc rot** — SOUL.md instructions referencing infrastructure that no longer exists (PostgreSQL after migration to JSON files, Traefik when Caddy is running)
6. **Check for migration annotations** — are migration notes cleanly integrated into the SOUL.md or just appended as bulky "NEW RESPONSIBILITIES" sections?

### Layer 5.5: Voting, gating & Kanban dispatch audit

Check the approval/decision-making infrastructure that governs how work progresses through the system.

**Approval & voting audit:**
- Read `approvals.mode` in config.yaml — `false` means **no approval gating** at the system level; every command and subagent spawn is auto-approved
- Look for voting workflow descriptions in SOUL.md files (e.g., critic → synthesizer pattern: critics evaluate, synthesizer aggregates)
- Determine if the voting workflow is **actually automated** or just described:
  - Are critics and synthesizer triggered automatically by any event/mechanism?
  - Or do they only exist as SOUL.md files with no pipeline wiring?
- Check `subagent_auto_approve` — when true, all sub-agent tasks skip approval

**Kanban dispatch configuration:**
- Read the `kanban:` section in config.yaml:
  - `orchestrator_profile: ''` → no profile is orchestrating — tasks may never be created/assigned
  - `default_assignee: ''` → no fallback; unassigned tasks sit in `ready` forever
  - `auto_decompose: true` → decomposition is enabled but idle with no tasks in the pipeline
  - `dispatch_stale_timeout_seconds` — timeout for reclaiming stuck tasks
- Verify the kanban database exists and has content: `hermes kanban list` and `hermes kanban stats`
- Check if any profile is configured as a kanban orchestrator (orchestrator_profile should name one of the profiles)

**Human-in-the-loop (HITL) audit:**
- Does a HITL script exist and have valid bot credentials?
- Is there a kanban gating pattern (human must approve before deploy)?
- Check if HITL is wired into any actual pipeline or only exists as a standalone script

### Layer 6: State files & business pipeline

Read project state (`/opt/data/state/project_state.json`) and opportunities (`/opt/data/state/opportunities.json`).

Map the **opportunity pipeline**:
1. Are there opportunities in the pipeline?
2. What stage: proposed → approved → active project?
3. Is there unit economics data? (AOV, CAC, LTV, margin, break-even)
4. Are events being logged? (`system_events.log`)

### Layer 7: Business process mapping

Synthesize findings into a process flow:

```
Идея/Задача → [Agent A] → [Agent B] → ... → Готовый продукт
```

Identify:
- **Conveyor gaps** — agents that exist but never receive tasks (SOUL.md on disk, 0 tasks in agent_performance.json)
- **Voting/approval gaps** — voting described in SOUL.md but no automated mechanism; approvals.mode set to false disables gating
- **Handoff points** — how does work move from one agent to another? (manual Telegram message, kanban, cron trigger?)
- **Quality gates** — where is work reviewed before progressing? (critics, synthesizer, human approval?)
- **Feedback loops** — how does the system improve based on past results?

### Layer 8: Recommendations

Produce a prioritized recommendation list:

| Priority | Category | Finding | Recommendation |
|----------|----------|---------|----------------|
| 🔴 Critical | Single point of failure | All business on one server | DR plan |
| 🟡 Medium | Idle agent | Agent X has 0 tasks | Wire handoff from Agent Y → X |
| 🟢 Minor | Low-code unused | Budibase installed but cold | Use it for dashboard |
| ⚪ Info | Success | Watchdog catches failures in 5 min | Keep and extend |

### Discovery output format

```markdown
## 📊 БИЗНЕС-АНАЛИТИКА: [System Name]
*Дата: [date] | Аналитик: Hermes BA*

### 1. СТРАТЕГИЧЕСКИЙ КОНТЕКСТ
[one-paragraph summary of what the system is]

### 2. КАРТА ВСЕХ ИНСТРУМЕНТОВ
[structured table per layer]

### 3. БИЗНЕС-ПРОЦЕССЫ
[flowchart + cron table]

### 4. ФИНАНСОВЫЙ АНАЛИЗ (если применимо)
[unit economics for active projects]

### 5. УЗКИЕ МЕСТА И РЕКОМЕНДАЦИИ
[prioritized table of issues]

### 6. ВЫВОД
[synthesis: what the system IS as a whole]
```

### Discovery pitfalls

| Pitfall | Workaround |
|---------|------------|
| **Docker not accessible from container** | SSH to the host — use `docker ps` via SSH, check `/var/run/docker.sock` mounting |
| **Traefik mentioned in docs but Caddy in reality** | Trust running config (`Caddyfile`) over stale docs/memory. Update both. |
| **NocoDB/Budibase compose file exists but containers are down** | Check `docker ps` specifically for those names, not just compose files |
| **Flat file listing doesn't reveal Swarm stacks** | `docker stack ls` for Swarm vs `docker compose ls` for Compose |
| **Cron jobs reference scripts that don't exist** | Cross-check every cron job's `script` field against actual filesystem paths |
| **Subagent summaries may be inaccurate** | After delegate_task, verify side effects (file writes, HTTP calls) yourself |
| **Many agents created but never triggered** | Check if the handoff chain is wired or if agents only exist as SOUL.md files |

---

### 7. Infrastructure
- Vault: `ls /opt/data/vault/` — keys, audit log, management scripts
- Sandbox: `ls /opt/data/sandboxes/` — does it have test environments ready?
- Backups: cron job for backup is running, last run was ok

## Remediation (after audit)

The `system-audit` skill identifies issues. Use `agent-profile-management` to fix the most common ones:

| Audit finding | Fix via `agent-profile-management` |
|---------------|-------------------------------------|
| Dead cron jobs referencing missing scripts | Remove/update the cron job entries |
| SOUL.md referencing PostgreSQL after migration | Update SOUL.md to JSON files, add `## Твои файлы` section |
| Duplicate agent roles (cto ≈ chief-programmer) | Consolidate: merge content, symlink the duplicate |
| Event sourcing silence | Add standardized `log_event.sh` call to all profiles |
| Session DB issues (session_search fails) | See `references/session-memory-diagnosis.md` |

## Failure mode analysis (auto-repair feasibility)

Use when the user asks: «что может сломаться», «нужен ли fixic», «анализ рисков системы», «разбери — нужно ли вообще». Full workflow in `references/failure-mode-analysis.md`.

**5-step method:**
1. **Map the system** — enumerate every component (gateway, RAG, MCP, cron, profiles, tools, vault, state)
2. **Collect failure history** — errors.log, gateway-shutdown-diag.log, container-boot.log, system_events.log, lessons.json, cron jobs.json
3. **Categorize** by severity (🔴 Critical / 🟡 Medium / 🟢 Light / 🟣 Logic) AND root cause type (Infrastructure / Provider / Tooling / Config / Logic)
4. **Assess auto-repairability** — Level 1 (0 LLM, pure bash) vs Level 2 (1 LLM call) vs ❌ Not automatable
5. **Cost/benefit verdict** — >50% automatable or critical crashes >1/month → fixic is worth it

**Two-tier fixic architecture:** Level 1 (cron every 15 min, 0 LLM, checks gateway/RAG/MCP/cron/SSH/vault/disk) → Level 2 (only on Level 1 failure, 1 LLM call, root cause → plan → fix → log → notify).

**What fixic must NOT do:** quality evaluation (Critic), business decisions (HITL), config changes without logging, SOUL.md edits, database writes.

## Common pitfalls

| Pitfall | What to check |
|---------|---------------|
| **SOUL.md agents never triggered** | Check agent_performance.json vs profile count — many agents with 0 tasks means they exist on disk but aren't wired into any pipeline |
| **Telegram-only gateway has no HTTP health endpoint** | When the gateway runs in Telegram-only mode (no web dashboard, no API-facing listener), port 8642/gateway HTTP port will **not be listening**. `curl localhost:8642` → Connection refused is NORMAL behavior. Check actual gateway health via: (1) `ps aux | grep hermes` — process must be running, (2) Telegram responds (current session proves connectivity), (3) `tail -5 /opt/data/logs/agent.log` — for recent activity. Do NOT flag 'gateway port not listening' as a problem when Telegram delivery is working.
| **approvals.mode: false kills voting** | If the architecture describes voting (critics→synthesizer), verify that approvals.mode isn't false — that bypasses any approval gating in the system |
| **Duplicate agent roles** | Two profiles with nearly identical SOUL.md (e.g. cto and chief-programmer) cause confusion about which profile to use for which task |
| **Kanban dispatcher configured but no orchestrator** | dispatcher runs every 60s but orchestrator_profile is empty — no one is creating or assigning tasks on the board |
| **HITL script exists but no wired pipeline** | hitl_send.py references old infrastructure (config.yaml bot_token parsing), has dead credentials, or isn't called by any cron/agent |
| **State file exists but is read-only** | Check writeability with a temp file write test — a file can be valid JSON but unwritable by the agent |
| **Missing external API keys** | Replicate (Designer), Wordstat (Copywriter), GitHub (Scout) are frequently unconfigured. Check during every healthcheck — the system may appear functional but key agents are crippled |
| **Telegram «точечки» (constant typing indicator)** | User reports bot shows "typing..." constantly even when idle. Causes: (1) duplicate gateway at 100% CPU — most likely, (2) `auto_tts: true` generating voice on every response, (3) frequent cron jobs (every 5-10 min) delivering to "origin". Diagnose: `ps aux | grep -c 'hermes gateway run'` — if >1, kill the extra. Reduce cron delivery frequency or switch non-essential jobs to `deliver: local`. |
| **Abstract/Analysis mode vs Concrete/Business mode confusion** | When the user says "не бери конкретные бизнесы из памяти, работай с процессом" — they want the abstract process layer (agents, workflows, tools, gating) analyzed separately from concrete business instances. Present findings at the process level, not tied to specific businesses. Only introduce concrete examples if they directly demonstrate a process gap. |
| **Empty-valid state** | project_state.json with projects: {} — valid JSON but zero real data |
| **Dead cron jobs** | Jobs with status: error that nobody checks; some may be paused indefinitely |
| **Role duplication** | Two agents with nearly identical SOUL.md (e.g., cto and chief-programmer) |
| **Event sourcing silence** | Declared event log with only 1 event from migration day — nobody wired it up |
| **JSON formatting issues** | system_events.log starting with [, as LF-separated JSON not proper array |

## Output format

Produce a structured report in this format:

```
## 📊 ИТОГ СВЕРКИ

### ✅ СОВПАЛО
- item 1 — brief evidence
- item 2 — brief evidence

### ⚠️ НЕ ДО КОНЦА
- issue — detail + recommendation

### ❌ ОТСУТСТВУЕТ
- gap — severity + fix needed

### 🏁 ИТОГ
Match: ~XX%
Key actions needed: ...
```
