# Three Block Designs — Card, Slider, Tooltip

## Session: 25-26 June 2026
Developer: Фёдор (@fedorkap)
Approach: Custom Gutenberg blocks (block.json + render.php + wp.* globals)

## BM Card

### Image modes
- **top** — image above content, standard card layout
- **bg-bottom** — image as background, gradient bottom-to-top (opaque at bottom, transparent top), content pinned to bottom with top padding
- **bg-left** — image as background, gradient left-to-right (opaque left, transparent right), content occupies 70% width, right 30% empty

### Settings
- Border width (0-10px), border color (color picker)
- Border radius (0-40px)
- Shadow (boolean toggle)
- Overlay opacity (10-100%, for gradient modes)
- InnerBlocks — can contain any blocks inside

### Editor
- MediaUpload for image selection
- InspectorControls with 3 panels: Изображение, Градиент и наложение, Оформление

## BM Slider

### Settings
- Slides per view: desktop (1-6), tablet (1-4), mobile (1-3)
- Gap between slides (0-60px)
- Autoplay (boolean + speed 1000-10000ms)
- Loop (boolean)
- Arrows (boolean)
- Dots/Pagination (boolean)
- Height (optional, e.g. "400px")

### Frontend
- Library: Splide.js (13KB gzip, loaded from CDN only when block present)
- Init via `data-splide` attribute + frontend JS
- Responsive via Splide breakpoints (1024px tablet, 640px mobile)
- JSON options embedded in `data-splide-options` using `htmlspecialchars(json_encode(...))`

### Critical: JSON quoting in HTML attributes + Splide v4 double-parse bug

```php
// ✅ Correct — use htmlspecialchars + json_encode
// AND use a CUSTOM attribute name (Splide v4 internally reads data-splide-options!)
$json = htmlspecialchars(json_encode($options), ENT_QUOTES, 'UTF-8');
echo '<div data-splide data-bm-slider=\'' . $json . '\'>';

// ❌ Wrong — data-splide-options causes Splide's own JSON.parse to throw "Invalid JSON"
echo '<div data-splide data-splide-options=\\'...\\'>'; // Splide v4 double-parses this
```

**See SKILL.md Pitfall #0 for details on Splide v4 `data-splide-options` bug.

## BM Tooltip / Details

### Two modes
1. **Details mode** — uses `<details>/<summary>` HTML elements, collapsible panel
2. **Tooltip mode** — inline span that shows popup on hover

### Settings
- Summary text (string)
- Open by default (boolean, for Details mode)
- Tooltip mode (boolean switch)

## Grid container (planned, not yet built)

Фёдор wants a container block with these display modes:
1. Not selected (default flow)
2. 2 columns (CSS Grid 2fr 2fr)
3. Horizontal scroll (flex row, overflow-x: auto)
4. Horizontal scroll mini (same but smaller cards)
5. Slider only on mobile (grid on desktop, Splide on mobile)
6. Slider desktop 2 slides
7. Slider desktop 3 slides
8. Slider always
9. Hide on mobile
10. Hide everywhere

This is separate from the slider block — it's a **grid/container mode selector**.
