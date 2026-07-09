# DnD Architecture Patterns (from July 2026 port-8094 editor)

## Bug: `this` context lost in nested function (`renderChildren`)

**Symptom:** Canvas renders empty. `TypeError: this.renderNode is not a function` in console. `editor.nodes` has 20 items but canvas has 0 children.

**Root cause:** `renderChildren` is defined as a `function` declaration inside `renderNode` method. When called as `renderChildren(el, node, allNodes)` — no `this` binding — `this` is `undefined`. The `forEach(this)` parameter doesn't help because `this` was already `undefined` in the `renderChildren` scope.

**Fix — capture `const self = this` at the top of `renderNode`, use `self.renderNode()`:**

```js
renderNode(node, nodes) {
    const self = this;  // ← capture editor context

    function renderChildren(parentEl, parentNode, allNodes) {
        parentNode.children.forEach(childId => {
            const child = allNodes[childId];
            if (child) {
                parentEl.appendChild(self.renderNode(child, allNodes));  // ← self, not this
            }
        });  // ← no `, this` arg
    }
}
```

**Prevention:** Any nested `function` inside a method referencing `this` must capture `self = this`, be an arrow function, or be bound.

---

## Bug: DnD methods defined but NOT connected as event listeners

**Symptom:** All DnD methods exist. Green indicators appear. But drops do nothing.

**Root cause:** `handleDragOver` and `handleDrop` were defined but never registered:
```js
// MISSING from init():
canvas.addEventListener('dragover', (e) => { e.preventDefault(); ... });
canvas.addEventListener('drop', (e) => { e.preventDefault(); ... });
```

Without `dragover` → `e.preventDefault()`, the browser never allows drop. Without `drop` listener, the drop event is never processed.

**Diagnosis:**
```bash
grep -c 'addEventListener.*dragover' editor.html  # → 0 means broken!
```

---

## Bug: `clearDragHover()` ordering

**Symptom:** `handleDragOver()` always resulted in `_hoverTarget = null`. Visual feedback never appeared — only red indicators when moving over containers.

**Root cause:** `clearDragHover()` was called AFTER `this._hoverTarget = { uuid, position }` was set. `clearDragHover()` sets `this._hoverTarget = null`, immediately wiping the value that was just set.

**Fix:** Move `clearDragHover()` BEFORE the assignment:
```js
this.clearDragHover();          // ← clears _hoverTarget and CSS classes
this._hoverTarget = { uuid, position };  // ← sets new target (persists!)
```

---

## Bug: `clearDragHover()` called before `handleDrop()` (event listener)

**Symptom:** Green indicators show correctly during drag. Drop fires. But nothing happens.

**Root cause:** The `drop` event listener calls `clearDragHover()` BEFORE `handleDrop()`:
```js
// ❌ BROKEN — clears _hoverTarget before handleDrop can read it
canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    this.clearDragHover();   // ← _hoverTarget = null
    this.handleDrop(e);      // ← checks _hoverTarget → null → returns!
});

// ✅ CORRECT — handleDrop clears internally
canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    this.handleDrop(e);  // ← handleDrop calls clearDragHover internally
});
```

---

## Bug: `editor._dragData` fallback for synthetic drag events

**Symptom:** `canDrop()` returned false for all drag operations, even valid ones. `handleDragOver()` set `_hoverTarget` correctly but `canDrop()` received empty data.

**Root cause:** `e.dataTransfer.getData('text/plain')` returns **empty string** during synthetic `dragover` events. `getData()` is only reliably available during the `drop` event.

**Fix:** Store drag payload in `editor._dragData` at `dragstart` and use as fallback:

```js
// Store at dragstart:
editor._dragData = 'move:' + uuid;     // existing block
editor._dragData = 'palette:' + type;   // palette item

// Read with fallback everywhere:
const data = e.dataTransfer.getData('text/plain') || editor._dragData || '';
```

---

## Bug: `isDescendant` parameter reversal

**Symptom:** Moving a section before/after another block always failed. `canDropMove` returned false for valid operations.

**Root cause:** Called `isDescendant(sourceUuid, targetUuid)` — asking "is TARGET inside SOURCE?" — which returns true when target is nested inside source.

**Fix:** `isDescendant(ANCESTOR_candidate, NODE_to_check)`. For DnD: "is SOURCE inside TARGET?" — blocking circular moves (parent into child):
```js
// ❌ Wrong
if (this.isDescendant(sourceUuid, targetNode.uuid)) return false;

// ✅ Correct
if (this.isDescendant(targetNode.uuid, sourceUuid)) return false;
```

---

## Bug: `reorderRoot` — delete+re-add ignores position (no undo support)

**Symptom:** Root-level section reorder shows correct green indicator but block always moves to LAST position. Undo doesn't revert the reorder.

