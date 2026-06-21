---
name: visualization-canvas
description: Use when the user asks for an interactive canvas, infinite whiteboard, block diagram, or visual schema that they can view and interact with from a mobile phone (Android). Covers tldraw vs custom SVG tradeoffs, deployment pipeline, and common pitfalls.
version: 1.2.0
related_skills:
  - business-canvas-diagram
  - interactive-schema
---

# Визуализация и холсты (canvas/whiteboard) для мобильных

## Когда использовать готовое (tldraw/Excalidraw), а когда чистый SVG

**Для мобильных (Android Chrome) — ЧИСТЫЙ SVG.** Не tldraw, не Excalidraw.

Обе библиотеки проверены в бою на реальном устройстве (Xiaomi, Android 14, Chrome). Результат: схема появляется на долю секунды и пропадает — белый лист. Причины:

| Библиотека | Проблема | Почему |
|---|---|---|
| tldraw v3 + React 18 | `o.forEach is not a function` | React 19 несовместим с tldraw 3; React 18 через esm.sh даёт intermittent ошибки на мобильных |
| Excalidraw 0.17.6 + React 17 | `o.forEach is not a function` | Excalidraw 0.17.6 внутренне несовместим с React 17+18; ошибка не фатальна на десктопе, но роняет canvas на мобильных |
| Excalidraw 0.17.6 + React 18 | То же + `createRoot` API mismatch | Двойная несовместимость |

**Правило:** если холст должен работать на телефоне — только чистый SVG + vanilla JS. Без React, без CDN-зависимостей, без внешних библиотек. Никаких `importmap`, `esm.sh`, `unpkg`.

| | Чистый SVG | tldraw/Excalidraw |
|---|---|---|
| Время до рабочего состояния | 20 минут (один файл) | Часы отладки несовместимостей |
| Мобильная надёжность | 100% (ни одной ошибки) | ~0% (белый лист на всех проверенных) |
| Жесты (pan/pinch) | 30 строк vanilla JS | Из коробки (но не работает) |
| Редактирование пользователем | Только через код | Пользователь сам рисует (теоретически) |
| Зависимости | 0 | React, ReactDOM, CDN, importmap |
| Консоль | 0 errors | `o.forEach is not a function` всегда |

**Когда всё-таки tldraw:** только для десктопного использования, когда пользователю нужно САМОСТОЯТЕЛЬНО рисовать на холсте. Для схем, которые строит агент по диктовку пользователя — SVG.

**Исключение:** если нужна ЖЁСТКО фиксированная схема (нередактируемая, только кликабельные блоки с модалками) — можно сделать на чистом HTML/CSS без canvas-жестов.

## Интеграция tldraw (десктоп)

## SVG-холст для мобильных (основной подход)

Шаблон: один HTML-файл, всё inline. Никаких внешних зависимостей.

```html
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=5,user-scalable=yes">
<title>Холст</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;overflow:hidden;background:#f8f9fa;font-family:-apple-system,sans-serif}
svg{display:block;width:100%;height:100%}
#lock{position:fixed;inset:0;z-index:999;background:#f8f9fa;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px}
#lock input{border:2px solid #d0d5dd;border-radius:12px;padding:14px 20px;font-size:17px;width:240px;text-align:center;outline:none}
#lock button{background:#2563eb;color:#fff;border:none;border-radius:12px;padding:14px 36px;font-size:17px;cursor:pointer;font-weight:600}
</style>
</head>
<body>
<div id="lock">
  <p>🔒 Доступ к холсту</p>
  <input type="password" id="pw" placeholder="Пароль" autofocus>
  <button id="lbtn">Войти</button>
  <p class="err" id="err">Неверный пароль</p>
</div>

<svg id="cv" viewBox="0 0 1400 1200" style="display:none">
  <rect width="1400" height="1200" fill="#f8f9fa"/>
  <!-- Блоки и стрелки здесь -->
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0,0 L10,5 L0,10 Z" fill="#94a3b8"/>
    </marker>
  </defs>
</svg>

<script>
// Пароль
(function(){
  var lock=document.getElementById('lock'),pw=document.getElementById('pw');
  if(localStorage.getItem('sas')==='1'){lock.remove();document.getElementById('cv').style.display='block';return;}
  document.getElementById('lbtn').onclick=function(){
    if(pw.value==='12345'){localStorage.setItem('sas','1');lock.remove();document.getElementById('cv').style.display='block';}
  };
})();

# Touch pan/zoom — native pinch + 1-finger pan
# Key insight: DO NOT fight the browser's native pinch-to-zoom.
# Use `user-scalable=yes` + only handle 1-finger pan + mouse wheel zoom.
var svg=document.getElementById('cv'),vb=svg.viewBox.baseVal,px=0,py=0;
svg.addEventListener('touchstart',function(e){
  if(e.touches.length===1){px=e.touches[0].clientX;py=e.touches[0].clientY;}
});
svg.addEventListener('touchmove',function(e){
  if(e.touches.length===1){
    var dx=px-e.touches[0].clientX,dy=py-e.touches[0].clientY;
    vb.x+=dx*(vb.width/svg.clientWidth);vb.y+=dy*(vb.height/svg.clientHeight);
    px=e.touches[0].clientX;py=e.touches[0].clientY;
  }
});
svg.addEventListener('wheel',function(e){
  e.preventDefault();
  var sc=e.deltaY>0?1.1:0.9;
  var ox=vb.x+e.clientX*(vb.width/svg.clientWidth),oy=vb.y+e.clientY*(vb.height/svg.clientHeight);
  vb.width*=sc;vb.height*=sc;
  vb.x=ox-(ox-vb.x)*sc;vb.y=oy-(oy-vb.y)*sc;
},{passive:false});
</script>
</body>
</html>
```

