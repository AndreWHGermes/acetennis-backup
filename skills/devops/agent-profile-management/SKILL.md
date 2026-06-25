---
name: agent-profile-management
description: "Manage Hermes agent profiles: SOUL.md structure, role consolidation, event sourcing integration, log_event.sh standardization, and profile lifecycle."
---

# Agent Profile Management

Manage Hermes agent profiles — the `profiles/<name>/` directories containing `SOUL.md` (agent instructions), `skills/`, and logs. Use when the user asks you to update agent roles, fix profile docs, consolidate duplicates, or wire up event sourcing.

## Where Profiles Live

```bash
/opt/data/profiles/          # Standard location
  ├── <agent-name>/SOUL.md   # Agent soul/instructions
  ├── <agent-name>/skills/   # Agent-specific skills
  └── <agent-name>/logs/     # Agent execution logs
```

Each profile has a corresponding cron job that runs it on schedule, or is invoked by name from another agent (e.g. via `profile: <name>` in cronjob config).

## SOUL.md Standard Structure

Every SOUL.md should have these sections:

```markdown
# [Emoji] [Role Name]

Ты — [one-sentence identity].

## Твоя роль
[2-3 sentence description of what the agent does and doesn't do]

## 🧠 Учебник (встроенные знания)
[Embedded frameworks, methodologies, formulas, checklists]
[This is the key new section — see references/agent-training-methodology.md]

## Инструменты
- Tool references

## 📊 Самодиагностика
[Self-rating reading, self-referral to Scout]

## Память
ChromaDB (неймспейс: <agent>).

## Логирование
...
```

### Deep Learning Content — Narrow Specialist Methodology

Each agent should be a **narrow specialist** with embedded domain knowledge in their SOUL.md. Not just «знай NN Group» — but the actual principles, checklists, and formulas.

See `references/agent-training-methodology.md` for the full methodology and examples by agent.

**Key principles:**
- Not «умный вообще» — а «специалист в одном»
- Фреймворки и методологии — прямо в промпт (формулы, таблицы, чеклисты)
- Самодиагностика — агент читает свой рейтинг и улучшается
- Self-referral — при низких оценках обращается к Scout

## Твои файлы

## Что ты делаешь
### По запросу
1. Step-by-step workflow

### По расписанию (cron)
[if applicable]

### По триггеру
[if applicable]

## Инструменты
- Tool references

## Логирование
После выполнения задачи вызови /opt/data/scripts/log_event.sh с параметрами:
$1 — тип события (TASK_STARTED, TASK_COMPLETED, ...)
$2 — тип сущности (project, task, opportunity, ...)
$3 — ID сущности
$4 — JSON-данные события
```

## Standard log_event.sh Parameters

Every profile (except master-keys) MUST end with the log_event.sh call using this exact format:

```bash
# Add to SOUL.md:
## Логирование
После выполнения задачи вызови /opt/data/scripts/log_event.sh с параметрами:
$1 — тип события (TASK_STARTED, TASK_COMPLETED, ...)
$2 — тип сущности (project, task, opportunity, ...)
$3 — ID сущности
$4 — JSON-данные события
```

See `references/log-event-params.md` for the full parameter table per agent role.

## Common Tasks

### 1. Update SOUL.md for PostgreSQL → JSON Migration

When migrating from PostgreSQL to JSON file storage:

1. **Identify affected profiles**: search SOUL.md files for `PostgreSQL`, `postgres`, `agent_events`, `business_machine`
2. **For each profile**, remove DB references and add:
   - A `## Твои файлы` section listing the JSON files it owns
   - Updated workflow steps that read/write JSON files instead of SQL
3. **For the database-specific profiles** (keeper with `agent_events` table):
   - Replace "загрузи из PostgreSQL таблицы agent_events" with "читай /opt/data/state/system_events.log"
   - Add concrete file paths: `project_state.json`, `opportunities.json`, `agent_performance.json`, `failed_tasks.json`

### 2. Consolidate Duplicate Roles

When two profiles have nearly identical instructions (e.g., `cto` and `chief-programmer`):

1. **Detect symlink drift**: Always check if one SOUL.md is a symlink to another:
   ```bash
   ls -la /opt/data/profiles/<name>/SOUL.md
   # If symlink: SOUL.md -> /opt/data/profiles/<other>/SOUL.md
   ```
   A symlink means both profiles share the same physical file. Changing one changes both.

