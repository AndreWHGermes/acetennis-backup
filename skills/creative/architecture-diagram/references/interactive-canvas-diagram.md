# Interactive Canvas Diagram Template

Two approaches: **Canvas 2D** (simpler, no click events) or **SVG transform** (recommended — clickable blocks, modals, glassmorphism). Use SVG for any diagram with interactive elements (tappable blocks, modal dialogs, group frames, legends).

## SVG Transform Approach (RECOMMENDED)

Use `transform="translate(tx,ty) scale(s)"` on an SVG `<g>` group. All blocks are SVG elements — native click handling, crisp at any zoom, no manual font sizing.

### Core pattern

```html
<svg id="cv" viewBox="0 0 4000 3000">
  <rect width="4000" height="3000" fill="#e8edf5"/>
  <g id="scene">
    <!-- Blocks, arrows, groups placed in viewBox coordinates -->
    <g class="bl" data-b="lid">
      <rect x="30" y="100" width="180" height="110" rx="14" fill="url(#g-blue)" stroke="#1E88E5"/>
      <text x="120" y="142" text-anchor="middle" font-size="30">📥</text>
    </g>
  </g>
  <defs>
    <filter id="sh"><feDropShadow dx="0" dy="3" stdDeviation="6" flood-opacity=".10"/></filter>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7"
      orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#999"/></marker>
    <!-- Gradient fills for glassmorphism -->
    <linearGradient id="g-blue" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E3F2FD"/><stop offset="100%" stop-color="#BBDEFB"/>
    </linearGradient>
  </defs>
</svg>
```

### Pan & zoom (pointer events + pinch)

```js
var svg=document.getElementById('cv'), scene=document.getElementById('scene');
var tx=0,ty=0,scale=1,MIN=.25,MAX=3;
var drag=false,px=0,py=0,d0=0,s0=1,pcache=[];

function apply(){scene.setAttribute('transform','translate('+tx+','+ty+') scale('+scale+')');}

function fit(){ // Auto-fit to viewport
  var ww=window.innerWidth,wh=window.innerHeight;
  scale=Math.min(ww/4000,wh/3000,.8);
  tx=(ww-4000*scale)/2;ty=(wh-3000*scale)/2;apply();
}

// Single-finger pan, two-finger pinch via pointer events + coalesced event cache
svg.addEventListener('pointerdown',function(e){
  if(e.target===svg||e.target.id==='bg'){drag=true;px=e.clientX;py=e.clientY;d0=0;s0=scale;}
});
svg.addEventListener('pointermove',function(e){
  if(!drag)return;pcache.push(e);
  while(pcache.length>2)pcache.shift();
  if(pcache.length===2){ // Pinch: two pointers
    var d=Math.hypot(pcache[1].clientX-pcache[0].clientX,pcache[1].clientY-pcache[0].clientY);
    if(!d0){d0=d;return}
    var ns=s0*d/d0,rs=ns/scale,cx=(pcache[0].clientX+pcache[1].clientX)/2,cy=(pcache[0].clientY+pcache[1].clientY)/2;
    tx=cx-rs*(cx-tx);ty=cy-rs*(cy-ty);scale=ns;
  }else{tx+=e.clientX-px;ty+=e.clientY-py;px=e.clientX;py=e.clientY;}apply();
});
svg.addEventListener('pointerup',function(){drag=false;d0=0;pcache=[];});
```

### Clickable blocks → modal

Each block is an SVG `<g class="bl" data-b="id">`. Click opens a glassmorphism modal with structured data:

```js
var D={lid:{icon:'📥',title:'Лид',sub:'Входящий звонок',b:'b-blue',bt:'Воронка',
  f:[['Кто','Менеджер'],['Что','Фиксация: имя, телефон, источник.']]}};
function o(id){var b=D[id]; /* populate modal DOM */ document.getElementById('ov').classList.add('on');}

document.querySelectorAll('.bl').forEach(el=>{
  el.addEventListener('click',e=>{e.stopPropagation();o(el.getAttribute('data-b'));});
});
```

### localStorage password (ask once)

```js
(function(){
  if(localStorage.getItem('auth')==='ok')return;
  if(prompt('Пароль')==='12345'){localStorage.setItem('auth','ok');return}
  document.body.innerHTML='<h2>Неверный пароль</h2>';
})();
```

