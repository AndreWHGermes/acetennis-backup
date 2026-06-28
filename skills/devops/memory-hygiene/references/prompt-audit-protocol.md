# Prompt Audit Protocol — mapping the full stack to files

When you need a complete picture of what loads into your system prompt,
run this 6-step audit. You can't control all components (see memory-hygiene
SKILL.md for the 9-component model), but you CAN enumerate every one.

## Step 1 — Config & env

```bash
# Hermes config
cat ~/.hermes/config.yaml

# Environment (masked by system, but existence tells you there's env-var config)
ls -la /opt/data/.env
wc -c /opt/data/.env
```

## Step 2 — Memory files (components 3-4)

```bash
ls -la /opt/data/memories/
cat /opt/data/memories/USER.md
cat /opt/data/memories/MEMORY.md
```

Key question: which blocks dominate? USER.md >5KB or MEMORY.md >20KB means
cleanup is due (see memory-hygiene main SKILL.md for procedure).

## Step 3 — Active skills (components 5 + 9)

Two sources give different views:

```bash
# A. System-level registry (all registered skills with descriptions)
#    Use skills_list() — this is what Hermes loads for the skills index
skills_list()

# B. Filesystem (agent-created skills live here)
ls /opt/data/skills/*/*/SKILL.md   # all directories under devops/, etc.
```

Cross-reference: the `skills_list()` catalog may be larger than the filesystem
because it includes bundled + hub-installed skills. The filesystem under
`/opt/data/skills/` contains agent-created skills — these are the ones that
curator monitors and cleans.

## Step 4 — Protocols embedded in skills (component 9, active-loadable)

Protocols are skills whose job is to define multi-agent behavior. They load
via skill_view() and their content goes into context. Key ones to inventory:

| Protocol skill | Path | Controls |
|----------------|------|----------|
| supergroup-team-protocol | devops/supergroup-team-protocol | Team structure, voting, pipeline phases |
| agent-routing | devops/agent-routing | system-report.py before each reply, 4-phase flow |
| hdsp-protocol | devops/hdsp-protocol | Distributed system protocol (Core + PC nodes) |
| engineering-culture | devops/engineering-culture | Decision system, 10 laws, Uncertainty Check |
| self-development-cycle | devops/self-development-cycle | Execution Record, post-task learning |
| multi-agent-system | devops/multi-agent-system | Umbrella: absorbed agent-routing, agent-self-improvement, etc. |
| vector-agent-weighting | devops/vector-agent-weighting | fastembed cosine-similarity agent selection |

Protocol discovery query:
```bash
# Find skills that describe themselves as protocols
skill_view('supergroup-team-protocol')
skill_view('agent-routing')
skill_view('hdsp-protocol')
skill_view('engineering-culture')
skill_view('self-development-cycle')
```

## Step 5 — SOUL.md agent profiles (components 1 + 9 context)

Every profile at `/opt/data/profiles/<name>/SOUL.md` is loaded when
`delegate_task` routes to that agent. The root `/opt/data/SOUL.md` is
the baseline persona.

```bash
# Root persona
cat /opt/data/SOUL.md

# All agent profiles
for f in /opt/data/profiles/*/SOUL.md; do
  name=$(basename $(dirname $f))
  lines=$(wc -l < "$f")
  echo "$name: $lines lines"
done
```

Profiles define: role, prohibited actions, tools, self-diagnosis,
and the Continuous Excellence Framework (repeated across all profiles).

## Step 6 — Tool schemas (component 6)

These are loaded by the Hermes framework itself at runtime — you can't
inventory them from the prompt. But you can discover tool presence by
checking the system prompt preamble (the first ~15KB of Persona text
includes tool definitions).

```bash
# Not directly readable — but you can inspect tool scripts
ls /opt/data/tools/*.py | head -30
```

## Consolidated snapshot recipe

The full audit produces a structured registry. The canonical example is
`/opt/data/hermes-prompt-registry.md` (created 2026-06-27) which maps:

- 2 config files
- 2 memory files
- 64 skills (10 key protocols + 54 operational)
- 6 core protocols
- 16 SOUL.md files (1 root + 15 agent profiles)
- ~20 utility scripts

To regenerate: run Steps 1-5 above, then cross-reference results against
the existing registry to detect drift (new skills, deleted profiles,
changed config).