**Root cause:** The old implementation:
```js
const temp = this.nodes[sourceUuid];
delete this.nodes[sourceUuid];
this.nodes[sourceUuid] = temp;
// ^ Always puts source at END of Object.keys() order.
```
Also didn't use the command bus, so undo skipped this change entirely.

**Fix — rebuild `nodes` in correct order + use `ReorderCommand`:**

```js
reorderRoot(sourceUuid, targetUuid, position) {
    const rootUuids = Object.keys(this.nodes).filter(id => this.nodes[id] && !this.nodes[id].parent);
    const srcIdx = rootUuids.indexOf(sourceUuid);
    const tgtIdx = rootUuids.indexOf(targetUuid);
    if (srcIdx === -1 || tgtIdx === -1) return;

    rootUuids.splice(srcIdx, 1);
    const newTgtIdx = rootUuids.indexOf(targetUuid);
    if (newTgtIdx === -1) return;

    const insertPos = position === 'before' ? newTgtIdx : newTgtIdx + 1;
    rootUuids.splice(insertPos, 0, sourceUuid);

    const cmd = this.cmdReorder(rootUuids);
    this.execute(cmd);
}
```

**ReorderCommand** stores `previousKeys` for rollback and rebuilds the `nodes` object in the desired order:
```js
class ReorderCommand {
    constructor(orderedRootUuids) {
        this.orderedRootUuids = orderedRootUuids;
        this.previousKeys = null;
    }

    execute(nodes) {
        this.previousKeys = Object.keys(nodes);
        const nonRootUuids = Object.keys(nodes).filter(id => nodes[id] && nodes[id].parent);
        const reordered = {};
        this.orderedRootUuids.forEach(id => { if (nodes[id]) reordered[id] = nodes[id]; });
        nonRootUuids.forEach(id => { if (nodes[id]) reordered[id] = nodes[id]; });
        // Replace keys preserving object reference
        Object.keys(nodes).forEach(key => delete nodes[key]);
        Object.keys(reordered).forEach(key => { nodes[key] = reordered[key]; });
    }

    rollback(nodes) { /* restore previousKeys order */ }
}
```

**Registration:** `cmdReorder(orderedRootUuids) { return new ReorderCommand(orderedRootUuids); }`

---

## Bug: `addBlock()` called but undefined

**Symptom:** Palette drag appears to work (green indicators show) but no block is created. Silent failure.

**Root cause:** `addBlock(type, parentId, position)` is called throughout `handlePaletteDrop` but was never defined on the editor object.

**Fix:**
```js
addBlock(type, parentId, position) {
    const cmd = this.cmdInsert(type, parentId, position);
    this.execute(cmd);
},
```

---

## Grip handle — always visible

```css
.canvas-block .grip-handle {
    display: flex;            /* NOT display: none */
    opacity: 0.4;             /* faded but always visible */
    transition: opacity 0.15s;
}
.canvas-block:hover > .grip-handle { opacity: 0.85; }
.canvas-block .grip-handle:hover { opacity: 1; }
```

## Grip handle position

Top-left corner of the block, NOT offset outside:

```css
.canvas-block .grip-handle {
    position: absolute;
    top: 0; left: 0;
    width: 24px; height: 24px;
    border-radius: 0 0 4px 0;
    z-index: 20;
    cursor: grab;
}
```

## Drop zone detection — section behavior differs by drag type

For Section blocks being MOVED (not palette-added), the middle zone splits into before/after:

```js
const isDraggingSection = (action === 'move' && sourceNode?.type === 'section') ||
                          (action === 'palette' && typeOrUuid === 'section');

if (isDraggingSection) {
    position = y < height / 2 ? 'before' : 'after';  // reorder only
} else if (y < threshold) {
    position = 'before';
} else if (y > height - threshold) {
    position = 'after';
} else if (this.isContainerType(node.type)) {
    position = 'inside';
} else {
    position = y < height / 2 ? 'before' : 'after';
}
```

## Complete minimal event wiring for canvas

```js
const canvas = document.getElementById('canvas-frame');

canvas.addEventListener('dragover', (e) => {
    e.preventDefault();
    const dd = editor._dragData || e.dataTransfer.getData('text/plain') || '';
    e.dataTransfer.dropEffect = dd.startsWith('move:') ? 'move' : 'copy';
    this.handleDragOver(e);
});

canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    // DO NOT clearDragHover here — handleDrop does it
    this.handleDrop(e);
});

canvas.addEventListener('dragenter', (e) => { e.preventDefault(); });

canvas.addEventListener('dragstart', (e) => {
    const block = e.target.closest('.canvas-block[data-uuid]');
    if (!block) return;
    const uuid = block.dataset.uuid;
    e.dataTransfer.setData('text/plain', 'move:' + uuid);
    e.dataTransfer.effectAllowed = 'move';
    editor._dragData = 'move:' + uuid;
    editor._dragSourceUuid = uuid;
    block.classList.add('drag-ghost');
});

canvas.addEventListener('dragend', () => {
    document.querySelectorAll('.drag-ghost').forEach(el => el.classList.remove('drag-ghost'));
    this.clearDragHover();
    editor._dragData = null;
    editor._dragSourceUuid = null;
});
```

