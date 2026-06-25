# Migration Manifest Format (User-Given Plan)

A self-contained, sequential execution plan with safety guards. The user provides this; the agent executes it step-by-step.

## Template structure

```markdown
# TITLE — [SCOPE] ([LABEL])

## ЦЕЛЬ
One-sentence goal.

## ПРИНЦИПЫ
- Constraint 1 (e.g. "Use existing mechanisms, no new software")
- Constraint 2 (e.g. "New entities in JSON files")
- Constraint 3

---

## ПОРЯДОК ШАГОВ

### ШАГ 0: [NAME]
1. Verification command(s)
2. Backup command(s)
3. Expected confirmation

### ШАГ 1: [NAME]
Description of what to create/change.
Commands and file contents inline.

### ШАГ N: [NAME]
...

---

## ПЛАН ОТКАТА
If any step fails:
1. Stop execution.
2. Report error to user with details.
3. Restore from backup.
4. Wait for user command.
```

## Key conventions

| Element | Rule |
|---------|------|
| **ШАГ 0** | Always backup. Point of no return. |
| **Confirmation gates** | Explicit: "На шагах X, Y запрашивай моё подтверждение" — the agent pauses and asks before those steps |
| **Failure handling** | Stop → report → rollback → wait. Never continue past a failure. |
| **Language** | If the user writes the manifest in Russian, report progress in Russian too |
| **Files to create** | Include full file content inline in the manifest |
| **Rollback** | Must be a section in the manifest, not improvised |
| **Final report** | Bullet list of what was created/changed |

## Real example

See the original conversation: "MIGRATION MANIFEST v2.0 — HERMES NATIVE" session (2026-06-22) on Telegram.
