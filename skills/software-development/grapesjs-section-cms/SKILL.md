---
name: grapesjs-section-cms
description: Build a lightweight CMS using GrapesJS as the visual editor, with section-based content storage (each section = separate editable unit), reordering, categorization, and persistent save to a lightweight backend. Designed for sites where each section opens as a modal/fullscreen overlay.
tags: [grapesjs, cms, sections, python, flask, visual-editor, site-builder, persistent-storage]
---

# GrapesJS Section CMS

Build a lightweight CMS where GrapesJS edits individual sections/pages of a site, with persistent server-side storage and drag-to-reorder.

## When to use this skill

- User has an existing single-page site with sections (modals/fullscreen overlays)
- User wants to edit each section visually via GrapesJS
- User wants sections saved on server (not just localStorage)
- User wants to reorder, add, delete sections
- User wants categories for sections
- Full CMS (WordPress/PocketBase) is overkill

## Architecture

```
┌──────────────────────────────────────────────────┐
│                  Caddy / nginx                     │
│  :80 (site)        :8093 (editor admin)           │
│  index.html  ←→  admin.html (GrapesJS)           │
│       │                │                          │
│       └───── API ──────┘                          │
│                │                                  │
│         Python Flask/FastAPI                      │
│         sections.json (storage)                   │
└──────────────────────────────────────────────────┘
```

**Key design decisions:**
- **No database** — JSON file storage (`sections.json`) keeps it minimal, deployable with zero dependencies. SQLite upgrade path if needed.
- **Sections stored independently** — each section has its own HTML content, title, category, order index.
- **Site page is dynamic** — `index.html` fetches sections via API and renders them in order, or is rebuilt as static HTML on save.
- **GrapesJS edits one section at a time** — admin panel lists all sections, click one to open it in GrapesJS.

## Data model

```json
{
  "sections": [
    {
      "id": "fs-first",
      "title": "Первое занятие",
      "category": "main",
      "order": 1,
      \"is_published\": true,
      \"html_content\": \"<div class=\\\"fullscreen-content\\\">...</div>\",
      \"openMode\": \"fullscreen\"
    }
  ],
  "menu": [
    {
      "title": "Занятия и цены",
      "icon": "ruler",
      "children": [
        { "section_id": "fs-levels", "label": "Уровни игры", "subtitle": "От новичка до продвинутого" },
        { "section_id": "fs-groups", "label": "Групповые занятия", "subtitle": "Цены и расписание" }
      ]
    }
  ]
}
```

## API endpoints

### Sections

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/sections` | List all sections (ordered) |
| GET | `/api/sections/:id` | Get single section content |
| POST | `/api/sections` | Create new section |
| PUT | `/api/sections/:id` | Update section content (any field: html, css, title, category, icon) |
| PATCH | `/api/sections/:id/order` | Reorder (move before/after) |
| DELETE | `/api/sections/:id` | Delete section |
| PUT | `/api/sections/reorder` | Batch reorder (new order array) |
| GET | `/api/site` | Get assembled site HTML (all sections in order) |
| POST | `/api/site/build` | Rebuild static index.html |

### Categories (dynamic)

Categories should NOT be hardcoded in the build script. Store them in a separate `categories.json`:

```json
[
  {"id": "main", "name": "Основное", "order": 0},
  {"id": "promo", "name": "Акции и предложения", "order": 1},
  {"id": "info", "name": "Полезная информация", "order": 2}
]
```

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/categories` | List all categories (ordered) |
| PUT | `/api/categories` | Replace full category list `[{id, name, order}, ...]` |
| POST | `/api/categories` | Add/rename category `{id, name}` (upserts) |
| DELETE | `/api/categories?id=X` | Delete category |

**Build script must read from `categories.json`**, not from hardcoded arrays. If the file doesn't exist, fall back to defaults.

**Python pattern:**
```python
cat_file = BASE / 'data' / 'categories.json'
default_cats = [
    {'id': 'main', 'name': 'Основное', 'order': 0},
    {'id': 'promo', 'name': 'Акции и предложения', 'order': 1},
    {'id': 'info', 'name': 'Полезная информация', 'order': 2},
]
if cat_file.exists():
    try:
        categories = json.loads(cat_file.read_text('utf-8'))
    except:
        categories = list(default_cats)
else:
    categories = list(default_cats)

cat_names = {c['id']: c.get('name', c['id']) for c in categories}
categories.sort(key=lambda c: c.get('order', 0))
cat_order = [c['id'] for c in categories]
```

**PHP pattern (categories.php):**
```php
$defaultCategories = [
    ['id' => 'main', 'name' => 'Основное', 'order' => 0],
    ['id' => 'promo', 'name' => 'Акции и предложения', 'order' => 1],
    ['id' => 'info', 'name' => 'Полезная информация', 'order' => 2],
];
function loadCategories() {
    $f = __DIR__ . '/../data/categories.json';
    if (!file_exists($f)) file_put_contents($f, json_encode($defaultCategories));
    return json_decode(file_get_contents($f), true) ?: $defaultCategories;
}
```

**Admin panel needs a "⚙️ Категории" button** that opens a modal with:
- Renameable category names (input fields)
- Drag-and-drop reordering (HTML5 drag or SortableJS)
- Delete button (with confirmation — resets affected sections to 'main')
- Add button (generates unique id)
- Save button → PUT /api/categories

**Each section card needs a category dropdown** allowing inline category change:
```html
<select onchange="changeCategory('sectionId', this.value)">
  <option value="main">Основное</option>
  <option value="promo">Акции</option>
  ...
</select>
```

The PUT `/api/sections` handler must accept `category` as an updatable field:
```python
if s['id'] == data['id']:
    for key in data:  # update ANY field from the payload
        sections[i][key] = data[key]
```

## Backend pattern (Flask)

```python
from flask import Flask, request, jsonify
import json, os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'sections.json')

def load_db():
    with open(DB_PATH) as f:
        return json.load(f)

def save_db(data):
    with open(DB_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/api/sections', methods=['GET'])
def list_sections():
    db = load_db()
    return jsonify(sorted(db['sections'], key=lambda s: s['order']))

@app.route('/api/sections/<section_id>', methods=['PUT'])
def update_section(section_id):
    db = load_db()
    for s in db['sections']:
        if s['id'] == section_id:
            data = request.get_json()
            s['html_content'] = data.get('html_content', s['html_content'])
            s['title'] = data.get('title', s['title'])
            save_db(db)
            return jsonify({'ok': True})
    return jsonify({'error': 'not found'}), 404

@app.route('/api/sections/reorder', methods=['PUT'])
def reorder_sections():
    db = load_db()
    order = request.get_json().get('order', [])
    for i, sid in enumerate(order):
        for s in db['sections']:
            if s['id'] == sid:
                s['order'] = i + 1
                break
    save_db(db)
    return jsonify({'ok': True})
```

Serve static files from `static/` directory:
```python
app = Flask(__name__, static_folder='static', static_url_path='')
```

## GrapesJS admin panel integration

The admin panel (`admin.html`) should:

1. **Section list** — fetch GET `/api/sections`, render as sortable list (HTML5 drag-and-drop or SortableJS CDN)
2. **Edit button** — click opens GrapesJS editor loaded with that section's HTML
3. **Save button in GrapesJS** — PUT `/api/sections/:id` with `{html_content: editor.getHtml()}`
4. **New section** — modal with title/category, POST `/api/sections`, then open in GrapesJS
5. **Delete** — confirmation → DELETE `/api/sections/:id`

### Custom GrapesJS component types with editable traits

When site HTML uses custom elements like tooltips (`<span class="tip" data-tippy-content="...">?</span>`) that store content in HTML attributes, GrapesJS doesn't know how to display or edit them. The solution: create a custom component type.

### Pattern: DomComponents.addType

```js
editor.DomComponents.addType('tip-component', {
  // Auto-detect existing elements
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('tip')) {
      return {type: 'tip-component'};
    }
    if (el && el.tagName === 'SPAN' && el.getAttribute && el.getAttribute('data-tippy-content')) {
      return {type: 'tip-component'};
    }
    return false;
  },
  model: {
    defaults: {
      name: 'Подсказка',
      draggable: true,
      traits: [
        {
          type: 'text',
          name: 'data-tippy-content',
          label: 'Текст подсказки',
          placeholder: 'Введите текст подсказки...',
        }
      ],
    }
  },
  view: {
    events: {
      dblclick: function() {
        editor.runCommand('core:component-trait');
      }
    }
  }
});
```

**Key parts:**
- **`isComponent`** — function that receives a DOM element and returns `{type: 'tip-component'}` if it matches, or `false`. This is how GrapesJS recognizes existing elements.
- **`model.defaults.traits`** — array of editable properties shown in the Traits panel. Each trait has: `type` ('text' | 'number' | 'color' | 'select' | 'checkbox'), `name` (HTML attribute name), `label` (display name in UI), `placeholder`.
- **Traits panel** — GrapesJS shows these automatically in the right sidebar when the element is selected.
- **`view.events`** — DOM events on the component in the canvas (dblclick, click, etc.).

### Register BEFORE loading content

Call `addType` immediately after `editor = grapesjs.init({...})`, BEFORE you call `editor.setComponents(content)`:

```js
editor = grapesjs.init({
  container: '#gjs',
  // ... config ...
});

// ⚠️ Register custom types BEFORE loading content
editor.DomComponents.addType('tip-component', { ... });

// Now load content — existing elements will be auto-detected by isComponent
editor.setComponents(wrapper);
```

### Block for the palette

Add a matching block so users can drag-and-drop the component:

```js
blockManager: {
  blocks: [
    // ... other blocks ...
    {id: 'tip-block', label: '❓ Подсказка',
     content: '<span class="tip" style="display:inline-block;background:#4d6589;color:#fff;border-radius:50%;width:22px;height:22px;text-align:center;line-height:22px;font-size:13px;font-weight:600;cursor:help" data-tippy-content="Текст подсказки">?</span>',
     category: 'Секции'},
  ]
}
```