2. **Pick the survivor**: choose the more descriptive name (usually `cto` for technical lead, `chief-programmer` as alias)

3. **Create a REAL file for the survivor** (break the symlink):
   ```bash
   # Remove symlink
   rm /opt/data/profiles/<survivor>/SOUL.md
   # Copy current content as a real file
   cp /opt/data/profiles/<other>/SOUL.md /opt/data/profiles/<survivor>/SOUL.md
   ```

4. **Differentiate the roles**: Update each SOUL.md to describe a distinct role:
   - Survivor: keep or enhance its role description
   - Other: rewrite with a new role that diverges from the survivor

5. **Or archive the duplicate**: If the duplicate role is truly not needed, archive it:
   ```bash
   mv /opt/data/profiles/<duplicate> /opt/data/profiles/__archived_<name>
   ```

6. **Update cron jobs** that reference the old profile to use the survivor name

7. **Remove s6 gateway service** for the deleted profile:
   ```bash
   rm -rf /run/service/gateway-<deleted-name>
   ```

### 3. Standardize log_event.sh Across All Profiles

1. Find all profiles: `ls /opt/data/profiles/`
2. Read each SOUL.md
3. For profiles without logging section, append the standard block
4. For profiles with old format (`"с параметрами события (тип, описание, результат)"`), replace with the standardized $1-$4 format
5. For each profile, choose appropriate event/entity type values (see `references/log-event-params.md`)
6. **Skip** `master-keys` — it manages secrets and should not log event details

### 4. Fix SOUL.md Reference Rot

Check each SOUL.md for:

- **Dead infrastructure references**: `Traefik` when running Caddy, `PostgreSQL` when using JSON files, old API endpoints
- **Migration annotations**: bulky "НОВЫЕ ОБЯЗАННОСТИ" sections that should be merged into the main workflow
- **Mutually contradictory instructions**: e.g., "Аналитик — исследуй рынок" AND "Не анализируй рынок" in the same file
- **Role bleed**: instructions that belong to a different agent (e.g., CTO doing market research that belongs to rlm-analyst or scout)

### 5. Add a Shared Tool to Multiple Agent Profiles

When a new shared tool is introduced (e.g., Cloud Code, custom script, API wrapper), roll it out across all relevant agent profiles consistently:

1. **Document the tool first**: Create a reference file (`references/<tool-name>.md`) with purpose, syntax, and pitfalls. This is the single source of truth that all SOUL.md sections will reference.

2. **List all profiles**:
   ```bash
   ls -d /opt/data/profiles/*/SOUL.md
   ```

3. **Classify each profile** by access level:

   | Access level | Description | Example |
   |---|---|---|
   | **Full** | Generate, edit, exec | Chief Programmer |
   | **Limited** | Generate + explain only (no exec) | Scout, RLM Analyst, Keeper |
   | **Read-only** | Explain only (never write code) | Critic |
   | **None** | Doesn't need the tool | Copywriter, Designer, Synthesizer |

4. **For each agent that gets access**, add a consistent block in their SOUL.md:

   - Place it in the **«Доступные инструменты»** / **«Инструменты»** section
   - Include exact CLI syntax (`python3 /path/to/tool.py --flag`)
   - Add a **«Когда использовать»** line specific to that agent's role
   - For read-only agents, add a clear **«Не используй для»** guard

5. **Verify consistency**: Read back each updated SOUL.md and confirm:
   - Same syntax, same flags
   - Different «Когда использовать» guidance per role
   - «Не используй для» guard where applicable

6. **Save to memory**: Log which agents got the tool and at what access level, so future sessions don't redo the work.

**Example** — Cloud Code rollout across 5 agents:
```
chief-programmer → Full (генерация, редактирование, запуск)
scout            → Limited (прототипирование, тесты API)
rlm-analyst      → Limited (скрипты расчётов, визуализация)
keeper           → Limited (скрипты мониторинга, отчёты)
critic           → Read-only (только --explain, не пишет код)
```

### 6. Design Multi-Agent Architecture

When the user asks to plan, review, or restructure their multi-agent system (which agents to run, how to invoke them, resource planning), follow this process.