## Container type detection

```js
isContainerType(type) {
    return ['section', 'container', 'grid', 'card', 'columns', 'accordion'].includes(type);
}
```

## canDropMove rules

| Scenario | Result |
|----------|--------|
| Self-drop | `false` |
| Source is descendant of target (circle) | `false` |
| Section + `inside` | `false` |
| Non-container + `inside` | `false` |
| `before`/`after` | `true` (always) |

## canDropPalette rules

| Scenario | Result |
|----------|--------|
| Section + `before`/`after` | `true` |
| Section + `inside` | `false` |
| Non-section + `inside` + target is container | `true` |
| `before`/`after` + target has parent | `true` |
| `before`/`after` + target has NO parent | `false` (use root-level insertion) |

## Data transfer format

```js
'palette:' + item.dataset.type    // e.g. 'palette:heading'
'move:' + block.dataset.uuid      // e.g. 'move:heading_abc123'
```

## Visual feedback CSS classes

| Class | Meaning |
|---|---|
| `.drag-hover-inside` | Drop inside this container (green outline+bg) |
| `.drag-hover-before` | Drop before this block (green top border) |
| `.drag-hover-after` | Drop after this block (green bottom border) |
| `.drag-hover-invalid` | Cannot drop here (red outline) |
| `.drag-ghost` | Source block during drag (50% opacity) |

## Block spacing in editor canvas

```css
.canvas-block { padding: 4px 0; }
.canvas-block.block-heading,
.canvas-block.block-text,
.canvas-block.block-button,
.canvas-block.block-spacer,
.canvas-block.block-divider { padding: 8px 4px; min-height: 36px; }
.canvas-block.block-card,
.canvas-block.block-container { padding: 12px 8px; min-height: 40px; }
.canvas-block.block-section { padding: 16px 8px; }
.canvas-block.block-grid,
.canvas-block.block-columns { padding: 8px; min-height: 60px; }
```

## Full test suite (browser_console)

```js
var results = [], pass = 0, fail = 0;
function test(name, fn) {
    try {
        var r = fn();
        if (r) { pass++; results.push('✓ ' + name); }
        else { fail++; results.push('✗ ' + name); }
    } catch(e) { fail++; results.push('✗ ' + name + ': ' + e.message); }
}

// 1. Rendering
test('blocks rendered', function() {
    return document.getElementById('canvas-frame').children.length > 0;
});

// 2. Palette add
var nodeCountBefore = Object.keys(editor.nodes).length;
editor.addBlock('heading', 'container_2cxpyqkl', -1);
var nodeCountAfter = Object.keys(editor.nodes).length;
test('palette add creates node', function() { return nodeCountAfter > nodeCountBefore; });

// 3. Root reorder
var rootBefore = Object.values(editor.nodes).filter(function(n) { return !n.parent; }).map(function(n) { return n.uuid; });
editor.handleMoveDrop('spacer_433t0w', 'section_1jsqxc07', 'before');
var rootAfter = Object.values(editor.nodes).filter(function(n) { return !n.parent; }).map(function(n) { return n.uuid; });
test('root reorder works', function() { return rootAfter[0] === 'spacer_433t0w' && rootBefore.length === rootAfter.length; });

// 4. Move between containers
editor.handleMoveDrop('heading_wiekl1qo', 'card_rt8s41ie', 'inside');
var card1Kids = editor.nodes['card_hcxz6lqa'].children;
var card2Kids = editor.nodes['card_rt8s41ie'].children;
test('move between cards', function() {
    return card1Kids.indexOf('heading_wiekl1qo') === -1 && card2Kids.indexOf('heading_wiekl1qo') !== -1;
});

// 5. Section rules
test('section cannot drop inside', function() {
    return editor.canDrop('move:section_1jsqxc07', { uuid:'x', type:'container', parent:'y' }, 'inside') === false;
});
test('section can drop before', function() {
    return editor.canDrop('move:section_1jsqxc07', { uuid:'x', type:'container', parent:'y' }, 'before') === true;
});

// 6. Undo
editor.undo();
var afterUndo = Object.values(editor.nodes).filter(function(n) { return !n.parent; }).map(function(n) { return n.uuid; });
test('undo reverts reorder', function() { return afterUndo[0] !== 'spacer_433t0w'; });

console.log('Pass: ' + pass + '/' + (pass+fail) + ' | ' + results.join(' · '));
```
