# Multi-Agent Architecture v2 — Quick Reference

Full document: `/opt/data/ARCHITECTURE_v2.md`

## Two Modes (Channel-Determined)

| Mode | Channel | Role | Access |
|------|---------|------|--------|
| **Orchestrator** | Personal DM | Full admin | Configs, SOUL.md, cron, gateway, vault |
| **Gateway** | Supergroup topic | Router only | Routes to agents by task type |

No code words. Mode is automatic based on WHERE the message arrives.

## 10 Agents

| Emoji | Name | Role | Mode |
|-------|------|------|------|
| 🧠 | Hermes | Orchestrator/Gateway | always-on |
| 👨‍💻 | Chief Programmer | Writes code, uses Cloud Code | always-on |
| 📜 | Keeper | Memory, state, backups | always-on |
| 🔑 | Master Keys | Security, keys in Vault | always-on |
| 🔍 | Scout | Research, Opportunity Score | on-demand |
| 🔬 | RLM Analyst | Calculations, Risk Score | on-demand |
| 🎯 | Critic | Quality evaluation | on-demand |
| 🧩 | Synthesizer | Opinion synthesis | on-demand |
| ✍️ | Copywriter | Texts, articles | on-demand |
| 🎨 | Designer | Design, layouts | on-demand |

## Gateway Response Format

### Single Agent
```
Emoji Name · Role
[Response text]
```

### Multi-Agent (Pipeline)
```
🤖 Участвовали: эмодзи Name (роль) + эмодзи Name (роль)
[Individual contributions]
**Итог:** [summary]
```

## Routing Table

Message type → invoke matching agent. Type determines agent.

## State Persistence

- Keeper writes to `/opt/data/state/project_state.json`
- Agents read project context before invocation
- User decisions in one topic available in other topics of same project

## Models by Complexity

- v3: lightweight (status checks)
- v4-flash: medium (main work, coding)
- v4-pro: complex (architecture, review)
- r1: extreme (RLM analysis)

## Removed Profiles

- CTO (duplicate of chief-programmer, archived at `__archived_cto`)

## Telegram Bot Name

Default: `GermesMCP · Секретарь`. Set via `setMyName` API.
Bot short description: "Секретарь Бизнес-Машины" (setMyShortDescription).