#### Design principles (captured from user)

These principles must guide every architecture decision:

| Principle | Meaning |
|---|---|
| **Не плодить сущности раньше времени** | Don't create agent rooms, cabinets, or permanent topics until the user explicitly asks. Start lean — agents live in project topics on-demand. Add dedicated rooms only when the workflow proves they're needed. |
| **Один бот — секретарь** | One Telegram bot for the whole system (main Hermes). No dedicated bots per agent. The bot determines its mode by chat context, not keyword. |
| **Оркестратор в личке, шлюз в группе** | When the user writes in a personal chat → full access (orchestrator mode). When anyone writes in the supergroup → gateway mode: route to agents, save important edits to state files. |
| **Память привязана к агенту и проекту** | Each agent has its own RAG namespace (skills, preferences, voice). Each project tags its RAG entries. When an agent is invoked in a project topic, it gets both its personal memory AND the project context. |
| **Агенты не умирают** | Agents are not one-shot disposable tasks. They accumulate memory across invocations. Their skills and preferences persist. |

#### Step 1 — Understand the two-mode operation

Before designing agents, determine **where the bot lives**:

```
📱 Personal chat (creator)          👥 Supergroup "Бизнес-Машина"
   ┌─────────────────────┐            ┌──────────────────────┐
   │ MODE: ORCHESTRATOR  │            │ MODE: GATEWAY        │
   │                     │            │                      │
   │ • Полный доступ     │            │ • Маршрутизация      │
   │ • Конфиги, профили  │            │ • Вызов агентов      │
   │ • Менять SOUL.md    │            │ • Запись в state     │
   │ • Прямые ответы     │            │ • НЕТ доступа к      │
   │ • Вызвать агента    │            │   конфигам/SOUL.md   │
   │   вручную           │            │                      │
   └─────────────────────┘            └──────────────────────┘
```

The bot **determines its mode automatically** from the chat it's in:
- Creator's personal chat → **Orchestrator** (full sysadmin)
- Supergroup (with team) → **Gateway** (routing + state recording)
- No keywords needed, no manual switching

In supergroup, when a team member (e.g. the developer) makes an important architectural edit or decision, the gateway records it to `/opt/data/state/project_state.json` so the relevant agent picks it up next time.

#### Step 2 — Discover existing profiles and resources

```bash
ls /opt/data/profiles/                    # All profiles on disk
ps aux | grep "hermes -p"                 # Currently running gateway processes
free -h                                   # Available RAM
cat /proc/loadavg                         # Current load
ls -d /run/service/gateway-*/             # s6 gateway service definitions
```

Each `profile/` directory becomes a candidate agent. Each agent can be invoked in **three modes**:

| Mode | Resource Usage | Latency | When to Use |
|---|---|---|---|
| **Always-on gateway** (`hermes -p <name> gateway run`) | ~150-200 MB RAM each | Instant | Agents that must respond immediately or have their own scheduled cron |
| **On-demand via delegate_task** | 0 MB when idle, ~200 MB while running | Cold start ~2-5 sec | Agents for specific task types (research, design, analysis) |
| **Cron with profile** (`profile: <name>` in cronjob) | 0 MB when idle, ~200 MB during run | Depends on schedule | Scheduled tasks (daily backup, key audit, monitoring) |

**Key distinction**: always-on agents run as separate s6-supervised processes. On-demand agents are sub-processes of the main Hermes — they don't need s6 services, `down` files, or port assignments.

#### Step 3 — Topic organization pattern (rooms)

Two kinds of Telegram topics in the supergroup:

```
🏢 Супергруппа «Бизнес-Машина»
│
├── 🚪 Agent rooms (optional, create only when needed)
│   ├── #1  👨‍💻 Chief Programmer    ← talk about code approach
│   ├── #2  ✍️  Copywriter          ← define writing style
│   └── #3  🎨  Designer            ← discuss design system
│
├── 🏗️ Project rooms (created per task or project)
│   ├── #10 Сайт лестниц            ← +designer +copywriter +chief-programmer
│   └── #11 Статья для блога        ← +copywriter +critic
│
└── #0  Общий чат                   ← status questions, admin
```

