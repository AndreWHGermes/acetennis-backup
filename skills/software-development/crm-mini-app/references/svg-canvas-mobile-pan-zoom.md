# SVG Canvas: Mobile Infinite Canvas with Pan & Zoom

## When to Use

When the user needs a **large, pannable, zoomable canvas** for:
- Business process diagrams with many blocks
- Schema/flowchart pages viewed on Android phones/tablets
- Interactive visualizations where the user dictates changes via Telegram and Hermes updates the canvas

NOT for simple linear chains (≤8 blocks) — use static SVG with viewBox instead.

## Architecture

**SVG element with explicit `width/height` (e.g. 3000×2000)**, rendered inside a fixed `<div id="wrap">`. All content lives in a `<g id="scene">` with CSS `transform` for pan/zoom.

```html
<div id="wrap">
<svg id="cv" width="3000" height="2000">
  <rect width="3000" height="2000" fill="#dce3f0"/>
  <g id="scene">
    <!-- all blocks, arrows, text here -->
  </g>
</svg>
</div>
```

JS controls `transform: translate(tx,ty) scale(s)` on `#scene` via:
```js
cv.style.transform = 'translate('+tx+'px,'+ty+'px) scale('+scale+')';
```

## Pan & Zoom Implementation

### One-Finger Pan
```js
cv.addEventListener('pointerdown', function(e){
  dragging = true; lastX = e.clientX; lastY = e.clientY;
  cv.setPointerCapture(e.pointerId);
});
window.addEventListener('pointermove', function(e){
  if(!dragging) return;
  if(initDist > 0) return; // DON'T pan during pinch
  tx += e.clientX - lastX; ty += e.clientY - lastY;
  lastX = e.clientX; lastY = e.clientY;
  apply();
});
window.addEventListener('pointerup', function(){ dragging = false; });
```

### Two-Finger Pinch Zoom
```js
cv.addEventListener('touchstart', function(e){
  if(e.touches.length === 2){
    dragging = false; // DISABLE pan during pinch
    initDist = Math.hypot(
      e.touches[0].clientX - e.touches[1].clientX,
      e.touches[0].clientY - e.touches[1].clientY
    );
    initScale = scale;
  }
}, {passive:true});

cv.addEventListener('touchmove', function(e){
  if(e.touches.length === 2 && initDist > 0){
    var d = Math.hypot(
      e.touches[0].clientX - e.touches[1].clientX,
      e.touches[0].clientY - e.touches[1].clientY
    );
    var ns = initScale * (d / initDist);
    ns = Math.min(MAX, Math.max(MIN, ns));
    var cx = (e.touches[0].clientX + e.touches[1].clientX) / 2;
    var cy = (e.touches[0].clientY + e.touches[1].clientY) / 2;
    var rs = ns / scale;
    tx = cx - rs * (cx - tx);
    ty = cy - rs * (cy - ty);
    scale = ns;
    apply();
  }
}, {passive:true});
```

### Critical: Pan/Pinch Conflict Resolution

The **pointer events AND touch events both fire** on mobile. Without guards:
- Pointerdown sets `dragging = true` when 2 fingers touch
- Touchstart detects 2 fingers, sets `initDist`
- Pointermove and touchmove BOTH fire → pan AND zoom simultaneously → chaos

**Fix:** 
1. `touchstart` with 2 fingers → set `dragging = false`
2. `pointermove` → check `if(initDist > 0) return`

### Mouse Wheel Zoom (Desktop Testing)
```js
cv.addEventListener('wheel', function(e){
  e.preventDefault();
  var ns = scale * (e.deltaY < 0 ? 1.1 : 1/1.1);
  ns = Math.min(MAX, Math.max(MIN, ns));
  var rs = ns / scale;
  tx = e.clientX - rs * (e.clientX - tx);
  ty = e.clientY - rs * (e.clientY - ty);
  scale = ns;
  apply();
}, {passive:false});
```

