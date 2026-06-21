# Kanban Setup — Live Commands (19.06.2026)

## First-time initialization

```bash
# 1. Init the board — discovers all profiles automatically
hermes kanban init
# Output: "Discovered N profile(s) on disk: chief-programmer, default, keeper, master-keys, scout, supergroup"

# 2. Set orchestrator profile
hermes config set kanban.orchestrator_profile default

# 3. Create config.yaml for each worker profile
# Minimal config (inherits providers/keys from system config):
cat > ~/.hermes/profiles/scout/config.yaml << 'EOF'
model:
  default: deepseek-v4-pro
  provider: deepseek
EOF
# Repeat for: chief-programmer, master-keys, keeper

# 4. Verify models are set
hermes profile list
# All profiles should show a model, not '—'
```

## Creating and dispatching tasks

```bash
# Create a task
hermes kanban create \
  --assignee scout \
  --body "Task description here" \
  "Task title"

# Manual dispatch (for testing — gateway does this every 60s)
hermes kanban dispatch

# Check status
hermes kanban show t_<task_id>

# List all tasks
hermes kanban list

# Watch task events live
hermes kanban tail t_<task_id>
```

## Auto-retry behavior

- Workers get `max-retries: 2` (default)
- On crash: dispatcher auto-spawns next run within seconds
- Heartbeats every ~60s keep the claim alive
- After exhausting retries: task goes to `blocked`
- Recovery: `hermes kanban unblock t_<id>` then `hermes kanban dispatch`

## Pitfalls encountered

1. **Stopped profiles with no models** — `hermes profile list` shows `—` for model. Fix: create config.yaml with model section.
2. **Worker crash on first run** — normal; auto-retry handles it. Check `hermes kanban show` for run history.
3. **Scratch workspace is ephemeral** — worker output in `/opt/data/kanban/workspaces/t_<id>/` is deleted on completion. Use `--workspace dir:/abs/path` to persist.
