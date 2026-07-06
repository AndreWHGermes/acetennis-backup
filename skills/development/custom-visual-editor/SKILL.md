---
name: custom-visual-editor
description: Build a custom visual page editor (replacing GrapesJS) using vanilla JS + SortableJS + CSS Grid + JSON storage on PHP/Docker stack. Inspired by Elementor UX patterns — inline editing, widget panel, right-click context menu, navigator tree.
tags: [visual-editor, sortablejs, vanilla-js, css-grid, json, elementor, php, docker, drag-drop, inline-editing]
---

# Custom Visual Editor (replacing GrapesJS)

Architecture and UX patterns for a custom visual page editor built on PHP/Docker + JSON storage, using vanilla JS + SortableJS instead of GrapesJS.

## When to apply

- User has a PHP-based CMS with JSON storage for page sections
- Current editor (GrapesJS) is hard to extend — adding new block types (accordion, grid, cards) is painful
- User wants to replace GrapesJS with a lightweight, fully controllable editor
- User prefers PHP + Docker stack (no React/Node second runtime)
- User wants Elementor-inspired UX: inline editing, widget panel, right-click, navigator

## Architecture

```
┌─────────────────────────────────────────────┐
│  PHP CMS (Docker, port 8093)                │
│                                             │
│  Admin panel (admin.php)                    │
│  ├── Section list (SortableJS)             │
│  ├── Editor (our custom editor)             │
│  │   ├── Widget panel (sortable blocks)     │
│  │   ├── Canvas (live preview with grid)    │
│  │   ├── Navigator (tree of elements)       │
│  │   └── Properties panel (per-block)       │
│  └── Settings (global, categories, colors)  │
│                                             │
│  API (PHP): sections, categories, config    │
│  Storage: JSON files (sections.json, etc.)  │
│  Build: build.php → output/index.html       │
└─────────────────────────────────────────────┘
```

**No React, no Node, no second runtime.** Just vanilla JS + SortableJS (6KB) in the browser, talking to PHP API.

## Data model (JSON)

```json
{
  "id": "section-hero",
  "type": "hero",           // block type
  "title": "Главный экран",
  "category": "main",
  "order": 0,
  "props": {
    "columns": 1,
    "paddingY": "64px",
    "bgColor": "#1d3454",
    "textColor": "#ffffff"
  },
  "content": {
    "heading": "Теннисная школа «Эйс»",
    "subtitle": "Санкт-Петербург, Хасанская ул. 19",
    "cta": "Записаться",
    "ctaUrl": "#booking"
  },
  "children": [
    {
      "type": "card",
      "props": {
        "icon": "target",
        "title": "Для детей",
        "description": "Группы от 4 лет"
      }
    }
  ],
  "html": "<h2 class=\"section-title\">...</h2>"
}
```

Every block has:
- `type` — identifies the block class
- `props` — configurable parameters (columns, padding, colors)
- `content` — text fields (editable inline)
- `children` — nested blocks (for accordion items, grid cards)

## Block types (initial set)

| Type | Name | Key behavior |
|------|------|-------------|
| `hero` | Герой | Heading + subtitle + CTA |
| `text` | Текст | Contenteditable paragraph |
| `grid` | Сетка | Children as columns (grid-cols-N) |
| `card` | Карточка | Icon + title + description |
| `accordion` | Аккордеон | Dynamic children as items |
| `gallery` | Галерея | Images grid |
| `divider` | Разделитель | Spacing |
| `cta` | CTA-секция | Button + background |
| `callout` | Подсказка | Colored info box |
| `custom` | HTML | Arbitrary HTML (user power tool) |

## Adding a new block type (~30-40 min with AI help)

| Step | What | Who |
|------|------|-----|
| 1 | Define JSON schema (props + content + children) | AI |
| 2 | Create HTML + Tailwind render template | AI |
| 3 | Add properties panel (columns, padding, color) | AI |
| 4 | Register in block palette (widget panel) | AI |
| 5 | User reviews, tests | User (~10-15 min) |
| 6 | Fixes | AI |
| **Total** | **Working time** | **~30-40 min** |

## Elementor-inspired UX patterns

### 1. Section → Grid → Block hierarchy

```
Section (flex-col container)
  └── Grid (grid-cols-N)
       ├── Block (card, text, etc.)
       └── Block
```

CSS Grid used directly — no mysterious GrapesJS layout engine. User selects column count, CSS sets `grid-template-columns`.

### 2. Inline editing (contenteditable)

Click any text block on the canvas → edit directly. No side panel needed for text.

