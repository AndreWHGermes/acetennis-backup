# Block Architecture Conventions

From the port 8094 Custom Page Builder project (Фёдор).

## Core principle

**Minimal defaults.** When a user drags a block from the widget panel, the block should contain as little pre-filled content as possible. No complex nested structures by default.

## Container vs Leaf blocks

| Type | Kind | Uses `children[]` | Strategy |
|------|------|-------------------|----------|
| `section` | container | via `columns[*].blocks[]` | 2 columns with 1 heading + 1 text each |
| `cards` | container | **yes** — each child is a `card` block | Empty grid or **1 card** with heading+text |
| `card` | container | yes — holds any blocks inside | Empty, user drops blocks into it |
| `columns` | container | yes — each child occupies a column cell | Empty, just grid structure |
| `grid` | container | **no** (uses `items[]` — legacy) | Keep minimal |
| `accordion` | container | **no** (uses `items[]` — legacy) | Keep minimal |
| `heading` | leaf | no | Single H3 with "Heading" |
| `text` | leaf | no | Empty `<p>` |
| `image` | leaf | no | Empty with placeholder |
| `button` | leaf | no | "Button" → "#" |
| `divider` | leaf | no | Simple line |
| `spacer` | leaf | no | 40px height |

## Cards block design (refactored)

**DON'T** use monolithic `items[]` format:

```json
// BAD — monolithic, cards not individually editable
{ "type": "cards", "settings": { "items": [{ "title": "X", "description": "Y" }] } }
```

**DO** use `children[]` with individual `card` blocks:

```json
// GOOD — each card is its own block
{ "type": "cards", "settings": { "columns": "2", "gap": "24" },
  "children": [
    { "type": "card", "settings": { "bgColor": "#f8f9fa", "padding": "20" },
      "children": [
        { "type": "heading", "content": "Card", "settings": { "level": "h3" } }
      ]
    }
  ]
}
```

### Widget panel default

When user drags **Cards** from widgets, create:
- Grid container with `columns: "2"`, `gap: "24"`
- **No** children by default (empty grid)
- User adds `card` blocks inside manually

## Migration from items[] to children[]

When rendering existing data, check for old `items[]` format and convert on the fly:

```js
let cards = block.children || [];
if (cards.length === 0 && block.settings.items?.length) {
  cards = block.settings.items.map(item => ({
    type: 'card',
    id: 'card_' + Date.now(),
    settings: { bgColor: '#f8f9fa', padding: '20' },
    children: [
      ...(item.title ? [/* heading block */] : []),
      ...(item.description ? [/* text block */] : [])
    ]
  }));
}
```

## CONTAINER_TYPES registration

Every container block type must be listed in `CONTAINER_TYPES` in `init.js` (JS) so drag-and-drop into it works:

```js
const CONTAINER_TYPES = ['section', 'columns', 'cards', 'grid', 'accordion', 'card'];
```

Leaf blocks (`LEAF_TYPES`) cannot receive drops:

```js
const LEAF_TYPES = ['heading', 'text', 'image', 'button', 'divider', 'spacer'];
```

## Properties panel (block settings)

For container blocks with `children[]`, properties should show structural controls only:

- `cards`: columns (text input), gap (text input) + placeholder text "Drop card blocks inside the grid"
- `card`: bgColor (color picker), padding (text input) — children edit individually
- `columns`: count (select), gap (text input)

No inline items editing in properties — children are standalone blocks.

## Files to touch when adding/changing a block

| File | What to change |
|------|---------------|
| `lib/blocks/<type>.php` | PHP render function |
| `js/editor/blocks/<type>.js` | JS render function |
| `js/editor/utils.js` | `createBlock()` default settings |
| `js/editor/properties.js` | Properties panel UI |
| `js/editor/render.js` | Switch-case dispatch |
| `js/editor/init.js` | `CONTAINER_TYPES` or `LEAF_TYPES` |
| `editor/index.php` | Script include tag |