## Auto-Fit on Load

Center the content (not the whole canvas) in the viewport:

```js
function center(){
  var vw = window.innerWidth, vh = window.innerHeight;
  var cw = 1850, ch = 750; // actual content width/height
  scale = Math.min(vw/cw, vh/ch) * 0.9;
  if(scale < 0.4) scale = 0.4; // don't make blocks invisible
  tx = (vw - cw*scale) / 2;
  ty = (vh - ch*scale) / 2;
  apply();
}
center();
window.addEventListener('resize', center);
```

**Pitfall:** On a 390px phone with 1850px content, scale ≈ 0.19 without min — blocks become 40px wide and invisible. Use `min(0.4)` so they're at least 88px.

## Password with localStorage Persistence

```js
(function(){
  if(localStorage.getItem('auth') === 'ok') return;
  var p = prompt('Пароль');
  if(p === '12345') { localStorage.setItem('auth', 'ok'); return; }
  document.body.innerHTML = '<error page>';
})();
```

User enters password ONCE, never again. Reset: `localStorage.removeItem('auth')`.

## Clickable Blocks with Modals

SVG blocks use `class="block"` with `data-b="id"`:
```html
<g class="block" data-b="lid">
  <rect .../>
  <text .../>
</g>
```

JS:
```js
document.querySelectorAll('.block').forEach(function(el){
  el.addEventListener('click', function(e){
    e.stopPropagation();
    o(el.getAttribute('data-b'));
  });
});
```

Modal: `position:fixed; bottom-sheet animation; backdrop-filter: blur()` for glass effect.

## Floating Toolbar

```html
<div id="tb">
  <button id="btMinus">−</button>
  <span class="zoom-val">100%</span>
  <button id="btPlus">+</button>
  <button id="btHome">⊡</button>
</div>
```

Styled: `position:fixed; bottom:20px; left:50%; translateX(-50%); backdrop-filter: blur(12px); border-radius: 28px`.

## Block Design (Glassmorphism)

```html
<rect rx="16" fill="url(#g-blue)" stroke="#1E88E5" stroke-width="2" filter="url(#sh)"/>
```
- Gradients: `linearGradient` with light colors
- Shadow: `<feDropShadow dx="0" dy="4" stdDeviation="8" flood-opacity=".12"/>`
- Role label: semi-transparent white pill at bottom of block
- Arrows: `<marker>` with `orient="auto-start-reverse"`

## Deployment (Same as CRM Static)

```bash
sshpass -p 'PASS' ssh root@HOST "cat > /root/stairs-frontend/schema/index.html && docker exec stairs-frontend nginx -s reload" < local.html
```

No docker build, no restart — volume mount picks up new file instantly.

## Common Failure Modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| Blocks tiny in top-left corner | `center()` sets scale=1 on 390px screen | Use `Math.min(vw/cw, vh/ch)*0.9` with min threshold |
| Pinch zoom doesn't work | Pointer events consume touch before `touchmove` fires | Set `dragging=false` in `touchstart` when 2 fingers |
| Pan and zoom happen simultaneously | `pointermove` fires during pinch | Guard: `if(initDist>0) return` in pointermove |
| Page shows line numbers (e.g. `131| text`) | Used `read_file()` output as `write_file()` input | Generate content fresh in `execute_code`, never pipe read_file → write_file |
| Password prompt every visit | Not saved to localStorage | Use `localStorage.setItem('auth','ok')` |
| Black/empty background | SVG background rect missing or wrong color | Add `<rect width="..." height="..." fill="#dce3f0"/>` as first element |

## Mobile-Only Directive

When user says "делай только для телефона android, на компьютер не нужна":
- Remove all desktop `@media` queries
- Use `maximum-scale=1, user-scalable=no` in viewport
- Touch-only interaction (no hover effects that need a mouse)
- Modal opens as bottom-sheet (not centered dialog)
- Test on 390px width viewport
