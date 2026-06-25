---
name: sketch
description: "Throwaway HTML mockups: 2-3 design variants to compare."
version: 1.0.0
author: Hermes Agent (adapted from gsd-build/get-shit-done)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [sketch, mockup, design, ui, prototype, html, variants, exploration, wireframe, comparison]
    related_skills: [spike, claude-design, popular-web-designs, excalidraw]
---

# Sketch

Use this skill when the user wants to **see a design direction before committing** to one — exploring a UI/UX idea as disposable HTML mockups. The point is to generate 2-3 interactive variants so the user can compare visual directions side-by-side, not to produce shippable code.

Load this when the user says things like "sketch this screen", "show me what X could look like", "compare layout A vs B", "give me 2-3 takes on this UI", "let me see some variants", "mockup this before I build".

## When NOT to use this

- User wants a production component — use `claude-design` or build it properly
- User wants a polished one-off HTML artifact (landing page, deck) — `claude-design`
- User wants a diagram — `excalidraw`, `architecture-diagram`
- The design is already locked — just build it

## Reference-driven mockup (user gives a URL + "сделай в этом стиле" / "show mockup")

When the user provides a **live reference URL** and says "make a site in this style, show the mockup", the workflow differs from scratch exploration:

- **1 variant is enough** — the user has already picked a style. Don't produce 2–3 exploratory variants; produce 1 faithful replication.
- **Analyze the reference site first** — don't guess the style from memory.

### Reference site analysis technique

Use `curl` to fetch the HTML, then extract design tokens:

```
curl -sL &lt;url&gt; | grep -i 'fonts.googleapis.com'   # find Google Fonts
curl -sL &lt;url&gt; | grep -E '#[0-9a-fA-F]{3,6}'       # find hex colors (first pass)
curl -sL &lt;url&gt; | grep -i 'font-family'              # font stacks
```

Manual extraction checklist after fetching the full HTML:

1. **Fonts** — look for `<link href="https://fonts.googleapis.com/..."` and `font-family` in inline `<style>` blocks
2. **Color palette** — scan for `color:`, `background:`, `background-color:` with hex/rgb values; note which colors are accents vs backgrounds vs text
3. **Layout structure** — identify the main sections (navbar, hero, features grid, pricing, gallery, FAQ, footer); note grid column counts
4. **Special elements** — carousels/sliders, speech bubbles, hover animations, video embeds, modals
5. **Design stance** — the overall mood: minimal/cinematic/tech/corporate/friendly; note border-radius (sharp vs pill), shadows, animation patterns

### Replication approach

1. Create one self-contained HTML file mimicking the reference site's visual identity
2. Use the same or similar Google Font + matching font weights
3. Replicate the color palette exactly (same hex values for accent, background, text)
4. Mirror the section structure even if content is placeholder
5. Include distinctive visual flair (speech bubbles, animated sections, cards, pricing badges)
6. Open the file in browser, take a screenshot, deliver to user
7. Ask: "Это демка стиля или под конкретную задачу?" — if for a specific business, escalate to the `design-prototyping` or `multi-agent-system` pipeline

### Example (from a real session)

User gives URL `https://l-e-r.ru/` and says "сделай сайт в таком стиле":

- Fetch HTML → identify **Golos Text** font, **#000** background, **#70EF35** accent, **#fff** text
- Sections: navbar → hero with slider + speech bubbles → применение (3-col grid) → фишки → тарифы (3 cards) → галерея → FAQ → footer
- Replicate in a single HTML file, inline CSS, one Google Font `<link>`
- Verify with screenshot via `browser_vision` and deliver
- If vision fails, screenshot path is still available — share directly via MEDIA:`&lt;path&gt;`

## If the user has the full GSD system installed

If `gsd-sketch` shows up as a sibling skill (installed via `npx get-shit-done-cc --hermes`), prefer **`gsd-sketch`** for the full workflow: persistent `.planning/sketches/` with MANIFEST, frontier mode analysis, consistency audits across past sketches, and integration with the rest of GSD. This skill is the lightweight standalone version — one-off sketching without the state machinery.

## Core method

```
intake  →  variants  →  head-to-head  →  pick winner (or iterate)
```

### 1. Intake (skip if the user already gave you enough)

Before generating variants, get three things — one question at a time, not all at once:

1. **Feel.** "What should this feel like? Adjectives, emotions, a vibe." — *"calm, editorial, like Linear"* tells you more than *"minimal"*.
2. **References.** "What apps, sites, or products capture the feel you're imagining?" — actual references beat abstract descriptions.
3. **Core action.** "What's the single most important thing a user does on this screen?" — the variants should all serve this well; if they don't, they're just decoration.

Reflect each answer briefly before the next question. If the user already gave you all three upfront, skip straight to variants.

### 2. Variants (2-3, never 1, rarely 4+)

Produce **2-3 variants** in one go. Each variant is a complete, standalone HTML file. Don't describe variants — build them. The point is comparison.