Rules:
- **Agent rooms** are where you talk to ONE agent at a time to set up their skills, voice, preferences. They are NOT created upfront — only when someone (creator or team) wants to fine-tune an agent.
- **Project rooms** are created per project. The gateway bot decides which agents to summon based on the task. Multiple agents can work in the same project room sequentially or in parallel.
- **No overlapping memory**: what you discussed with Copywriter in Room #1 about "warm tone" is available in Project Room #10 when Copywriter is summoned there (via RAG with agent namespace + project tag).

#### Step 4 — Design RAG memory architecture

Each agent needs persistent memory. The strategy:

```
ChromaDB (/opt/data/rag/chroma_db)
│
├── namespace: "chief-programmer"     ← coding preferences, stack decisions
│   └── tag: project:stairs           ← specific to stairs project
│   └── tag: project:tennis           ← specific to tennis site
│
├── namespace: "copywriter"           ← writing style, SEO rules
│   └── tag: project:stairs
│
├── namespace: "designer"             ← color palette, typography
│
└── namespace: "scout"                ← research findings
```

When an agent is invoked in a project topic:
1. It loads its **personal namespace** (skills, preferences — always)
2. It loads entries tagged with the **project tag** (context specific to this project)
3. It loads entries tagged with **project-related topics** (cross-project learning)

**Implementation**: The RAG server (`/opt/data/rag/`) exposes:
- `POST /api/rag/search?q=...&namespace=<agent>&tag=project:<id>` — search for context
- `POST /api/rag/remember {"text":"...", "namespace":"<agent>", "tags":["project:<id>"]}` — save memory

Gateway bot (in supergroup mode) calls `remember` when a team member makes an important decision or agreement with an agent.

#### Step 5 — Capacity planning

Calculate how many always-on gateways the server can sustain:

```
MemAvailable ≈ total_RAM - OS - Docker - main_Hermes - buffer/cache
Always-on budget = MemAvailable × 0.6  (leave 40% headroom for spikes)
Max gateways ≈ Always-on budget / 180 MB
```

For a typical 7.8 GB server with Docker:
- MemAvailable ≈ 4.9 GB
- Safe budget: ~3 GB (leaving 1.9 GB headroom)
- Max always-on gateways (including main Hermes): ~5-6 total
- **Rule of thumb**: keep named gateways to 3-4 max (main Hermes + 2-3 specialists)

Memory-aware routing: when MemAvailable < 1.5 GB, pause on-demand agent creation and fall back to always-on only.

#### Step 6 — Design the routing matrix

Every user request should map to exactly one agent. Build a table like this and store it in `references/multi-agent-routing.md`:

| User says | Primary agent | Mode | Tool | Notes |
|---|---|---|---|---|
| «напиши код / сделай фичу» | chief-programmer | always-on | Cloud Code (codex) | GP пишет ТЗ, запускает Codex на DeepSeek |
| «проверь код» | critic | on-demand | delegate_task | Критик ревьюит, GP фиксит |
| «найди библиотеку для X» | scout | on-demand | web_search + GitHub | Ищет, анализирует, оценивает |
| «посчитай / проанализируй» | rlm-analyst | on-demand | Python + RLM | Расчёты, риски, отчёт |
| «сделай бэкап / отчёт» | keeper | cron (daily) | backup + state | Ежедневно в 4:00 |
| «проверь ключи» | master-keys | cron (daily) | vault.py | Ежедневно в 3:00 |
| «напиши текст» | copywriter | on-demand | browser + humanizer | SEO-текст, статья, лендинг |
| «сделай дизайн» | designer | on-demand | impeccable + sketch | Цвета, компоненты, HTML/CSS |
| «оцени идею» | critic (×3) → synthesizer | on-demand → on-demand | chained delegate_task | 3 критика → синтез → итог |
| общий вопрос / административное | main Hermes (default) | always-on | — | Приём запроса, маршрутизация |

**Opportunity Pipeline** (Scout → RLM → approve/reject → HITL):

```mermaid
flowchart LR
    A[Scout finds new tool] --> B{Score > 60?}
    B -->|Yes| C[Write to opportunities.json\nstatus: proposed]
    B -->|No| D[Discard]
    C --> E[RLM Analyst: Risk Score]
    E --> F{Risk Score < 50?}
    F -->|Yes| G[status: approved\n HITL if system update]
    F -->|No| H[status: rejected\nlog reason]
    G --> I[HITL: Telegram buttons\nif update > 1000₽ or deploy]
```

