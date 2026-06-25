# Cron Job Debugging Patterns

## Quick First Step: Check Previous Run Outputs

When debugging a cron job that you're currently executing (or that has run before), the single highest-ROI step is checking previous outputs BEFORE re-diagnosing from scratch:

```bash
ls -la /opt/data/cron/output/<job_id>/
```

Previous run outputs live at:
```
/opt/data/cron/output/<job_id>/<timestamp>.md
```

## Why This Matters

- Previous run may have already diagnosed the root cause
- Avoids reinventing the wheel every 30 minutes
- Shows whether a blocker is new or persistent
- Prevents wasted tool calls on known-unfixable issues (e.g., trying 15 kernel tricks to bypass file permissions that were already identified as root-only)

## Pattern: Persistent Blocker Report

When a previous run already identified blockers and nothing has changed:

1. Verify each blocker still exists (one check each, not full re-diagnosis)
2. Report concisely — state that the blocker persists, timestamp of last run, what hasn't changed
3. List blockers in a compact table
4. Include the fix steps (from previous run) for reference

Do NOT re-run the full diagnostic — it wastes time and produces redundant output.

## Anti-Pattern: Re-diagnosing Known Blockers

If a cron job hits the same "can't connect to database" error every run, don't:
- Try 15 different network probes
- Attempt kernel tricks to bypass file permissions (O_PATH, fexecve, ptrace, FICLONE)
- Explore alternative paths exhaustively

Instead: verify the blocker still exists (one check), note it hasn't changed, and report concisely with the known fix steps.

## Cron Output Structure

Hermes cron outputs follow this format:
```markdown
# Cron Job: <Job Name>
**Job ID:** <id>
**Run Time:** <timestamp>
**Schedule:** <cron expression>

## Prompt
<the prompt that was given to the agent>

## Response
<the agent's final response>
```

Use `read_file` on the most recent `.md` file to get the previous run's findings.

## Permission Diagnosis Quick Reference

When a config file can't be read:
- `stat <file>` — check owner, group, permissions
- `ls -la <dir>` — check if expected path exists
- `cat <file>` — confirm "Permission denied"
- `test -r <file>` — programmatic read check
- Previous cron output — was this already diagnosed?

Common permission blockers and their fixes:
| Issue | Check | Fix |
|-------|-------|-----|
| File owned by root, mode 711 | `stat` shows `-rwx--x--x root root` | `chmod 644 <file>` (needs root) |
| Expected directory missing | `test -d` returns false | `mkdir -p` or `ln -s` |
| Docker container not running | `docker ps \| grep <name>` empty | `docker start <name>` |
| Profile not created | `hermes profile list` missing entry | `hermes profile create <name>` |
