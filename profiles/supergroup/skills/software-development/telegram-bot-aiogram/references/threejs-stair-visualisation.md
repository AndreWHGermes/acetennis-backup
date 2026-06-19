# Three.js 3D Staircase Visualisation (Mini App)

## Overview

Full 3D staircase model rendered client-side with Three.js + OrbitControls inside a Telegram Mini App. Supports 5 stair types with proper geometry, materials, shadows, and camera positioning.

## Supported Types

| Type Code | Description | 3D Layout |
|-----------|-------------|-----------|
| `straight` | Прямая маршевая | Single flight along Z axis |
| `l_platform` | Г-образная с площадкой | Lower flight down Z → landing → upper flight right along X |
| `l_winder` | Г-образная с забежными | Same, with wedge-shaped winder steps instead of landing |
| `u_platform` | П-образная с площадкой | Lower flight down Z → two landings → upper flight up Z (parallel) |
| `u_winder` | П-образная с забежными | Same, with winder steps in the turn |

## Data Flow

```
Bot (Python)                                Mini App (JS)
     │                                             │
     │  URL params (integer/string only):          │
     │  stairType, height, width, steps,           │
     │  riser, tread, angle, length,               │
     │  lowerSteps, upperSteps, winderSteps,        │
     │  lowerLen, upperLen, material, grade...      │
     │────────────────────────────────────────────> │
     │                                             │
     │  tg.sendData({type: 'request_offer'})       │
     │ <─────────────────────────────────────────── │
```

## Two-View Architecture

### Tab 1: 3D модель — Three.js (interactive)

Scene setup:
```javascript
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setClearColor(0xf5f5f7);
renderer.shadowMap.enabled = true;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, aspect, 0.1, 100);
const controls = new THREE.OrbitControls(camera, renderer.domElement);

// Lighting
const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);  // casts shadows
const hemiLight = new THREE.HemisphereLight(0xffffff, 0x444444, 0.3);

// Ground plane with grid helper
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(20, 20),
  new THREE.MeshStandardMaterial({ color: 0xe8e8ed, roughness: 0.9 })
);
floor.rotation.x = -Math.PI / 2;
```

### Tab 2: Чертёж — Canvas 2D (top view with dimensions)

Drawn client-side from the same integer params. No SVG generation needed.

### Tab 3: Параметры — HTML cards with prices and checks

## 3D Geometry by Type

### Straight (Прямая)
```javascript
// Stringers: two ExtrudeGeometry shapes along diagonal
// Steps: loop i from 0 to steps-1, position at (i*tread, i*riser)
const step = new THREE.Mesh(
  new THREE.BoxGeometry(tread, thick, W),
  stairMaterial
);
step.position.set(i * t + t/2, i * r + thick/2, 0);
```

### L-shaped (Г-образная)
Lower flight along -Z (negative Z direction) from Z=0 to Z=lowerSteps*tread.
Then either:
- landing: flat square at (0, lowerSteps*r, -(lowerSteps-1)*tread)
- winder steps: progressively rotating steps in the corner
Upper flight along +X from X=0 to X=upperSteps*tread, at Z = -(lowerSteps-1)*tread (or winder max).

### U-shaped (П-образная)
Lower flight along -Z from Z=0 to Z=lowerSteps*tread.
Two landings or winder section.
Upper flight along +Z (positive Z direction) at X offset = W*1.5, from Z = upperSteps*tread back toward origin.
Both flights visible in the same view.

## Stringer Generation

Use `THREE.Shape` + `ExtrudeGeometry` for stair stringers:

```javascript
const stringerShape = new THREE.Shape();
const gap = 0.02;
stringerShape.moveTo(-stThick/2 - gap, 0);
stringerShape.lineTo(-stThick/2 - gap + 0.08, 0);
// diagonal along the flight
stringerShape.lineTo(-stThick/2 - gap + 0.08 + len * 0.08/len, h - 0.08);
stringerShape.lineTo(-stThick/2 - gap, h);
stringerShape.lineTo(-stThick/2 - gap, 0);

const extSettings = { steps: 1, depth: stThick, bevelEnabled: false };
const stringer = new THREE.Mesh(new THREE.ExtrudeGeometry(stringerShape, extSettings), stringerMat);
stringer.position.z = -w/2 - stThick/2;  // left side
```

## Materials

| Element | Color | Hex | Use |
|---------|-------|-----|-----|
| Stringers (тетивы) | Dark wood | `0x8B5A2B` | `roughness: 0.7` |
| Steps (ступени) | Light wood | `0xDEB887` | `roughness: 0.6, metalness: 0.1` |
| Landing (площадка) | Light gray | `0xf0f0f0` | `roughness: 0.8` |
| Floor | Light gray | `0xe8e8ed` | `roughness: 0.9` |

