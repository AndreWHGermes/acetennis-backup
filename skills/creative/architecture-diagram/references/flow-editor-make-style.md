# Flow Editor — Make.com / n8n-style visual process editor

A reusable pattern for building visual process editors with blocks, arrows, and modal inspectors. Built on the SVG transform pan/zoom approach (see `references/interactive-canvas-diagram.md`).

## When to use

- User wants a visual flowchart of processes (agents, pipelines, business logic)
- User wants make.com/n8n-like interface without the server
- User needs clickable blocks with detailed modals (prompts, inputs/outputs)

## Core architecture

```
SVG viewBox="0 0 4000 3000"
├── rect (background)
├── g id="scene" (transform group for pan/zoom)
│   ├── rect (group frame, dashed)
│   ├── text (group label)
│   ├── path (arrows — drawn FIRST, behind blocks)
│   ├── g.bl (blocks — drawn SECOND, on top)
│   └── defs (markers, filters, gradients)
└── script (pan/zoom, modal, process switching)
```

## Block design (make.com style)

Each block: 180×120 rounded rect, gradient fill, color-coded by category.

```
┌─────── 180 ─────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │ ← accent bar (4px, category color)
│                      │
│        🎨            │ ← icon (30px font, centered)
│    Генератор         │ ← name (13px bold)
│   Агент-дизайн       │ ← type (10px muted)
│                      │
│ ●                 ●  │ ← dots: input (left), output (right)
└──────────────────────┘
```

## Color categories

Map agent/block types to semantic colors:

| Category | Stroke | Gradient |
|----------|--------|----------|
| orchestration | `#0052CC` | `url(#g-blue)` |
| research | `#7C3AED` | `url(#g-purple)` |
| creation | `#059669` | `url(#g-green)` |
| analysis | `#D97706` | `url(#g-orange)` |
| infrastructure | `#0D9488` | `url(#g-teal)` |
| entry | `#1E88E5` | `url(#g-blue)` |
| process | `#E65100` | `url(#g-orange)` |
| approval | `#7B1FA2` | `url(#g-purple)` |
| production | `#E91E63` | `url(#g-red)` |
| delivery | `#00838F` | `url(#g-cyan)` |
| done | `#558B2F` | `url(#g-green)` |

## Arrows

Curved paths between blocks. Formula: `from block's right dot → to block's left dot` with control points offset ±40px.

```js
// Path: M x1 y1 C (x1+40) y1 (x2-40) y2 x2 y2
// Label: centered on midpoint, white rect background
```

## Modal (block inspector)

Click on a block → glassmorphism modal slides up from bottom (mobile) or centers (desktop). Modal shows:
- 🎨 Icon + name + type (color dot)
- 📋 Description (text block)
- 🧠 Prompt (monospace, blue bg)
- 🔗 Input / Output (two-column grid)

## Process switching

Top bar with pill buttons. Each process = array of blocks + arrows. `switchProcess(idx)` clears scene and re-renders.

## Pan & zoom

Identical to `interactive-canvas-diagram.md` pattern:
- Single-finger pan via pointer events
- Pinch zoom via two-pointer distance ratio
- Wheel zoom (desktop)
- Toolbar: − / ⊡ / +

## Mobile compatibility

- `touch-action: manipulation` on body
- `pointer-events: auto` set explicitly on SVG block groups
- No React, no CDN libraries — pure SVG + vanilla JS
- Tested on Xiaomi Android 14 Chrome

## Deployment

```bash
cat local.html | sshpass -p 'ROOT_PASS' ssh root@HOST \
  "cat > /var/www/dashboard/flow.html"
```

## Pitfalls

1. **Arrows must be drawn before blocks** in the SVG — otherwise arrowheads show through semi-transparent fills.
2. **Group frame coordinates** must be calculated after all blocks, expanding by padding (30px X, 50px Y top).
3. **Pinch zoom needs coalesced events** — store last 2 pointermove events in a cache array, not just the current event.
4. **Modal close** — add click listener on overlay that checks `e.target === overlay` to close, plus Escape key.
5. **iframe integration** — when embedding in dashboard, set `height:calc(100vh - 200px)` to fill available space.