Each variant should take a **different design stance**, not different pixel values. Three good variant axes:

- **Density:** compact / airy / ultra-dense (pick two contrasting poles)
- **Emphasis:** content-first / action-first / tool-first
- **Aesthetic:** editorial / utilitarian / playful
- **Layout:** single-column / sidebar / split-pane
- **Grounding:** card-based / bare-content / document-style

Pick one axis and pull apart from it. Two variants that differ only in accent color are wasted effort — the user can't distinguish them.

**Variant naming:** describe the stance, not the number.

```
sketches/
├── 001-calm-editorial/
│   ├── index.html
│   └── README.md
├── 001-utilitarian-dense/
│   ├── index.html
│   └── README.md
└── 001-playful-split/
    ├── index.html
    └── README.md
```

### 3. Make them real HTML

Each variant is a **single self-contained HTML file**:

- Inline `<style>` — no build step, no external CSS
- System fonts or one Google Font via `<link>`
- Tailwind via CDN (`<script src="https://cdn.tailwindcss.com"></script>`) is fine
- Realistic fake content — actual sentences, actual names, not "Lorem ipsum"
- **Interactive**: links clickable, hovers real, at least one state transition (open/close, filter, toggle). A frozen static image is a worse spike than a sloppy animated one.

Open it in a browser. If it looks broken, fix it before showing the user.

**Verify variants visually — use Hermes' browser tools.** Don't just write HTML and hope it renders; load each variant and look at it:

```
browser_navigate(url="file:///absolute/path/to/sketches/001-calm-editorial/index.html")
browser_vision(question="Does this layout look clean and readable? Any visible bugs (overlapping text, unstyled elements, broken images)?")
```

`browser_vision` returns an AI description of what's actually on the page plus a screenshot path — catches layout bugs that pure source inspection misses (e.g. a font import that silently failed, a flex container that collapsed). Fix and re-navigate until each variant looks right.

#### Vision fallback: programmatic layout verification

When `browser_vision` fails (unavailable model, quota, or API error), use `browser_console` with `getBoundingClientRect()` to verify layout geometry. This also catches "floating" elements — a common user complaint (elements "разбегаются"/"поплыли").

Run after `browser_navigate`:

```
browser_console(expression="(function(){
  const result = [];
  // Check all blocks have identical width + x-start
  const blocks = document.querySelectorAll('.block, .section, main > *');
  let ref = null;
  blocks.forEach(function(b, i) {
    var r = b.getBoundingClientRect();
    if (i === 0) ref = {w: r.width, x: r.left};
    result.push('#' + i + ': w=' + Math.round(r.width) + ' x=' + Math.round(r.left) + ' top=' + Math.round(r.top) + (ref && (r.width !== ref.w || r.left !== ref.x) ? ' *** MISALIGNED' : ''));
  });
  // Check CTA/primary button fills its container width
  var btn = document.querySelector('.cta, .btn, .btn-primary, [class*=btn]');
  if (btn) {
    var br = btn.getBoundingClientRect();
    var pr = btn.parentElement.getBoundingClientRect();
    result.push('Button: w=' + Math.round(br.width) + ' parent w=' + Math.round(pr.width) + (br.width < pr.width - 4 ? ' *** NOT FULL WIDTH' : ''));
  }
  // Check grid items align
  var grid = document.querySelector('[class*=grid]');
  if (grid) {
    var items = grid.children;
    if (items.length > 1) {
      var r0 = items[0].getBoundingClientRect();
      var r1 = items[1].getBoundingClientRect();
      result.push('Grid items: h0=' + Math.round(r0.height) + ' h1=' + Math.round(r1.height) + ' gap=' + Math.round(r1.left - r0.right));
    }
  }
  return result.join('\\n');
})()")
```

Key checks that catch "floating" layout bugs:
1. **All content blocks start at same X** — if any block has a different left edge, padding/margin is inconsistent
2. **Primary CTA button width matches parent** — buttons should be `display: block; width: 100%` on mobile, not `inline-block` which lets them shrink
3. **Grid items have uniform heights** — unequal heights mean flex/grid alignment is off
4. **Sticky/fixed bars don't overlap content** — verify `wrapper` has `padding-bottom` >= sticky bar height

#### Layout stability rules for mockups (anti-float)

Users will reject mockups where elements "разбегаются" (wander/floating). Enforce these in every mockup HTML:

