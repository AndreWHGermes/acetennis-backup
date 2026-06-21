# Design Agent Toolkit — Research Results

Date: 19.06.2026 | GitHub search by Scout agent

## Finding: No single "AI design agent" exists on GitHub

The winning approach is **composing** 3 tools:

## Tool 1: pbakaus/impeccable (39K ⭐)

Design critique engine. Installs as a skill via `npx impeccable install`.

**What it does:**
- 23 commands: `/impeccable critique` (UX review), `/impeccable audit` (technical QA), `/impeccable polish` (shipping readiness), `shape`, `distill`, `colorize`, `typeset`, `animate`, etc.
- **44 deterministic detector rules** (no LLM needed!) for AI-generated frontend anti-patterns:
  - Contrast failures (body < 4.5:1, large text < 3:1)
  - Font pairing clashes (two similar fonts)
  - Z-index chaos (arbitrary 999/9999 values)
  - Hero heading ceiling (> 6rem = shouting)
  - Display tracking floor (< -0.04em = cramped)
  - Layout anti-patterns (nested cards, grid when flex works)
  - Motion rules (layout-animate, no reduced-motion, bounce/elastic)
  - Color rules (gray-on-color washout, contrast verification)
- DESIGN.md generation via `/impeccable init`
- Live browser iteration via extension

**Hermes integration:** Copy `skill/SKILL.src.md` → designer profile skill. Reference files go to `reference/`.

## Tool 2: marvkr/better-design (147 ⭐)

MCP server for design tokens + WCAG review.

**What it does:**
- `get-review-rules` — WCAG + visual-design checklist
- `get-ui-principle` — hierarchy, spacing, typography, depth, forms, motion guidance
- `resolve-design-system` — matches product to design theme
- **31 brand-grade themes** with OKLCH tokens: Linear, Stripe, Notion, Vercel, Apple, Airbnb, Figma, Supabase, etc.
- Works with any MCP client

**Hermes integration:** Created as a skill (`better-design`) with embedded design tokens and review rules. Components live at `/opt/data/better-design/components/`.

## Tool 3: Leonxlnx/taste-skill (47K ⭐)

Anti-slop design intelligence.

**What it does:**
- "Gives your AI good taste — stops boring, generic slop"
- Brief inference: reads project signals → infers design direction
- Three dials: DESIGN_VARIANCE (symmetry vs chaos), MOTION_INTENSITY (static vs cinematic), VISUAL_DENSITY (airy vs packed)
- Anti-default discipline: no purple gradients, no Inter+slate-900, no glassmorphism-by-default
- Portable Agent Skills for layout, typography, motion, spacing

**Hermes integration:** Skill file at `skills/taste-skill/SKILL.md`. Copy to designer profile.

## Designer Agent Profile

Created 19.06.2026. Profile: `designer`, model: `deepseek-v4-pro`, 9 skills.

**SOUL.md essence:** Design Director — two phases on every project: (1) DESIGN.md at start, (2) critique → audit → polish at end. Works on websites, PDFs, Word docs, app UIs — anything visual.

**Skills:** impeccable, taste-skill, better-design, claude-design, popular-web-designs, design-md, document-generation, sketch, visual-without-images.

**Gateway:** s6-supervised, auto-started with container.

## Agent vs Skill Decision

**Lesson from 19.06.2026:** Design is an AGENT, not a skill/role. Attempting design «по совместительству» netted «на троечку» and «1000 правок». The user explicitly demanded a dedicated agent.

Decision framework:
- **Agent:** high work volume, unique tools, minimal overlap with existing
- **Skill (role):** occasional, shared tools, significant overlap

## Other Notable Finds (for reference)

| Repo | Stars | What |
|------|-------|------|
| `nexu-io/open-design` | 68K | Full Claude Design alternative, Hermes-compatible |
| `grab/cursor-talk-to-figma-mcp` | 6.8K | Figma ↔ AI MCP bridge |
| `Manavarya09/design-extract` | 3.3K | Extract design systems + CSS audit + WCAG |
| `mizchi/vlmkit` | 2 | Visual regression + AI design audit |
| `southleft/figma-console-mcp-skills` | 51 | WCAG lint + a11y audits |