**Формат блока:**
```svg
<rect x="20" y="80" width="100" height="44" rx="8" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
<text x="70" y="107" font-size="10" font-weight="600" fill="#1e40af" text-anchor="middle">📥 Лид</text>

<!-- Стрелка -->
<line x1="122" y1="102" x2="140" y2="102" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#arr)"/>
```

**Секции:** оборачивать в пунктирный прямоугольник с заголовком:
```svg
<rect x="15" y="50" width="1370" height="160" rx="12" fill="none" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="6,4"/>
<text x="25" y="68" font-size="12" font-weight="700" fill="#64748b">🔄 ЗАГОЛОВОК СЕКЦИИ</text>
```

**Группировка:** `<g transform="translate(x,y)">` для смещения блоков внутри секции — координаты внутри группы считаются от (0,0).

## Пароль и вход

НЕ использовать `prompt()` — блокирует рендеринг на некоторых браузерах.

Правильный паттерн:
```html
<div id="lock">...(HTML-форма)</div>
<div id="root" style="display:none"></div>
<script>
if (localStorage.getItem('auth') === '1') { showApp(); return; }
// иначе показываем форму, при успехе: localStorage.setItem('auth','1'); showApp();
</script>
```

Пароль по умолчанию: `12345`

## Деплой статики на сервер

Контекст: проект stairs, домен spbstairs.info, контейнер stairs-frontend (nginx:alpine, порт 8760), volume mount `/root/stairs-frontend → /usr/share/nginx/html` (read-only).

**Важно:** volume смонтирован как `ro` — `docker cp` не работает. Пиши файл напрямую на хост:

```bash
# 1. Записать HTML на хост (через SSH pipe)
sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16 \
  "cat > /root/stairs-frontend/schema/index.html" < local.html

# 2. Перезагрузить nginx
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 \
  "docker exec stairs-frontend nginx -s reload"
```

Caddy на хосте проксирует `app.spbstairs.info → localhost:8760`.

## Business Canvas Diagrams (SVG Pan/Zoom)

For large business process maps, flowcharts, or architecture diagrams with 8+ blocks that need mobile pan/zoom. Absorbed from `business-canvas-diagram`.

### Design rules (Андрей's requirements)

