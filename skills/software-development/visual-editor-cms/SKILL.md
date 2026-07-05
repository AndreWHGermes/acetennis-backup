---
name: visual-editor-cms
description: |-
  Build a mini CMS with a visual editor: GrapesJS-based section editor OR
  SortableJS-based page builder (Section→Column→Block architecture).
  Covers: PHP API + JSON storage, CRUD API, Docker deployment,
  custom vanilla JS editor with nested container blocks (Section, Columns,
  Cards (single container with children), Grid, Accordion), SortableJS with forceFallback for stable
  cross-container drag-and-drop, container-based block model
  (CONTAINER_TYPES/LEAF_TYPES), 6-dot drag handles (always visible, 44px),
  inline editing (contenteditable), floating navigator toggle (≡ Nav button),
  auth gate with dev-mode toggle (DEV_MODE constant),
  Cyrillic slug transliteration, and critical pitfalls
  (PHP-JS escaping, recursive findBlockById, API block overwrite).
  NOT about WordPress (see wordpress-ops) or page-builder evaluation
  (see page-builder-selection). This is a from-scratch CMS/editor.
tags: [grapesjs, sortablejs, php, cms, docker, json-storage, visual-editor,
  static-site, config, icon-fallback, dnd, lucide, pitfalls, categories,
  colors, callouts, custom-components, accordion, vanilla-js, inline-editing,
  drag-handle, floating-navigator, section-column-block, container-model,
  force-fallback, transliteration, nested-sortable]
---

# Visual Editor CMS — мини-CMS с GrapesJS + PHP

## Когда применять

- Пользователь хочет редактировать страницы/секции сайта через визуальный редактор
- Нужна минимальная CMS без WordPress и базы данных (JSON-файл вместо SQL)
- Сайт состоит из независимых секций/разделов, которые собираются в единую страницу
- Нужно собрать статический index.html из отредактированных секций (кеш для быстрой загрузки)

## Архитектура

```
GrapesJS Editor (браузер)
    ↓ save / load
PHP API (api/sections.php)
    ↓ CRUD
sections.json (файловое хранилище)
    ↓ build
build.php → index.html (статический кеш)
    ↓
Apache/Docker → раздаёт статику посетителям
```

Две точки входа:
- **Админка** — список разделов, сортировка drag-n-drop, добавление/удаление
- **Редактор** — GrapesJS для каждого раздела отдельно

## Data model

### Sections (sections.json)

```json
[
  {
    "id": "fs-first",
    "title": "Первое занятие",
    "category": "main",
    "order": 0,
    "icon": "file-text",
    "iconColor": "green",
    "menuLabel": "",
    "menuDesc": "",
    "html": "<h2 class=\"section-title\">...</h2>",
    "css": ""
  }
]
```

### Categories (categories.json)

```json
[
  {"id": "main", "name": "Основное", "order": 0, "color": "green"},
  {"id": "promo", "name": "Акции", "order": 1, "color": "orange"},
  {"id": "info", "name": "Информация", "order": 2, "color": "gray"}
]
```

### Config (config.json)

```json
{
  "header": {"logo": "🎾", "schoolName": "Школа тенниса", "subtitle": ""},
  "footer": {"enabled": false, "html": ""},
  "contacts": {"enabled": true, "phone": "", "telegram": "", "address": ""},
  "booking": {"enabled": true, "url": ""}
}
```

## API endpoints

### Sections

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/sections.php` | List all sections |
| POST | `/api/sections.php` | Create section (upserts by id) |
| PUT | `/api/sections.php` | Update section fields (partial update by id) |
| PUT + `?rename=NEWID` | `/api/sections.php?rename=NEWID` | Rename section id |
| DELETE | `/api/sections.php?id=X` | Delete section |
| GET | `/api/build.php` | Rebuild static index.html |

### Categories

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/categories.php` | List all categories |
| PUT | `/api/categories.php` | Replace full list `[{id, name, order, color}, ...]` |
| POST | `/api/categories.php` | Add/rename `{id, name, color}` (upsert) |
| DELETE | `/api/categories.php?id=X` | Delete category |

## Admin panel (index.php)

### Structure

- Sidebar: Section list, Categories modal, Site Settings modal, Editor link, Site link
- Main: draggable section cards grouped by collapsible categories
- Modals: Categories (rename, reorder, delete, color picker), Settings (header, footer, contacts, booking), Delete confirmation

### Key JS patterns

#### Section rendering with icons

```js
function render() {
  catOrder.forEach(cat => {
    const items = catSections(cat);
    html += `<div class="cat-section">
      <div class="cat-header" onclick="toggleCat(this)">...
      <div class="cat-zone" data-cat="${cat}" ...>
        ${items.map(s => renderCard(s)).join('')}
      </div>`;
  });
}
```

#### Drag & drop sections between categories

Save the drag target BEFORE calling cleanup:

```js
function onDrop(e) {
  const id = dragId;
  const indicator = document.querySelector('.drop-indicator');
  const beforeEl = indicator?.nextSibling;
  onDragEnd(e); // cleanup - clears dragId, removes indicator
  if (!id || !indicator) return;
  // insert block using saved beforeEl
}
```

#### Save section settings

```js
async function saveEdit() {
  const id = editTargetId;
  const title = document.getElementById('edit-title').value.trim();
  const icon = document.getElementById('edit-icon').value.trim() || 'file-text';
  const menuDesc = document.getElementById('edit-desc').value.trim();
  await fetch('/api/sections.php', {
    method: 'PUT',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({id, title, icon, menuDesc})
  });
}
```

## Editor (editor.html)

### Dual-field editing: main content + fullscreen overlay

When sections have separate content for the visible section-block and the fullscreen overlay (modal), GrapesJS needs to edit **both** fields. The data model stores:
- `html` — content for `.section-block` (visible on page)
- `overlayHtml` — content for `.fullscreen-content` (inside the modal)

#### Loading both fields into GrapesJS

```js
// In loadSection():
var mainHtml = s.html || '';
var overlayPart = '';
if (s.overlayHtml) {
  overlayPart = '<div class="section-block" data-overlay-block style="padding:20px;margin-top:24px;border:2px dashed #3B82F6;border-radius:var(--radius);position:relative">' +
    '<div style="font-size:11px;font-weight:600;color:#3B82F6;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;padding-bottom:8px;border-bottom:1px solid #BFDBFE">📱 Модальное окно (fullscreen)</div>' +
    s.overlayHtml + '</div>';
}
var wrapper = '<div class="section-block" style="padding:20px">' + mainHtml + '</div>' + overlayPart;
editor.setComponents(wrapper);
```

The overlay block uses `data-overlay-block` attribute as a marker, with a dashed blue border and label to distinguish it from the main block.

#### Saving both fields separately

When saving, parse the canvas HTML to extract main and overlay content:

```js
async function save() {
  if (!editor || !currentId) return;
  var h = editor.getHtml();
  var parser = new DOMParser();
  var doc = parser.parseFromString(h, 'text/html');
  var allBlocks = doc.body.children;
  var mainHtml = '', overlayHtml = '';
  for (var i = 0; i < allBlocks.length; i++) {
    var block = allBlocks[i];
    if (block.hasAttribute && block.hasAttribute('data-overlay-block')) {
      // Remove the label before saving
      var label = block.querySelector('[data-overlay-block] > div:first-child');
      if (label && label.style && label.style.fontSize === '11px') label.remove();
      overlayHtml = block.innerHTML.trim();
    } else {
      mainHtml = block.innerHTML.trim();
    }
  }
  var bodyData = {id: currentId, html: mainHtml, css: editor.getCss()};
  if (overlayHtml) bodyData.overlayHtml = overlayHtml;
  await fetch('api/sections.php', {
    method: 'POST',
    body: JSON.stringify(bodyData)
  });
}
```

#### Preserving overlay on HTML apply

When the user manually edits HTML via the code editor, the overlay block must be preserved:

```js
function applyHtml() {
  var h = document.getElementById('htmlEditor').value;
  if (!editor || !currentId) return;
  // Save overlay blocks before replacing
  var comps = editor.getComponents();
  var overlayBlocks = [];
  comps.each(function(c) {
    if (c.getAttributes && c.getAttributes()['data-overlay-block'] !== undefined) {
      overlayBlocks.push(c);
    }
  });
  editor.setComponents('<div class="section-block" style="padding:20px">' + h + '</div>');
  // Re-add overlay blocks
  var newComps = editor.getComponents();
  overlayBlocks.forEach(function(ob) { newComps.add(ob); });
}
```

#### Build pipeline

In `build.php`, use `overlayHtml` for the fullscreen content, falling back to `html`:

```php
$html = $s['overlayHtml'] ?? $s['html'] ?? '';
$blocksHtml .= '<div class="fullscreen-content">' . $html . '</div>';
```

#### Migration

To migrate existing sections from single-field to dual-field:

```python
# Copy html to overlayHtml for all sections
for s in sections:
    s['overlayHtml'] = s.get('html', '')
# Save via PUT API for each section
```

### Block categories

| Category | Blocks |
|----------|--------|
| Секции | Tip (подсказка), Booking link |
| Подсказки | callout-blue/green/orange/gray/red |
| Карточки | price-card, card |
| Сетка | grid-2, grid-3, accordion |

## Build pipeline (build.php)

1. Read sections.json, categories.json, config.json, head.html template
2. Build menu HTML (grouped by category, sorted by order)
3. Build fullscreen section blocks HTML
4. Build header (from config), footer
5. Build JS (openFullscreen, closeFullscreen, accordion toggle, video fallback, swipe-to-close, lucide init)
6. Replace placeholders in head.html template
7. Write output/index.html

Placeholders:

| Placeholder | Replaced with |
|-------------|---------------|
| `MCLASS:SECTION_MENU` | Menu `<ul>` HTML |
| `MSECTIONS:SECTION_BLOCKS` | Fullscreen overlay sections |
| `MSCRIPTS:SCRIPTS_PLACEHOLDER` | `<link>` + `<script>` tags |
| `MHEADER:HEADER_PLACEHOLDER` | Header HTML |
| `MFOOTER:FOOTER_PLACEHOLDER` | Footer HTML |

## Category color system

Each category can have a color preset that affects site hover effects (border, arrow, left-stripe, icon background). Two approaches:

### Approach A: data-cat-color + dynamic CSS in build.php (recommended)

Add `data-cat-color` to menu-category headers and `<li>` items in build.php. Generate per-category CSS dynamically, normalizing named colors to hex for opacity:

```php
function normalizeColor($c) {
    $map = ['gray'=>'#94A3B8','blue'=>'#3B82F6','sky'=>'#0EA5E9',
            'green'=>'#82B343','lime'=>'#A3E635','red'=>'#EF4444',
            'orange'=>'#F97316','purple'=>'#A855F7'];
    return $map[$c] ?? $c;
}
$catColorCss = '';
foreach ($catColors as $cat => $raw) {
    $c = normalizeColor($raw); $light = $c . '20';
    $catColorCss .= ".menu-category[data-cat-color=\"{$raw}\"]::before{background:{$c}}"
        . "[data-cat-color=\"{$raw}\"]:hover{border-color:{$c}}"
        . "[data-cat-color=\"{$raw}\"]:hover .menu-arrow{color:{$c}}"
        . "[data-cat-color=\"{$raw}\"]::after{background:{$c}}"
        . "[data-cat-color=\"{$raw}\"]::before{background:linear-gradient(135deg,{$light},transparent)}"
        . "[data-cat-color=\"{$raw}\"] .menu-icon-wrap:not(:empty){background:{$light};color:{$c}}";
}
```

Replace `MCATCOLORS:CAT_COLORS_CSS` placeholder in head.html. Add `display:flex` on `.menu-category` for the dot and add `::before` dot CSS.

### Approach B: CSS classes (legacy) — hardcode color-specific CSS classes per preset.

### 5 color presets (Фёдор, 2026-07)

| id | label | hex | CSS named |
|---|---|---|---|
| gray | Серый | #94A3B8 | gray |
| blue | Синий | #3B82F6 | blue |
| sky | Голубой | #0EA5E9 | — |
| green | Зелёный | #82B343 | green |
| lime | Светло-салатовый | #A3E635 | lime |

### Admin: hex-based CAT_COLORS + small inline swatches (18px circles)

```js
const CAT_COLORS = ['#94A3B8','#3B82F6','#0EA5E9','#82B343','#A3E635'];
```

Add `<span class="cat-colors">${CAT_COLORS.map(...)}</span>` between name input and delete button in renderCategories(). Save color via POST with `{id, color}` — API must accept color-only updates (no name required).

### Admin CSS for swatches

```css
.cat-colors{display:inline-flex;gap:4px;align-items:center;flex-shrink:0;padding:0 4px}
.cat-color-swatch{width:18px;height:18px;border-radius:50%;cursor:pointer;border:2px solid transparent;transition:all 0.15s}
.cat-color-swatch:hover{transform:scale(1.25);border-color:var(--border)}
.cat-color-swatch.active{border-color:var(--text);box-shadow:0 0 0 2px #fff,0 0 0 4px currentColor}
```

### Category delete button: use red × with border (not 🗑️ or tiny ✕)

🗑️ emoji as `btn btn-xs btn-icon` is too small and hard to see on dark backgrounds (Фёдор, 2026-07). Use a dedicated `.btn-del-cat` class with red border, red background on hover, and visible glow:

```js
`<button class="btn-del-cat" onclick="deleteCategory('${c.id}')" title="Удалить категорию">×</button>`
```

With CSS:

```css
.btn-del-cat {
  width: 28px; height: 28px; border-radius: 6px;
  border: 1px solid var(--red);
  background: var(--red-light);
  color: var(--red); font-size: 16px; font-weight: 700;
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; transition: var(--transition); line-height: 1;
}
.btn-del-cat:hover {
  background: var(--red); color: #fff;
  transform: scale(1.1); box-shadow: 0 0 12px rgba(239,68,68,0.4);
}
```


### Icon picker: ❓ fallback instead of palette icon

When icon is `file-text` or empty, show ❓ instead. Apply in section list, edit modal preview, and build.php output.

The icon picker modal and 🎨 button were removed entirely per user preference (Фёдор found them redundant).

**Симптом:** `<i data-lucide="trash-2">` присутствует в HTML (видно в инспекторе), но иконка не отображается — вместо неё пустое место или текст.

**Причина:** `innerHTML = ...` вставляет сырой HTML. Lucide не знает о новых элементах — нужно явно вызывать `lucide.createIcons()` после каждого присвоения `innerHTML`, содержащего `<i data-lucide="...">`.

**Фикс — вызывать lucide.createIcons() после каждого innerHTML:**

```javascript
// ❌ НЕПРАВИЛЬНО — иконки не отрендерятся
list.innerHTML = html;

// ✅ ПРАВИЛЬНО
list.innerHTML = html;
try { lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"}); } catch(e) {}

// Особенно важно в асинхронных функциях, где DOM обновляется после fetch:
async function renderCategories() {
  const r = await fetch('/api/categories.php');
  const cats = await r.json();
  list.innerHTML = cats.map(c => `<button onclick="deleteCategory('${c.id}')"><i data-lucide="trash-2"></i></button>`).join('');
  try { lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"}); } catch(e) {}  // ← обязательно!
}
```

**Проверка:** После вызова `renderCategories()` в консоли проверить, что `<i data-lucide="...">` заменены на `<svg class="lucide lucide-...">`:
```js
document.querySelectorAll('[data-lucide]').length  // должно быть 0
document.querySelectorAll('.lucide-trash-2').length  // должно быть N
```

## Пользовательский сайт — ховер-эффекты под цвет категории

Per-category hover effects are generated dynamically by build.php via `[data-cat-color]` selectors (see Approach A under Category color system). No hardcoded CSS variables needed — the normalizeColor() function + hex opacity suffix handles all colors.

### Synchronization: when palette changes

1. `index.php` — update `CAT_COLORS` array (hex values)
2. `api/build.php` — update `normalizeColor()` map
3. `templates/head.html` — ensure `MCATCOLORS:CAT_COLORS_CSS` placeholder exists

## Admin panel — ховер-эффекты под цвет категории

Когда пользователь выбирает цвет для категории (серый, синий, голубой, зелёный, светло-салатовый), ховеры на карточках секций, заголовках и зонах перетаскивания внутри этой категории должны подсвечиваться этим цветом, а не стандартным зелёным.

**Реализация: `data-cat-color` + CSS custom properties.**

#### Шаг 1: Сохранять цвета категорий в JS

```javascript
// В load() — добавляем catColors
let catColors = {};
// ...
categories.forEach(c => {
  catNames[c.id] = c.name;
  catColors[c.id] = c.color || 'green';  // ← сохраняем цвет
  catOrder.push(c.id);
});
```

#### Шаг 2: Добавить `data-cat-color` в `.cat-section` при рендеринге