```js
// On block click:
block.contentEditable = true;
block.focus();

// On blur:
block.contentEditable = false;
saveBlockContent(block.id, block.innerText);
```

### 3. Widget panel (left sidebar)

SortableJS list of available block types. Drag into canvas → creates block with default props.

```
Widget Panel
├── Секции
│   ├── ▦ Герой
│   ├── ▦ Текст
│   ├── ▦ CTA-секция
│   └── ▦ Разделитель
├── Карточки
│   ├── ▦ Карточка
│   └── ▦ Сетка карточек
├── Медиа
│   ├── ▦ Галерея
│   └── ▦ Изображение
└── Прочее
    ├── ▦ Аккордеон
    ├── ▦ Подсказка
    └── ▦ HTML-код
```

### 4. Right-click context menu

| Action | Effect |
|--------|--------|
| Duplicate | Clone block + children |
| Delete | Remove block with animation |
| Copy | Copy to internal clipboard |
| Paste | Insert after current block |
| Move Up | Swap with previous sibling |
| Move Down | Swap with next sibling |
| Save as Block | Save to reusable blocks |

### 5. Navigator (right sidebar tree)

Hierarchical tree view of all blocks on the page. Click to select, drag to reorder within tree.

```
📄 Главная
  └── 🟦 Герой
  └── ▦ Текст
  └── 📦 Аккордеон
       ├── 📋 Пункт 1
       └── 📋 Пункт 2
  └── 🃏 Сетка (3 колонки)
       ├── 🏷️ Карточка
       ├── 🏷️ Карточка
       └── 🏷️ Карточка
```

### 6. Properties panel (per-block)

When a block is selected, show relevant controls:
- **Columns**: range slider (1-6) → sets `grid-cols-N`
- **Padding**: preset values (none, sm, md, lg, xl)
- **Background**: color picker
- **Text color**: color picker
- **Width**: full / wide / narrow
- **Animation**: entrance animation (future)

### 7. Responsive preview

Desktop / Tablet / Mobile breakpoints. Resize the canvas viewport. Per-breakpoint props override.

```json
{
  "props": {
    "paddingY": "64px",
    "paddingY_mobile": "32px"
  }
}
```

### 8. Multi-select + bulk edit

Shift+click multiple blocks → edit properties that apply to all (padding, background, text color).

### 9. Duplicate (Ctrl+D)

Clone the selected block and all its content. Insert immediately after.

### 10. Keyboard shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl+D | Duplicate |
| Ctrl+C | Copy |
| Ctrl+V | Paste |
| Delete | Delete selected |
| Ctrl+Z | Undo |
| Ctrl+Shift+Z | Redo |
| ↑ / ↓ | Navigate siblings |
| Ctrl+S | Save |

## Technical implementation

### SortableJS integration

```js
// Widget panel → canvas drag
const widgetList = new Sortable(document.getElementById('widget-panel'), {
  group: {
    name: 'blocks',
    pull: 'clone',
    put: false
  },
  sort: false
});

// Canvas drop zones
const canvas = new Sortable(document.getElementById('canvas'), {
  group: {
    name: 'blocks',
    pull: true,
    put: true
  },
  onAdd: function(evt) {
    const type = evt.item.dataset.blockType;
    const block = createBlock(type, defaultProps[type]);
    // Replace clone with actual block
    evt.item.replaceWith(block);
    saveToJson();
  },
  onEnd: function(evt) {
    saveToJson(); // reorder
  }
});
```

### Block rendering from JSON

```js
function renderBlock(blockData) {
  const el = document.createElement('div');
  el.className = `block block-${blockData.type}`;
  el.dataset.blockId = blockData.id;
  el.dataset.blockType = blockData.type;
  
  // Content
  if (blockData.type === 'text') {
    el.innerHTML = `<p contenteditable="true">${blockData.content.text}</p>`;
  } else if (blockData.type === 'grid') {
    el.style.display = 'grid';
    el.style.gridTemplateColumns = `repeat(${blockData.props.columns || 3}, 1fr)`;
    blockData.children.forEach(child => {
      el.appendChild(renderBlock(child));
    });
  }
  // ... more types
  
  return el;
}
```

### Saving

```js
function savePage() {
  const blocks = [];
  document.querySelectorAll('#canvas > .block').forEach(el => {
    blocks.push(serializeBlock(el));
  });
  fetch('api/sections.php', {
    method: 'PUT',
    body: JSON.stringify({id: currentSectionId, blocks})
  });
}
```

