# Flow Editor Pattern — SVG Auto-Layout + Dynamic viewBox

Template for a make.com/n8n-style visual process editor that works on mobile without React/CDN dependencies.

## When to use

- User asks for a visual process editor, flowchart, or node-arrow diagram
- 5-10 blocks (agents, process steps, pipeline stages)
- Must work on mobile (Android Chrome / iOS Safari)
- Each block is clickable → modal with details (prompt, input/output, description)

## Design

```
[Tab: Контент-завод] [Tab: Создание сайта] [Tab: Лестницы]  ← process switcher

┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 🔍       │     │ ✍️       │     │ 🎨       │     │ 🔊       │
│ Researcher│ →  │ Writer   │ →  │ Imager   │ →  │ Voicer   │ →
│ Analytics │     │ Content  │     │ Design   │     │ Audio    │
└──────────┘     └──────────┘     └──────────┘     └──────────┘

  ↑ click opens modal:
  ┌──────────────────────────┐
  │ 🔍 Researcher            │
  │ ● Analytics              │
  │ 📋 Description           │
  │ 🧠 Prompt (full text)    │
  │ 📥 Input / 📤 Output     │
  └──────────────────────────┘
```

## Core architecture

- **SVG** (not HTML divs, not Canvas) — vector-sharp at any zoom, native click handling
- **Dynamic viewBox** — computed from block count × (width + gap), no fixed 4000×3000
- **No pan/zoom needed** — SVG fills the viewport, blocks always visible
- **Vanilla JS** — zero dependencies, one HTML file

## Auto-layout algorithm

```javascript
var BLOCK_W = 160;   // block width (px in viewBox coords)
var BLOCK_H = 110;   // block height
var GAP = 50;        // gap between blocks

function layout(blocks) {
  var maxW = svg.clientWidth || 360;
  var needed = blocks.length * (BLOCK_W + GAP) - GAP;
  var cols = blocks.length;

  // Single row if fits, otherwise wrap
  if (needed > maxW - 40) {
    var perRow = Math.max(2, Math.floor((maxW - 40) / (BLOCK_W + GAP)));
    for (var i = 0; i < blocks.length; i++) {
      var r = Math.floor(i / perRow), c = i % perRow;
      blocks[i]._x = 20 + c * (BLOCK_W + GAP);
      blocks[i]._y = 20 + r * (BLOCK_H + GAP + 30);
    }
  } else {
    for (var i = 0; i < blocks.length; i++) {
      blocks[i]._x = 20 + i * (BLOCK_W + GAP);
      blocks[i]._y = 20;
    }
  }
  // Set viewBox to exactly fit content
  svg.setAttribute('viewBox', '0 0 ' + totalW + ' ' + totalH);
}
```

## Block rendering

Each block is an SVG `<g>` group with:
- Rounded `<rect>` with gradient fill + colored stroke
- Top accent bar (4px height, category color)
- Icon emoji (centered, 28px)
- Name (bold, 12px)
- Type label (muted, 10px)
- Input dot (left edge) and output dot (right edge) — colored circles

## Arrows

Between consecutive blocks: SVG `<path>` with `marker-end` arrowhead:
- Horizontal: straight line `M x1 y1 L x2 y2`
- Elbow (when blocks wrap to next row): `M x1 y1 L (x1+hw) y1 L (x1+hw) y2 L x2 y2`

## Process switcher

Top bar with `<button>` tabs. Each tab calls `switchProcess(idx)` which re-lays out blocks and resets viewBox.

## Modal pattern

Glassmorphism modal (same as interactive-schema pattern):
```css
.ov{position:fixed;inset:0;background:rgba(0,0,0,.35);backdrop-filter:blur(4px)}
.m{background:rgba(255,255,255,.96);border-radius:20px;padding:24px;max-width:440px;animation:up .25s}
```

## Data structure

```javascript
var PROCESSES = [
  { name: 'Process Name',
    blocks: [
      { id:'b1', i:'🔍', n:'Name', t:'Type', cat:'research',
        d:'Description text',
        pr:'FULL PROMPT TEXT that this agent/block uses',
        inp:'What comes in', out:'What goes out' }
    ]
  }
];
```

## Deployment (dashboard project)

```bash
cat flow.html | sshpass -p 'ROOT_PASS' ssh root@91.132.57.16 \
  "cat > /var/www/dashboard/flow.html"
```

URL: `http://hermes.91.132.57.16.nip.io:8085/office/flow.html`

Can be embedded in dashboard via `<iframe>`.

## Pitfalls

1. **Fixed viewBox kills mobile.** A 4000×3000 viewBox makes blocks tiny and off-center. Always compute viewBox from block layout.
2. **`window.innerWidth` unreliable on mobile** — address bar and system panels eat space. Use `svg.clientWidth` with fallback.
3. **No CDN, no React** — tldraw and Excalidraw crash on Xiaomi Android 14 Chrome (`o.forEach is not a function`). Pure SVG is the only reliable path for mobile schemas.
4. **Delayed init** — if `<svg>` is inside a flex container that needs layout first, use `setTimeout(render, 200)` so `clientWidth` is available.