1. **NO visual effects** — no SVG filters (dropShadow), no gradients, no backdrop-filter/blur, no glassmorphism
2. **Minimal graphics** — colored border + solid fill + text + arrows ONLY
3. **Light background** — #f7f8fa or #fafafa (near white)
4. **Blocks**: white fill (#fff) + colored border (2px), rounded corners (rx=12)
5. **Arrows**: thin gray lines (#ccc or #bbb), 2px stroke
6. **Group frames**: dashed gray border, no fill
7. **Modal**: white background, bottom-sheet animation (slide up), close button

### Canvas architecture

Use CSS `transform` on the SVG element (GPU-accelerated), NOT SVG attribute transforms. RAF-throttle for 60fps. `will-change: transform` mandatory. Solid fills + borders = fastest rendering path.

### Gestures on mobile

| Gesture | Action |
|---------|--------|
| 1 finger drag | Pan canvas in any direction |
| 2 finger pinch | Zoom in/out (with center point) |
| Tap block | Open modal with details |

### Clickable blocks with modals

Each block is an SVG `<g>` with data attribute. Modal opens on tap — fixed overlay with bottom-sheet animation (slide up from bottom on mobile).

### Password gate (localStorage)

One-time password entry, saved in localStorage — use `<div>` overlay instead of `prompt()` (prompt blocks rendering on some mobile browsers).

### Template

`templates/canvas-blank.html` — minimal copy-paste canvas skeleton with auth gate, pan/zoom engine (1-finger pan + 2-finger pinch + wheel zoom), toolbar (±/home buttons), and modal overlay. Ready to populate with SVG blocks.

### Performance notes

- SVG `filter` (dropShadow): **KILLS mobile performance** — never use
- SVG `linearGradient`: perceptible lag on pinch-zoom — avoid
- `backdrop-filter: blur()`: expensive on mobile — avoid
- `will-change: transform`: mandatory for smooth panning
- `requestAnimationFrame` throttle: mandatory — apply() called on every pointermove pixel
- Solid fills + borders: fastest rendering path

### Pitfalls specific to canvas diagrams

1. **SVG `<filter>` shadows** — single biggest performance killer on mobile. Use CSS `box-shadow` sparingly or skip entirely.
2. **Pan/pinch conflict** — pointer events fire alongside touch events. Disable pan (`dragging=false`) when pinch detected.
3. **SVG `use` elements with filters** — exponential slowdown. Avoid.
4. **Read-only Docker mount** — files must be written to host path, then nginx reloaded inside container.

---

## Pitfalls

1. **Ни tldraw, ни Excalidraw не работают на мобильных.** Обе проверены на Xiaomi Android 14 Chrome. Результат: схема появляется на долю секунды → белый лист. Консоль: `o.forEach is not a function`. Это внутренняя несовместимость библиотек с React 17/18 на мобильных JS-движках. Решение: только чистый SVG + vanilla JS.

2. **Excalidraw UMD с React 17 — тоже не панацея.** Даже с React 17 UMD (вместо React 18) ошибка `o.forEach` сохраняется на мобильных. На десктопе не фатальна, на телефоне — белый лист. Проверено 15.06.2026: Excalidraw 0.17.6 + React 17 UMD + `ReactDOM.render()` (старый API) — ошибка та же.

3. **Docker read-only mount не позволяет `docker cp`.** Volume смонтирован как `ro`. Пиши файлы напрямую на хост по пути монтирования (`/root/stairs-frontend/...`): `cat local.html | ssh root@host "cat > /root/stairs-frontend/schema/index.html"`.

4. **read_file + write_file портит HTML.** `read_file()` возвращает контент с номерами строк (`1|`, `2|`). Если передать это в `write_file()` или `patch()` — номера строк попадут в HTML и сломают страницу. Для HTML-файлов используй только `write_file()` с чистым текстом, либо `terminal("cat file")` для чтения сырого содержимого.

5. **SVG touch handlers: `{passive: false}` обязательно.** Без этого `preventDefault()` не работает на Android Chrome. Вешай на сам SVG-элемент: `svg.addEventListener('touchstart', handler, {passive: false})`.

6. **Pinch zoom: отключай одно-пальцевую панораму.** При двух пальцах `pd` (pinch distance) не null → одно-пальцевая панорама игнорируется. Иначе холст дёргается.

7. **Начальный viewBox.** `viewBox="0 0 1400 1200"` — оптимально для схемы с 10+ секциями. При 390px ширине телефона масштаб ~0.28 — блоки 100px становятся ~28px, читаемо.

8. **Минимальный шрифт для мобильных — 9pt.** На планшете 7-8pt нечитаем. Основной текст блоков: 11pt, подписи: 9-10pt, заголовки секций: 13pt. Проверено: пользователь сказал "текст в облаках что ли рисуешь" при 7-8pt.

9. **Родной pinch-to-zoom надёжнее кастомного.** Кастомный pinch (viewBox-манипуляция) ломается на Android при e.preventDefault() на touchstart. Проще отдать зум браузеру (user-scalable=yes) и оставить только 1-finger pan. Плюс mouse wheel zoom для десктопа.

## Overlap with other skills

This skill is the umbrella for interactive canvases and schemas.

- **`interactive-schema`** — HTML/CSS flexbox schemas WITHOUT canvas gestures (for fixed non-editable schemas), plus **flow-editor** (SVG auto-layout + dynamic viewBox), dashboards with glassmorphism design system, and 18+ reference files covering modal patterns, tab consolidation, cloud-code JS pitfalls, and deployment. Use when building dashboards, glass-morphism schemas, or fixed process diagrams where pan/zoom isn't needed.
- **`business-canvas-diagram`** — absorbed into this skill. Its SVG pan/zoom template lives at `templates/canvas-blank.html`.

Готовый пример SVG-холста: `/opt/data/stairs-miniapp/schema/index.html`
Доступен по https://app.spbstairs.info/schema/ (пароль 12345).

## Reference files

| File | Purpose |
|------|---------|
| `references/deploy-stairs-frontend.md` | Deployment commands for stairs-frontend container |
| `references/excalidraw-fallback.html` | Working Excalidraw template with UMD React — use when tldraw touch issues persist |