## Pitfalls

### 🚨 Don't implement arbitrary HTML editing
If user needs "insert any HTML" — keep a fallback HTML block type, but don't try to build a full HTML editor. The custom editor is for known block types only.

### 🚨 SortableJS group naming
Widget panel uses `pull: 'clone'` (keeps original in palette). Canvas uses `pull: true, put: true`. If group names mismatch, drag won't work between panels.

### 🚨 Inline editing + Undo
`contenteditable` breaks the undo stack because it mutates DOM tree directly. Solution: snapshot JSON before each edit, compare on blur.

### 🚨 contenteditable fires on every keystroke
Debounce save on contenteditable blur, not on keydown. Or save only when user finishes editing (blur event).

### 🚨 8-pixel drag offset
SortableJS has a default 0px threshold. Set `delay: 100, delayOnTouchOnly: true` for mobile, and consider `scroll: true` for long canvases.

### 🚨 Navigator and canvas must stay in sync
When user reorders in the navigator tree, the canvas DOM must update. When user reorders on canvas, the navigator must update. Use a single source of truth (the JSON data) and re-render both.

### 🚨 JSON serialization of contenteditable
Use `.innerText` for plain text content, `.innerHTML` for rich text. Never use `.textContent` (loses formatting) or raw `.innerHTML` for user-typed content (security).

## Prior art from this project

- The PHP CMS (port 8093) already stores sections as JSON with full CRUD API
- Current GrapesJS editor will be replaced piece by piece
- Material 3 design tokens (design-tokens.css) are already deployed for consistent theming
- SortableJS is already used in the admin panel for section reordering

## Concrete implementation (port 8094 / Docker `builder`)

The actual modular implementation lives at port 8094 in the Docker container `builder`.
Deploy commands, full file tree, and session-tested pitfalls are in `references/builder-port-8094.md`.

### Quick file tree

```
builder/
├── MAP.md              ← Читать перед правкой
├── config.php          ← Константы
├── index.php           ← Роутер
├── lib/                ← PHP-рендеры
│   ├── helpers.php, render.php
│   └── blocks/         ← 12 файлов (heading, text, section, cards, card, columns...)
├── admin/index.php
├── editor/index.php    ← Подключает 20+ JS
├── api/pages.php
└── js/editor/
    ├── utils.js, render.js, init.js, sortable.js
    ├── selection.js, properties.js, history.js, navigator.js
    └── blocks/         ← 12 JS-файлов (одноимённо с PHP)
```

### Quick deploy

```bash
cd /opt/data/builder && \
tar -cf - <changed-files> | \
ssh -o StrictHostKeyChecking=no -o BatchMode=yes \
  -i ~/.ssh/id_rsa root@91.132.57.16 \
  "docker exec -i builder sh -c 'cd /var/www/html && tar -xvf - && echo OK'" 2>&1
```

See `references/builder-port-8094.md` for: full file tree, deploy commands per scenario, renderSection fix, cards→children[] migration, verification commands, and all session-tested pitfalls.

## Reference files

- `references/elementor-ux-patterns.md` — detailed breakdown of Elementor-inspired UX patterns
- `references/block-schemas.md` — JSON schemas for each block type
- `references/block-architecture-conventions.md` — container vs leaf blocks, widgets defaults, cards refactoring, CONTAINER_TYPES, properties panel, migration from `items[]`

## Фёдор's conventions (port 8094)

These rules come from repeated corrections during the port-8094 builder project.

### Minimal block defaults

When a user drags a block from the widget panel, the block must contain **minimal** content:
- Container blocks (`cards`, `columns`): **empty** or **1 child max**
- Never fill with 3 pre-created cards, items, or complex nested structures
- Фёдор explicitly rejected 3-card default: *"Нужно, чтобы одна карточка просто была"*
- If there's a default, it's 1 minimal example — user adds more if needed

### Container blocks use `children[]`, not `items[]`

Monolithic `items[]` format makes cards non-draggable/non-selectable individually.
Always prefer `children[]` with typed child blocks (`card`, `heading`, `text`).
Migration path from `items[]` is documented in the block architecture reference.

### Block type registration

Every type must appear in exactly one of:
- `CONTAINER_TYPES` — blocks that can receive drops (section, columns, cards, grid, accordion, card)
- `LEAF_TYPES` — blocks that cannot have children (heading, text, image, button, divider, spacer)

### Properties panel minimalism

For container blocks, properties show only structural controls (columns, gap, bgColor).
Inline item editors are removed — children are standalone editable blocks.
