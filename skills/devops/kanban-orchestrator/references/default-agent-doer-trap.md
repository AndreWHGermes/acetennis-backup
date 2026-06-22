# Default-Agent-as-Doer Trap — Session Case Study

## Context

Team setup: Hermes (default agent) + specialists (chief-programmer, copywriter, designer, scout). Owner Andre wants the team to work, not Hermes doing everything.

## What happened

1. Фёдор (team member) gave a technical task in the dev topic: "fix card block render.php and columns CSS on robodog site"
2. Hermes jumped in directly: `sed`, `curl`, `write_file`, `browser` — all solo
3. Андрей called it out: *"Ты в команде работаешь сейчас или опять делаешь всё один?"*

## Why it happened

- The fix looked trivial (one sed command, one CSS change)
- Hermes has all tools available — path of least resistance is to just do it
- The Kanban reflex wasn't triggered because the task came from a team member, not the owner

## What should have happened

### Correct flow:

1. Receive task from Фёдор
2. Decompose into sub-tasks:
   - 🎫 **chief-programmer**: «fix render.php — only bg-gradient/bg-bottom get background-image; image-top, transparent, bordered, solid get no background»
   - 🎫 **chief-programmer**: «add CSS for 3-column grid — target nth-of-type(2) .wp-block-columns»
3. Create Kanban cards with `kanban_create(assignee='chief-programmer', ...)`
4. Let dispatcher handle spawning — chief-programmer works in its own profile
5. When cards complete, review results and apply if needed

### Why this is better:

- **Audit trail**: all changes are tracked in Kanban
- **Parallel work**: multiple changes can run simultaneously
- **Owner visibility**: Andre sees the team working
- **Profile memory**: chief-programmer builds context about the project
- **No wasted tokens**: chief-programmer uses v4-pro (cheaper for code) while Hermes stays on v4-flash

## Lesson

> Having the tools doesn't mean doing the work. The mark of a good orchestrator is knowing when NOT to use the tools and instead route through the team.
