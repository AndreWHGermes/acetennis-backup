---
name: tldraw-mobile-canvas
description: Deploy a tldraw canvas page that works on mobile with touch drawing. Touch events, password gate, auto-save.
category: devops
---

# Mobile Canvas — OBSOLETE. Use visualization-canvas instead.

**Both Excalidraw AND tldraw fail on mobile Android Chrome.** The "o.forEach is not a function" error in React makes both libraries produce a white screen after a fraction of a second, even with React 17 UMD.

For mobile canvases, use **pure SVG + vanilla JS** as documented in the `visualization-canvas` skill. No React, no CDN dependencies, zero console errors.

| Approach | Mobile result | Console |
|---|---|---|
| tldraw + React 19 | White screen | `o.forEach is not a function` |
| tldraw + React 18 | White screen | `o.forEach is not a function` |
| Excalidraw 0.17.6 + React 18 | White screen | `o.forEach is not a function` |
| Excalidraw 0.17.6 + React 17 UMD | White screen | `o.forEach is not a function` |
| **Pure SVG + vanilla JS** | **Works** | **0 errors** |

Deployment path: same as before. Container: stairs-frontend, host path: /root/stairs-frontend/schema/, URL: https://app.spbstairs.info/schema/

The old recipe below is preserved for historical reference only. Do NOT use Excalidraw or tldraw for mobile canvases.

---

## Historical recipe (OBSOLETE — use visualization-canvas instead)

## Recipe: Excalidraw

1. **React 18 UMD** (global scripts, NOT ES modules) — Excalidraw needs `window.React`
2. **Excalidraw v0.17.6** from unpkg CDN
3. **NO `excalidrawAPI` callback** — it crashes the component (re-renders during mount)
4. Save data in `onChange` to localStorage key `ex`
5. Demo blocks pre-built as Excalidraw elements

## Template

```html
<script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@excalidraw/excalidraw@0.17.6/dist/excalidraw.production.min.js"></script>
```

```js
var E = window.ExcalidrawLib.Excalidraw;
var root = ReactDOM.createRoot(document.getElementById('root'));
root.render(React.createElement(E, {
  initialData: data,
  onChange: function(elements, appState) {
    localStorage.setItem('ex', JSON.stringify({elements, appState}));
  }
}));
```

## Required element fields

Every Excalidraw element MUST include these fields for proper deserialization:

```json
{
  "versionNonce": <unique_int>,
  "isDeleted": false,
  "seed": <random_int>
}
```

Missing `versionNonce` or `seed` causes silent rendering glitches (blocks don't appear, positions are wrong).

## Pitfalls

### Silent init() crash — the guard-loop pattern

The most reliable init pattern for Excalidraw. Three layers of defense:

1. **Guard loop** — retry if ExcalidrawLib isn't ready yet
2. **setTimeout deferral** — don't render synchronously after DOM mutation
3. **localStorage validation** — reject corrupted data from previous sessions

```js
function init(){
  // Guard: retry if library not loaded
  if(!window.ExcalidrawLib||!window.ExcalidrawLib.Excalidraw){
    setTimeout(init, 200);
    return;
  }
  try{
    var E=window.ExcalidrawLib.Excalidraw, saved=FULL;
    try{
      var s=localStorage.getItem("ex");
      if(s){
        var p=JSON.parse(s);
        if(p&&p.elements&&Array.isArray(p.elements)&&p.elements.length>0&&p.appState)
          saved=p;
      }
    }catch(e){}
    ReactDOM.createRoot(document.getElementById("root"))
      .render(React.createElement(E,{initialData:saved,onChange:save}));
  }catch(e){console.error('init:',e);}
}
```

Call from IIFE with deferred timing:
```js
function go(){ lockDiv.remove(); setTimeout(init, 300); }
```

**Why `setTimeout` matters:** After `lockDiv.remove()`, the DOM reflow hasn't completed. Synchronous `ReactDOM.createRoot().render()` collides with the unfinished reflow. A 200-300ms delay avoids this race condition.

**Why the guard loop matters:** On slow connections or large inline JSON (60KB+), the UMD script tags may not have finished initializing `window.ExcalidrawLib` by the time `init()` fires. The guard loop retries instead of failing silently.

### Corrupted localStorage
If a previous version (e.g., tldraw) wrote data to the same localStorage key, Excalidraw may crash trying to parse it. Always validate:
```js
if(p && p.elements && Array.isArray(p.elements) && p.elements.length > 0 && p.appState)
```

### tldraw touch bug (do not use for mobile)
tldraw v3 on Android Chrome produces **dots instead of lines** when drawing with the pencil tool. Touch→pointer event conversion is unreliable. Excalidraw has its own touch engine that works correctly. Do not attempt to fix tldraw with touch polyfills — they don't work reliably across Android versions.

## What NOT to do (crashes)

- Do NOT use `excalidrawAPI` callback — causes crash
- Do NOT use ES module React with Excalidraw — needs UMD globals
- Do NOT mix tldraw and Excalidraw on same page

## Excalidraw element format (required fields)

Every element MUST have these fields or Excalidraw crashes silently:
```json
{
  "type": "rectangle",
  "version": 1,
  "versionNonce": 1000,
  "isDeleted": false,
  "id": "unique-id",
  "seed": 123456,
  ...
}
```
Missing `versionNonce`, `isDeleted`, or `seed` → white screen with empty exceptions.

## Large schema rendering pitfall

When embedding large inline JSON (150+ elements, 60KB+), the `init()` function's `setTimeout` call often fails silently — no errors, but root div stays empty. This happens because the inline script parsing blocks, and Excalidraw's internal initialization collides with the async rendering cycle.

**Workaround**: If the auto-render fails, call `init()` manually from browser console. For production, keep the schema under 50 elements or split across pages.
- Do NOT call `ReactDOM.createRoot().render()` synchronously after DOM removal — use `setTimeout`
- Do NOT omit `versionNonce`, `isDeleted`, or `seed` from hand-built elements

## Programmatic element generation (Python)

Use the helper pattern in `references/element-builders.py` for building Excalidraw schemas in Python.

## Reference version

Working reference: `/root/stairs-frontend/schema/reference-v1.html` (also at `/opt/data/schema-reference-v1.html`)

## Deployment path

Container: `stairs-frontend` (nginx:alpine)
Host path: `/root/stairs-frontend/schema/index.html`
URL: `https://app.spbstairs.info/schema/`
Password: `12345` (localStorage key `sa`)
Demo blocks saved in localStorage key `ex`