**Model selection by complexity**:

| Complexity | Model | When |
|---|---|---|
| 1 (trivial) | v3 | Status checks, simple confirmations, key verification |
| 2 (normal) | v4-flash | Most coding tasks, text generation, design briefs |
| 3 (complex) | v4-pro | Architecture design, deep analysis, code review |
| 4 (extreme) | r1 | RLM recursion, critical decisions, system migration |

The model is selected based on the `complexity` field in `agent_tasks`. The gateway bot reads this field before dispatching.

Key principle: **Orchestrator-only agents** (critic, synthesizer, copywriter, designer) should always be on-demand. They are specialists called only when their domain is needed. Running them 24/7 wastes memory.

#### Step 7 — Set up gateway processes (always-on agents only)

For agents that need to be always-on:

1. **Check if s6 service already exists**:
   ```bash
   ls /run/service/gateway-<name>/
   ```

2. **Create the run script** if missing. The script must:
   - Set `HERMES_S6_SUPERVISED_CHILD=1`
   - Run as `hermes` user: `hermes -p <name> gateway run`

3. **Remove the `down` file** to activate:
   ```bash
   rm /run/service/gateway-<name>/down
   ```

4. **Verify**:
   ```bash
   ps aux | grep "hermes -p <name>"
   # Should show the gateway Python process
   ```

5. **Check logs**:
   ```bash
   tail -f /opt/data/logs/gateways/<name>/current
   ```

#### Step 8 — Profile cleanup

When consolidating or removing roles:

- **Delete duplicate profiles**: remove the directory and any cron jobs referencing it
- **Fix SOUL.md drift**: two agents with nearly identical SOUL.md (e.g. cto/chief-programmer) must be differentiated or merged
- **Update cron jobs**: any job referencing a deleted profile must be updated to use the survivor
- **Gateway services**: remove s6 service files for deleted profiles:
  ```bash
  rm -rf /run/service/gateway-<deleted-name>
  find /opt/data/logs/gateways/ -name "<deleted-name>" -exec rm -rf {} +
  ```

#### Step 9 — Document the final architecture

After setup, save the architecture to memory and create a comprehensive document (`ARCHITECTURE.md` in the project root):

```markdown
# Multi-agent Architecture

## Modes
- **Orchestrator** (creator's personal chat): full system access
- **Gateway** (supergroup with team): routing + state recording

## Agents
- Always-on: Hermes (default), chief-programmer, keeper, master-keys
- On-demand: rlm-analyst, scout, critic, synthesizer, copywriter, designer
- Invocation: delegate_task for on-demand, cron with profile for scheduled

## Routing
- See `references/multi-agent-routing.md`
- Opportunity Pipeline: Scout → Score → RLM Analyst → approve/reject → HITL
- Model selection: complexity 1→v3, 2→v4-flash, 3→v4-pro, 4→r1

## Memory
- ChromaDB with per-agent namespaces and per-project tags
- Gateway records team decisions to state files
- Agents load personal+project context on each invocation

## Capacity
- 4 always-on gateways use ~850 MB, remaining ~4 GB for spikes
- On-demand agents: max 3 concurrent, paused when MemAvailable < 1.5 GB
```

## Pitfalls

| Pitfall | Workaround |
|---------|------------|
| **Logging section has old format** | Replace the entire legacy line with the standardized $1-$4 block. The old line is `"После выполнения задачи вызови /opt/data/scripts/log_event.sh с параметрами события (тип, описание, результат)."` |
| **Two agents with identical roles** | Pick the canonical name, symlink the other. Do NOT keep both — cron jobs will target the wrong one. |
| **master-keys profile** | DO NOT add log_event.sh or any logging to master-keys. It handles secrets and must remain silent. |
| **File-based event log is malformed JSON** | system_events.log uses LF-separated JSON objects, not a proper JSON array (`[, ... ,]`). Log reading scripts must handle this. |
| **Profile exists as directory but has no cron job** | The agent exists on disk but is never invoked. Either create a cron job or document it as manual-invocation-only. |
| **SOUL.md still references old HITL mechanism** | If hitl_send.py was rewritten, update the call signature in SOUL.md to match the current script's argument order. |
