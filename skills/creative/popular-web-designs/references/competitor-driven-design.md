# Competitor-Driven Design Methodology

## Anti-Pattern: Same Template, Different Colors

The user notices when sites share the same HTML skeleton. Three consecutive designs
(Саблинские пещеры, робот-собака v1 dark, робот-собака v2 Notion) were rejected
because they all used the same structural flow:

```
header → hero (text left + image right) → stats row → tariff cards → event grid →
features → gallery → about → FAQ → contact → CTA banner → footer
```

Each iteration only changed colors (Neon Lab → dark cyberpunk → Notion warm).
**This is detected instantly and causes frustration.**

## The Fix: Competitor Research + DESIGN.md First

### Step 1 — Research (via Scout agent)
Before any HTML, find 5-10 real competitor/industry sites. Study:
- Actual structure (NOT guessing what structure to use)
- Unique design decisions (blobs, glass headers, diagonal layouts, overlapping cards)
- What each site does DIFFERENTLY from the default landing page formula

### Step 2 — DESIGN.md (via Designer agent)
From the Scout report, extract non-template structural decisions:
- Instead of sticky header → glass pill centered on screen
- Instead of hero text-left/image-right → robot centered, text in glass overlay
- Instead of 3 cards in a row → waterfall (middle card raised, overlapping neighbors)
- Instead of 2x2 grid → diagonal cascade with CSS rotations
- Instead of static cards → overlapping deck with negative margins

### Step 3 — Spec (via CTO agent)
Turn DESIGN.md into a detailed technical specification (DOM tree, CSS variables,
component structure, animation specs). This becomes the contract for Cloud Code.

### Step 4 — Build (via Cloud Code)
Generate HTML from the spec. Do NOT improvise the structure — follow the spec.

## Key Principle

> If two sites share the same block order and just differ in colors,
> they are the same site to the user. Structure must change.

## Reference: Session 2026-06-19

Scout found 10 real robot-dog rental sites. Key non-template findings:
- **rexrobots.com**: Wave dividers between sections, monochrome
- **robopaws.ru**: Glassmorphism cards, rental/sale toggle
- **corporateentertainmentagency.com**: Magenta→blue gradient hero, image gallery with zoom
- **futurobots.com**: Navy hero, fleet product cards, video grid, "who rents" audience segments
- **rent-robot.ru**: Anchor menu, honest footer CTA ("if you're reading this, you haven't figured out how this robot helps you — let's think together")

Full research: `/opt/data/robot-dog-competitor-analysis.md` (10 sites, 50+ tool calls, detailed per-site structure/palette/UX breakdown).
