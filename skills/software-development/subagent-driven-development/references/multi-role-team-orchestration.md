# Multi-Role Team Orchestration (Design + Dev Projects)

## Overview

When the user asks you to organise a **multi-role team** with different specialists (analyst, designer, programmer) to build a non-code artifact (dashboard redesign, landing page, prototype), use this pattern.

**Core principle:** Independent roles run in parallel → results are synthesised → implementer uses both outputs.

This is different from the standard 2-stage review pattern (which is for code tasks with spec+quality gates).

## When to Use This Pattern

Use this instead of the standard implement→review pattern when:

- The task involves **different disciplines** (research, visual design, development)
- Roles produce **different types of output** (requirements doc, prototype HTML, production code)
- The user explicitly names **role personas** ("бизнес-аналитик", "дизайнер", "программист")
- Outputs from one role **inform** the next role's work (analyst → designer → developer)

## The Process

### 1. Analyser Task Context

Before delegating, gather enough context yourself:
- Current state of the project (files, URLs, existing code)
- What data/APIs are available
- Constraints (server, tools, dependencies)

### 2. Create a Plan

Write a markdown plan in `.hermes/plans/` BEFORE delegating. The plan defines:
- Roles needed (analyst, designer, programmer)
- What each role produces
- Dependencies between roles
- Acceptance criteria

### 3. Deploy Parallel Expert Tasks

Use `delegate_task` with `tasks` array for parallel, independent roles:

```python
delegate_task(
    tasks=[
        {
            "goal": "Анализ: ...",
            "context": "...",
            "toolsets": ["terminal", "file", "browser", "search", "web"],
        },
        {
            "goal": "Дизайн: ...",
            "context": "...",
            "toolsets": ["terminal", "file", "browser", "search", "web"],
        },
    ]
)
```

**Key context to include for each task:**
- Current state (URLs, file paths, data structure)
- What the role should produce
- Where to save results
- SSH access details if needed
- **Language**: always say "отвечай по-русски" if the user speaks Russian
- Links to relevant existing files

### 4. Verify Results

After parallel tasks complete, verify:
- ✅ Files were actually created (check via terminal/SSH)
- ✅ Content is valid
- ✅ No errors in the output

### 5. Dispatch the Implementer

Create a third task that uses both previous outputs:

```python
delegate_task(
    goal="Разработка: ...",
    context="""
    ## Что уже готово
    1. Аналитик: /path/to/requirements.md
    2. Дизайнер: /path/to/prototype.html
    
    ## Что нужно сделать
    - Use the designer's prototype as base
    - Implement all requirements from analyst
    - ...
    """,
    toolsets=["terminal", "file", "browser", "search", "web"],
)
```

### 6. Final Verification

- Open the result URL in browser
- Check console for JavaScript errors
- Verify all sections render with real data
- Take a screenshot (if vision available)
- Report with a clear before/after comparison table

## Role Templates

### Business Analyst (Бизнес-аналитик)
- **Produces:** requirements.md with user stories, priorities, gap analysis
- **Context needed:** current data sources, existing UI, user personas
- **Key tools:** browser (to view current), terminal (to read files)

### Designer (Дизайнер)
- **Produces:** HTML prototype with new UI/UX (light/neutral theme, animations, charts)
- **Context needed:** current design, brand preferences, required sections, user's theme preference
- **Key tools:** write_file (create prototype), terminal (to copy to server)
- **Recommended stack:** self-contained HTML, CSS variables, Chart.js CDN, **light/neutral theme** (dark themes cause rework — many users reject them)
- **⚠️ Theme default:** Always start with a light/neutral theme (`#F5F7FA` bg, `#FFFFFF` cards, one restrained accent color). Explicitly ask about dark theme preference before using it. Defaulting to dark themes without user confirmation has caused full redesign cycles in real sessions.