```javascript
// В render() — заменить <div class="cat-section"> на:
html += `<div class="cat-section" data-cat-color="${catColors[cat] || 'green'}">
```

#### Шаг 3: CSS-переменные для каждого цвета

```css
.cat-section[data-cat-color="gray"]{--cat-accent:#64748B;--cat-glow:rgba(100,116,139,0.25);--cat-light:rgba(100,116,139,0.1)}
.cat-section[data-cat-color="blue"]{--cat-accent:#3B82F6;--cat-glow:rgba(59,130,246,0.25);--cat-light:rgba(59,130,246,0.1)}
.cat-section[data-cat-color="cyan"]{--cat-accent:#06B6D4;--cat-glow:rgba(6,182,212,0.25);--cat-light:rgba(6,182,212,0.1)}
.cat-section[data-cat-color="green"]{--cat-accent:#82B343;--cat-glow:rgba(130,179,67,0.25);--cat-light:rgba(130,179,67,0.1)}
.cat-section[data-cat-color="lime"]{--cat-accent:#65A30D;--cat-glow:rgba(101,163,13,0.25);--cat-light:rgba(101,163,13,0.1)}
```

#### Шаг 4: Использовать переменные в ховерах

```css
.cat-section[data-cat-color] .cat-header:hover{border-color:var(--cat-accent)!important}
.cat-section[data-cat-color] .cat-header:hover .cat-arrow{color:var(--cat-accent)!important}
.cat-section[data-cat-color] .section-card:hover{border-color:var(--cat-accent)!important;background:var(--cat-light)!important}
.cat-section[data-cat-color] .section-card:hover .section-drag-handle{color:var(--cat-accent)!important}
.cat-section[data-cat-color] .section-card:hover .section-title-text{color:var(--cat-accent)}
.cat-section[data-cat-color] .cat-select:hover{border-color:var(--cat-accent)!important;color:var(--cat-accent)}
.cat-section[data-cat-color] .placeholder:hover{border-color:var(--cat-accent)!important;color:var(--cat-accent);background:var(--cat-light)!important}
.cat-section[data-cat-color] .cat-zone.drag-over-zone{background:var(--cat-light)!important;outline-color:var(--cat-accent)!important}
```

**Принцип:** каждый `.cat-section` получает CSS-переменные, соответствующие цвету категории. Все ховеры внутри этой секции используют `var(--cat-accent)` вместо жёстко заданного зелёного цвета. `!important` нужен, чтобы переопределить стандартные ховеры (которые тоже используют `!important`).

### Admin CSS — улучшенные точки выбора цвета (5 colors, glow effects)

```css
.cat-colors{display:flex;gap:10px;flex-wrap:wrap;padding:10px 0 6px;align-items:center}
.cat-color-dot{width:42px;height:42px;border-radius:50%;cursor:pointer;transition:all 0.2s cubic-bezier(0.34,1.56,0.64,1);
  flex-shrink:0;position:relative;display:inline-flex;align-items:center;justify-content:center;font-size:18px;font-weight:700;
  border:3px solid rgba(0,0,0,0.15);box-shadow:0 2px 8px rgba(0,0,0,0.2);color:#fff!important}
.cat-color-dot:hover{transform:scale(1.25);z-index:2;border-color:rgba(255,255,255,0.4);
  box-shadow:0 0 20px currentColor,0 6px 16px rgba(0,0,0,0.3)!important}
.cat-color-dot.active{border-color:#fff!important;
  box-shadow:0 0 0 3px rgba(0,0,0,0.3),0 0 0 5px #fff,0 0 24px currentColor!important;color:#fff!important}
```

Ключевой трюк: `currentColor` в box-shadow на hover/active — кружок светится своим цветом (т.к. `color:#fff` переопределяется до активности, а inline `background` задаёт реальный цвет). Крупные кружки (42px) + жирная галочка ✓ на выбранном.

### Categories API

- Default categories include 'color' => 'green'
- POST handler accepts `{id, name}` or `{id, color}` — partial update, does NOT require both fields
- PUT replaces full array with colors intact

### Spacing: `.grid + .callout` — vertical margin

Когда `.grid.grid-2` (или `.grid-3`) идёт сразу перед `.callout`, между ними нет отступа — блоки слипаются, так как у `.grid` нет `margin-bottom`, а у `.callout` нет `margin-top`.

**Фикс в head.html (templates):**
```css
.grid + .callout { margin-top: 16px; }
```

После добавления — пересобрать сайт через `POST /api/build.php`.

### Callout icons — hardcode by type

Callouts use fixed lucide icons per type:

| Callout class | Lucide icon | Purpose |
|--------------|-------------|---------|
| `callout-green` | `check-circle` | Success |
| `callout-blue` | `info` | Information |
| `callout-gray` | `info` | Reference |
| `callout-orange` | `alert-triangle` | Warning |
| `callout-red` | `alert-octagon` | Error |

### Editor block template

Always use lucide icons, never emoji:

```js
{id:'callout-green',label:'Зелёная',
 content:'<div class="callout callout-green"><span class="callout-icon"><i data-lucide="check-circle"></i></span><div class="callout-body"><span class="callout-title">Готово</span>Текст</div></div>'}
```

### Fix existing callouts in sections.json

```php
$data = json_decode(file_get_contents('sections.json'));
foreach ($data as $s) {
    $s->html = preg_replace_callback(
        '/(callout-(green|blue|orange|gray|red))[^>]*>.*?<span class="callout-icon">(.*?)<\/span>/s',
        function($m) {
            $map = ['green'=>'<i data-lucide="check-circle">','blue'=>'<i data-lucide="info">','orange'=>'<i data-lucide="alert-triangle">','gray'=>'<i data-lucide="info">','red'=>'<i data-lucide="alert-octagon">'];
            $pos = strpos($m[0], '<span class="callout-icon">');
            return substr($m[0], 0, $pos + 28) . ($map[$m[2]] ?? $m[3]) . '</span>';
        },
        $s->html
    );
}
file_put_contents('sections.json', json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

## Admin panel branding (school colors, logo, title)

The admin panel can be styled with school/brand colors. The default CMS uses purple accent (#7C3AED). For Фёдор's tennis school, it was rebranded to:

### CSS Variables

```css
:root {
  /* School brand colors */
  --brand: #293753;       /* dark navy */
  --brand2: #3A4F6E;      /* lighter navy */
  --green: #82B343;       /* primary green */
  --green2: #9CC85E;
  --green-dark: #6A9635;
  --green-light: rgba(130,179,67,0.15);
  --green-glow: rgba(130,179,67,0.3);
  /* Remove purple — replace with green/blue */
}
```

### Sidebar

```css
.sidebar {
  background: linear-gradient(180deg, #0F172A 0%, #1a2332 100%);
  border-bottom: 1px solid rgba(130,179,67,0.2);
}
.sidebar-logo-icon {
  background: linear-gradient(135deg, var(--brand), var(--brand2));
  box-shadow: 0 0 16px rgba(130,179,67,0.3);
}
.sidebar-logo-text {
  color: var(--green);
}
```

### Navigation items

```css
.nav-item:hover,
.nav-item.active {
  background: var(--green-light);
  color: var(--green);
}
.nav-item.active::before {
  background: var(--green);
  box-shadow: 0 0 8px var(--green-glow);
}
```

### Buttons

```css
.btn-primary {
  background: linear-gradient(135deg, var(--brand), var(--brand2));
}
.btn-primary:hover {
  background: linear-gradient(135deg, var(--green-dark), var(--green));
  box-shadow: var(--shadow-glow);
}
.btn-success {
  background: linear-gradient(135deg, var(--green), var(--green-dark));
}
```

### Title text

Admin page title and sidebar text should reflect the project:

```html
<title>CMS — Стартовая страница Теннисной школы «Эйс»</title>
<div class="sidebar-logo-text">Теннисная школа «Эйс»</div>
<div class="sidebar-logo-sub">Стартовая страница школы</div>
```

### Editor header

```html
<h2>
  <i data-lucide="pen-tool" style="width:20px;height:20px;color:var(--brand)"></i>
  <span>Теннисная школа «Эйс»</span> — Редактор
</h2>
```

## Mobile responsive admin layout

### Breakpoints

| Device | Rule | Changes |
|--------|------|---------|
| Tablet (1024px) | `@media (max-width: 1024px)` | Sidebar 200px, main padding reduced |
| Mobile (768px) | `@media (max-width: 768px)` | Horizontal sidebar, stacked cards |
| Small phone (480px) | `@media (max-width: 480px)` | Smaller fonts, wrapped buttons |

### Mobile sidebar (768px)

```css
@media (max-width: 768px) {
  .app { flex-direction: column; }
  .sidebar {
    width: 100%; height: auto;
    position: relative; top: 0;
    border-right: none;
    border-bottom: 1px solid var(--border);
    flex-direction: row; flex-wrap: wrap;
    padding: 8px 12px;
    background: var(--surface);
  }
  .sidebar-nav {
    flex: 1; padding: 0;
    display: flex; flex-wrap: wrap;
    gap: 2px; margin-left: 8px;
    overflow: visible;
  }
  .nav-item {
    padding: 6px 10px; font-size: 12px;
    width: auto; white-space: nowrap;
  }
  .nav-item.active::before { display: none; }
  .status-bar { display: none; }
}
```

### Mobile section cards

```css
@media (max-width: 768px) {
  .section-card {
    flex-wrap: wrap;
    padding: 10px 12px;
    gap: 8px;
  }
  .section-card:hover { transform: none; }
  .section-drag-handle { display: none; }
  .section-actions {
    width: 100%;
    justify-content: flex-end;
  }
  .section-meta-inline {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  .top-actions .btn {
    flex: 1; justify-content: center;
    padding: 8px 10px; font-size: 11px;
  }
}
```

### Mobile toasts

```css
.toast {
  display: flex;
  align-items: center;
  gap: 6px;  /* needed for lucide icons in toasts */
}
```

## Icon preview in edit modal

The section edit modal shows a text input + ❓ preview. No icon picker popup (user preference — Фёдор found it redundant).

```html
<div style="display:flex;gap:8px;align-items:center">
  <input type="text" id="edit-icon" class="cfg-input" ...>
  <span id="edit-icon-preview" style="...">❓</span>
</div>
```

On input, the preview updates live. Empty or `file-text` → ❓:

```js
document.addEventListener('input', function(e) {
  if (e.target && e.target.id === 'edit-icon') {
    const preview = document.getElementById('edit-icon-preview');
    const val = e.target.value;
    preview.innerHTML = val
      ? `<i data-lucide="${escapeHtml(val)}" style="width:16px;height:16px"></i>`
      : '❓';
    try { lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"}); } catch(ex) {}
  }
});
```

On opening the modal, set the icon and preview:

```js
function openEditModal(id) {
  const s = sections.find(x => x.id === id);
  const icon = s.icon || 'file-text';
  document.getElementById('edit-icon').value = icon;
  const preview = document.getElementById('edit-icon-preview');
  preview.innerHTML = (!icon || icon === 'file-text') ? '❓' : `<i data-lucide="${escapeHtml(icon)}" style="width:16px;height:16px"></i>`;
  try { lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"}); } catch(ex) {}
  // ...
}
```

## Admin UI — lucide icons вместо emoji

Все иконки в админке (index.php) заменены с emoji на lucide SVG:

| Было | Стало (lucide name) |
|------|-------------------|
| 📄 (sidebar nav) | `file-text` |
| 🏷️ (categories) | `tag` |
| ⚙️ (settings) | `settings` |
| ✏️ (editor link) | `pen` |
| 🌐 (site link) | `globe` |
| ♻️ (rebuild btn) | `refresh-cw` |
| 🗑️ (delete btn) | `trash-2` |
| ✕ (close btn) | `x` |
| ▶ (category toggle) | `chevron-right` |
| ⠿ (drag handle) | сохраняется как текст (не lucide) |
| 💾 (save btn) | `save` |

### Implementation pattern

Replace emoji in HTML with `<i data-lucide="name" style="width:Npx;height:Npx"></i>`, then ensure `lucide.createIcons()` is called after DOM render.

Sidebar nav uses `<span class="nav-icon">` wrapper:

```html
<button class="nav-item">
  <span class="nav-icon"><i data-lucide="file-text" style="width:18px;height:18px"></i></span>
  Секции
</button>
```

Section action buttons use title attribute approach:

```js
const actionHtml = `
  <button title="Настройки секции"><i data-lucide="settings" style="width:14px;height:14px"></i></button>
  <a title="Редактировать"><i data-lucide="pen" style="width:14px;height:14px"></i></a>
  <button title="Удалить"><i data-lucide="trash-2" style="width:14px;height:14px"></i></button>
`;
```

### CSS helper for inline icons

```css
.section-list-icon {
  display: inline-flex; align-items: center; justify-content: center;
  width: 22px; height: 22px; border-radius: 6px;
  background: var(--green-light); color: var(--green);
  font-size: 12px; margin-right: 8px; flex-shrink: 0;
}
.cat-arrow {
  color: var(--text3); font-size: 12px;
  transition: transform 0.2s;
  display: inline-flex; align-items: center;
}
```

## Icon picker — ❓ fallback, no picker button

The icon input is a **plain text field** with a ❓ preview. No «Выбрать» button, no modal picker (Фёдор, 2026-07 — user explicitly rejected the picker and «Выбрать» button as redundant).

```html
<div style="display:flex;gap:8px;align-items:center">
  <input type="text" id="edit-icon" class="cfg-input" style="flex:1;..." placeholder="file-text, home, calendar...">
  <span id="edit-icon-preview" style="width:36px;height:36px;border-radius:8px;background:var(--bg2);color:var(--text2);display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0">❓</span>
</div>
<div style="font-size:11px;color:var(--text3);margin-top:4px">Оставьте пустым или ❓ — будет знак вопроса</div>
```

### Evolution (Фёдор, 2026-07)

| Stage | State | Reason |
|-------|-------|--------|
| 1 | 🎨 button + grid modal | Original implementation |
| 2 | Button REMOVED, modal REMOVED, text-input only | Фёдор: "palette icon is redundant, two icons why" |
| 3 | «Выбрать» text button RESTORED + modal RESTORED | Фёдор: "icon can't be selected in admin" |
| 4 (current) | Text-input only, NO button, NO modal | Фёдор: "верни старый дизайн" — text-input-only is the stable preference |

**Lesson:** User prefers text input + ❓ fallback. If icon selection via text input proves confusing later, consider adding inline icon name suggestions (datalist) rather than a full modal picker.

### Edit modal HTML

```html
<div style="display:flex;gap:8px;align-items:center">
  <input type="text" id="edit-icon" class="cfg-input" style="flex:1;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px" placeholder="file-text, home, calendar...">
  <span id="edit-icon-preview" style="width:36px;height:36px;border-radius:8px;background:var(--bg2);color:var(--text2);display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0">❓</span>
</div>
```

### ❓ fallback — when no icon is set

Treat `file-text` and empty strings as "no icon". Show ❓ instead in:
- Section list cards in admin
- Edit modal preview
- Generated site output (build.php)

The icon picker modal title should be just `<h3>Выберите иконку</h3>` (no 🎨 emoji — user found it redundant).

## User-facing site — hover animation in category colors

Each category on the user-facing site has hover animations in its color. The build.php generates per-category CSS with:

**Glow shadow** on hover: `box-shadow:0 4px 20px {$med},var(--shadow-md)` where `$med = $color . '40'` (25% opacity hex alpha).

**Icon transforms** on hover — the icon circle fills with the category color (38% opacity) → white icon, scales up (1.12), gets a glow ring (`box-shadow:0 0 16px {$med}`).

**Arrow** moves further right (6px vs default 4px) in category color.

**Left stripe** (`::after`) appears in category color.

**Background gradient** intensifies on hover (`{$med}` vs `{$light}` before hover).

### Implementation (build.php per-category CSS generation)

```php
$catColorCss = '';
foreach ($catColors as $cat => $raw) {
    $c = normalizeColor($raw);
    $light = $c . '20'; $med = $c . '40';
    $catColorCss .= ".menu-category[data-cat-color=\"{$raw}\"]::before{background:{$c}}"
        . "[data-cat-color=\"{$raw}\"]:hover{border-color:{$c};box-shadow:0 4px 20px {$med},var(--shadow-md)}"
        . "[data-cat-color=\"{$raw}\"]:hover .menu-arrow{color:{$c};transform:translateX(6px)}"
        . "[data-cat-color=\"{$raw}\"]::after{background:{$c}}"
        . "[data-cat-color=\"{$raw}\"]::before{background:linear-gradient(135deg,{$light},transparent)}"
        . "[data-cat-color=\"{$raw}\"]:hover::before{background:linear-gradient(135deg,{$med},transparent)}"
        . "[data-cat-color=\"{$raw}\"] .menu-icon-wrap:not(:empty){background:{$light};color:{$c}}"
        . "[data-cat-color=\"{$raw}\"]:hover .menu-icon-wrap:not(:empty){background:{$c}60;color:#fff;transform:scale(1.12);box-shadow:0 0 16px {$med}}";
}
```

### Default (green) hover in head.html — glow for categories without explicit color

```css
.section-menu li:hover{box-shadow:0 4px 20px rgba(130,179,67,0.25),var(--shadow-md)}
.section-menu li:not([data-cat-color]):hover .menu-icon-wrap{
  background:rgba(130,179,67,0.38);color:#fff;
  transform:scale(1.12);box-shadow:0 0 16px rgba(130,179,67,0.3)}
.section-menu li:not([data-cat-color]):hover .menu-arrow{color:var(--green);transform:translateX(6px)}
```

### Category colored dot via CSS

```css
.menu-category{display:flex;align-items:center;gap:8px}
.menu-category::before{content:'';width:8px;height:8px;border-radius:50%;background:var(--green);flex-shrink:0}
```

Per-category override via generated CSS:
```css
.menu-category[data-cat-color="#3B82F6"]::before{background:#3B82F6}
```

## 🚨 `index.html` takes priority over `index.php` in subfolder (DirectoryIndex)

**Симптом:** Пользовательский сайт показывает старый статический контент. Изменения в админке и сборке не видны. PHP-лог чист — код работает. Но браузер видит неактуальную версию.

**Причина:** `.htaccess` содержит `DirectoryIndex index.html index.php`. В папке лежит `index.html` (старый артефакт от предыдущей сборки) и `index.php` (правильный динамический вьювер). Apache отдаёт `index.html` первым.

```apache
# .htaccess
Options -Indexes
DirectoryIndex index.html index.php  # ← index.html побеждает!
```

**Фикс:** удалить `index.html` из папки или изменить порядок: `DirectoryIndex index.php index.html`.

**Профилактика:** При деплое в подпапку — проверить что нет лишних `index.html` файлов. Если пользовательский сайт и админка в одной папке, единственный `index.php` должен быть вьювером `output/index.html`, а админка — `admin.php`.

## User-facing index.php + admin.php split

When deploying the CMS, use **two separate entry points**:

| File | Purpose | URL |
|------|---------|-----|
| `index.php` | User-facing site — reads `output/index.html` | `/start/` |
| `admin.php` | Admin panel — full CMS management | `/start/admin.php` |

The user-facing `index.php` is simple — it reads the built `output/index.html` and **rewrites relative paths** so files resolve correctly from the subfolder root. This avoids `<base>` issues (broken anchors, hash links):

```php
<?php
header('Cache-Control: no-cache, no-store, must-revalidate');
header('Pragma: no-cache');
header('Expires: 0');

$outputFile = __DIR__ . '/output/index.html';
if (file_exists($outputFile)) {
    $content = file_get_contents($outputFile);
    
    // Fix relative paths: files are in output/ subfolder
    $content = str_replace('src="js/', 'src="output/js/', $content);
    $content = str_replace("src='js/", "src='output/js/", $content);
    $content = str_replace('href="js/', 'href="output/js/', $content);
    $content = str_replace('src="images/', 'src="output/images/', $content);
    $content = str_replace("src='images/", "src='output/images/", $content);
    $content = str_replace('src="video/', 'src="output/video/', $content);
    $content = str_replace("src='video/", "src='output/video/", $content);
    
    echo $content;
} else {
    echo '<h1>Сайт еще не собран</h1>';
    echo '<p>Перейдите в <a href="admin.php">админку</a> и нажмите «Собрать сайт».</p>';
}
```

**⚠️ Критично: `\"` в одинарных кавычках PHP не работает!**
```php
// ❌ НЕ РАБОТАЕТ — ищет src=\"js/ (слеш+кавычка), в HTML src="js/ (просто кавычка)
str_replace('src=\"js/', 'src=\"output/js/', $content);

// ✅ РАБОТАЕТ — ищет src="js/ как в HTML
str_replace('src="js/', 'src="output/js/', $content);
```
В одинарных кавычках PHP `\"` — это литерал `\` + `"`, не экранированная двойная кавычка.

### Path resolution

When user visits `/start/`:
- Apache serves `index.php`
- `index.php` reads `output/index.html`, replaces paths
- Script tag `src="output/js/lucide.min.js"` → resolves to `/start/output/js/lucide.min.js` ✅

When user visits `/start/output/index.html` directly:
- Apache serves static `output/index.html` directly
- Paths are relative to `output/`: `js/lucide.min.js` → `/start/output/js/lucide.min.js` ✅

The admin is renamed from `index.php` → `admin.php` in subfolder deployments, with relative API paths (`fetch('api/sections.php')` instead of `fetch('/api/sections.php')`).

When deploying the CMS as a subfolder (e.g., `site.ru/start/`), all absolute paths must be converted to relative paths. Per user preference (Фёдор, 2026-07), **no auth/password system** should be added — the admin panel is open.

### Path conversion checklist

| Original path | Relative replacement |
|---|---|
| `href="/admin.css"` | `href="admin.css"` |
| `src="/js/lucide.min.js"` | `src="js/lucide.min.js"` |
| `href="/editor.html"` | `href="editor.html"` |
| `href="/output/index.html"` | `href="output/index.html"` |
| `fetch('/api/sections.php')` | `fetch('api/sections.php')` |
| `"/output/js/grapes.min.css"` | `"output/js/grapes.min.css"` |
| `"/output/site.css"` | `"output/site.css"` |
| `window.open('/editor.html?section=' + id)` | `window.open('editor.html?section=' + id)` |

### Auth architecture

The admin panel (admin.php) doubles as both login page and admin panel:

```
admin.php
├── Not authenticated → show login form
├── POST with password → verify, start session, redirect to self
└── Authenticated → show admin panel
```

Key files:
- `data/auth.php` — session helpers, password verification, login/logout handlers
- `data/.admin_hash` — bcrypt hash of the password (easy to change)
- `admin.php` — checks auth, shows login OR admin panel

### Session-based auth implementation

```php
<?php
// admin.php top:
session_start();
require_once __DIR__ . '/data/auth.php';
handleLogout();

// Handle login POST
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['password'])) {
    handleLogin();
    exit;
}

// Show login form if not authenticated
if (!isAdminAuthenticated()) {
    $error = $_SESSION['login_error'] ?? '';
    unset($_SESSION['login_error']);
    // ... login form HTML ...
    exit;
}

// --- Authenticated: show admin panel ---
?>
```

### API auth check

All API endpoints (`api/sections.php`, `api/categories.php`, `api/config.php`, `api/build.php`) must check session:

```php
<?php
session_start();
require_once __DIR__ . '/../data/auth.php';
requireAdminAuthAPI();
// ... existing API code ...
```

`requireAdminAuthAPI()` returns 403 JSON if not authenticated.

### Password management

```bash
# Generate a new password hash:
docker exec cms-php php -r 'echo password_hash("newpassword", PASSWORD_BCRYPT);'

# Write it to the .admin_hash file:
echo '$2y$10$...' | docker exec -i cms-php sh -c 'cat > /var/www/html/start/data/.admin_hash'
```

### File structure for subfolder

```
start/
├── index.php              # user-facing site (reads output/index.html)
├── admin.php              # admin panel with auth
├── editor.html            # GrapesJS editor (relative paths)
├── admin.css              # styles
├── .htaccess              # disable directory listing
├── data/
│   ├── auth.php           # session helpers
│   ├── .admin_hash        # bcrypt password hash
│   ├── sections.json
│   ├── categories.json
│   ├── config.json
│   └── .htaccess          # Deny from all (blocks direct HTTP)
├── api/
│   ├── sections.php       # + auth check
│   ├── categories.php     # + auth check
│   ├── config.php         # + auth check
│   └── build.php          # + auth check
├── js/
│   ├── lucide.min.js
│   ├── popper.min.js
│   └── tippy.min.js
├── output/
│   ├── index.html         # generated site
│   └── js/                # grapesjs files
├── images/
└── templates/
```

### Testing auth flow with curl

```bash
# Login
curl -s -c /tmp/cookies.txt -X POST --data-urlencode "password=admin|@ceTenn1s" \
  http://localhost/start/admin.php > /dev/null

# Check if admin panel loaded
curl -s -b /tmp/cookies.txt http://localhost/start/admin.php | grep -o '<title>.*</title>'
# Expected: <title>CMS — Стартовая страница...</title>

# Test API
curl -s -b /tmp/cookies.txt http://localhost/start/api/sections.php | head -c 100
# Expected: JSON array of sections

# Test auth rejection (no cookie)
curl -s http://localhost/start/api/sections.php | head -c 50
# Expected: 403 Forbidden
```

## Pitfalls

### 🚨 Lucide version compatibility (v1.23.0 vs v0.130+)

The CMS project originally bundled Lucide v1.23.0. The current deployment may use **v0.130+** (downloaded from CDN for larger icon set). The two versions have **different APIs**.

#### v0.130+ — API break from v1.23

After upgrading from v1.23 to v0.130+, `createIcons()` **requires explicit parameters**:

```js
// ❌ v0.130+ — throws error silently (no icons rendered, no console message)
lucide.createIcons();

// ✅ v0.130+ — MUST pass icons + nameAttr
lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"});
```

**Reason:** In v0.130+, `createIcons({...})` default `nameAttr` changed from `"data-lucide"` to `"icon-name"`. The function also requires an `icons` object — calling it empty throws `Error("Please provide an icons object")`.

**Fix all calls** in admin.php, build.php, editor.html, and anywhere lucide is used:

```js
// Before (v1.23 style):
try { lucide.createIcons(); } catch(e){}

// After (v0.130+ style):
try { lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"}); } catch(e){}
```

**Diagnosis checklist when icons disappear:**
1. `typeof lucide` → should be `"object"` (or `"function"` for UMD)
2. `typeof lucide.createIcons` → should be `"function"`
3. `document.querySelectorAll('svg.lucide').length` → should be > 0. If 0, lucide didn't render.
4. Check browser console for errors — v0.130+ silently throws with empty args.
5. Verify the version: check the loaded script URL or see if `lucide.version` exists.

#### v1.23.0 (original bundle) — differences

- **PascalCase in JS** — `lucide.AlertCircle`, not `lucide.alertCircle`
- **kebab-case in `data-lucide` attributes** — `<i data-lucide="alert-circle">` works correctly
- **createIcons()** — works with NO args (unlike v0.130+)
- **Limited icon set** — modern icons like `tennis-ball`, `target`, `zap` may NOT exist

**Check available icons (both versions):**
```js
Object.keys(lucide).slice(0, 20).join(', ')
```

**Safe icons that always exist:** `file-text`, `info`, `check-circle`, `alert-triangle`, `alert-octagon`, `x`, `chevron-right`, `chevron-down`, `settings`, `pen`, `globe`, `tag`, `save`, `trash-2`, `plus`, `minus`, `search`, `loader`, `refresh-cw`, `circle`, `crosshair`, `grid`, `layers`, `star`, `shield`, `flag`, `compass`, `navigation`.

**Always test new icons in the browser before deploying:**
```js
var exists = Object.keys(lucide).some(k => k.toLowerCase() === 'zap');
// false → use 'refresh-cw' or another existing icon
```

### 🚨 Docker exec + PHP editing: shell escaping

When editing files inside a Docker container with complex multi-line PHP scripts, the heredoc approach works but escaping can fail with `$` signs in template literals (JS `${...}`) or nested quotes.

**Pattern 1: Write PHP script via `cat` + heredoc (most reliable)**
```bash
ssh host 'docker exec -i container sh -c "cat > /tmp/script.php && php /tmp/script.php"' << 'PHPEOF'
<?php
$c = file_get_contents("/path/to/file");
// PHP code with $variables, quotes, etc. — no escaping issues
echo "Done\n";
PHPEOF
```

**Pattern 2: Base64 encode for single-line calls**
```bash
echo "PD9waHAgZWNobyAiT0siOwo=" | base64 -d | docker exec -i container php
```

**Pattern 3: PHP `-r` with careful quoting (only for simple commands)**
```bash
docker exec container php -r 'echo "OK";'
# For $ signs: escape them outside single quotes
docker exec container php -r 'echo $var;'  # ❌ variable interpolation
docker exec container php -r 'echo "'"$var"'";'  # ✅ context switching
```

### 🚨 Копирование файлов из Docker-контейнера через терминал обрезает большие файлы

**Симптом:** После копирования большого PHP/JS-файла через `terminal()` → `cat` → запись в локальный файл, внутри файла появляется строка:
```
... [OUTPUT TRUNCATED - X chars omitted out of Y total] ...
```
При загрузке обратно через `docker exec -i sh -c 'cat > file'` — эта строка попадает как literal в файл, ломая JavaScript синтаксис.

**Причина:** Инструмент `terminal()` обрезает вывод при превышении лимита (~50KB). Если PHP-файл больше этого лимита, средняя часть заменяется маркером `[OUTPUT TRUNCATED...]`.

**Фикс: Всегда использовать `base64` для копирования файлов из/в контейнер.**

```python
import subprocess, base64

# Чтение из контейнера:
result = subprocess.run(
    ['ssh', 'host', 'docker exec container base64 /path/to/file'],
    capture_output=True, text=True, timeout=30
)
content = base64.b64decode(result.stdout.strip()).decode('utf-8')

# Запись в контейнер:
r = subprocess.run(
    ['ssh', 'host', 'docker exec -i container sh -c "cat > /path/to/file"'],
    input=content,
    capture_output=True, text=True, timeout=30
)
```

**Проверка после записи:** Сравнить размер файла в контейнере и ожидаемый размер. Проверить отсутствие маркера `[OUTPUT TRUNCATED]`:
```bash
grep -c 'OUTPUT TRUNCATED' /path/to/file  # должно быть 0
```

**Примечание:** `base64` может не быть на хосте — всегда вызывать внутри контейнера: `docker exec container base64 file`.

### 🚨 `\"` внутри JS template literals в PHP-файлах ломает скрипт

**Симптом:** Весь inline-скрипт не выполняется. Функции после определённой точки не определены (`render is not defined`, `openCategories is not defined`). Консоль браузера показывает `SyntaxError: missing ) after argument list`. `curl` к странице показывает, что весь JS-код на месте, но браузер его не исполняет.

**Причина:** В PHP-файле (вне `<?php ?>` тегов, в raw HTML/JS секции) используется `\"` внутри JS template literal (обратные кавычки `` ` ``):

```javascript
// ❌ ЛОМАЕТСЯ — \" внутри template literal
preview.innerHTML = val ? `<i data-lucide=\"${escapeHtml(val)}\" style="width:18px;height:18px"></i>` : `<i data-lucide=\"file-text\" style=\"width:18px;height:18px\"></i>`;
```

PHP передаёт `\"` как литерал `\` + `"` в браузер. Хотя `\"` технически валиден в JS template literal (экранированная кавычка), в некоторых версиях браузеров или при определённых условиях парсинга это вызывает SyntaxError.

**Фикс — убрать экранирование двойных кавычек внутри template literals:**

```javascript
// ✅ ПРАВИЛЬНО — внутри `` кавычки не нужно экранировать
preview.innerHTML = val
  ? `<i data-lucide="${escapeHtml(val)}" style="width:18px;height:18px"></i>`
  : `<i data-lucide="file-text" style="width:18px;height:18px"></i>`;
```

**Правило:** Внутри template literal (`` ` ``) двойные кавычки `"` — обычные символы, их не нужно экранировать. Если в PHP-файле в raw HTML/JS секции есть `\"` внутри `` `...` ``, это гарантированная ошибка парсинга. При деплое через `docker exec -i sh -c 'cat > file'` — проверять отсутствие `\"` в template literal-строке.

**Проверка:** grep на `\"` внутри backtick-строк в PHP-файлах:

```bash
grep -n '`.*\\".*`' /var/www/html/index.php
# Если находит — нужно убрать экранирование
```

### 🚨 Никогда не редактировать admin.php без бэкапа этой же версии

**Симптом:** Пользователь говорит «вернул старый вариант» / «ты всё переиначил». Предыдущий дизайн admin.php был утерян, потому что бэкап был сделан ПОСЛЕ изменений, а не ДО.

**Причина:** Бэкап всего проекта (через tar.gz) был сделан, но уже после внесения изменений в admin.php. Отдельного бэкапа admin.php «до» не существует. Восстановить невозможно.

**Фикс — протокол перед любым редактированием admin.php (и любых UI-файлов):**

```bash
# Шаг 1 — сделать бэкап admin.php ДО правок
ssh host "docker cp cms-php:/var/www/html/start/admin.php /root/admin_$(date +%Y%m%d_%H%M%S)_before.php"

# Шаг 2 — сделать бэкап admin.css
ssh host "docker cp cms-php:/var/www/html/start/admin.css /root/admin_css_$(date +%Y%m%d_%H%M%S)_before.css"

# Шаг 3 — теперь редактировать
cat new_admin.php | ssh host "docker exec -i cms-php sh -c 'cat > /var/www/html/start/admin.php'"
```

**Альтернатива — бэкап всей папки start/ до изменений:**
```bash
ssh host "docker exec cms-php sh -c 'cd /var/www/html/start && tar czf /tmp/start-before-$(date +%Y%m%d_%H%M).tar.gz .'"
ssh host "docker cp cms-php:/tmp/start-before-*.tar.gz /root/"
```

**Проверка:** после бэкапа убедиться, что файл существует и не нулевой:
```bash
ssh host "ls -la /root/admin_*_before.*"
```

**Правило:** backup → edit → test → confirm. Не edit → backup (бэкап после изменений бесполезен для отката).

### 🚨 `textContent` вместо `innerHTML` показывает raw HTML в кнопках

**Симптом:** После нажатия кнопки «Собрать сайт» — вместо иконки показывается HTML-код:
```
<i data-lucide="refresh-cw" style="width:16px;height:16px"></i> Собрать сайт
```
Кнопка выглядит как строка с тегами, а не как кнопка с иконкой.

**Причина:** В `rebuild()` при сбросе кнопки обратно используется `btn.textContent = '<i data-lucide="...">...</i>'`. `textContent` вставляет текст буквально, не парся HTML — все теги показываются как обычный текст.

**Фикс:** Использовать `innerHTML` + `lucide.createIcons()`:

```js
// ❌ НЕПРАВИЛЬНО — показывает raw HTML
btn.textContent = '<i data-lucide="refresh-cw"></i> Собрать сайт';

// ✅ ПРАВИЛЬНО — рендерит иконку
btn.innerHTML = '<i data-lucide="refresh-cw"></i> Собрать сайт';
try { lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"}); } catch(e){}
```

**Проверка:** Когда функция `rebuild()` сбрасывает текст кнопки через `textContent` — заменить на `innerHTML`. `textContent` допустим только для текста без HTML (например, `'⏳ Собираю...'` или `'✅ Готово'`).

**Важно:** После любого присвоения `innerHTML` с `<i data-lucide="...">` — немедленно вызывать `lucide.createIcons()`. Без этого иконка не отрендерится, и пользователь снова увидит raw HTML.

### 🚨 Незакрытый `<i data-lucide>` тег ломает весь контент страницы

**Симптом:** Иконка `check-circle` (или другая) «размножается» по всей странице. Часть контента пропадает. Редактор показывает HTML с иконками в неправильных местах. Консоль браузера чистая — нет JS-ошибок.

**Причина:** В HTML-контенте секции тег `<i data-lucide="check-circle">` не закрыт `</i>`:

```html
<!-- ❌ НЕПРАВИЛЬНО — </i> отсутствует -->
<span class="callout-icon"><i data-lucide="check-circle"></span>

<!-- ✅ ПРАВИЛЬНО -->
<span class="callout-icon"><i data-lucide="check-circle"></i></span>
```

Браузер, видя незакрытый `<i>`, пытается «додумать» где закрывающий тег. В результате:
- Содержимое до следующего `</i>` (или `</span>`, `</div>` вверх по дереву) считается содержимым `<i>` и скрывается/отображается как часть иконки
- Иконка «размножается», контент исчезает
- В editor.html (GrapesJS) это выглядит как поломанная вёрстка

**Фикс — проверить все `<i data-lucide="...">` на наличие `</i>`:**

```php
// PHP — поиск и исправление во всех секциях
$data = json_decode(file_get_contents('/var/www/html/data/sections.json'), true);
foreach ($data as &$s) {
    $html = $s['html'] ?? '';
    $new = preg_replace(
        '/<i\s+data-lucide="([^"]*)"(?:\s[^>]*)?>(?!\s*<\/i>)/',
        '<i data-lucide="$1"></i>',
        $html
    );
    if ($new !== $html) {
        $s['html'] = $new;
        echo "Fixed: " . ($s['title'] ?? '?') . "\n";
    }
}
file_put_contents('/var/www/html/data/sections.json', json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

**Как это возникает:**
- В блоке редактора (editor.html) шаблон callout-компонента написан с ошибкой: `<i data-lucide="..."></span>` вместо `<i data-lucide="..."></i></span>`
- При вставке через drag-n-drop из блоков редактора ошибка попадает в sections.json

**Профилактика:** Все callout-шаблоны в `blockManager.blocks` проверять на корректное закрытие `<i>`:

```js
// ✅ Правильный шаблон в blockManager
{id:'callout-green',label:'Зелёная',
 content:'<div class="callout callout-green">'
   + '<span class="callout-icon"><i data-lucide="check-circle"></i></span>'
   + '<div class="callout-body">'
   + '<span class="callout-title">Готово</span>Текст</div></div>'}
```

**Фикс — foreach вместо array_merge:**

```php
foreach ($input as $key => $val) {
    if ($key !== 'id') $s[$key] = $val;
}
```

### 🚨 НИКОГДА не добавлять Lucide JS в canvas GrapesJS редактора

**Симптом:** Иконки `check-circle` размножаются по всему контенту. В HTML-редакторе вместо `<i data-lucide="...">` видны готовые SVGs. Контент в некоторых местах пропадает.

**Причина:** Если Lucide JS загружен в iframe редактора (через `canvas.scripts`), он конвертирует `<i data-lucide="info">` в полноценный `<svg>`. Когда пользователь сохраняет — `editor.getHtml()` возвращает готовые SVGs, а не исходные `<i>` теги. Эти SVGs попадают в `sections.json`. При следующей загрузке редактор видит SVGs → если Lucide включён, он их не трогает (они уже готовые), если нет — показывает как сырой текст.

**Фикс: НЕ добавлять Lucide в canvas редактора.**

```js
// ❌ НЕ ДЕЛАТЬ — испортит сохранённый контент
canvas: {
  styles: ['/output/site.css'],
  scripts: ['/js/lucide.min.js']  // НИКОГДА
}

// ✅ ПРАВИЛЬНО — только site.css, никаких скриптов
canvas: {
  styles: ['/output/site.css']
}
```

**Где рендерить Lucide: ТОЛЬКО в финальной сборке (build.php → index.html).**
Вызов `lucide.createIcons()` должен быть только в скрипте собранной страницы, не в редакторе.

**Проверка:** Открыть секцию в редакторе → кнопка `</> HTML` → убедиться, что видны `<i data-lucide="...">`, а не `<svg class="lucide lucide-...">`. Если видны SVGs — sections.json испорчен, нужно восстановить через regexp (см. ниже).

### 🚨 Custom type definitions для `<ul>`/`<ol>` ломают списки

**Симптом:** После регистрации типа `gjs-list` для `<ul>`/`<ol>` через `editor.DomComponents.addType()`, в редакторе списки отображаются с искажёнными маркерами.

**Фикс — НЕ регистрировать типы для стандартных HTML-элементов:** `DomComponents.addType()` с `isComponent` используйте ТОЛЬКО для компонентов, идентифицируемых по CSS-классам (`.callout`, `.card`, `.accordion`, `.grid`). Стандартные HTML-элементы (`<ul>`, `<ol>`, `<li>`, `<table>`, `<p>`, `<h2>`) GrapesJS уже умеет рендерить — кастомный тип только ломает отображение.

### 🚨 GrapesJS 0.23.2 — model.defaults вызывает TypeError

Использовать `init()` вместо `defaults`:

```js
model: {
  init: function() {
    this.set('name', 'Мой тип');
    this.set('traits', [{type: 'text', name: 'data-attr', label: 'Поле'}]);
  }
}
```

### 🚨 CDN scripts вызывают зависание браузера

Скачивать CDN-скрипты локально (popper, tippy, lucide). Никогда не грузить с unpkg/cdnjs в production.

### 🚨 Docker cp создаёт файлы как root:root

После `docker cp` обязательно:
```bash
docker exec cms-php chown www-data:www-data /var/www/html/ФАЙЛ
docker exec cms-php chmod 644 /var/www/html/ФАЙЛ
```

### 🚨 PHP DQ string: `\\'` (backslash-quote) is NOT an escape in double-quoted PHP strings

**Симптом:** В собранном index.html JavaScript не выполняется. Консоль браузера: `Uncaught SyntaxError: Invalid or unexpected token`. При этом curl к странице показывает 200 OK. PHP-линтер (`php -l`) ошибок не находит.

**Причина:** В PHP строках в двойных кавычках (`"..."`) `\\'` НЕ экранируется — это два литеральных символа (обратный слеш + кавычка):

```php
// PHP DQ (двойные кавычки):
// ⚠️ \\' → literal \\' (слеш + кавычка) в HTML
$js = "setTimeout(function(){var v=D(\\'bookingVideo\\');});";
// → HTML: D(\\'bookingVideo\\')  ← SyntaxError в JS!

// ✅ ПРАВИЛЬНО — внутри DQ кавычек ' не требует экранирования
$js = "setTimeout(function(){var v=D('bookingVideo');});";
// → HTML: D('bookingVideo')  ← валидный JS
```

**Правило:** В PHP double-quoted строках пиши `'` (одинарную кавычку) напрямую — она не требует экранирования. `\\'` никогда не используй в PHP DQ строках. Если нужно экранировать внутри двойных кавычек — используй `\\"` для двойных кавычек.

**Контраст с PHP single-quoted строками (обратная ситуация):**
- PHP SQ (`'...'`): `\\'` → `'` (ЭТО escape)
- PHP SQ (`'...'`): `\\"` → literal `\\"` (НЕ escape, пиши `'..."'`)
- PHP DQ (`"..."`): `\\"` → `"` (ЭТО escape)
- PHP DQ (`"..."`): `\\'` → literal `\\'` (НЕ escape, пиши просто `'`)

**Диагностика через hex:**
```bash
# В PHP исходнике build.php:
docker exec cms-php sh -c 'sed -n "98p" /var/www/html/start/api/build.php | od -c'
# Если видишь \\ ' — это баг, замени на просто '

# В сгенерированном output/index.html:
docker exec cms-php sh -c 'grep -o "bookingVideo.*createIcons" /var/www/html/start/output/index.html | od -c'
# Если видишь \\ ' (слеш+кавычка) — SyntaxError в JS
# Если видишь ' (просто кавычка) — всё правильно
```

**Фикс:** Заменить `\\'` на `'` в PHP DQ строках (только в строках с JS-кодом внутри `"..."`). Не трогать PHP SQ строки (`'...'`), где `\\'` — корректный escape. Использовать execute_code с subprocess (см. выше), НЕ sed/perl.

**Подробнее:** `cms-dev-rules` → Грабля 7 («PHP-экранирование при вставке JS в двойные кавычки»).

### 🚨 PHP build — JS escaping в двойных кавычках

Ставить `;` между минифицированными функциями в PHP. Использовать JSON_UNESCAPED_UNICODE при сохранении JSON.

### 🚨 CSS content: Unicode — не путать JS и CSS форматы

CSS: `\2713` (без u). JS: `\u2713`. Лучше вставлять реальный символ: `✓`.

### 🚨 Drag & Drop: сохранять DOM-ссылки до очистки

Сохранять dragId, indicator и beforeEl в локальные переменные ДО вызова onDragEnd().

### 🚨 Права www-data на JSON-файлы

```bash
docker exec cms-php sh -c 'chown -R www-data:www-data /var/www/html/data/ && chmod -R 664 /var/www/html/data/'
```

### 🚨 Никогда не делать str_replace на сыром JSON

Любые изменения HTML внутри JSON-файлов — только через json_decode → модификация → json_encode. Прямая str_replace ломает экранирование кавычек.

### 🚨 `.htaccess` в `api/` блокирует AJAX-запросы из админки

**Симптом:** Админка загружается, но секции не отображаются (видно «Загрузка секций...»). JS в консоли показывает ошибки `exception` (без сообщения — это fetch rejection). Прямой curl к API возвращает `403 Forbidden` от Apache (не от PHP).

**Причина:** В папке `api/` размещён `.htaccess` с `Deny from all`, который блокирует все AJAX-запросы (`fetch('api/sections.php')`) на уровне Apache, ДО выполнения PHP. Даже аутентифицированные запросы получают 403.

**Фикс:** Убрать `.htaccess` из `api/` — защита должна быть только на уровне PHP (`requireAdminAuthAPI()`), а не на уровне Apache.

**Диагностика — Apache 403 vs PHP 403:**

```bash
# Apache 403 (Content-Type: text/html)
curl -s http://localhost/start/api/sections.php | head -5
# → <!DOCTYPE HTML...> <h1>Forbidden</h1>

# PHP 403 (Content-Type: application/json)
curl -s -b /tmp/cookies.txt http://localhost/start/api/sections.php | head -5
# → {"ok":false,"error":"Unauthorized"}

# Успешный ответ
# → [{"id":"fs-first","title":"...}]
```

**Где `.htaccess` с `Deny from all` уместен:** только в `data/` (блокирует прямой HTTP-доступ к JSON), не в `api/`.

### 🚨 PHP json_encode экранирует `/` → `\/` — блокирует XSS инжекцию через page data

**Симптом:** Попытка внедрить `</script><script>...</script>` через content блока не срабатывает. Код есть в HTML (curl показывает), но не выполняется в браузере.

**Причина:** `json_encode()` экранирует forward slash по умолчанию. В HTML:
```html
<script>const PAGE_DATA = {"content":"<\/script><script>...</script>"};</script>
```
HTML-парсер видит `<\/script>` и НЕ закрывает script-тег. Инжекция невозможна.

**Диагностика:**
```bash
curl -sL "http://host:port/editor/?page=test" | grep -o 'test/abc'
# Если показывает test\/abc — слеши экранируются
```

### 🚨 API slug sanitisation — path traversal невозможен

API `/api/pages?action=save&slug=../../js/editor`:
- Slug фильтруется `[^a-z0-9-_]` — точки, слеши, `.php`/`.js` вырезаются
- Файл всегда сохраняется как `data/pages/{sanitized}.json`
- Единственный способ обновить editor.js — прямой доступ к файловой системе (SSH, docker exec)

## Reference files

- `references/custom-grapesjs-components.md` — кастомные GrapesJS компоненты: иерархия, isComponent, defaults, canvasCss, inline editing
- `references/lucide-version-compatibility.md` — Lucide v1.23.0 quirks, safe icons, diagnostic queries
- `references/toast-lucide-refactoring.md` — полный паттерн замены emoji на Lucide в тостах (toast textContent→innerHTML, createIcons после каждого вызова)
- `references/cms-session-20260701.md` — заметки по CMS-сессии (CSS unicode, JS escaping, DnD баги, config system)
- `references/booking-contacts-links.md` — протокол проверки и починки ссылок на бронирование/контакты во всех секциях
- `references/elementor-inspired-custom-editor.md` — архитектура и UX-паттерны для кастомного редактора на SortableJS (замена GrapesJS): section→column→block, inline editing, widget panel, auth gate с dev-mode

## Related skills

- `grapesjs-section-cms` — Python/Docker alternative (overlapping heavily)

## Модульная структура (SortableJS редактор)

При рефакторинге монолита (1200 строк editor.js, 238 config.php) — разбивать на:

```
config.php              — только define() константы, BLOCKS definitions
lib/helpers.php         — transliterate, is_logged_in, CRUD
lib/render.php          — render_blocks(), render_block() диспетчер
lib/blocks/*.php        — каждый тип блока отдельным файлом
  (heading, text, image, button, divider, spacer,
   section, cards, grid, accordion, card, columns)
js/editor/init.js       — глобальные переменные + DOMContentLoaded
js/editor/render.js     — renderPage, renderBlockContent (диспетчер)
js/editor/utils.js      — findBlockById, createBlock, escHtml
js/editor/sortable.js   — Sortable init + drag/drop
js/editor/selection.js  — выделение + контекстное меню
js/editor/properties.js — панель свойств + field helpers
js/editor/history.js    — save, undo/redo, keyboard
js/editor/navigator.js  — дерево навигации
js/editor/blocks/*.js   — JS рендер каждого блока
```

### Pitfalls при рефакторинге

- **renderSectionBlock vs appendChild:** section renderer возвращает HTML-строку, renderPage ждёт DOM-узел. Фикс: создать div, innerHTML от renderSectionBlock, взять firstElementChild.
- **Drag-handle внутри section:** drag-handle должен быть внутри `<section>`, а не снаружи. Sortable ищет handle внутри sortable-элемента.
- **Browser cache:** после замены editor.js на модули старый кэш не видит новые файлы. Добавить `?t=timestamp` при тестировании.
- **tar сбрасывает права:** после `tar -xvf` в Docker — файлы 600, Apache не читает. Всегда chmod 644 на файлы + chmod 755 на папки.
- **data-container-id:** контейнерные блоки (section, cards) должны иметь `data-container-id` на своём корневом элементе для Sortable. Дочерние блоки НЕ должны иметь `data-container-id` — иначе создаются вложенные Sortable, что ломает drag-and-drop.

### Drag & drop в контейнерные блоки (widget → container)

Чтобы блоки из виджетов можно было таскать прямо в container-блоки (cards, section columns):

1. **Контейнер** должен иметь `data-container-id="${id}"` на корневом DOM-узле
2. **Каждый child** внутри контейнера — `<div data-block-id="${cid}" data-type="${ctype}" class="ed-block" draggable="true">` с drag-handle внутри
3. `initSortable()` в sortable.js сканирует все `[data-container-id]` после reinitAll
4. `onAdd` → определяет widget drop по отсутствию `data-block-id` → вызывает `handleWidgetDrop(evt, toId)`
5. `handleWidgetDrop` определяет тип через `evt.item.dataset.blockType || evt.item.dataset.type` (оба атрибута — fallback)
6. `getContainerChildren(toId)` находит правильный массив через `findBlockDeep` → `.children`
7. Пустой контейнер показывает "Drop blocks here" placeholder на весь grid-column

### Контейнерные блоки с children[]

Типы `card`, `columns`, `cards` используют `children[]` — рекурсивно рендерят вложенные блоки:

```js
case 'card': {
    const children = block.children || [];
    const handleHtml = editorMode ? '<div class="drag-handle">...' : '';
    let h = `${handleHtml}<div${prefix}...>`;
    children.forEach(c => { h += renderBlockContent(c, editorMode); });
    return h + '</div>';
}
```

**card** — обёртка с bgColor, padding, внутри children[]. Каждый child — обычный блок (heading, text, image).  
**columns** — grid-контейнер с count, gap, внутри children[].  
**cards** — grid-контейнер, дети — обычные блоки в отдельных ed-block с drag-handle, каждый отдельно перетаскиваемый.

### cards — один блок при создании, не три

По умолчанию createBlock('cards') создаёт **пустой** контейнер с `children: []`, columns: 2, gap: 24. Пользователь сам добавляет блоки внутрь. Без дефолтных карточек, без вложенности card→heading+text.

### Миграция cards из items[] в children[]

Старые данные `{type:"cards", settings:{items:[{title,description,...}]}}` — конвертируются на лету при рендере:

**PHP (cards.php):**
```php
if (empty($children) && !empty($settings['items'])) {
    foreach ($settings['items'] as $item) {
        if (!empty($item['title']))
            $children[] = ['type' => 'heading', 'content' => $item['title'], ...];
        if (!empty($item['description']))
            $children[] = ['type' => 'text', 'content' => '<p>'.$item['description'].'</p>', ...];
    }
}
```

**JS (cards.js):**
```js
if (children.length === 0 && settings.items && settings.items.length > 0) {
    settings.items.forEach(item => {
        if (item.title) children.push({type:'heading', content: item.title, ...});
        if (item.description) children.push({type:'text', content: '<p>'+escHtml(item.description)+'</p>', ...});
    });
}
```

CONTAINER_TYPES: `['section', 'columns', 'cards', 'grid', 'accordion', 'card']`
