# Quality Gate & UX Review — Tool Inventory

**Source:** Scout research, 19.06.2026
**Last verified:** 19.06.2026

## UX/UI Review Tools (for Designer agent)

### Installed / Available in system

| Tool | Version / Access | What for |
|------|------------------|----------|
| **impeccable** (39K⭐) | skill: designer profile | 44 deterministic design rules. Commands: `/impeccable critique`, `/impeccable audit`, `/impeccable polish`. Checks: contrast, fonts, z-index, margins, motion, colors. |
| **taste-skill** (47K⭐) | skill: designer profile | Anti-slop evaluation. 3 axes: DESIGN_VARIANCE, MOTION_INTENSITY, VISUAL_DENSITY. |
| **better-design** MCP (147⭐) | skill: designer profile | 31 brand themes (OKLCH tokens). WCAG review rules. Checks: hierarchy, spacing, typography, forms. |
| **Playwright** (91K⭐) | `npx playwright` (v1.61.0) | Cross-browser screenshots, device emulation (iPhone/iPad/Desktop). Use for: visual capture → vision model analysis. |
| **Lighthouse** (30K⭐) | `npx lighthouse` (v13.4.0) | Numeric audit: performance, accessibility, SEO, best practices, PWA. Use for: baseline metrics. |
| **Pillow** (12.2.0) | `pip: pillow` | Image processing for screenshot comparison. |

### Recommended UX Review Pipeline

```
1. npx playwright screenshot → 2. vision model analysis (by criteria) → 3. structured report
   or
1. npx lighthouse --output=json → 2. parse scores → 3. report
   or
1. /impeccable critique → 2. taste-skill evaluation → 3. better-design WCAG check → 4. consolidated report
```

### UX Review Checklist (10 heuristic principles)
1. Visibility of system status (loaders, progress, notifications)
2. Match between system and real world (familiar icons, terms)
3. User control and freedom (undo, back, exit)
4. Consistency (fonts, colors, spacing, element behavior)
5. Error prevention (validation before submit, confirmation dialogs)
6. Recognition over recall (all actions visible, no need to remember)
7. Flexibility and efficiency (shortcuts, search, quick actions)
8. Aesthetic minimalism (only what's needed)
9. Help users diagnose errors (clear error messages)
10. Help and documentation (tooltips, FAQ, inline help)

---

## Code Quality Tools

### Already installed

| Tool | Version | What for |
|------|---------|----------|
| **ruff** (48K⭐) | v0.15.10 | Python linter + formatter (replaces flake8/pylint/isort/pyupgrade) |
| **pytest** (9.2⭐) | 9.0.2 | Test framework |
| **eslint** (27K⭐) | via node | JavaScript/TypeScript linter |
| **node** | v22.22.3 | Runtime for JS tools |
| **npm** | 10.9.8 | Package manager |

### Needs installation (~5 min)

| Tool | Stars | Install | What for |
|------|-------|---------|----------|
| **pre-commit** | 15K⭐ | `uv pip install pre-commit` | Framework for pre-commit hooks |
| **bandit** | 8.1K⭐ | `uv pip install bandit` | Python security scanner |
| **mypy** | 20K⭐ | `uv pip install mypy` | Python static type checking |
| **shellcheck** | 39K⭐ | `apt install shellcheck` | Bash script linter |
| **hadolint** | 12K⭐ | `apt install hadolint` | Dockerfile linter |
| **lychee** | 3.7K⭐ | `apt install lychee` | Broken link checker |

### Existing AI Code Review (Hermes skill)

`requesting-code-review` provides:
- Static security scan (secrets, injections, eval, SQLi)
- Baseline test comparison (stash → run → pop → compare)
- Independent reviewer subagent via `delegate_task` (JSON verdict)
- Auto-fix loop (max 2 cycles)
- Commit with `[verified]` prefix

### Future external AI reviewers

| Tool | Stars | Notes |
|------|-------|-------|
| **CodiumAI PR-Agent** | 11.6K⭐ | Best open-source AI code review. CLI + GitHub integration. |
| **reviewdog** | 9.3K⭐ | Wrapper for any linter → inline PR comments. |
| **super-linter** | 10.4K⭐ | All linters in one GitHub Action. |
| **Sourcery** | 1.8K⭐ | Real-time AI code quality suggestions. |

### Recommended .pre-commit-config.yaml

See business-machine skill's `templates/pre-commit-config.yaml` for the full template.

### quality-gate.sh extensions

Current: ruff check, syntax check (node --check, python -m py_compile), Docker build

Add:
```bash
ruff format --check .       # formatting
bandit -r .                 # security
mypy .                      # types (if project uses)
prettier --check .          # JS formatting
hadolint Dockerfile         # Dockerfile
shellcheck scripts/*.sh     # bash
lychee README.md            # broken links
```

### Key insight (19.06.2026)

**Most tools are already available** — either installed (ruff, Playwright, Lighthouse) or already in the Designer profile (impeccable, taste-skill, better-design). The task is **integration**, not acquisition: wire existing tools into a unified pipeline per agent.