**Inline styles** on the block content make it visible in the editor canvas (without site.css loaded).

### Auto-show traits on selection

For convenience, auto-open the Traits panel when a custom component is selected:

```js
editor.on('component:selected', function(component) {
  if (component && component.get('type') === 'tip-component') {
    setTimeout(function() {
      try { editor.runCommand('core:component-trait'); } catch(e) {}
    }, 100);
  }
});
```

This saves the user one click — they see the editable field immediately.

### General pattern for any custom element

Any site component with HTML-attribute content (tooltips, data attributes, custom element properties) can be made editable with this pattern:

```js
editor.DomComponents.addType('my-component', {
  isComponent: function(el) {
    if (el.matches && el.matches('selector-for-your-component')) {
      return {type: 'my-component'};
    }
    return false;
  },
  model: {
    defaults: {
      name: 'Display Name',
      traits: [
        { type: 'text', name: 'data-my-attr', label: 'Edit Me' },
      ]
    }
  }
});
```

```html
<div id="gjs"></div>
<script>
var editor = grapesjs.init({
  container: '#gjs',
  fromElement: true,
  storageManager: false,
  // ... full Style Manager, blocks, etc.
});

// Load existing content
var sectionId = 'fs-first'; // set dynamically
fetch('/api/sections/' + sectionId)
  .then(r => r.json())
  .then(data => {
    if (data.html_content) editor.setComponents(data.html_content);
  });

// Save button
function saveToServer() {
  var html = editor.getHtml();
  var css = editor.getCss();
  var fullContent = '<style>' + css + '</style>' + html;
  fetch('/api/sections/' + sectionId, {
    method: 'PUT',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({html_content: fullContent})
  }).then(r => r.json()).then(d => {
    alert('Сохранено!');
  });
}

// Autosave
editor.on('component:update component:add component:remove styleManager:change',
  debounce(saveToServer, 2000));
</script>
```

## Site assembly

Two strategies (ask user which they prefer):

### Strategy A: Dynamic site (JS fetches sections)
Cons: needs JS enabled, slower initial load. Pro: sections update instantly.

```js
// In index.html
fetch('/api/sections')
  .then(r => r.json())
  .then(sections => {
    sections.forEach(s => {
      var el = document.getElementById(s.id);
      if (el) el.innerHTML = s.html_content;
    });
  });
```

### Strategy B: Static rebuild (server generates index.html)
Pro: fast, works without JS (after build). Cons: needs rebuild after each edit.

POST `/api/site/build` regenerates `index.html` from a template + all sections' content.

## Section display modes: fullscreen vs bottom-sheet

Each section can be displayed in two modes, controlled by the `openMode` field (`fullscreen` or `bottom-sheet`):

- **`fullscreen`** (default) — overlay slides in from the right, fills the viewport. Best for primary content sections.
- **`bottom-sheet`** — panel slides up from the bottom with a dimmed backdrop. Best for secondary/utility sections (contacts, booking references).

### Data model

```json
{
  "id": "fs-contacts",
  "title": "Контакты",
  "openMode": "bottom-sheet",
  "html": "<h2 class=\"section-title\">Контакты</h2>..."
}
```

Add `openMode` to existing sections via API:
```python
payload = json.dumps({'id': section_id, 'openMode': 'fullscreen'}).encode('utf-8')
req = urllib.request.Request('http://HOST:PORT/api/sections.php', data=payload,
                             headers={'Content-Type': 'application/json'}, method='PUT')
```

### Build script — generating bottom-sheet overlays

In the build script (build.php or build.py), read `openMode` and generate different HTML:

```php
$openMode = $s["openMode"] ?? "fullscreen";
if ($openMode === "bottom-sheet") {
    $blocksHtml .= '<div class="bottom-sheet-overlay" id="' . $sid . '">';
    $blocksHtml .= '<div class="bottom-sheet-handle"></div>';
    $blocksHtml .= '<div class="bottom-sheet-bar">';
    $blocksHtml .= '<span class="bottom-sheet-bar-title">' . $title . '</span>';
    $blocksHtml .= '<span class="bottom-sheet-close" onclick="closeBottomSheet(\'' . $sid . '\')"><i data-lucide="x"></i></span>';
    $blocksHtml .= '</div>';
    $blocksHtml .= '<div class="bottom-sheet-content">' . $html . '</div>';
    $blocksHtml .= '</div>';
} else {
    // standard fullscreen overlay
}
```

### Menu generation based on openMode

Each menu item calls the right function based on the section's openMode:

```php
$openFn = ($openMode === "bottom-sheet") ? "openBottomSheet" : "openFullscreen";
$menuHtml .= '<li onclick="' . $openFn . "('" . $s["id"] . "')\">...';
```

### Admin UI — edit modal with openMode selector

In the section edit modal (admin.php), add a `<select>`:

```html
<div class="config-field" style="margin-top:12px">
  <label>Режим открытия</label>
  <select id="edit-openMode" class="cfg-input">
    <option value="fullscreen">Горизонтально (fullscreen)</option>
    <option value="bottom-sheet">Снизу (bottom-sheet)</option>
  </select>
</div>
```

JS — load current value:
```js
document.getElementById('edit-openMode').value = s.openMode || 'fullscreen';
```

JS — save with PUT:
```js
const openMode = document.getElementById('edit-openMode').value;
await fetch('./api/sections.php', { method: 'PUT',
  body: JSON.stringify({id, title, icon, menuDesc, openMode})
});
```

### JS runtime — openSection() routes to correct mode

In the build script, generate a section lookup map and a unified `openSection()` function:

```js
// Generated from section data:
window._sectionModes = [
  {"id":"fs-first","mode":"fullscreen"},
  {"id":"fs-contacts","mode":"bottom-sheet"},
  // ...
];

window.openSection = function(id) {
  var m = window._sectionModes || [];
  var f = m.find(function(x) { return x.id === id; });
  if (f && f.mode === 'bottom-sheet') { openBottomSheet(id); }
  else { openFullscreen(id); }
};

// Keep backward-compatible helpers:
window.openBookingPanel = function() { openSection('fs-booking-panel'); return false; };
window.openContactsPanel = function() { openSection('fs-contacts'); return false; };
```

**🚨 closeBottomSheet without args:** When called without arguments (e.g. from backdrop `onclick="closeBottomSheet()"`), the function must still work. Use `querySelectorAll` to find any open bottom-sheet:

```js
window.closeBottomSheet = function(e) {
  if (e) {
    var t = D(e);
    if (t) t.classList.remove('open');
  } else {
    document.querySelectorAll('.bottom-sheet-overlay.open').forEach(function(el) {
      el.classList.remove('open');
    });
  }
  var b = D('bottomSheetBackdrop');
  if (b) b.classList.remove('open');
  document.body.style.overflow = '';
};
```

### Anchor link interception

Add a global click handler so that `<a href="#section-id">` links also open sections with the correct mode:

```js
document.addEventListener('click', function(e) {
  var a = e.target.closest('a[href^="#"]');
  if (!a) return;
  var id = a.getAttribute('href').substring(1);
  if (window._sectionModes && window._sectionModes.some(function(s) { return s.id === id; })) {
    e.preventDefault();
    window.openSection(id);
  }
});
```

This catches ANY link on the page that points to a section ID — even those created inside GrapesJS content that lack inline onclick handlers.

### Complete CSS for bottom-sheet

Required CSS classes (inline in build script or separate CSS):

```css
.bottom-sheet-backdrop {
  position: fixed; inset: 0; z-index: 2500; /* ABOVE fullscreen (2000) */
  background: rgba(0,0,0,0.4);
  opacity: 0; pointer-events: none;
  transition: opacity 0.35s ease;
}
.bottom-sheet-backdrop.open { opacity: 1; pointer-events: auto; }

.bottom-sheet-overlay {
  position: fixed; bottom: 0; left: 0; right: 0; z-index: 2501; /* ABOVE fullscreen (2000) */
  background: var(--bg); border-radius: 16px 16px 0 0;
  box-shadow: 0 -4px 32px rgba(0,0,0,0.15);
  transform: translateY(100%);
  transition: transform 0.4s cubic-bezier(0.32,0.72,0,1);
  max-height: 85vh; overflow-y: auto;
}
.bottom-sheet-overlay.open { transform: translateY(0); }

.bottom-sheet-handle {
  width: 36px; height: 4px; border-radius: 2px;
  background: var(--border2); margin: 8px auto 0;
  flex-shrink: 0;
}

.bottom-sheet-bar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 16px; border-bottom: 1px solid var(--border);
  position: sticky; top: 0; background: var(--bg); z-index: 2;
}

.bottom-sheet-content {
  padding: 20px;
}
```

**🚨 z-index critical:** Bottom-sheet z-index MUST be higher than fullscreen overlay z-index (2000). Fullscreen z-index=2000, bottom-sheet z-index=2500/2501. Otherwise bottom-sheet opens BEHIND the fullscreen overlay when opened from inside a fullscreen section.

### JS runtime — bottom-sheet opens OVER fullscreen without closing it

**User preference (Фёдор):** bottom-sheet opens on top of an open fullscreen section — does NOT close it.
Fullscreen DOES close any open bottom-sheet first (since fullscreen takes the whole viewport).

When closing either type, guard body overflow: don't reset it if the other type is still open.

