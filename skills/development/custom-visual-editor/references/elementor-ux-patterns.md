# Elementor-inspired UX patterns

Reference for the custom visual editor. These patterns were identified from studying Elementor's interface and are adapted for a vanilla JS + PHP + CSS Grid stack.

## 1. Section → Column → Widget hierarchy

Elementor's core structural hierarchy:

```
Section
  └── Column (inner)
       └── Widget (component)
```

In our editor, this maps to:

```
Container (section)
  └── Grid (grid-cols-N)
       └── Block (card, text, accordion-item, etc.)
```

Key difference: Elementor uses a separate Column concept. We use CSS Grid directly — fewer layers, same flexibility.

## 2. Widget Panel (left sidebar)

Elementor's panel shows:
- Categories of widgets (Basic, Pro, WordPress, etc.)
- Search field at top
- Drag from panel → drop into canvas
- Icon + label per widget

Implementation:
- HTML list with `data-block-type="hero"` attributes
- SortableJS with `pull: 'clone'` (keeps widget in palette)
- Categories as collapsible sections
- Search filter on keyup

## 3. Inline editing (WYSIWYG)

Elementor:
- Click text → editable inline
- Mini toolbar appears (bold, italic, link, etc.)
- Changes reflected immediately
- No need to open side panel for text

Implementation:
- `contenteditable="true"` on `.block-title`, `.block-text`, etc.
- On focus: save JSON snapshot for undo
- On blur: serialize `.innerText` or `.innerHTML` to JSON
- Mini toolbar: optional `<div class="inline-toolbar">` that appears on text selection

## 4. Navigator (tree view)

Elementor's Navigator:
- Hierarchical tree showing all elements
- Click to select on canvas
- Drag to reorder (works both in tree and on canvas)
- Eye icon to hide/show elements
- Indication of custom changes (blue dot)

Implementation:
- Recursive `<ul>` tree matching the JSON structure
- Each item: icon + type name + first few chars of title
- Click → select block on canvas (+ highlight)
- SortableJS on the tree itself for reordering
- A single source of truth (JSON) prevents sync issues

## 5. Right-click context menu

Elementor's context menu:
- Duplicate
- Copy / Paste Style
- Delete
- Save as Template
- Add New Column (in sections)
- Navigate Up/Down

Implementation:
```js
block.addEventListener('contextmenu', function(e) {
  e.preventDefault();
  showContextMenu(e.clientX, e.clientY, [
    { label: 'Дублировать', icon: 'copy', action: () => duplicateBlock(id) },
    { label: 'Удалить', icon: 'trash-2', action: () => deleteBlock(id) },
    { label: 'Копировать', icon: 'clipboard', action: () => copyBlock(id) },
    { label: 'Вставить', icon: 'clipboard-paste', action: () => pasteBlockAfter(id) },
    { type: 'separator' },
    { label: 'Переместить вверх', icon: 'chevron-up', action: () => moveBlock(id, -1) },
    { label: 'Переместить вниз', icon: 'chevron-down', action: () => moveBlock(id, 1) },
  ]);
});
```

## 6. Properties panel (per-block context)

Elementor shows different controls depending on selected widget type:
- Heading: text, tag (h1-h6), align, link
- Image: src, alt, size, link, caption
- Button: text, link, icon, size, hover animation

Implementation:
- When block is selected, read `block.dataset.blockType`
- Show relevant `<form>` with controls based on block schema
- On change → update JSON → re-render block
- Controls: input, color-picker, select, range-slider, toggle

## 7. Responsive preview

Elementor:
- Desktop / Tablet / Mobile icons at bottom
- Each breakpoint: separate settings (margin, padding, font-size)
- Canvas viewport resizes
- Tablet: 768px, Mobile: 360px

Implementation:
- Container width changes via CSS class (`.preview-desktop`, `.preview-tablet`, `.preview-mobile`)
- Each prop can have breakpoint suffix: `paddingY_mobile`
- On breakpoint switch: show active breakpoint props in panel

## 8. Global styles / Site Settings

Elementor:
- Site identity (logo, favicon)
- Global colors (primary, secondary, text, accent)
- Global fonts (heading, body)
- Layout (container width, content width, spacing)

Implementation:
- Already have this in config.json + design-tokens.css
- Theme panel: show/edit Material 3 tokens
- Global changes re-render all blocks

## 9. Multi-select + bulk edit

Elementor:
- Shift+click to add to selection
- Properties panel shows controls that apply to all selected elements
- Can delete, duplicate, copy all selected at once

Implementation:
- Track `selectedBlocks` array (vs single `selectedBlock`)
- Shift+click: toggle block id in array
- Border highlight on all selected
- Properties panel: only show controls that are common (padding, bg, text color)
- Bulk delete/duplicate

## 10. Undo / Redo (History)

Elementor:
- Ctrl+Z / Ctrl+Shift+Z
- History panel shows steps with timestamps
- Each step is a snapshot of the page JSON

Implementation:
- `history = []` — array of JSON snapshots
- `historyIndex = -1` — current position
- On any change: snapshot JSON, push to history, increment index
- On undo: restore history[--index]
- On redo: restore history[++index]
- Cap at 50 entries
