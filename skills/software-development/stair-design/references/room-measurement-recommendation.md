# Room Measurements → Stair Type Recommendation Algorithm

## Input from Client

The client knows ONLY these measurements:
- **H**: floor-to-floor height (mm)
- **W_opening**: width of stairwell opening (mm)
- **L_opening_top**: length from edge of opening to wall above (mm)
- **L_bottom**: length from first step to wall/corner below (mm)
- (Optional) desired stair width — default 900 mm

The client does NOT know: type, step count, riser height, tread depth.

## Step 1: Determine if multi-flight fits in width

For a U-shaped (П-образная) stair:
```
usable_width = W_opening - 40  // minimum gap between flights
per_stair_width = usable_width / 2
if per_stair_width >= 600:
    U-shaped is POSSIBLE (per_stair_width becomes W_stair)
else:
    U-shaped NOT possible — try L-shaped or straight
```

## Step 2: Try types in priority order

For each type (straight → L-platform → U-platform):
1. Calculate optimal steps via `find_optimal_steps(H, max_length)`
2. For multi-flight: distribute steps (lower ~40%, upper ~60%)
3. Check if total dimensions fit in the opening:
   ```
   straight:  total_length ≤ L_opening * 0.95
   L-shaped:  max(lower_len, upper_len) + W ≤ L_opening * 1.05
   U-shaped:  max(lower_len, upper_len) + W ≤ L_opening * 1.05
   ```
4. Return first type that fits. If none fits, report "no suitable type — widen opening or use spiral".

## Step 3: Present to client

Show all candidates sorted by priority (fits first, then priority).
Label clearly: ✅ fits / ❌ does not fit.
Show required width × length vs available.

## Full reference implementation

```python
# In stair_math.py:

def suggest_stair_type(room: RoomMeasurements) -> list[dict]:
    H = room.floor_height_mm
    W = room.stair_width_mm
    opening_w = room.opening_width_mm
    opening_l = room.opening_length_mm
    candidates = []

    # 1. Прямая
    c = StairConfig(height_mm=H, width_mm=W, stair_type='straight')
    r = solve_stair(c)
    fits = r.total_length <= opening_l * 0.95
    candidates.append({...})

    # 2. Г-образная
    if opening_w >= W * 2.5:
        c = StairConfig(..., stair_type='l_platform')
        r = solve_stair(c)
        total_len = max(r.lower_flight_length, r.upper_flight_length) + W
        fits = total_len <= opening_l * 1.05
        candidates.append({...})

    # 3. П-образная
    if opening_w >= W * 3:
        c = StairConfig(..., stair_type='u_platform')
        r = solve_stair(c)
        total_len = max(r.lower_flight_length, r.upper_flight_length) + W
        fits = total_len <= opening_l * 1.05
        candidates.append({...})

    candidates.sort(key=lambda c: (not c['fits'], c['priority']))
    return candidates
```

## Canvas Scaling — CRITICAL PITFALL

When drawing 2D top view in Canvas, the scale must be calculated correctly:

```javascript
// OUTSIDE drawTopView (in draw2D):
maxDim = max(lowerLen, upperLen) + W * 2.5;  // размер лестницы в мм
viewSize = Math.min(c2dW, c2dH);             // доступные px на экране
sc = (viewSize * 0.7) / Math.max(maxDim, 1) * 1000;  // px на метр

// CALL with calculated sc:
drawTopView(w/2, padding, sc);

// INSIDE drawTopView(cx, cy, px_per_meter):
const sc = px_per_meter;  // НЕ ДЕЛИТЬ НА 1000 ЕЩЁ РАЗ!
```

**DO NOT** do `const sc = maxDim / 1000` inside drawTopView — that double-divides and makes steps < 1 pixel.