```js
window.closeAllFullscreen = function() {
  document.querySelectorAll('.fullscreen-overlay.open').forEach(function(el) {
    el.classList.remove('open');
  });
  // Guard: if bottom-sheet is open, don't reset body overflow
  if (!document.querySelector('.bottom-sheet-overlay.open')) {
    document.body.style.overflow = '';
    document.body.style.position = '';
    document.body.style.top = '';
    document.body.style.width = '';
  }
};

window.openFullscreen = function(e) {
  closeBottomSheet(); // close bottom-sheet first
  var t = D(e);
  if (t) {
    _sp = window.scrollY;
    document.body.style.overflow = 'hidden';
    document.body.style.position = 'fixed';
    document.body.style.top = '-' + _sp + 'px';
    document.body.style.width = '100%';
    t.classList.add('open');
  }
};

window.openBottomSheet = function(e) {
  // Do NOT close fullscreen — opens on top
  var t = D(e);
  var b = D('bottomSheetBackdrop');
  if (t && b) {
    b.classList.add('open');
    t.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
};

window.closeBottomSheet = function(e) {
  if (e) {
    var t = D(e);
    if (t) t.classList.remove('open');
  } else {
    document.querySelectorAll('.bottom-sheet-overlay.open').forEach(function(el) {
      el.classList.remove('open');
    });
  }
  var b = D('bottomSheetBackdrop');
  if (b) b.classList.remove('open');
  // Guard: if fullscreen is still open, don't reset overflow
  if (!document.querySelector('.fullscreen-overlay.open')) {
    document.body.style.overflow = '';
  }
};

window.closeFullscreen = function(e) {
  var t = D(e);
  if (t) {
    t.classList.remove('open');
    // Guard: if bottom-sheet is still open, don't reset overflow
    if (!document.querySelector('.bottom-sheet-overlay.open')) {
      document.body.style.overflow = '';
      document.body.style.position = '';
      document.body.style.top = '';
      document.body.style.width = '';
    }
  }
};
```

z-index: fullscreen overlay = 2000, bottom-sheet backdrop = 2500, bottom-sheet overlay = 2501 (above fullscreen).

### Swipe-down gesture to close bottom-sheet (mobile)

Add touch handlers so users can swipe the bottom-sheet down to dismiss it:

```js
document.querySelectorAll('.bottom-sheet-overlay').forEach(function(el) {
  var sy = 0, dy = 0, swiping = false;
  el.addEventListener('touchstart', function(e) {
    sy = e.touches[0].clientY;
    dy = 0;
    swiping = false;
  }, {passive: true});
  el.addEventListener('touchmove', function(e) {
    dy = e.touches[0].clientY - sy;
    if (dy > 0 && el.scrollTop <= 0) {
      swiping = true;
      el.style.transform = 'translateY(' + dy + 'px)';
      el.style.transition = 'none';
      var b = D('bottomSheetBackdrop');
      if (b) b.style.opacity = 0.6 + (1 - Math.min(1, dy / 300)) * 0.4;
    }
  }, {passive: true});
  el.addEventListener('touchend', function() {
    if (swiping && dy > 80) {
      closeBottomSheet(el.id);
    }
    el.style.transition = '';
    el.style.transform = '';
    var b = D('bottomSheetBackdrop');
    if (b) b.style.opacity = '';
    swiping = false;
  }, {passive: true});
});
```

Key details:
- Only activates on **downward** swipe (`dy > 0`)
- Only when content is scrolled to top (`scrollTop <= 0`) — doesn't conflict with vertical scrolling inside the sheet
- Visual feedback: sheet follows the finger (`translateY`), backdrop fades out proportionally
- Threshold: **80px** — below that, sheet snaps back; above, it closes
- Added AFTER `closeBottomSheet` definition so the function exists
- Must be inside the build script's generated JS (not in external file) so it runs on every page load

### Close bottom-sheet without arguments (from backdrop)

The backdrop element has `onclick="closeBottomSheet()"` — must handle the no-argument case by querying all open sheets:

```js
window.closeBottomSheet = function(e) {
  if (e) {
    var t = D(e);
    if (t) t.classList.remove('open');
  } else {
    document.querySelectorAll('.bottom-sheet-overlay.open').forEach(function(el) {
      el.classList.remove('open');
    });
  }
  var b = D('bottomSheetBackdrop');
  if (b) b.classList.remove('open');
  document.body.style.overflow = '';
};
```

### 🚨 Brace balance in PHP-string-concatenated JS

When building JS inside PHP strings, **count braces** before deploying. An extra `}` in the JS concatenation produces a cryptic `SyntaxError: Unexpected token '}'` and breaks ALL JS — menu clicks fail with `openFullscreen is not defined`.

**Pattern for safe concatenation:**

```php
// Trace: { function body // { if(e) // } no extra brace
. "window.closeBottomSheet=function(e){if(e){var t=D(e);if(t)t.classList.remove('open')}"
. "else{document.querySelectorAll('.bottom-sheet-overlay.open').forEach(function(el){el.classList.remove('open')})}"
. "var b=D('bottomSheetBackdrop');if(b)b.classList.remove('open');document.body.style.overflow=''};"
//                                                                                          ^ one } closes function body, then ;  ← NOT }}
```

**Diagnostic (Python):**
```python
opens = js.count('{')
closes = js.count('}')
print(f'{opens} opens, {closes} closes, balanced={opens==closes}')
if opens != closes:
    depth = 0
    for i, c in enumerate(js):
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        if depth < 0:
            print(f'Extra }} at position {i}')
```

### Anchor link interception

Add a global click handler so `<a href="#section-id">` links inside GrapesJS content (which lack inline onclick since GrapesJS strips them) still open the section with the correct mode:

```js
document.addEventListener('click', function(e) {
  var a = e.target.closest('a[href^="#"]');
  if (!a) return;
  var id = a.getAttribute('href').substring(1);
  if (window._sectionModes && window._sectionModes.some(function(s) { return s.id === id; })) {
    e.preventDefault();
    window.openSection(id);
  }
});
```

This catches ANY link on the page that points to a section ID — including those created inside GrapesJS content that lack inline onclick handlers.

## Section HTML structure convention

Each section's HTML should follow this structure:

```html
<h2 class="section-title">Заголовок секции</h2>
<div class="section-block">
  <!-- контент -->
  <h3>Подзаголовок</h3>
  <p>Текст</p>
  <div class="grid grid-2">...</div>
</div>
```

**Rules:**
- `h2.section-title` is OUTSIDE `section-block`, not inside it
- `section-block` contains only content, not the title
- Multiple `section-block` elements at the same level are fine
- **No nesting** `section-block` inside `section-block` — flatten them
- **No `<body>` tags** — they confuse GrapesJS parser
- **No `data-gjs-*`, `draggable`, `contenteditable`** — these are editor runtime artifacts

### Why rows section-block nesting is bad

```html
<!-- ❌ WRONG: h2 inside section-block, nested section-block -->
<div class="section-block">
  <h2 class="section-title">Заголовок</h2>
  <div class="section-block">
    ...контент...
  </div>
</div>

<!-- ✅ CORRECT: h2 outside, single section-block -->
<h2 class="section-title">Заголовок</h2>
<div class="section-block">
  ...контент...
</div>
```

**Nested section-block causes:**
- Double padding/margins in the editor canvas
- Editor wraps content in yet another layer — triple nesting
- CSS rules target `.section-block` and compound unexpectedly

### Fixing structure on the server (PHP via docker exec)

When sections in `data/sections.json` have wrong structure, fix them directly:

```php
<?php
$data = json_decode(file_get_contents('/var/www/html/start/data/sections.json'), true);
foreach ($data as &$s) {
    $html = $s['html'] ?? '';
    
    // 1. Remove <body> tags
    $html = preg_replace('/<body[^>]*>/i', '', $html);
    $html = preg_replace('/<\\/body>/i', '', $html);
    
    // 2. Extract h2.section-title from inside section-block
    if (preg_match('/^<div\\s+class="section-block">\\s*<h2([^>]*)>.*?<\\/h2>\\s*(.*)<\\/div>$/s', $html, $m)) {
        preg_match('/<h2[^>]*>.*?<\\/h2>/s', $html, $h2m);
        $h2 = $h2m[0];
        $html = $h2 . "\\n<div class=\\"section-block\\">" . trim($m[2]) . "</div>";
    }
    
    // 3. Flatten nested section-block
    if (preg_match('/^<div\\s+class="section-block">\\s*<div\\s+[^>]*class="[^"]*section-block[^"]*"[^>]*>(.*)<\\/div>\\s*<\\/div>$/s', $html, $m)) {
        $html = '<div class="section-block">' . $m[1] . '</div>';
    }
    
    $s['html'] = $html;
}
file_put_contents('/var/www/html/start/data/sections.json', json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

### Applying in editor.html: double-wrap guard

```javascript
// In loadSection(): detect if content already has section-block
var cleanHtml = (s.html || '').trim();
var wrapper;
if (cleanHtml.indexOf('class="section-block"') >= 0) {
  wrapper = '<div style="padding:20px">' + cleanHtml + '</div>';
} else {
  wrapper = '<div class="section-block" style="padding:20px">' + cleanHtml + '</div>';
}
```

Same guard in `applyHtml()` and `save()` — see pitfalls section.

## Root component protection in editor

When GrapesJS loads a section, the root elements (direct children of the wrapper) should be protected from accidental deletion. Users editing in the canvas can otherwise remove the critical `section-block` wrapper or the `h2.section-title`, breaking the section.

**Pattern: `component:create` with `parent().is('wrapper')` check**

```javascript
editor.on('component:create', function(c) {
  var parent = c.parent();
  if (parent && parent.is('wrapper')) {
    c.set('removable', false);   // prevent delete (Del key)
    c.set('copyable', false);    // prevent copy (Ctrl+C)
    c.set('draggable', false);   // prevent drag within canvas
  }
  // ... other traits/cleanup
});
```

This marks the first-level children of the GrapesJS document wrapper as non-removable, non-copyable, and non-draggable. All content INSIDE them remains fully editable.

**What gets protected:**
- The outer `<div class="section-block">` or the `<h2 class="section-title">` + `<div>` pair
- Any other root-level wrapper

**What stays editable:**
- All text content inside
- Nested components (cards, buttons, callouts, accordions, etc.)
- Classes, styles, traits — everything except structural removal

## Pitfalls

### 🚨 Config data loss and recovery

**Symptom:** Site header logo/school name disappears after POST to config API.

**Cause:** Sending any JSON via POST/PUT to `api/config.php` **replaces** the entire config. Even a test payload like `{"action":"test"}` overwrites header, footer, and all settings.

**Recovery — force defaults by deleting config.json:**

```bash
# config.php has hardcoded defaults — it recreates the file on next GET
docker exec cms-php rm /var/www/html/start/data/config.json
# Then make any GET request to trigger recreation:
curl -s http://host/start/api/config.php
```

The PHP code checks `if (!file_exists($dataFile))` and writes defaults including logo SVG, school name, and footer. This is more reliable than trying to reconstruct the exact config from memory.

**Prevention:** Never POST/PUT to `config.php` with partial data. Always send the FULL config object after reading it first via GET.

### 🚨 Partial update затирает поля секции

**Симптом:** После отправки `{id: "fs-first", order: 5}` через PUT/POST — секция теряет заголовок и HTML-контент, остаётся только ID. В админке `0 символов`.

**Причина:** `array_merge($s, $input)` (PHP) или безусловное `sections[i] = data` (Python) полностью заменяет запись, если в data только часть полей.

**Фикс — обновлять только переданные поля:**

```python
# Python — обновить только присутствующие ключи
if s['id'] == data['id']:
    for key in data:
        if key != 'id':
            sections[i][key] = data[key]
