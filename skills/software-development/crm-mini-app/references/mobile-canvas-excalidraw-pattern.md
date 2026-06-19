# Mobile Canvas: tldraw vs Excalidraw — Decision Log

## When this matters

You need an interactive zoomable/pannable canvas for a business process diagram, flowchart, or whiteboard that works on **Android mobile devices** (Chrome browser, Telegram WebView). The user will draw with their finger.

## TL;DR

**Use Excalidraw, not tldraw.** On Android Chrome, tldraw's pencil tool creates only dots — not lines. Excalidraw works correctly after proper touch-event setup.

## Library Comparison

| Factor | tldraw (v2/v3) | Excalidraw (v0.17) |
|--------|----------------|---------------------|
| Mobile drawing | ❌ Pencil = dots only | ✅ Works |
| Loading | ES modules (importmap) | UMD script tags |
| React dependency | ES module React | Global `window.React` |
| Bundle size | ~2MB | ~1.5MB |
| UI polish | Higher | Good |
| Auto-save | Built-in persistenceKey | Manual localStorage |

## Why tldraw fails on Android

Android Chrome throttles `pointermove` events during touch. tldraw relies on pointer events for drawing. Without explicit `preventDefault()` on `touchstart`, the browser doesn't send `pointermove` reliably — so the pencil registers `pointerdown` (creates a dot) but never `pointermove` (no line).

Both CSS `touch-action: none` AND JS `preventDefault()` on touchstart are required — CSS alone is not enough on Android Chrome.

## Working Setup (Excalidraw)

### 1. Load React as UMD globals FIRST — React 17 REQUIRED

**CRITICAL (2026-06-15): Excalidraw 0.17.6 is INCOMPATIBLE with React 18 on mobile.** Using React 18 causes `o.forEach is not a function` — the canvas renders for a split second, then goes white. The error is in React's internal reconciler (`react.production.min.js`), not in our code. Downgrade to React 17 + `ReactDOM.render()`:

```html
<!-- MUST be UMD, NOT ES module importmap -->
<!-- React 17 — REQUIRED (React 18 breaks Excalidraw 0.17.6 on mobile) -->
<script crossorigin src="https://unpkg.com/react@17/umd/react.production.min.js"></script>
<script crossorigin src="https://unpkg.com/react-dom@17/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@excalidraw/excalidraw@0.17.6/dist/excalidraw.production.min.js"></script>
```

**Pitfall:** If you use ES modules (importmap), `window.React` is undefined, Excalidraw fails silently, and the screen is white with no error.

**Pitfall:** React 18's `ReactDOM.createRoot()` is NOT compatible — use `ReactDOM.render()` (React 17 API).

### 2. Viewport meta (touch-friendly)

```html
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
```

### 3. CSS: touch-action — `none` on canvas

```css
html, body, #root {
  width: 100%; height: 100%;
  overflow: hidden;
  background: #f8f9fa;
  font-family: sans-serif;
}
canvas { touch-action: none !important; }
```

**Pitfall:** Setting `touch-action: manipulation` on `html,body,#root` can interfere with Excalidraw's touch handling on mobile. Always use `touch-action: none` specifically on the canvas element. The `!important` is needed because Excalidraw may set its own touch-action inline.

### 4. Password gate with localStorage persistence

```javascript
if (localStorage.getItem('sa') === '1') {
  lock.remove(); initCanvas(); return;
}
// On successful login:
localStorage.setItem('sa', '1');
```

### 5. Init canvas — NO `excalidrawAPI` (CRASHES)

**PITFALL (2026-06-15):** The `excalidrawAPI` prop callback crashes the Excalidraw React component on mobile. The canvas appears for a split second, then the screen goes white. The error is silent — no console message. **Do NOT use `excalidrawAPI`.**

**PITFALL (2026-06-15): React 18 + Excalidraw 0.17.6 = `o.forEach is not a function` on mobile.** Symptom: schema renders briefly, then white screen. Console shows React internal error. Fix: React 17 + `ReactDOM.render()` (see section 1). The error occurs in React's production reconciler, not in user code.

The fix: use `initialData` for first-load blocks, and rely on `onChange` for persistence.