### Programmer (Программист)
- **Produces:** production-ready replacement file
- **Context needed:** prototype.html (design), requirements.md (spec), live data API
- **Key tools:** terminal + SSH (to read/write on server), browser (to verify)
- **Backup:** always create `.bak` of original files before replacing

## User Preferences Capture (Dashboard)

From real user sessions, these preferences emerged as **must-know defaults** — always start here unless the user says otherwise:

### Theme
- **Default to light/neutral theme** (`#F5F7FA` background, `#FFFFFF` cards, `#3182CE` or `#4FD1C5` accent). Dark themes have been explicitly rejected in real sessions — do NOT default to dark.
- If unsure, ask: *"Светлая или тёмная тема?"* — one question, not a debate.

### Layout
- **Mobile-first** — compact cards (2 columns on phone), burger menu (☰), minimal padding on small screens
- **Consistent card sizes** — use `> * { height: 100% }` in grids so all cards match regardless of content length
- **Readable fonts** — base 16px, sidebar menu items 15px+, headings 22-24px, never below 13px for body text

### Interaction
- **Collapsible sections** — all section headers should have ▶/▼ toggle with smooth animation. Only the first section ("Сводка") open by default. User explicitly wanted this back from the old version.
- **Info-modals on click** — tapping any metric/sensor card opens a popup with plain-Russian explanation of what it is and why it matters (e.g. *"Оперативная память сервера. Чем больше свободно — тем быстрее работают агенты."*). Close on ✕, click-outside, or Escape. Supply ~18 descriptions covering RAM, CPU, disk, agents, projects, Docker, etc.
- **Filters** — kanban boards should have filter buttons by project, agent, and priority

### Naming
- Dashboard title pattern: `«Дашборд Офис — [Система] — [Подраздел]»`
- Sidebar: brand name + subtitle (e.g. "Дашборд Офис" / "Показатели")

### Content
- **Real data only** — never fake metrics. Always connect to live API.
- **Chart.js** for graphs (line, radar, donut, bar) — loaded from CDN
- **Auto-refresh** every 60 seconds
- **Russian language** for all UI labels and descriptions

### Budget for Iterations
After the first implementer pass, expect 2-3 feedback rounds:
1. Color/theme fix (even with light default, the user may want warmer/cooler tones)
2. Font size adjustments (too small → bump up)
3. Mobile layout tweaks (something doesn't fit)

Capture each correction as a memory entry so the NEXT dashboard redesign starts even closer.

## Pitfalls

- **Don't skip the plan step** — multi-role tasks need clear scope
- **Don't give roles too narrow context** — they need the full picture (current code, data structure, constraints)
- **Don't assume independent roles share context** — each task gets its own isolated subagent
- **Always verify file creation** — subagents may claim success but fail to write (especially SSH targets or remote paths the agent's filesystem can't reach). Verify with `ls -la` or `read_file` over SSH.
- **Language contamination** — subagents default to English unless you say "отвечай по-русски"
- **Designers may add fake data** — instruct them to use real API data structure and to NOT invent metrics
- **Analysts may propose too many changes** — focus on P0/P1 (must-have) requirements
- **Iteration cost** — after the implementer finishes, the user will likely want tweaks (colors, fonts, layout). Budget for 2-3 feedback loops. Capture user preferences (light vs dark theme, font sizes, collapsible sections, info popups) in a skill or reference so the first pass is closer to what they want.
- **SSH file writes** — subagents inside delegate_task cannot `write_file` to remote SSH paths directly. They must either: (a) write locally and copy via `scp`, (b) use `cat > /path` heredoc over SSH, or (c) write to a local path and report the path for the parent to copy.
- **API data structure drift** — when the implementer modifies the data backend (adds new API endpoints), the designer's prototype may reference data fields that don't exist yet. Always align on data contract before implementer starts.
- **Vision verification** — if vision models (Gemini, Ollama) are unavailable, you cannot visually verify the result via `browser_vision`. Fall back to browser console checks, DOM inspection, and sharing the screenshot path as MEDIA for the user to judge.