```

```php
// PHP — foreach вместо array_merge
foreach ($input as $key => $val) {
    if ($key !== 'id') {
        $s[$key] = $val;
    }
}
```

### 🚨 Custom type definitions для `<ul>`/`<ol>`/`<li>` ломают редактирование и рендеринг списков

**Симптомы:**
1. Списки отображаются с искажёнными маркерами (цифры/символы вместо нормальных bullets)
2. **Текст внутри LI не редактируется двойным кликом**, хотя вложенные ссылки редактируются
3. Если в LI есть кастомные компоненты (например `<span class="tip">` типа `gjs-tip`), часть LI перестаёт редактироваться — текст слева/справа от кастомного компонента не редактируется
4. Из 4 LI — первый и последний (только текст + ссылка) редактируются, а второй и третий (текст + `<span class="tip">`) — нет

**Симптом:** После регистрации типа `gjs-list` для `<ul>`/`<ol>` через `editor.DomComponents.addType()`, в редакторе списки отображаются с искажёнными маркерами — вместо нормальных bullets показываются цифры/символы/код. При этом в панели Layers тип отображается правильно (как «Маркированный»), но визуальное отображение сломано.

**Причина:** Кастомный тип `gjs-list` не имеет своего `view`, поэтому GrapesJS использует view по умолчанию, который неправильно рендерит стандартные списки. GrapesJS нормально работает с `<ul>`/`<ol>`/`<li>` как с компонентами типа `text` (по умолчанию) — списки отображаются корректно.

**Фикс — НЕ регистрировать типы для стандартных HTML-элементов (либо удалить их):**

**Самый надёжный способ починить редактирование текста в списках — удалить регистрацию `gjs-list-item` полностью**, а не пытаться добавить `editable: true`. Когда LI обрабатывается как обычный элемент (без кастомного типа), GrapesJS корректно управляет textnode внутри него, и двойной клик для редактирования текста работает.

Если кастомный тип LI остаётся — даже с `editable: true` — редактирование текста может работать нестабильно, особенно при наличии других кастомных компонентов внутри LI (например, `gjs-tip`). Внутри LI с `gjs-tip` textnode слева/справа от tip фрагментируются и теряют редактирование.

```javascript
// ❌ ЛОМАЕТ ОТОБРАЖЕНИЕ СПИСКОВ — не использовать
dc.addType('gjs-list', {
  isComponent: function(el) {
    if (el && (el.tagName === 'UL' || el.tagName === 'OL')) {
      return { type: 'gjs-list' };
    }
  },
  model: {
    init: function() {
      this.set('name', 'Маркированный');
    }
  }
});

// ✅ ПРАВИЛЬНО — регистрировать типы ТОЛЬКО для CSS-классовых компонентов
dc.addType('gjs-callout', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('callout')) {
      return { type: 'gjs-callout' };
    }
  },
  model: {
    init: function() {
      this.set('name', 'Подсказка');
    }
  }
});
```

**Правило:** `DomComponents.addType()` с `isComponent` используйте ТОЛЬКО для компонентов, идентифицируемых по CSS-классам (`.callout`, `.card`, `.accordion`, `.grid`). Стандартные HTML-элементы (`<ul>`, `<ol>`, `<li>`, `<table>`, `<p>`, `<h2>`) GrapesJS уже умеет рендерить — кастомный тип только ломает отображение, не добавляя полезной функциональности.

**Важно:** даже регистрация типа списка БЕЗ `model` (только `isComponent`) может ломать отображение в некоторых версиях GrapesJS. Если список визуально глючит — удалите определение типа списка полностью.

Исключение: `<table>` можно регистрировать (GrapesJS имеет встроенную поддержку таблиц, кастомный тип не ломает их).

### 🚨 GrapesJS 0.23.2 — `model.defaults` может вызывать `Cannot set property defaults`

**Симптом:** При добавлении кастомного типа компонента через `editor.DomComponents.addType()` с `model.defaults`:
```js
editor.DomComponents.addType('my-type', {
  model: {
    defaults: { name: 'Тип' }  // ❌ Может быть ошибка!
  }
});
```
Консоль: `Uncaught (in promise) TypeError: Cannot set property defaults of #<n> which has only a getter`.

**Когда работает, когда нет:** `defaults` в модели v0.23.2 работает для ПОЛНЫХ определений — когда указаны `traits`, `components`, `name`, `draggable`, `droppable` вместе. Ошибка возникает при минимальных определениях (когда Backbone пытается переопределить getter-only `defaults`). Если ошибка есть — перейти на `init()`.

**Фикс 1 — попробовать `defaults` (работает для полных определений):**
```js
model: {
  defaults: {
    name: 'Мой тип',
    draggable: true,
    droppable: true,
    traits: [{ type: 'text', name: 'data-attr', label: 'Поле' }],
    components: [{ tagName: 'div', components: 'Привет' }]
  }
}
```

**Фикс 2 — `init()` + `this.set()` (если defaults не работает):**
```js
model: {
  init: function() {
    this.set('name', 'Мой тип');
    this.set('draggable', true);
    this.set('traits', [{ type: 'text', name: 'data-tippy-content', label: 'Текст' }]);
  }
}
```

**Фикс 3 — кастомные traits через `init()`:**
```js
model: {
  init: function() {
    this.set('name', 'Аккордеон');
    this.set('traits', [
      { type: 'button-action', label: '➕ Добавить', command: 'my-command' }
    ]);
  }
}
```

**Кастомные типы traits** (например `button-action`) регистрируются через `editor.Traits.addType()`:
```js
editor.Traits.addType('button-action', {
  createInput: function() { /* create button element */ },
  onRender: function() { /* bind click → run command */ }
});
```
Подробная реализация: `references/grapesjs-accordion-component.md`.

**Приоритет:** `isComponent` регистрируется до загрузки контента. Вызывать `domc.addType()` сразу после `editor = grapesjs.init()` и ПЕРЕД `editor.setComponents(wrapper)`.

### 🚨 GrapesJS editor CSS conflicts
GrapesJS injects its own CSS into the iframe. If the section's fullscreen overlay CSS is in the main page stylesheet, the editor won't see it. **Solution:** embed critical section styles inline in each section's HTML, or load a shared CSS file in the editor config via `canvas: { styles: ['/static/site.css'] }`.

### ✅ Canvas CSS для раскрытия скрытого контента (аккордеон)

Если на сайте есть аккордеоны (`.accordion-body` скрыт через CSS `height: 0`), GrapesJS показывает пустой блок — содержимое не видно и недоступно для редактирования.

**Решение: `canvasCss`** — опция GrapesJS для внедрения CSS только в iframe редактора (не влияет на реальный сайт):

```js
editor = grapesjs.init({
  container: '#gjs',
  canvas: {
    styles: ['output/site.css'],
    scripts: ['js/lucide.min.js']
  },
  canvasCss: '.accordion-body{height:auto!important}', // ← раскрыть аккордеоны в редакторе
  // ...
});
```

Этот CSS применяется ТОЛЬКО к canvas редактора. Основной сайт продолжает работать с оригинальными стилями (аккордеон свёрнут).

**Когда использовать:** для любых элементов, скрытых через CSS (вкладки, спойлеры, аккордеоны, collapse). Добавьте правила, которые делают скрытое видимым в редакторе.
### 🚨 Sections with JS event handlers (class-based approach)

GrapesJS strips inline `onclick` handlers. If your sections have `onclick=\"openFullscreen(...)\"` or custom JS, they'll be removed. **Preferred solution:** use CSS-class-based event delegation with `class=\"open-{section-id}\"`.

```html
<!-- ❌ GrapesJS вырезает onclick при сохранении -->
<a class=\"booking-link\" href=\"#\" onclick=\"openBookingPanel(); return false;\">системе бронирования</a>

<!-- ✅ Классы не вырезаются, JS-обработчик перехватывает клик -->
<a class=\"open-fs-booking-panel\" href=\"#\">системе бронирования</a>
```

#### JS-обработчик (один на весь сайт, в build.php)

```javascript
// Заменяет старые openBookingPanel() / openContactsPanel() и любые future-секции
document.addEventListener('click', function(e) {
  var a = e.target.closest('a');
  if (!a) return;
  var c = a.className || '';
  if (typeof c === 'string' && c.match(/\\bopen-fs-[\\w-]+/)) {
    var m = c.match(/\\bopen-(fs-[\\w-]+)/);
    if (m && window._sectionModes && window._sectionModes.some(function(s) { return s.id === m[1]; })) {
      e.preventDefault();
      openSection(m[1]);
    }
  }
});
```