## Camera Positioning

Auto-adapt to stair size:

```javascript
function updateCamera(stairGroup) {
  const box = new THREE.Box3().setFromObject(stairGroup);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  
  const maxDim = Math.max(size.x, size.y, size.z);
  const distance = maxDim * 1.8;
  
  controls.target.copy(center);
  camera.position.set(center.x + distance * 0.5, center.y + distance * 0.4, center.z + distance * 0.7);
  controls.update();
}
```

## Canvas 2D Top View

Drawn entirely from integer parameters — no SVG needed.

For each stair type, `drawTopView(cx, cy, sc)` renders. `sc` is the scale factor in **pixels per meter** (NOT mm!).

### CRITICAL: Correct scale calculation

**WRONG — steps invisible on mobile:**
```javascript
// maxDim is magic-pixels-per-meter, divided arbitrarily
maxDim = Math.max(W * 3 + tread * Math.max(lowerSt, upperSt), W * 4) / 3;
const maxDim2 = Math.min(c2dW, c2dH) * 0.7;
drawTopView(w / 2, pad, maxDim2);
// Result: 1 meter = ~1.7 pixels. 270mm tread = 0.46px — invisible!
```

**CORRECT — fit to available canvas space:**
```javascript
// maxDim in MM — the real total size of the staircase
if (sType === 'straight') {
  maxDim = tread * (steps - 1) + W;
} else if (sType === 'l_platform' || sType === 'l_winder') {
  maxDim = Math.max(lowerLenF + W * 0.5, upperLenF + W * 0.5) + W;
} else {
  // U-shaped: two parallel flights + two landings + gap
  maxDim = Math.max(lowerLenF, upperLenF) + W * 2.5;
}

const viewSize = Math.min(availW, availH);
// sc = pixels per meter = (available pixels * 0.7) / total mm * 1000
const sc = (viewSize * 0.7) / Math.max(maxDim, 1) * 1000;
drawTopView(w / 2, pad + 30 + viewSize * 0.15, sc);
```

**Key rule:** `sc` must represent real-world scale: total_mm * sc / 1000 ≈ avail_px * 0.7. For a 3780mm long U-stair on a 360px canvas, sc ≈ 250 px/meter, making a 270mm tread ≈ 67px — clearly visible.

- Straight: long rectangle with step numbers
- L-shaped: vertical flight → corner (landing/winders) → horizontal flight
- U-shaped: vertical flight → corner (landings/winders) → parallel vertical flight

### Size labels for landing platforms

When drawing U-shaped stairs with two platforms, add width labels below each:

```javascript
ctx.fillStyle = '#e53935';
ctx.font = '8px sans-serif';
ctx.fillText('W=' + W.toFixed(0), cx, turnY + stepSz + 12);          // under Пл.1
ctx.fillText('W=' + W.toFixed(0), cx + gap * 0.7, turnY + stepSz + 12); // under Пл.2
```

Dimension lines in red (`#e53935`): L₁ (lower flight), L₂ (upper flight), W (width).

## Pitfalls

1. **Units discrepancy** — Stair data arrives in mm (from bot), Three.js works in meters. Divide ALL dimensions by 1000 before creating geometry. Forgot this? Your staircase is 2700 units wide instead of 2.7m.

2. **ExtrudeGeometry performance** — Each extruded stringer creates many tris. For complex shapes, consider using merged geometry or instancing. For stair Mini Apps under 20 steps, individual meshes are fine.

3. **Nginx location block for stair-mini-app** — Must listen on a SEPARATE port from the calculator-mini-app. Use port 8081 for stairs, 8080 for calculator. They have different entry points and different URL structures. Don't merge them into one location block.

4. **Zero `stairType` = straight fallback** — New URL params (stairType, lowerSteps, upperSteps, winderSteps, lowerLen, upperLen) were added after the initial Mini App was built. If a user opens a stale URL from history, fall back to 'straight' type and compute lower/upper from total steps / 2.

5. **3D model doesn't auto-update on param change** — The Mini App is read-only (params arrive via URL once). If users need to edit and see the 3D update, you need a full SPA architecture with bot callbacks or WebSocket. For the survey → result flow, one-shot rendering is correct.

6. **Canvas 2D redraw on tab switch** — `draw2D()` must be called when the user switches to the Чертёж tab, not just on initial load. Store data in `twoDData` variable and re-draw on tab click.