1. **Universal box-sizing**: `*, *::before, *::after { box-sizing: border-box; }` — without this, padding expands elements beyond their grid
2. **Block-width CTA buttons**: Primary buttons on mobile MUST be `display: block; width: 100%` (or `width: 100%; max-width: 100%`). Never `display: inline-block` with auto-width — they collapse to content width and look broken
3. **Uniform block widths**: All card/block sections should have identical `width` (check with scrollbar accounting: `getBoundingClientRect().width` excludes scrollbar, `offsetWidth` includes it). Use a shared wrapper class
4. **Fixed heights for grid items**: When grid items have varying content, set `min-height` or `height` to keep them aligned. Unequal card heights in a 2-column grid look "разъехались"
5. **Fixed bottom bars**: Sticky CTA bars need explicit `padding-bottom` on the main container equal to the bar height + padding
6. **Select/input uniformity**: Form controls need explicit `height` (not just padding) so they align in rows. Use `height: 46px` or similar fixed value
7. **Test at the mockup viewport**: Constrain `max-width` to ~420px for mobile mockups so the view emulates a phone screen. Verify at both 420px and wider to catch responsive breakage

Always run the programmatic geometry check before sending screenshots to the user. A user who sees "поплыло" will lose confidence in the mockup.

Quick-reference JS snippets for the three most common checks are in `references/layout-verification.md` — block uniformity, CTA width, and grid alignment.

**Default CSS reset + system font stack** for fast starts:

```html
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
                 "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    color: #1a1a1a;
    background: #fafafa;
    line-height: 1.5;
  }
</style>
```

### 4. Variant README

Each variant's `README.md` answers:

```markdown
## Variant: {stance name}

### Design stance
One sentence on the principle driving this variant.

### Key choices
- Layout: ...
- Typography: ...
- Color: ...
- Interaction: ...

### Trade-offs
- Strong at: ...
- Weak at: ...

### Best for
- The kind of user or use case this variant actually serves
```

### 5. Head-to-head

After all variants are built, present them as a comparison. Don't just list — **opinionate**:

```markdown
## Three takes on the home screen

| Dimension | Calm editorial | Utilitarian dense | Playful split |
|-----------|----------------|-------------------|---------------|
| Density   | Low            | High              | Medium        |
| Primary action visibility | Low | High | Medium |
| Scan-ability | High | Medium | Low |
| Feel | Calm, trusted | Sharp, tool-like | Inviting, energetic |

**My take:** Utilitarian dense for power users, calm editorial for content-forward audiences. Playful split is weakest — tries to do both and commits to neither.
```

Let the user pick a winner, or combine two into a hybrid, or ask for another round.

## Theming (when the project has a visual identity)

If the user has an existing theme (colors, fonts, tokens), put shared tokens in `sketches/themes/tokens.css` and `@import` them in each variant. Keep tokens minimal:

```css
/* sketches/themes/tokens.css */
:root {
  --color-bg: #fafafa;
  --color-fg: #1a1a1a;
  --color-accent: #0066ff;
  --color-muted: #666;
  --radius: 8px;
  --font-display: "Inter", sans-serif;
  --font-body: -apple-system, BlinkMacSystemFont, sans-serif;
}
```

Don't over-tokenize a throwaway sketch — three colors and one font is usually enough.

## Interactivity bar

A sketch is interactive enough when the user can:

1. **Click a primary action** and something visible happens (state change, modal, toast, navigation feint)
2. **See one meaningful state transition** (filter a list, toggle a mode, open/close a panel)
3. **Hover recognizable affordances** (buttons, rows, tabs)

More than that is over-engineering a throwaway. Less than that is a screenshot.

## Frontier mode (picking what to sketch next)

If sketches already exist and the user says "what should I sketch next?":

- **Consistency gaps** — two winning variants from different sketches made independent choices that haven't been composed together yet
- **Unsketched screens** — referenced but never explored
- **State coverage** — happy path sketched, but not empty / loading / error / 1000-items
- **Responsive gaps** — validated at one viewport; does it hold at mobile / ultrawide?
- **Interaction patterns** — static layouts exist; transitions, drag, scroll behavior don't

Propose 2-4 named candidates. Let the user pick.

## Output

- Create `sketches/` (or `.planning/sketches/` if the user is using GSD conventions) in the repo root
- One subdir per variant: `NNN-stance-name/index.html` + `README.md`
- Tell the user how to open them: `open sketches/001-calm-editorial/index.html` on macOS, `xdg-open` on Linux, `start` on Windows
- Keep variants disposable — a sketch that you felt the need to preserve should be promoted into real project code, not curated as an asset

**Typical tool sequence for one variant:**

```
terminal("mkdir -p sketches/001-calm-editorial")
write_file("sketches/001-calm-editorial/index.html", "<!doctype html>...")
write_file("sketches/001-calm-editorial/README.md", "## Variant: Calm editorial\n...")
browser_navigate(url="file://$(pwd)/sketches/001-calm-editorial/index.html")
browser_vision(question="How does this look? Any obvious layout issues?")
```

Repeat for each variant, then present the comparison table.

## Attribution

Adapted from the GSD (Get Shit Done) project's `/gsd-sketch` workflow — MIT © 2025 Lex Christopherson ([gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done)). The full GSD system ships persistent sketch state, theme/variant pattern references, and consistency-audit workflows; install with `npx get-shit-done-cc --hermes --global`.