**Из build.php нужно удалить** старые функции для каждого конкретного ID:
```php
// ❌ Удалить — их заменил универсальный обработчик
. \"window.openBookingPanel=function(){openSection('fs-booking-panel');return false};\"
. \"window.openContactsPanel=function(){openSection('fs-contacts');return false};\"
```

**PHP-строка для build.php (без ошибок экранирования):**
```php
. \"document.addEventListener('click',function(e){\"
. \"var a=e.target.closest('a');if(!a)return;\"
. \"var c=a.className||'';\"
. \"if(typeof c==='string'&&c.match(/\\\\\\\\bopen-fs-[\\\\\\\\w-]+/)){\"
. \"var m=c.match(/\\\\\\\\bopen-(fs-[\\\\\\\\w-]+)/);\"
. \"if(m&&window._sectionModes&&window._sectionModes.some(function(s){return s.id===m[1]})){\"
. \"e.preventDefault();openSection(m[1])}});\"
```

**Важно:** считай скобки! У обработчика 4 `{` и 4 `}`, последний `}` закрывает `function(e)`. Не хватает одной — SyntaxError ломает весь JS.

#### Миграция существующих секций

Все onclick-ссылки в `sections.json` заменяются на классовые. Данные замены работают для всех секций:

**PHP (на сервере через docker exec):**
```php
// openBookingPanel → open-fs-booking-panel
$html = str_replace(
    'class=\"booking-link\" href=\"#\" onclick=\"openBookingPanel(); return false;\"',
    'class=\"open-fs-booking-panel\" href=\"#\"',
    $html
);
// openContactsPanel → open-fs-contacts
$html = str_replace(
    'class=\"booking-link\" href=\"#\" onclick=\"openContactsPanel(); return false;\"',
    'class=\"open-fs-contacts\" href=\"#\"',
    $html
);
// Убрать голый onclick (если booking-link уже не было)
$html = str_replace(' onclick=\"openBookingPanel(); return false;\"', '', $html);
$html = str_replace(' onclick=\"openContactsPanel(); return false;\"', '', $html);
```

После исправления всех секций — пересобрать сайт:
```bash
curl -s http://HOST:PORT/api/build.php
```

#### Преимущества open-* подхода

1. **Не вырезается редактором** — GrapesJS не трогает CSS-классы
2. **Можно задать через Traits** — пользователь добавляет класс в панели свойств
3. **Единый обработчик** — не нужно новых функций для каждой секции
4. **Совместимость** — классовый и href-обработчики (`<a href=\"#section-id\">`) работают вместе
5. **Чистый HTML** — без inline-кода

Подробнее: `references/class-based-modal-delegation.md`

### 🚨 Fullscreen overlay structure
The editor might break the fullscreen overlay wrapper div. **Save only the `.fullscreen-content` inner HTML**, not the full overlay wrapper. The wrapper is structural — it shouldn't be editable.

### 🚨 Swipe-to-close: touchend должен полностью восстанавливать body scroll

**Симптом:** После закрытия fullscreen секции через свайп (касание → сдвиг вправо) скролл страницы не возвращается — body остаётся с `position: fixed` и `top: -Npx`. Кнопка «Назад» и крестик работают нормально.

**Причина:** В обработчике `touchend` свайп-жеста (реализация drag-to-dismiss) при закрытии fullscreen сбрасывается только `overflow`, но НЕ восстанавливаются `position`, `top`, `width` и не вызывается `window.scrollTo(0, _sp)`. Тело страницы остаётся зафиксированным.

**Фикс — в обработчике `touchend` восстанавливать все свойства body, как в `closeFullscreen`:**

```php
// Build.php JS-конкатенация:
. "document.querySelectorAll('.fullscreen-overlay').forEach(function(el){"
. "var sx=0,curX=0,dr=false;"
. "el.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;curX=0;dr=false},{passive:true});"
. "el.addEventListener('touchmove',function(e){var dx=e.touches[0].clientX-sx;"
. "if(dx>10&&Math.abs(dx)>Math.abs(e.touches[0].clientY-sx)+5){dr=true;curX=dx;"
. "el.style.transform='translateX('+dx+'px)';el.style.opacity=0.6+(1-Math.min(1,dx/300))*0.4}},{passive:true});"
. "el.addEventListener('touchend',function(){if(dr&&curX>100){"
. "el.classList.remove('open');"
. "document.body.style.overflow='';"
. "document.body.style.position='';"        // ← добавить
. "document.body.style.top='';"              // ← добавить
. "document.body.style.width='';"            // ← добавить
. "window.scrollTo(0,_sp)"                   // ← добавить
. "}"
. "el.style.transform='';el.style.opacity='';dr=false},{passive:true})});"
```

**Важно:** В обработчике `closeFullscreen` (кнопка «Назад»/крестик) все эти свойства уже восстанавливаются — проблема только в свайп-обработчике. Причина: свайп-обработчик был скопирован/написан отдельно от `closeFullscreen` и забыли добавить полное восстановление. Скопируйте блок восстановления из `closeFullscreen` в свип-обработчик, чтобы они были идентичными.

### 🚨 Content preservation: JS must NOT be in section HTML
When extracting sections from an existing site, inline JS functions (`onclick`, event handlers) are often mixed into the section HTML. If these are saved as section content and the user opens them in GrapesJS, the editor strips or corrupts them. **Worse**: the user's actual content is replaced by JS code.

**Rule: JS functions belong in the build template/script, NEVER in the section's `html` field.**

```python
# BAD — JS in section content (user's content is lost):
section['html'] = '''
<script>function openFullscreen(id){...}</script>
<h2>Реальный контент</h2>
'''

# GOOD — JS in the build script, only content in section:
section['html'] = '<h2>Реальный контент</h2>'

# Build script adds JS separately:
scripts = '''
<script>
function openFullscreen(id){...}
</script>
'''
```

If the original site has JS mixed with HTML, extract the JS functions into the build script's `scripts` variable and restore **only the original content HTML** in the section's `html` field. Verify: the section's HTML should contain NO script tags, no function declarations.

### 🚨 CDN scripts cause browser tab to hang
Loading external CDN scripts (unpkg.com, cdnjs.cloudflare.com, etc.) causes the browser tab to show a loading spinner **indefinitely** if the CDN is slow, blocked, or throttled. The page appears visually loaded but the `load` event never fires.

**Solution: download CDN resources locally and reference them as local files.**

```python
# In the build script — download once, serve locally
mkdir -p output/js
curl -sL -o output/js/popper.min.js "https://unpkg.com/@popperjs/core@2"
curl -sL -o output/js/tippy.min.js "https://unpkg.com/tippy.js@6"
curl -sL -o output/js/lucide.min.js "https://unpkg.com/lucide@latest"

# In the assembled HTML — reference local files, not CDN
scripts = '''
<script src="js/popper.min.js"></script>
<script src="js/tippy.min.js"></script>
<script src="js/lucide.min.js"></script>
'''
```

This eliminates external dependencies entirely — the page loads fully from your own server.

### 🚨 Lucide v0.130.0+: `createIcons()` требует параметры

**Симптом:** Иконки lucide не отображаются на сайте или в GrapesJS редакторе после обновления lucide.min.js до версии 0.130.0+. Консоль браузера чистая, но `lucide.createIcons()` не рендерит иконки.

**Причина:** Начиная с v0.130.0, `lucide.createIcons()` БЕЗ параметров ничего не делает. Требуется явно передать библиотеку иконок и имя атрибута:

```js
// ❌ v0.130.0+ — не работает
lucide.createIcons();

// ✅ v0.130.0+ — работает
lucide.createIcons({
  icons: lucide.icons,
  nameAttr: "data-lucide"
});
```

Куда вставлять: после загрузки lucide.js и после любых динамических вставок HTML с `data-lucide`:

```js
// На сайте (build.php — в сборщике):
$scripts .= '<script>lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"});</script>';

// В GrapesJS редакторе (editor.html — после инициализации):
setTimeout(function(){
  try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e){}
}, 200);

// После динамического обновления HTML (например, после applyHtml в редакторе):
editor.setComponents(newHtml);
// перезапустить lucide:
lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"});
```

**Как проверить версию lucide:**
```js
// В консоли браузера:
console.log(lucide.version);  // "0.130.0" или "1.20.0"
```

**Правило:** Всегда явно указывайте параметры `{icons, nameAttr}`. Код будет работать и со старыми версиями (они игнорируют незнакомые опции), и с новыми.

### 🚨 Video preload causes slow initial load
A `<video>` element with `preload="metadata"` (default) or `preload="auto"` causes the browser to download part or all of the video file on page load. For large videos (3-4 MB+), this keeps the browser loading spinner active.

**Solution: set `preload="none"` so the video only loads when the user clicks play:**
```html
<video id="bookingVideo" controls preload="none" playsinline>
```

### 🚨 Images below the fold delay page load
Large images (scheme.webp, shoes.jpg, etc.) below the viewport trigger downloads immediately on page load.

**Solution: add `loading="lazy"` to images that are not in the initial viewport:**
```html
<img loading="lazy" src="images/shoes.jpg" ...>
```
### 🚨 Docker cp creates files as root:root (600)

**Симптом:** После `docker cp /tmp/file.php cms-php:/var/www/html/` — Apache отдаёт 403 Forbidden.

**Причина:** `docker cp` копирует файлы с текущими правами владельца (обычно root). Внутри контейнера файл root:root с правами 600, Apache (www-data) не может прочитать.

**Фикс — после каждого docker cp задавать владельца и права:**
```bash
docker cp /tmp/file.html cms-php:/var/www/html/file.html
docker exec cms-php chown www-data:www-data /var/www/html/file.html
docker exec cms-php chmod 644 /var/www/html/file.html
```

### 🚨 Server restart: kill ALL instances

When restarting a Python CMS server, old instances can linger in the background and keep serving the old code on the same port. The new instance fails to bind (port in use).