```javascript
function initCanvas() {
  var ExcalidrawLib = window.ExcalidrawLib;
  var Excalidraw = ExcalidrawLib.Excalidraw;

  // Load saved data, or use demo blocks for first visit
  var initialData = null;
  try {
    var saved = localStorage.getItem('excalidraw-data');
    if (saved) {
      var p = JSON.parse(saved);
      if (p.elements && p.elements.length > 0) initialData = p;
    }
  } catch(e) {}
  if (!initialData) initialData = buildDemoBlocks();

  var root = document.getElementById('root');
  ReactDOM.render(React.createElement(Excalidraw, {
    initialData: initialData,
    // NO excalidrawAPI — it causes blank screen on mobile
    onChange: function(elements, appState) {
      localStorage.setItem('excalidraw-data', JSON.stringify({ elements, appState }));
    },
    UIOptions: {
      canvasActions: { loadScene: false, saveAsImage: true, export: { saveFileToDisk: false } }
    },
    theme: 'light',
    viewModeEnabled: false,
    zenModeEnabled: false,
    gridModeEnabled: false
  }));
}
```

### 6. Programmatic element injection (via initialData, NOT updateScene)

Since `excalidrawAPI` is unavailable (crashes), inject demo blocks via `initialData` on first load, OR overwrite localStorage and force a page reload:

```javascript
function loadDemoBlocks() {
  var data = buildDemoBlocks();
  localStorage.setItem('excalidraw-data', JSON.stringify(data));
  location.reload();  // Excalidraw reads initialData from localStorage on reload
}
```

### 7. Demo button — hide after use, top-right, tiny

User feedback: a large "Загрузить тестовые блоки" button obstructs the canvas. Pattern:

```css
#demo-btn {
  position: fixed;
  top: 8px; right: 8px;
  z-index: 100;
  background: rgba(37,99,235,0.9);
  color: #fff;
  border: none;
  border-radius: 20px;
  padding: 4px 12px;
  font-size: 11px;
  cursor: pointer;
  display: none;       /* hidden by default */
  opacity: 0.85;
}
```

```javascript
// Show button only if canvas is truly empty (no saved data)
if (!initialData || initialData.elements.length === 0) {
  document.getElementById('demo-btn').style.display = 'block';
}

// Hide button once user has elements on canvas
onChange: function(elements, appState) {
  localStorage.setItem('excalidraw-data', JSON.stringify({ elements, appState }));
  if (elements && elements.length > 0) {
    document.getElementById('demo-btn').style.display = 'none';
  }
}
```

## Deployment Pattern (this server)

The CRM is served from a Docker container (`stairs-frontend`, nginx:alpine) with a **read-only** bind mount:

```
Host: /root/stairs-frontend/ → Container: /usr/share/nginx/html (ro)
```

**Pitfall:** `docker cp` fails on read-only mounts. Write directly to the HOST path:

```bash
# Write file on host first
sshpass -p 'PASS' ssh root@HOST 'cat > /tmp/file.html' < local.html
# Copy to bind mount source
sshpass -p 'PASS' ssh root@HOST 'cp /tmp/file.html /root/stairs-frontend/schema/index.html'
# Reload nginx inside container
sshpass -p 'PASS' ssh root@HOST 'docker exec stairs-frontend nginx -s reload'
```

No container restart needed — nginx picks up the new file immediately.

## Element Format (Excalidraw JSON)

For programmatic element creation:

```javascript
var rect = {
  type: "rectangle", version: 1, versionNonce: 1000, isDeleted: false,
  id: "unique-id", fillStyle: "solid", strokeWidth: 2, strokeStyle: "solid",
  roughness: 0, opacity: 100, angle: 0,
  x: 120, y: 100, width: 160, height: 80,
  seed: 100, strokeColor: "#36454f", backgroundColor: "#a5d6ff",
  roundness: { type: 3 },
  groupIds: ["group-name"],
  boundElements: [{ id: "text-id", type: "text" }]
};

var text = {
  type: "text", version: 1, versionNonce: 2000, isDeleted: false,
  id: "text-id", fillStyle: "solid", strokeWidth: 1, strokeStyle: "solid",
  roughness: 0, opacity: 100, angle: 0,
  x: 125, y: 130, width: 150, height: 28,
  seed: 200, strokeColor: "#1a1a1a", backgroundColor: "transparent",
  text: "📥 Лид", fontSize: 15, fontFamily: 1,
  textAlign: "center", verticalAlign: "middle",
  containerId: "unique-id",  // binds text to rectangle
  groupIds: ["group-name"]
};

var arrow = {
  type: "arrow", version: 1, versionNonce: 3000, isDeleted: false,
  id: "arrow-id", fillStyle: "solid", strokeWidth: 2, strokeStyle: "solid",
  roughness: 1, opacity: 100, angle: 0,
  x: 280, y: 140, width: 50, height: 0,
  seed: 300, strokeColor: "#555", backgroundColor: "transparent",
  points: [[0, 0], [50, 0]],
  groupIds: ["group-name"]
};
```

**Critical:** Text elements inside rectangles need `containerId` set to the rectangle's `id`. The text element's `boundElements` is NOT used for this — it's the rectangle that has `boundElements` pointing to the text.
