---
name: business-canvas-diagram
description: Build interactive pan/zoom HTML/SVG canvases for business process diagrams — mobile-first, gesture-driven, minimal graphics, clickable blocks with detail modals. Use when the user wants a big canvas for drawing flowcharts, process maps, or architecture diagrams.
version: 1.0.0
---

# Interactive business canvas diagrams

Build SVG-based infinite canvases with pan/zoom gestures for business process mapping. Mobile-first (Android phone/tablet), zero desktop-only code.

## Trigger conditions

Use when the user asks to:
- "нарисовать блок-схему"
- "сделать холст для рисования"
- "построить карту процесса"
- "визуализировать бизнес-процесс"
- build any interactive diagram with pan/zoom

## Design rules (по требованию Андрея)

1. **NO visual effects** — no SVG filters (dropShadow), no gradients, no backdrop-filter/blur, no glassmorphism
2. **Minimal graphics** — colored border + solid fill + text + arrows ONLY
3. **Light background** — #f7f8fa or #fafafa (near white)
4. **Blocks**: white fill (#fff) + colored border (2px), rounded corners (rx=12)
5. **Arrows**: thin gray lines (#ccc or #bbb), 2px stroke
6. **Group frames**: dashed gray border, no fill
7. **Modal**: white background, bottom-sheet animation (slide up), close button

## Canvas architecture

```html
<svg id="cv" viewBox="0 0 4000 3000">        <!-- large coordinate space -->
  <rect width="4000" height="3000" fill="#f7f8fa"/>  <!-- background -->
  <g id="scene">...</g>                        <!-- all content -->
</svg>
<div id="tb">...</div>                         <!-- floating toolbar -->
<div class="ov">...</div>                      <!-- modal overlay -->
```

### Pan & zoom (CSS transform method)

Use CSS `transform` on the SVG element (GPU-accelerated), NOT SVG attribute transforms:

```javascript
var cv = document.getElementById('cv');
// RAF throttle for 60fps:
var rafId = null;
function apply() {
  if (rafId) return;
  rafId = requestAnimationFrame(function() {
    rafId = null;
    cv.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + scale + ')';
  });
}
```

CSS: `#cv { will-change: transform; transform-origin: 0 0; }`

### Gestures on mobile

| Gesture | Action |
|---------|--------|
| 1 finger drag | Pan canvas in any direction |
| 2 finger pinch | Zoom in/out (with center point) |
| Tap block | Open modal with details |

### Pointer + touch event handling

```javascript
// Pan — pointer events
cv.addEventListener('pointerdown', ...);   // start pan
window.addEventListener('pointermove', ...); // pan (skip if pinch active)
window.addEventListener('pointerup', ...);   // end pan

// Pinch zoom — touch events (multitouch)
cv.addEventListener('touchstart', ...);      // detect 2 fingers → init pinch
cv.addEventListener('touchmove', ...);       // calculate zoom from pinch distance
cv.addEventListener('touchend', ...);        // end pinch
```

Key: set `dragging = false` in touchstart when 2 fingers detected to prevent pan/pinch conflict.

### Auto-fit on load

```javascript
function center() {
  var vw = innerWidth, vh = innerHeight;
  var cw = 1850, ch = 750;  // content size
  scale = Math.min(vw/cw, vh/ch) * 0.9;
  if (scale < 0.4) scale = 0.4;  // minimum scale
  tx = (vw - cw * scale) / 2;
  ty = (vh - ch * scale) / 2;
  apply();
}
center();
```

## Password gate (localStorage)

One-time password entry, saved in localStorage:

```javascript
(function(){
  if (localStorage.getItem('auth') === 'ok') return;
  var p = prompt('Пароль');
  if (p === '12345') { localStorage.setItem('auth', 'ok'); return; }
  // show error
})();
```

## Clickable blocks with modals

Each block is an SVG `<g>` with data attribute. Modal opens on tap:

```javascript
document.querySelectorAll('.bl').forEach(function(el) {
  el.addEventListener('click', function(e) {
    e.stopPropagation();
    var id = el.getAttribute('data-b');
    if (id) openModal(id);
  });
});
```

Modal: fixed overlay with bottom-sheet animation (slide up from bottom on mobile).

## Deployment (spbstairs.info pattern)

```
sshpass → scp file to /root/stairs-frontend/ → docker exec stairs-frontend nginx -s reload
```

One-liner:
```bash
sshpass -p 'PASS' ssh root@HOST "cat > /root/stairs-frontend/schema/index.html && docker exec stairs-frontend nginx -s reload" < file.html
```

## Performance notes

- SVG `filter` (dropShadow): **KILLS mobile performance** — never use
- SVG `linearGradient`: perceptible lag on pinch-zoom — avoid
- `backdrop-filter: blur()`: expensive on mobile — avoid
- `will-change: transform`: mandatory for smooth panning
- `requestAnimationFrame` throttle: mandatory — apply() called on every pointermove pixel
- Solid fills + borders: fastest rendering path

## Reference files

| File | Purpose |
|------|---------|
| `templates/canvas-blank.html` | Minimal copy-paste canvas skeleton with auth gate, pan/zoom engine, and toolbar |

## Pitfalls

1. **SVG `<filter>` shadows** — single biggest performance killer on mobile. Use CSS `box-shadow` sparingly or skip entirely.
2. **Pan/pinch conflict** — pointer events fire alongside touch events. Disable pan (`dragging=false`) when pinch detected.
3. **SVG `use` elements with filters** — exponential slowdown. Avoid.
4. **Read-only Docker mount** — files must be written to host path, then nginx reloaded inside container.
5. **Google blocks headless browser login** — don't use browser automation for Gmail/Groq registration. Ask user for codes.