**Solution: kill ALL Python CMS processes before restarting:**
```bash
kill $(ps aux | grep cms_server | grep -v grep | awk '{print $2}') 2>/dev/null
sleep 2
# Verify port is free
python3 -c "import socket; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('0.0.0.0', PORT)); s.listen(5); s.close()"
python3 cms_server.py &
```

### 🚨 Tooltip elements (`.tip`) invisible in GrapesJS editor

**Symptom:** The site has tooltip elements like `<span class="tip" data-tippy-content="...">?</span>`. In the GrapesJS editor they appear as a bare "?" with no indication they're interactive. The user can't find or edit them.

**Cause:** GrapesJS has no built-in understanding of custom elements with attribute-stored content. It treats `.tip` as a plain `<span>`.

**Solution — custom component type:**

Register a custom component via `editor.DomComponents.addType()` with:
- `isComponent` — auto-detect existing `.tip` and `span[data-tippy-content]` elements
- `traits` — expose `data-tippy-content` as an editable text field in the Properties panel
- `view.events.dblclick` — open the Traits panel on double-click

See full implementation in `references/grapesjs-tooltip-component.md`.

**The key insight:** this pattern works for ANY custom HTML element whose content lives in an attribute. Not just tooltips — data attributes, custom element properties, ARIA labels — all can be made editable with `DomComponents.addType` + traits.

### 🚨 Server restart on crash
Python `app.run()` is fine for dev/demo. For production on the server:
```bash
# Use nohup + watchdog, or systemd service
nohup python3 app.py > /var/log/grapesjs-cms.log 2>&1 &
```

### 🚨 GrapesJS CSS не попадает в собранную страницу

**Симптом:** Пользователь меняет размер иконки/цвет кнопки/ширину элемента через GrapesJS, сохраняет, но на собранном сайте (index.html) изменений нет. В sections.json CSS-правила есть, но в финальный HTML не попадают.

**Причина:** GrapesJS хранит CSS отдельно от HTML — `editor.getHtml()` возвращает HTML, `editor.getCss()` возвращает CSS-правила. Функция `save()` отправляет оба поля (`html`, `css`) в API, и sections.json их сохраняет. Но **build.php (сборщик) использует только `html`** — поле `css` игнорируется.

**Фикс — build.php должен собирать CSS из всех секций:**

```php
// Собрать CSS из всех секций
$sectionCss = "";
foreach ($sections as $sec) {
    $css = $sec["css"] ?? "";
    if (!empty($css)) {
        $sectionCss .= "/* " . ($sec["title"] ?? $sec["id"]) . " */\n" . $css . "\n";
    }
}
// Вставить в <head> перед </head>
if (!empty($sectionCss)) {
    $output = str_replace("</head>", "<style id=\"section-css\">\n" . $sectionCss . "</style>\n</head>", $output);
}
```

### 🚨 GrapesJS CSS не виден в редакторе после перезагрузки

**Симптом:** Пользователь изменил CSS (размер иконки, цвет кнопки), сохранил. На странице изменения работают. Но при повторном открытии редактора — CSS-правила не отображаются, размер/цвет сброшены (хотя на сайте всё правильно).

**Причина:** `loadSection()` в editor.html загружает HTML через `editor.setComponents(wrapper)`, но **НЕ загружает CSS** из секции. CSS есть в `sections.json`, но GrapesJS его не видит.

**Фикс — в editor.html добавить загрузку CSS после установки компонентов:**

```js
editor.setComponents(wrapper);
// 🚨 Загрузить CSS из секции — иначе стили не видны в редакторе
if (s.css) editor.setStyle(s.css);
```

### 🚨 GrapesJS создаёт сломанные селекторы с `\#` вместо `#`

**Симптом:** Пользователь вводит `#icivi` в поле Selector панели Styles, меняет ширину/цвет. CSS сохраняется как `.btn.btn-primary.\\#icivi` — селектор класса с экранированной решёткой. Элемент имеет `id="icivi"`, но GrapesJS создал правило для класса `#icivi`, которого нет в HTML. Стиль не применяется.

**Диагностика:** В sections.json поле `css` содержит селекторы вида `.\\#icivi`, `.\\#5hyj`, `.\\#fg345`.

**Причина:** GrapesJS интерпретирует ввод `#icivi` в поле Selector как имя класса (экранируя `#` → `\\#`), а не как ID-селектор. Это поведение встроенное — обойти его через UI нельзя.

**Автоматический фикс в build.php (рекомендуется):**

Добавить нормализацию селекторов при сборке — `preg_replace` превращает `.\#` обратно в `#`:

```php
// Собрать CSS из секций
$sectionCss = "";
foreach ($sections as $sec) {
    $css = $sec["css"] ?? "";
    if (!empty($css)) {
        $sectionCss .= "/* " . ($sec["title"] ?? $sec["id"]) . " */\n" . $css . "\n";
    }
}
// 🚨 Нормализовать селекторы GrapesJS: .\\#id → #id
$sectionCss = preg_replace('/\.\\\\\\\\#/', '#', $sectionCss);
// Вставить перед </head>
if (!empty($sectionCss)) {
    $output = str_replace("</head>", "<style id=\"section-css\">\n" . $sectionCss . "</style>\n</head>", $output);
}
```

**Автоматический фикс в editor.html (save):**

Перед отправкой CSS на сервер — нормализовать селекторы:

```js
async function save() {
  if (!editor || !currentId) { t('Сначала выберите секцию', 'error'); return; }
  var h = editor.getHtml();
  var c = editor.getCss();
  // 🚨 Normalize GrapesJS .\\#id → #id before saving
  c = c.replace(/\.\\#/g, '#');
  // ...
}
```

**Ручной фикс — использование inline-стилей (когда автофикс не сработал):**

Способ A — через **Traits** (надёжно для одной кнопки):
1. Выбрать элемент
2. Вкладка **Traits** (рядом со Styles)
3. Найти поле **style**, написать `width:48%`
4. Нажать Enter

Способ B — через **Styles → Inline**:
1. Выбрать элемент
2. Вкладка **Styles**
3. В поле Selector выбрать **Inline** (или режим ⚙️)
4. Изменять свойства — они сохранятся как inline-стиль `style="..."`

Способ C — очистить сломанные селекторы через API:
```python
import json, base64
# Загрузить sections.json, убрать все правила с \\#
for s in sections:
    css = s.get('css', '')
    clean = [r for r in css.split('}') if '\\\\#' not in r]
    s['css'] = '}\\n'.join(clean)
```

**Правило:** Per-element стили всегда задавать через inline-стили (`style="..."`) или через **Traits → style** — они надёжнее и не зависят от селекторов. CSS-классы использовать только когда стиль точно нужен для всех однотипных элементов.

### 🚨 Двойная обёртка в section-block при загрузке

**Симптом:** Редактор показывает внешний пустой блок вокруг основного контента. При осмотре — `<div class="section-block"><div id="..." class="section-block">...`. Двойная вложенность ломает стили и布局.

**Причина:** `editor.html` оборачивает контент в `<div class="section-block" style="padding:20px">`, но сам контент секции (из `sections.json`) уже начинается с `<div class="section-block">`. Получается матрёшка.

**Фикс — проверять, есть ли section-block в контенте ПЕРЕД обёрткой:**

```javascript
// В loadSection():
var cleanHtml = (s.html || '').trim();
// Не оборачиваем в section-block, если контент уже в нём
var wrapper;
if (cleanHtml.indexOf('class="section-block"') >= 0 || cleanHtml.indexOf("class='section-block'") >= 0) {
  wrapper = '<div style="padding:20px">' + cleanHtml + '</div>';
} else {
  wrapper = '<div class="section-block" style="padding:20px">' + cleanHtml + '</div>';
}
```

То же самое применить в `applyHtml()` (редактор HTML) и в `save()` (распаковка при сохранении):

```javascript
// applyHtml:
var wrapHtml;
if (h.indexOf('class="section-block"') >= 0) {
  wrapHtml = '<div style="padding:20px">' + h + '</div>';
} else {
  wrapHtml = '<div class="section-block" style="padding:20px">' + h + '</div>';
}

// save — пробуем section-block, а если нет — простую обёртку:
var m = ch.match(/<div class="section-block"[^>]*>([\s\S]*)<\/div>/);
if (m) {
  ch = m[1].trim();
} else {
  var m2 = ch.match(/<div[^>]*style="padding:20px"[^>]*>([\s\S]*)<\/div>/);
  if (m2) ch = m2[1].trim();
}
```

### 🚨 GrapesJS: изменение стиля через панель Styles применяется ко всем элементам с тем же классом

**Симптом:** Пользователь меняет width/background-color у одной кнопки — изменение применяется ко ВСЕМ кнопкам с тем же классом (`.btn`, `.btn-primary`, `.btn-outline`).

**Причина:** GrapesJS по умолчанию создаёт CSS-правила для классов, а не для конкретных элементов. Когда пользователь выбирает элемент и меняет стиль через панель Styles, GrapesJS:
1. Берёт селектор из поля Selector (например `.btn.btn-outline`)
2. Создаёт/обновляет CSS-правило для этого селектора
3. Правило применяется ко всем элементам с этими классами

**Решение A — avoidInlineStyle: false (САМОЕ ПРОСТОЕ — попробовать первым):**

Включить inline-режим в конфигурации GrapesJS. При `avoidInlineStyle: false` GrapesJS пишет изменения стилей как inline `style="..."` на элемент, а не как CSS-правило для класса. Inline-стиль по определению применяется только к одному элементу.

```js
editor = grapesjs.init({
  // ...
  avoidInlineStyle: false,  // false = разрешить inline-стили (true = только классовые CSS-правила)
  // ...
});
```

По умолчанию `avoidInlineStyle` = `false` в GrapesJS, но если в коде явно стоит `true` (случай из проекта — было `avoidInlineStyle: true`), его нужно поменять. `false` — единственный режим, при котором GrapesJS может создавать как классовые, так и inline-стили. `true` жёстко запрещает inline.