### Group frames (dashed rectangles around clusters)

```html
<rect class="gr" x="20" y="55" width="1200" height="230" stroke="#90A4AE" opacity=".4"/>
<text x="32" y="74" font-size="11" font-weight="700" fill="#90A4AE">📍 ВОРОНКА ПРОДАЖ</text>
```
```css
.gr{fill:none;stroke-width:2;stroke-dasharray:10 5;rx:18}
```

### Toolbar (floating bottom center)

```html
<div id="tb" style="position:fixed;bottom:16px;left:50%;transform:translateX(-50%);display:flex;gap:6px;
  background:rgba(255,255,255,.85);backdrop-filter:blur(12px);border-radius:24px;padding:8px 14px;">
  <button id="btMinus">−</button><button id="btHome">⊡</button><button id="btPlus">+</button>
</div>
```

### Modal (glassmorphism, slides up from bottom on mobile)

```css
.ov{display:none;position:fixed;inset:0;z-index:1000;background:rgba(0,0,0,.32);backdrop-filter:blur(4px);
  align-items:flex-end;justify-content:center;padding:12px}
.ov.on{display:flex}
.m{background:rgba(255,255,255,.9);backdrop-filter:blur(20px);border-radius:20px 20px 8px 8px;
  padding:22px 16px;max-width:420px;width:100%;animation:up .25s ease-out;max-height:80vh;overflow-y:auto}
@keyframes up{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:translateY(0)}}
```

## Color Palette

| Role | Stroke | Background | Gradient ID hint |
|------|--------|------------|------------------|
| Entry/Lead | `#1E88E5` | `#E3F2FD` | `g-blue` |
| Actions/Process | `#E65100` | `#FFF3E0` | `g-orange` |
| Documents/Outputs | `#2E7D32` | `#E8F5E9` | `g-green` |
| Approval | `#7B1FA2` | `#F3E5F5` | `g-purple` |
| Contracts/Legal | `#C62828` | `#FFEBEE` | `g-red` |
| Production | `#E91E63` | `#FCE4EC` | `g-pink` |
| Delivery/Logistics | `#00838F` | `#E0F7FA` | `g-cyan` |
| Installation | `#4E342E` | `#EFEBE9` | `g-brown` |
| Completion | `#558B2F` | `#F1F8E9` | `g-lime` |

## Deployment (stairs-frontend on this server)

```
sshpass -p 'ROOT_PASS' ssh root@91.132.57.16 \
  "cat > /root/stairs-frontend/schema/index.html && docker exec stairs-frontend nginx -s reload" \
  < local.html
```

URL: `https://app.spbstairs.info/schema/index.html` (or `https://app.spbstairs.info/schema/`).
Caddy on the host proxies `app.spbstairs.info → localhost:8760`, and `stairs-frontend` (nginx:alpine) serves from `/usr/share/nginx/html` (bind-mounted from `/root/stairs-frontend/` on host, read-only).

## Common Pitfalls

1. **Line numbers from read_file.** Never deploy the output of `read_file` directly — it has `LINE_NUM|content` prefixes. Always use `write_file` or `execute_code` to write clean content, then deploy from the written file.
2. **Dark background on canvas.** Set `fill="#e8edf5"` on the background `<rect>` and `background:#e8edf5` on `<style>body`. Without both, gaps show the browser's default white.
3. **Missing viewBox.** The SVG MUST have `viewBox="0 0 W H"` for the transform-based pan/zoom to work correctly. The larger the viewBox, the more space for blocks (recommend 4000×3000 minimum).
4. **Blocks not clickable on mobile.** SVG `<g>` elements need `style.pointerEvents='auto'` explicitly set via JS, otherwise touch events won't fire in some browsers.
5. **Container read-only mount.** `stairs-frontend` mounts `/root/stairs-frontend` as `Mode: ro`. Copy files to the host path first, then reload nginx. Don't try `docker cp` into the container.
6. **Fixed 4000×3000 viewBox kills mobile for small diagrams.** When the diagram has only 3-10 blocks spread across 1500px in a 4000px viewBox, the blocks become tiny and off-center on mobile. For small processes, use **auto-layout + dynamic viewBox** — see `references/flow-editor-auto-layout.md`. Reserve the fixed canvas for 15+ block schemas.