**Достаточно ли этого?** Для простых стилей (width, background-color, padding, margin, border, font-size) — да. Для псевдоклассов (:hover), медиа-запросов и анимаций — нет (они требуют CSS-правила). Если нужны только базовые стили — `avoidInlineStyle: false` решает проблему без кода.

**🚨 Критическое дополнение: `avoidInlineStyle: false` НЕ удаляет уже существующие `u-*` классы**

**Симптом:** Даже после включения `avoidInlineStyle: false`, элементы всё равно имеют множественные классы `u-iko4 u-is4u u-is8s`. При сохранении эти классы попадают в `sections.json` вместе с CSS-правилами для них.

**Причина:** `avoidInlineStyle: false` предотвращает создание **новых** `u-*` классов для будущих изменений стилей, но НЕ чистит классы, уже записанные в сохранённом HTML/CSS секций. Если секция была открыта в редакторе с `avoidInlineStyle: true` (по умолчанию), GrapesJS сгенерировал `u-*` классы, которые попали в `sections.json`. При загрузке секции снова — эти классы загружаются как часть HTML, GrapesJS их парсит и они остаются.

**Схема накопления:**
```
avoidInlineStyle: true → style change → u-классы → сохранено в sections.json
avoidInlineStyle: false → загрузка секции → u-классы из JSON → они остаются
                         → новый style change → inline-стиль (не класс) ✅
                         → сохранение → u-классы (старые) + inline-стили (новые) → они остаются
```

**Фикс — чистить `u-*` классы при загрузке секции:**

В `loadSection()`, ПЕРЕД `editor.setComponents()` и `editor.setStyle()`:

```javascript
// 1. Удалить u-* классы из HTML
var cleanHtml = (s.html || '').replace(/\\bu-[a-zA-Z0-9]{4,}\\s*/g, ' ')
  .replace(/class="\s*"/g, '')
  .replace(/class="\s+/g, 'class="')
  .replace(/\s+"/g, '"')
  .trim();

// 2. Удалить u-* CSS-правила (включая цепочки типа .btn.btn-outline.u-icfj-2)
var cleanCss = (s.css || '').replace(/[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}/g, '');

// 3. При загрузке — чистить классы на всякий случай
editor.on('component:create', function(c) {
  var classes = c.getClasses() || [];
  var clean = classes.filter(function(cls) { return cls.indexOf('u-') !== 0; });
  if (clean.length !== classes.length) {
    c.setClasses(clean);
  }
  // ... остальные traits
});

editor.setComponents(wrapper);
if (cleanCss) editor.setStyle(cleanCss);
```

**Варианты формата `u-*` классов:**
- Классический: `u-iko4`, `u-is4u` — 5 букв/цифр
- С суффиксами: `u-icfj-2`, `u-imqiw-2-2` — с тире и цифрами
- В цепочках: `.btn.btn-outline.u-icfj-2` — составные селекторы

**Регулярки для чистки:**
```javascript
// HTML: удалить u-XXXXX классы
html.replace(/\bu-[a-zA-Z0-9-]+\s*/g, ' ')

// CSS: удалить правила, содержащие .u- (включая цепочки)
css.replace(/[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}/g, '')
```

**Профилактика — чистить JSON на сервере:**

Когда `u-*` классы уже накопились в `data/sections.json`, их нужно удалить оттуда напрямую через API:

```python
import json, re, requests

def clean_html(html_str):
    result = re.sub(r'\bu-[a-zA-Z0-9]{4,}\s*', ' ', html_str)
    result = re.sub(r'class="\s*"', '', result)
    result = re.sub(r'class="\s+', 'class="', result)
    result = re.sub(r'\s+"', '"', result)
    result = re.sub(r'\s{2,}', ' ', result)
    return result.strip()

def clean_css(css_str):
    return re.sub(r'[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}', '', css_str)

# Для каждой секции:
for s in sections:
    payload = {'id': s['id'],
               'html': clean_html(s.get('html', '')),
               'css': clean_css(s.get('css', ''))}
    requests.post('http://host/api/sections.php', json=payload)
```

**Проверка после чистки:**
```bash
curl -s http://host/data/sections.json | python3 -c "
import json, sys, re
data = json.load(sys.stdin)
for s in data:
    u = re.findall(r'u-[a-zA-Z0-9-]{4,}', s.get('html','') + s.get('css',''))
    if u: print(f'⚠️ {s[\"id\"]}: {u[:5]}')
print('✅ Done')
"

**Решение D — Уникальные классы через addClass (РЕКОМЕНДУЕТСЯ):**

Добавить каждому элементу **уникальный класс** (например `u-ipm7f`), не удаляя оригинальные классы (`.card`, `.btn`). GrapesJS при изменении стиля создаёт правило `.card.u-ipm7f { width: 48% }` — уникальный класс делает селектор специфичным для одного элемента.

```javascript
// Определить функцию один раз в loadSection():
function addUniqueClass(model) {
  if (!model || !model.getId || !model.getSelectors) return;
  var type = model.get('type');
  if (type === 'textnode' || type === 'text' || type === 'gjs-accordion-header') return;
  var id = model.getId();
  if (!id) return; // ⚠️ НЕ присваиваем ID элементам без него (списки, текст)
                   // Присваивание ID элементам без ID ломает редактирование текста!
  var uid = 'u-' + id;
  var classes = model.getClasses() || [];
  if (classes.indexOf(uid) < 0) {
    model.addClass(uid); // addClass добавляет и DOM-класс, и селектор
  }
  // Рекурсивно обходим дочерние элементы — используем .each() вместо for-цикла
  if (typeof model.components === 'function') {
    var children = model.components();
    if (children && children.length) {
      children.each(function(child) { addUniqueClass(child); });
    }
  }
}

// При создании нового компонента (из блока GrapesJS):
editor.on('component:create', function(c) {
  if (!c.getId()) {
    c.setId('u' + Math.random().toString(36).slice(2,8));
  }
  // ⚠️ Проверяем, нет ли уже u-класса (GrapesJS может пересоздавать компонент)
  var cls = c.getClasses() || [];
  var hasUClass = false;
  for (var ci = 0; ci < cls.length; ci++) {
    if (cls[ci].indexOf('u-') === 0) { hasUClass = true; break; }
  }
  if (!hasUClass) {
    c.addClass('u-' + c.getId());
  }
});

// После загрузки контента:
editor.setComponents(wrapper);
// ⚠️ НЕ вызывать addUniqueClass(editor.getComponents()) отдельно!
// component:create уже срабатывает для каждого компонента при setComponents.
// Дополнительный рекурсивный обход приводит к дублированию u-классов
// (GrapesJS пересоздаёт компоненты в процессе парсинга — например,
// сначала как default, потом как gjs-tip — и component:create срабатывает
// несколько раз для одного элемента).
```

**Ключевое правило: НЕ присваивать ID элементам, у которых его нет.**
- Элементы без ID в исходном HTML (LI, спан, textnode, простые div) пропускаются
- `model.setId()` для них сломает редактирование текста двойным кликом
- Только элементы с ID в исходном HTML (карточки, кнопки, заголовки с id) получают уникальный класс
- Новые элементы из GrapesJS-блоков получают ID и уникальный класс (и это нормально — GrapesJS сам управляет новыми компонентами)

**🚨 Рекурсивный обход children: `model.components()` возвращает Collection, а не массив**
В некоторых версиях GrapesJS `model.components()` возвращает объект Collection с методом `.at(i)`, а не массив. Цикл `for (var i = 0; i < children.length; i++)` может не сработать — используйте `children.each()`:

```javascript
function addUniqueClass(model) {
  // ...
  var children = model.components();
  if (children && children.length) {
    // ✅ Безопасный обход:
    children.each(function(child) {
      addUniqueClass(child);
    });
    // Или:
    // for (var i = 0; i < children.length; i++) {
    //   var child = children.at ? children.at(i) : children[i];
    //   if (child) addUniqueClass(child);
    // }
  }
}
```

**🚨 addUniqueClass вызывает model.components() на всех элементах — может упасть на textnode**
Функция проверяет `!model.getId`, `!model.getSelectors` и `type === 'textnode'` перед обработкой — textnode пропускаются. Но `model.components()` может упасть на некоторых служебных нодах. Добавьте try-catch или проверку `typeof model.components === 'function'`:

```javascript
function addUniqueClass(model) {
  if (!model || !model.getId || !model.getSelectors) return;
  var type = model.get('type');
  if (type === 'textnode' || type === 'text' || type === 'gjs-accordion-header') return;
  var id = model.getId();
  if (!id) return;
  var uid = 'u-' + id;
  var classes = model.getClasses() || [];
  if (classes.indexOf(uid) < 0) {
    model.addClass(uid);
  }
  if (typeof model.components !== 'function') return; // Безопасная проверка
  var children = model.components();
  if (children && children.length) {
    children.each(function(child) {
      addUniqueClass(child);
    });
  }
}
```

### 🚨 gjs-list-item требует `editable: true` (или полное удаление регистрации)

Без этого параметра текст внутри `<li>` не редактируется двойным кликом (хотя вложенные ссылки редактируются). Причина: GrapesJS по умолчанию не позволяет редактировать textnode внутри кастомного типа `gjs-list-item`.

**Вариант A — добавить `editable: true`:**
```javascript
```javascript
dc.addType('gjs-list-item', {
  isComponent: function(el) {
    if (el && el.tagName === 'LI') {
      return { type: 'gjs-list-item' };
    }
  },
  model: {
    defaults: {               // ⚠️ Использовать defaults, НЕ init(), чтобы editable: true был доступен до инициализации
      name: 'Элемент',
      draggable: true,
      droppable: false,
      editable: true           // ← БЕЗ ЭТОГО текст внутри LI не редактируется
    }
  }
});
```

Примечание: В GrapesJS 0.21.x `defaults` в model работает для полных определений. Если возникает `TypeError: Cannot set property defaults of #<n>`, используйте `init()` + `this.set()`:

```javascript
model: {
  init: function() {
    this.set('name', 'Элемент');
    this.set('draggable', true);
    this.set('droppable', false);
    this.set('editable', true);
  }
}
```

**Результат на DOM:**
```html
<div class="card u-ipm7f"> ... </div>   <!-- ✅ карточка — получила уникальный класс -->
<li> ... </li>                            <!-- ✅ список — без лишнего ID и класса, текст редактируется -->
```

**Проверка уникальных классов:**
```javascript
editor.on('component:create', function(c) { /* ... */ });
// После загрузки:
editor.setComponents(wrapper);
addUniqueClass(editor.getComponents()); // idempotent — безопасно вызывать повторно
```

**Как это работает:**
1. Каждому элементу с существующим ID добавляется класс `u-XXXXX` (например `u-ipm7f`)
2. Оригинальные классы (`.card`, `.btn`) **не удаляются** — глобальные стили site.css работают
3. GrapesJS при изменении стиля создаёт CSS-правило с ВСЕМИ селекторами, включая уникальный → `.card.u-ipm7f { width: 48% }`
4. Элемент с классами `.card.u-i34ii` не будет затронут — у него другой уникальный класс
5. Элементы без ID (LI, спан, текст) не получают лишних атрибутов — редактирование текста работает

**Решение E — ID-селектор через getSelectors() (НЕ РЕКОМЕНДУЕТСЯ — ломает DOM-классы):**

```javascript
function setupIdSelectors(model) {
  if (!model || !model.getId || !model.getSelectors) return;
  var type = model.get('type');
  if (type === 'textnode' || type === 'text' || type === 'gjs-accordion-header') return;
  if (!model.getId()) return;
  var selectors = model.getSelectors();
  if (selectors && selectors.reset) {
    selectors.reset();  // ❌ ЭТО УДАЛЯЕТ ВСЕ КЛАССЫ С DOM-ЭЛЕМЕНТА!
    selectors.add({ name: model.getId(), type: 'id' });
  }
  var children = model.components();
  if (children && children.length) {
    for (var i = 0; i < children.length; i++) {
      setupIdSelectors(children[i]);
    }
  }
}
```

**⚠️ Проблема:** `selectors.reset()` синхронизируется с DOM и **удаляет все классы** с элемента. Элемент теряет `.card`, `.btn` и т.д. — глобальные стили из site.css перестают работать, визуальное отображение в редакторе ломается.

**Решение F — component:update перехват (НЕ РЕКОМЕНДУЕТСЯ — срабатывает поздно):**

```javascript
editor.on('component:update', function(c) {
  var st = c.getStyle();
  if (st && Object.keys(st).length > 0) {
    c.addStyle(st);
    c.setStyle({});
  }
});
```

**⚠️ Проблема:** `component:update` срабатывает **после** того, как GrapesJS уже создал CSS-правило для классов и применил его к DOM. К моменту срабатывания обработчика все элементы с тем же классом уже изменили ширину/фон. Обработчик может перенести стили в inline, но визуально изменение уже произошло.

**Решение A — avoidInlineStyle: false + component:update (альтернатива):**

Включить inline-режим в GrapesJS и слушать `component:update` (не `component:styleUpdate` — он не срабатывает в некоторых версиях) для переноса стилей:

```js
editor = grapesjs.init({
  // ...
  avoidInlineStyle: false,  // разрешить inline-стили (true = только классовые CSS-правила)
  // ...
});

// При любом изменении компонента — переносим стили из class-based правил в inline
editor.on('component:update', function(c) {
  var _st = c.getStyle();
  if (_st && Object.keys(_st).length > 0) {
    c.addStyle(_st);
    c.setStyle({});
  }
});
```

**Решение B — Inline-стили через Traits (проще, вручную):**

1. Выбрать элемент
2. Вкладка **Traits** (⚙️) → поле **Style**
3. Написать `width:48%; background:#436c91`
4. Нажать Enter
5. Inline-стили всегда применяются только к одному элементу

**Решение C — ID-селекторы через Styles (осторожно, есть нюанс):**

1. В Traits задать элементу ID (например `btn-1`)
2. В Styles в поле Selector написать `#btn-1`
3. GrapesJS создаст CSS-правило с селектором `.\\#btn-1` (экранированная решётка)
4. **Нужна нормализация** при сохранении/сборке — замена `.\\#` → `#` (см. отдельный pitfall про `\\#`)

### 🚨 GrapesJS: Traits панель не показывает ID/Class

**Симптом:** Вкладка ⚙️ Traits показывает только кастомные атрибуты (href, target для ссылок), но нет поля **ID** или **Class**.

**Причина:** GrapesJS по умолчанию не добавляет ID/Class traits для всех типов компонентов. Только явно объявленные traits показываются.

**Фикс — добавить ID trait глобально через `component:create` событие:**

```js
editor = grapesjs.init({ ... });

// Добавить ID trait всем компонентам при создании
editor.on('component:create', function(c) {
  var tr = c.get('traits') || [];
  var hasId = tr.some(function(t) { return t.name === 'id'; });
  if (!hasId) {
    tr.unshift({ type: 'text', name: 'id', label: 'ID' });
    c.set('traits', tr);
  }
});
```

**Либо через `domComponents` в init (менее надёжно — не работает для link типа):**

```js
editor = grapesjs.init({
  domComponents: {
    defaults: [{
      type: 'default',
      traits: [
        { type: 'text', name: 'id', label: 'ID' },
        { type: 'text', name: 'class', label: 'Class' }
      ]
    }]
  }
});
```
Примечание: этот способ добавляет traits только для элементов без своего типа. Для `<a>` (тип `link`) нужен `component:create` подход.

### 🚨 PHP build — JS escaping в double-quoted строках (`\\'` ломает JavaScript)

```php
// ❌ PHP double-quoted: \' → literal \' (2 символа)
$js = "var x = D(\'id\');";    // HTML: D(\'id\') — JS SyntaxError!

// ✅ PHP double-quoted: ' без слеша (одиночная кавычка не требует экранирования)
$js = "var x = D('id');";     // HTML: D('id') — JS валидно
```

**Проверка:** посмотреть hex исходного PHP-файла — если вокруг строки двойные кавычки `"..."`, то `\'` внутри неё даёт `\'` в HTML. Однокавычные строки `'...'` трактуют `\'` правильно (как экранированную кавычку → `'`).

**Фикс:** в PHP double-quoted строках не экранировать одиночные кавычки — писать `'` напрямую:

**Симптом:** В собранном index.html скрипты не работают, консоль `SyntaxError: Unexpected identifier 'window'` на строке `}}window.xxx=...`.

**Причина (две проблемы):**

**1. `}}` без `;` перед `window`** — в минифицированном JS на одной строке после `function(){...}}` обязательно нужен `;` перед следующим `window.xxx=...`. JS-парсер без `;` воспринимает `}window` как ошибку:
```js
// ❌ Ломается:
window.a=function(){...}}window.b=function(){...}
// ✅ Работает:
window.a=function(){...}};window.b=function(){...}
```

**2. `\"` в PHP single-quoted строках** — `\"` остаётся как литерал `\"` (два символа), а не как `"`. В HTML выдаётся `\"`, JS видит обратный слеш.
```php
// PHP single-quoted — ❌ `\"` не escape, а литерал
$js = 'alert(\"hello\")';  // HTML: alert(\"hello\") — ошибка JS
// PHP single-quoted — ✅ `"` без слеша
$js = 'alert("hello")';   // HTML: alert("hello") — правильно
```

**Фикс — PHP double-quoted строки + JS single-quotes + `;` между функциями:**
```php
$js = "function D(e){return document.getElementById(e)}"
    . "window.openFS=function(e){var t=D(e);t.classList.add('open')};"
    . "window.closeFS=function(e){D(e).classList.remove('open')};"
    . "lucide.createIcons();";
$scripts = '<script>' . $js . '</script>';
```

### 🚨 CSS content: Unicode — не путать JS и CSS форматы

**Симптом:** `content: '\u2713'` в CSS показывает букву `u`, а не галочку.

**Причина:** CSS Unicode escape — `\2713` (без u). JS формат `\u2713` в CSS воспринимается как `u` + `2713`.

**Фикс:**
```css
/* ❌ JS-формат — не работает */
content: '\u2713';
/* ✅ CSS-формат */
content: '\2713';
/* ✅ Лучше — реальный символ */
content: '✓';
```

### 🚨 Drag & Drop: сохранять DOM-ссылки до очистки

**Симптом:** DnD не срабатывает — "Не определена позиция".

**Фикс:** Сохранять `dragId`, индикатор и `beforeEl` ДО вызова `onDragEnd()`:
```js
function onDrop(e) {
  e.preventDefault();
  const id = dragId;
  const indicator = document.querySelector('.drop-indicator');
  const beforeEl = indicator?.nextSibling;
  onDragEnd(e);  // очищает dragId и удаляет индикатор
  if (!id || !indicator) return;
  const block = document.querySelector(`[data-id="${id}"]`);
  const parent = block.parentNode;
  if (beforeEl && beforeEl.parentNode === parent)
    parent.insertBefore(block, beforeEl);
  else
    parent.appendChild(block);
}
```

### 🚨 Docker exec deploy: права www-data

**Симптом:** PHP не может писать в JSON-файл (config.json, sections.json).

**Причина:** Файл создан через `docker exec` от root, а PHP от www-data.

**Фикс:**
```bash
docker exec cms-php sh -c 'chown -R www-data:www-data /var/www/html/data/ && chmod -R 664 /var/www/html/data/'
```

## Related skills

- `visual-editor-cms` — PHP/Docker alternative (overlapping heavily)
- `page-builder-selection` — evaluation history, GrapesJS deployment basics, Style Manager config, block presets
- `ssh-from-container` — SSH to host (91.132.57.16) for deploying files
- `static-content-serving` — serving static content via Caddy
