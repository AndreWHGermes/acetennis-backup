---
name: custom-visual-editor
description: Build a custom visual page editor (replacing GrapesJS) as a vanilla JS SPA with PHP API backend — Document Model with UUID tree, Command Bus undo/redo, JSON file storage on Docker. Inspired by Elementor UX patterns — inline editing, widget panel, right-click context menu, navigator tree.
tags: [visual-editor, spa, vanilla-js, document-model, command-pattern, php-api, docker, json-storage, drag-drop, undo-redo, elementor]
---

# Custom Visual Editor (replacing GrapesJS)

Architecture and UX patterns for a custom visual page editor built on PHP/Docker + JSON file storage, using vanilla JS SPA instead of GrapesJS.

## When to apply

- User has a PHP-based CMS with JSON storage for page sections
- Current editor (GrapesJS) is hard to extend — adding new block types (accordion, grid, cards) is painful
- User wants to replace GrapesJS with a lightweight, fully controllable editor
- User prefers PHP + Docker stack (no React/Node second runtime)
- User wants Elementor-inspired UX: inline editing, widget panel, right-click, navigator
- User (Фёдор) wants to build **from scratch**, not improve GrapesJS — complete rewrite

## Elementor-style headers (show on hover only)

**Условие по Фёдору:** Хедеры блоков (тип, метка, кнопка удаления, drag-handle) должны быть скрыты и появляться **только при наведении** на блок. Как в Elementor.

### CSS pattern

```css
/* Header — скрыт по умолчанию, показывается при hover */
.canvas-block .block-header{
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 2px 8px;
    background: #f8f9ff;
    border-radius: 4px 4px 0 0;
    font-size: 11px;
    color: #666;
    cursor: grab;
    user-select: none;
    border-bottom: 1px solid #eee;
    opacity: 0;                          /* ← hidden by default */
    transition: opacity .15s;
    position: absolute;                  /* ← positioned above block */
    top: -22px;
    left: -2px;
    right: -2px;
    z-index: 5;
    height: 20px;
    line-height: 20px;
    pointer-events: none;                /* ← can't click when hidden */
}

/* Show on hover, when selected, or when being dragged */
.canvas-block:hover>.block-header,
.canvas-block.selected>.block-header,
.canvas-block.drag-origin>.block-header{
    opacity: 1;
    pointer-events: auto;
}
```

**Key details:**
- `position: absolute; top: -22px` — хедер парит над блоком, не занимает место
- `pointer-events: none` → `auto` — чтобы кнопка удаления работала только когда хедер виден
- Показывается при `hover`, `selected` и `drag-origin`
- Border блока — `2px solid transparent`, при `hover`/`selected` подсвечивается

## Button Group (замена однократной кнопки)

**Условие по Фёдору:** Отдельного блока «Кнопка» нет. Вместо него — **Группа кнопок** (контейнер). Пользователь сам решает, сколько кнопок внутри.

### Регистрация

```js
containerTypes: ['section','container','card','grid','button-group'],

defaultProps(type){
    // ...
    'button-group': { style: { gap:'12', justifyContent:'center' } },
    'button-item': {
        content: 'Кнопка',
        style: { backgroundColor:'#4a7cff', color:'#fff', fontSize:'14px',
                borderRadius:'6px', paddingTop:'10', paddingBottom:'10',
                paddingLeft:'20', paddingRight:'20' },
        link: { type:'url', url:'#', target:'_self' }
    }
}
```

### Авто-создание 2 кнопок при создании группы

В `InsertCommand.execute()`, после добавления узла:

```js
// Auto-create items for button-group
if(this.type === 'button-group' && node.children.length === 0){
    const c1 = 'b' + Date.now().toString(36) + Math.random().toString(36).slice(2,4);
    const c2 = 'b' + Date.now().toString(36) + Math.random().toString(36).slice(2,4);
    n[c1] = { uuid:c1, type:'button-item', parent:this.uuid, children:[],
              props:editor.defaultProps('button-item'), meta:{label:'Кнопка 1'} };
    n[c2] = { uuid:c2, type:'button-item', parent:this.uuid, children:[],
              props:editor.defaultProps('button-item'), meta:{label:'Кнопка 2'} };
    node.children = [c1, c2];
    this.createdChildren = [c1, c2];
}
```

### Рендеринг button-item

```js
} else if(node.type === 'button-item'){
    const btn = document.createElement('button');
    btn.className = 'btn-preview';
    btn.textContent = node.props?.content || 'Кнопка';
    const s = node.props?.style || {};
    if(s.backgroundColor) btn.style.background = s.backgroundColor;
    if(s.color) btn.style.color = s.color;
    if(s.fontSize) btn.style.fontSize = s.fontSize;
    if(s.borderRadius) btn.style.borderRadius = s.borderRadius;
    btn.contentEditable = true;
    btn.addEventListener('blur', () => {
        node.props.content = btn.textContent;
        this.isDirty = true;
    });
    body.appendChild(btn);
}
```

### CSS

```css
.block-button-group > .block-body{
    display: flex; flex-wrap: wrap; gap: 12px;
    justify-content: center; padding: 16px; min-height: 50px;
}
.block-button-group > .block-body:empty::after{
    content: 'Drop button blocks here'; color: #ccc; font-size: 12px; padding: 16px;
}
.block-button-item .block-body{ text-align: center; padding: 4px; }
.block-button-item .block-body .btn-preview{
    display: inline-block; padding: 10px 24px; border-radius: 6px;
    font-size: 14px; font-weight: 600; border: none; cursor: pointer;
    background: #4a7cff; color: #fff;
}
.block-button-item .block-body .btn-preview:hover{ filter: brightness(1.1); }
```

### Palette HTML

```html
<div class="palette-item" data-type="button-group" draggable="true">
    <span class="icon">🔘</span> Группа кнопок
</div>
```

## Стандартные настройки блоков (padding, margin, class, id)

**Условие по Фёдору:** У любого блока должны быть в панели настроек поля: внутренние отступы (padding), внешние отступы (margin), CSS класс, HTML ID. Если class/id заданы — показывать их в заголовке.

### Метод renderBlockSettings — универсальный шаблон

```js
renderBlockSettings(uuid){
    const panel = document.getElementById('blockSettings');
    const node = this.nodes[uuid];
    if(!node) { panel.innerHTML = '<div>Выберите блок</div>'; return; }

    const p = node.props || {};
    let html = '<div>';

    // Заголовок с отображением class/id
    html += '<div><strong>'+node.type+'</strong>';
    if(node.meta?.label && node.meta.label !== node.type)
        html += ' <span>'+node.meta.label+'</span>';
    if(node.props?.htmlId)
        html += ' <span style="color:#4a7cff;">#'+node.props.htmlId+'</span>';
    if(node.props?.cssClass)
        html += ' <span style="color:#e67e22;">.'+node.props.cssClass+'</span>';
    html += '</div>';

    // ... per-type controls (grid mode/columns/gap, etc.) ...

    // === Стандартные настройки для ВСЕХ блоков ===
    html += '<div>';

    // Padding (4 поля: Top, Right, Bottom, Left)
    html += '<label>PADDING</label>';
    html += '<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:4px;">';
    ['Top','Right','Bottom','Left'].forEach(side => {
        const key = 'padding'+side;
        const val = (p.spacing||{})[key] || '';
        html += '<div><input id="std-'+key+'" value="'+val+'" placeholder="0">'
              + '<div>'+side+'</div></div>';
    });
    html += '</div>';

    // Margin (4 поля)
    html += '<label>MARGIN</label>';
    // ... same grid pattern with marginTop/Right/Bottom/Left ...

    // CSS Class
    html += '<label>CSS КЛАСС</label>';
    html += '<input id="std-cssClass" value="'+(p.cssClass||'')+'" placeholder="my-class">';

    // HTML ID
    html += '<label>HTML ID</label>';
    html += '<input id="std-htmlId" value="'+(p.htmlId||'')+'" placeholder="my-id">';

    html += '</div></div>';
    panel.innerHTML = html;

    // Bind standard settings
    const stdFields = ['paddingTop','paddingRight','paddingBottom','paddingLeft',
                       'marginTop','marginRight','marginBottom','marginLeft',
                       'cssClass','htmlId'];
    stdFields.forEach(field => {
        const el = document.getElementById('std-'+field);
        if(!el) return;
        el.addEventListener('change', () => {
            if(!node.props) node.props = {};
            if(!node.props.spacing && (field.startsWith('padding') || field.startsWith('margin')))
                node.props.spacing = {};
            if(field === 'cssClass' || field === 'htmlId')
                node.props[field] = el.value;
            else
                node.props.spacing[field] = el.value;
            this.isDirty = true;
            this.render();
            this.selectBlock(uuid);  // re-select to show updated header
        });
    });
}
```

### Важно: re-select после render

После `this.render()`, выбранный блок теряет класс `selected` и DOM-элементы обновляются. Всегда вызывайте `this.selectBlock(uuid)` после render в обработчиках настроек, чтобы панель оставалась видимой.

## Elementor-style three-panel layout (July 2026)

Условие по Фёдору: Интерфейс редактора должен быть как в Elementor — палитра слева (узкая, тёмная), канвас по центру, панель настроек справа. Панель настроек скрыта, пока не выбран блок.

### HTML Structure

```html
<div class="editor-body">
  <!-- Left palette — narrow, dark background, icons only -->
  <div class="editor-palette" id="palette">
    <div class="palette-item" data-type="heading" draggable="true">
      <span class="icon">H</span> Загол.
    </div>
    <!-- ... more palette items ... -->
  </div>
  <!-- Center canvas (flex: 1) -->
  <div class="editor-canvas" id="canvasWrap">
    <div class="canvas-frame" id="canvasFrame"></div>
  </div>
  <!-- Right settings panel — hidden (width:0) by default, opens on block select -->
  <div class="editor-settings" id="settingsPanel">
    <div class="editor-settings-header" id="settingsHeader">Настройки</div>
    <div class="editor-settings-body" id="settingsBody">
      <div>Выберите блок на странице</div>
    </div>
  </div>
</div>
```

### CSS

```css
.editor-palette{width:60px;min-width:60px;background:#1a1a2e;display:flex;flex-direction:column;align-items:center;padding:8px 4px;overflow-y:auto;gap:2px}
.editor-palette .palette-item{display:flex;flex-direction:column;align-items:center;justify-content:center;width:50px;height:50px;border-radius:6px;cursor:grab;font-size:10px;color:#ccc;user-select:none;text-align:center;padding:4px 2px;transition:background .15s,color .15s}
.editor-palette .palette-item:hover{background:#2a2a4a;color:#fff}
.editor-palette .palette-item .icon{font-size:18px;display:block;margin-bottom:2px}
.editor-palette .palette-group{display:none}

.editor-settings{width:0;min-width:0;background:#fff;border-left:1px solid #e0e0e0;overflow:hidden;transition:width .2s,min-width .2s;display:flex;flex-direction:column}
.editor-settings.open{width:280px;min-width:280px}
.editor-settings-header{padding:12px 16px;border-bottom:1px solid #e0e0e0;font-size:13px;font-weight:600;color:#333;background:#fafafa;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.editor-settings-body{padding:12px 16px;overflow-y:auto;flex:1;font-size:12px}
.editor-settings-body .section-title{font-size:10px;font-weight:700;color:#888;text-transform:uppercase;letter-spacing:.5px;margin:12px 0 4px}
.editor-settings-body .field-group{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:4px;margin-bottom:8px}
.editor-settings-body .field-group .field-item input{width:100%;padding:4px;border:1px solid #ddd;border-radius:3px;font-size:11px;text-align:center}
.editor-settings-body .field-group .field-item .field-label{font-size:9px;color:#999;text-align:center}
.editor-settings-body .block-meta{font-size:11px;color:#666;margin-bottom:12px;padding-bottom:8px;border-bottom:1px solid #eee}
.editor-settings-body .tag-id{background:#e8f0ff;color:#4a7cff;display:inline-block;font-size:10px;padding:1px 6px;border-radius:3px}
.editor-settings-body .tag-class{background:#fef3e0;color:#e67e22;display:inline-block;font-size:10px;padding:1px 6px;border-radius:3px}
```

### JS — open panel on select, close on deselect

```js
selectBlock(uuid){
  document.querySelectorAll('.canvas-block.selected')
    .forEach(el => el.classList.remove('selected'));
  const el = document.querySelector(`[data-uuid="${uuid}"]`);
  if(el) el.classList.add('selected');
  this.selectedUuid = uuid;
  document.getElementById('settingsPanel').classList.add('open');
  this.renderBlockSettings(uuid);
}
```

When no block selected, close and reset:

```js
renderBlockSettings(uuid){
  const header = document.getElementById('settingsHeader');
  const body = document.getElementById('settingsBody');
  const node = this.nodes[uuid];
  if(!node) {
    header.textContent = 'Настройки';
    body.innerHTML = '<div>Выберите блок на странице</div>';
    document.getElementById('settingsPanel').classList.remove('open');
    return;
  }
  // ... render header with type, label, id/class tags ...
  // ... render settings fields ...
  body.innerHTML = html;
  // ... bind events ...
}
```

### Palette item labels (shortened for 60px column)

| Original | Short label |
|----------|-------------|
| Заголовок | Загол. |
| Текст | Текст |
| Группа кнопок | Кнопки |
| Секция | Секция |
| Контейнер | Конт. |
| Карточка | Карт. |
| Сетка | Сетка |

### Canvas sizing

```css
.editor-canvas{flex:1;overflow-y:auto;padding:24px;background:#e8e8e8}
.canvas-frame{max-width:1000px;margin:0 auto;min-height:500px;background:#fff;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,.1);padding:20px}
```

## ✅ The Compact Editor Pattern (proven working, July 2026 rewrite)

After multiple iterations, the **single-file compact approach** (~300 lines) was the only version that actually worked reliably. The complex multi-file architecture with PHP engines, controllers, and build pipeline was aspirational but unmaintainable.

**Key insight for Фёдор:** Start minimal. Add features incrementally. The 300-line editor with:
- 6 block types (section, container, heading, text, button, card)
- Canvas-delegated DnD (one listener, no per-block binding)
- Command Bus (4 commands: Insert, Move, Delete, Reorder)
- Inline styles (no external CSS)
- `contenteditable` inline editing

...worked on the first deploy after a complete rewrite. All prior iterations (1500-line editor with split modules, multi-file architecture, PHP engines) were buggy.

**Architecture of the compact editor:**

```
editor.html (single file, ~300 lines)
├── Inline CSS (toolbar, palette, canvas blocks, DnD indicators)
├── HTML (toolbar + palette + canvas)
└── Inline <script>
    ├── Command classes (InsertCommand, MoveCommand, DeleteCommand, ReorderCommand)
    └── editor object
        ├── nodes{}, document{}, history[]
        ├── init() → loadPage() → bindEvents() → render()
        ├── renderNode(node) → DOM element with header + body
        ├── DnD: handleDragOver, handleDrop, canDrop, clearHover
        ├── Commands: execute, undo, redo, cmdInsert/Move/Delete/Reorder
        └── Palette: palette-item[draggable] with dragstart
```

**Data structure (minimal):**
```json
{
  "uuid": "section_hero",
  "type": "section",
  "parent": null,
  "children": ["container_hero"],
  "props": {
    "content": "text or heading content",
    "style": { "color": "#fff", "fontSize": "48px" },
    "spacing": { "paddingTop": "120", ... },
    "background": { "type": "color", "color": "#1a1a2e" }
  },
  "meta": { "label": "Hero Section" }
}
```

**Props are minimal** — only what each block type actually uses. Not the full 25-field props object from the architecture doc. Start with `content`, `style`, `spacing`, `background` and add as needed.

**CRITICAL: Keep DnD simple — canvas event delegation, NOT per-block listeners.**
- ONE `canvas.addEventListener('dragover', ...)` — calls `e.preventDefault()` + `handleDragOver()`
- ONE `canvas.addEventListener('drop', ...)` — calls `handleDrop()`
- ONE `canvas.addEventListener('dragstart', ...)` — finds `.canvas-block[data-uuid]` via `e.target.closest()`
- ONE `canvas.addEventListener('dragend', ...)` — cleanup
- Palette items have their own `dragstart` (sets `create:type`)

**Template:** See `templates/compact-editor.html` for a complete working editor (~300 lines, 6 block types, DnD with green visual indicators, Command Bus undo/redo, contenteditable inline editing, palette). Copy and modify for new projects.

## Фёдор's development process (MANDATORY — design-first, code-second)

These rules come from explicit requirements and repeated corrections. Follow them exactly.

### Golden rules

1. **No code before complete design.** Do not start coding until the full architecture is designed, documented, and approved.
2. **Agent must not change architectural decisions without approval.** If you see a better solution, STOP, describe the problem, propose 2-3 alternatives with pros/cons, and wait for approval.
3. **No temporary solutions.** Every decision must be scalable for years.
4. **TEST BEFORE REPORTING (CRITICAL).** Do NOT tell Фёдор "it's fixed" or "check now" without independently verifying the fix works. Use `browser_console` to simulate drag-and-drop events, check `canDrop()` return values, verify `_hoverTarget` is set, confirm nodes are actually modified in `editor.nodes`, and check for JS exceptions. Фёдор explicitly called this out: *"ты можешь, если что-то делаешь, то тестировать, потому что че толку, что я проверяю"*. Test checklist below.
5. **Structured process — follow all stages in order:**
   - Stage 1: Requirements analysis
   - Stage 2: Concept improvement proposals (present alternatives with pros/cons)
   - Stage 3: Full architecture design (save as ARCHITECTURE.md)
   - Stage 4: Data structure design
   - Stage 5: UX design
   - Stage 6: Module API design
   - Stage 7: Project format design
   - Stage 8: Architecture review/self-critique (weak spots analysis)
   - Stage 9: Only then — implementation
5. **After every stage, do a critical architecture analysis** and propose improvements.
6. **Save architecture as a formal document** (ARCHITECTURE.md) before coding — it becomes the reference.

### Key design principles
- User never works with HTML directly — HTML, CSS, JS are all generated
- Internal Document Model is the single source of truth
- Any action is reversible (undo/redo via Command pattern)
- Any element can be saved as template / reused / be a link
- Every element has a unique UUID + user-editable HTML id

## Architecture (v3 — July 2026 rewrite)

```
┌──────────────────────────────────────────────────┐
│          UI Layer (Vanilla JS SPA)                │
│  editor.html — полностью клиентский редактор      │
│  admin.html — админка                            │
│  index.html — публичный рендер                    │
│  └── Communication: fetch → PHP API (JSON)        │
├──────────────────────────────────────────────────┤
│          API Layer (PHP)                          │
│  api.php → роутер                                 │
│  api/PageController.php, BlockController.php,     │
│      BuildController.php, ComponentController.php,│
│      PresetController.php, HistoryController.php  │
├──────────────────────────────────────────────────┤
│          Domain Layer (PHP)                       │
│  Document Model (Node + Document)                 │
│  Command Bus (все изменения через команды)         │
│  History (undo/redo стек, 100 шагов)               │
│  Engines (CSS, HTML, Build, Component)             │
├──────────────────────────────────────────────────┤
│          Storage Layer (JSON files)               │
│  projects/current/pages/{slug}.json               │
│  projects/current/components/{uuid}.json          │
│  projects/current/presets/{slug}.json             │
│  projects/current/assets/images/                   │
│  projects/current/build/dist/ (результат сборки)  │
└──────────────────────────────────────────────────┘
```

**PHP — только API-слой.** Редактор — полностью клиентское vanilla JS SPA (один `editor.html`).
**Хранение — JSON-файлы без БД.** 
**Все изменения — через Command Bus.** Любое действие можно отменить.

## Document Model (v3 — UUID-based tree)

**Редактор НИКОГДА не работает напрямую с HTML.** Он работает исключительно с собственной моделью документа.

```
Document (Page)
├── id, title, slug, seo
└── nodes[] (плоский массив, индексированный по UUID)
     └── Node
          ├── uuid: string                (авто-генерация)
          ├── type: string                (section | container | grid | heading | text | ...)
          ├── parent: string|null         (uuid родителя)
          ├── children: string[]          (uuid детей)
          ├── props: Props                (единая структура: content, style, size, spacing, typography, background, border, shadow, animation, responsive, link, custom)
          ├── htmlId: string             (пользовательский id)
          ├── preset: string|null         (ссылка на пресет)
          └── meta: { locked, hidden, label }
```

**Градация узлов:**
| Тип | Дети | Примеры |
|---|---|---|
| **Контейнер** | ✅ да | section, container, grid, card, columns, accordion |
| **Листовой** | ❌ нет | heading, text, button, image, icon, divider, spacer |
| **Мульти-элемент** | ✅ строгая схема | accordion (items[]), gallery (images[]), slider (slides[]) |

**Props — единая структура настроек** (всегда одинаковая для любого блока):
```json
{
  "content": "текст/контент",
  "style": { "color": "#333", "fontSize": "32px", "fontWeight": "700", "textAlign": "center" },
  "spacing": { "paddingTop": "0", "paddingRight": "0", "paddingBottom": "0", "paddingLeft": "0", "marginTop": "0", "marginRight": "auto", "marginBottom": "0", "marginLeft": "auto" },
  "typography": { "fontFamily": "", "fontSize": "", "fontWeight": "", "textTransform": "", "letterSpacing": "", "lineHeight": "" },
  "background": { "type": "none", "color": "", "image": "", "position": "center center", "size": "cover", "repeat": "no-repeat" },
  "border": { "style": "none", "width": "1px", "color": "#e0e0e0", "radius": "4px" },
  "shadow": { "type": "none", "x": "0", "y": "2px", "blur": "8px", "spread": "0", "color": "rgba(0,0,0,0.1)" },
  "animation": { "type": "none", "duration": "0.3s", "delay": "0s", "easing": "ease" },
  "responsive": { "hideDesktop": false, "hideTablet": false, "hideMobile": false },
  "link": { "type": "none", "url": "", "target": "_self" },
  "custom": { "cssClass": "", "htmlId": "", "attributes": {} }
}
```

**Структурная иерархия:**
```
Page
└── Section       (полная ширина, padding)
    └── Container  (max-width: 1170px, центрирование)
        ├── Grid      (CSS Grid, 1-12 колонок)
        │   └── Card  (контейнер с bg/border/shadow)
        │       └── Container (вложенный)
        │           └── Columns (Flex, 1-6)
        ├── Columns   (Flex контейнер)
        │   ├── Heading
        │   └── Text
        └── Heading / Text / Button / Image (листовые)
```

### Command Bus (все изменения через команды)

```php
interface Command {
    public function execute(Document &$doc): void;
    public function rollback(Document &$doc): void;
}
```

**Команды:** InsertNodeCommand, DeleteNodeCommand, MoveNodeCommand, UpdateNodeCommand, DuplicateNodeCommand

**Поток:** API → CommandBus → History (стек 100 шагов) → Document → FileStorage

Любое действие:
1. Выполняется Command → меняет Document
2. Push в History
3. Save на диск
4. Re-render

## Block types (v3)

| Тип | Роль | Особенность |
|------|------|-------------|
| `section` | Контейнер (full width) | Padding, background, содержит всё |
| `container` | Контейнер (max-width) | Центрирует контент (1170px) |
| `grid` | CSS Grid layout | 1-12 колонок, через children |
| `card` | Контейнер с оформлением | bg + border + shadow + radius |
| `columns` | Flex layout | 1-6 колонок, через children |
| `heading` | Листовой | h1-h6, contenteditable |
| `text` | Листовой | HTML-контент, contenteditable |
| `button` | Листовой | Ссылка с классом btn |
| `image` | Листовой | Изображение |
| `divider` | Листовой | `<hr>` |
| `spacer` | Листовой | Пустой блок с min-height |
| `accordion` | Мульти-элемент | details/summary |
| `gallery` | Мульти-элемент | Сетка изображений |

**Пресеты карточки** (применяются → замораживаются, отвязываются от пресета):
- товар, услуга, отзыв, команда, новость, контакт, тариф, проект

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

### 🚨 dropEffect must match effectAllowed (critical DnD browser behavior)

If `dragstart` sets `effectAllowed = 'move'` but `dragover` sets `dropEffect = 'copy'`, the browser may not fire the `drop` event. The two values must be consistent:

```js
canvas.addEventListener('dragover', (e) => {
    e.preventDefault();
    // Detect drag type
    const dd = editor._dragData || e.dataTransfer.getData('text/plain') || '';
    const isMove = dd.startsWith('move:');
    e.dataTransfer.dropEffect = isMove ? 'move' : 'copy';  // match effectAllowed
    this.handleDragOver(e);
});
```

### 🚨 Enlarge grab target — make label draggable too

The grip handle is only 24x24px — hard to grab. Add `draggable="true"` to the block label as well for a larger target. Delegate the `dragstart` event through canvas (one listener) instead of per-element:

```js
// Block rendering:
const grip = document.createElement('div');
grip.className = 'grip-handle';
grip.draggable = true;
el.appendChild(grip);

const label = document.createElement('div');
label.className = 'block-label';
label.draggable = true;  // ← also draggable
el.appendChild(label);

// ONE canvas-level dragstart handler (no _rebindGrips needed):
canvas.addEventListener('dragstart', (e) => {
    const block = e.target.closest('.canvas-block[data-uuid]');
    if (!block) return;
    const uuid = block.dataset.uuid;
    const dragData = 'move:' + uuid;
    e.dataTransfer.setData('text/plain', dragData);
    e.dataTransfer.effectAllowed = 'move';
    editor._dragData = dragData;
    editor._dragSourceUuid = uuid;
    block.classList.add('drag-ghost');
});
```

This replaces the old pattern of per-grip-handle listeners + `_rebindGrips()` after each render.

### 🚨 [OUTPUT TRUNCATED] in read_file corrupts files

`read_file` with `offset`/`limit` truncates output and appends `[OUTPUT TRUNCATED - X chars omitted out of Y total] ...` as a **literal string**. Using this in `patch(old_string=...)` or `write_file` injects that marker into the real file, breaking syntax.

**ALWAYS verify after writing:**
```bash
grep -c 'OUTPUT TRUNCATED' /opt/data/builder/editor.html
# → must be 0
```

**For large files, use `terminal('cat file')` for full content, or use `base64` encoding for safe transfers.**

## Grid block with configurable mode/columns/gap

Added July 2026 session. A configurable grid layout block that supports Grid (CSS grid-template-columns) and Flex (flex-wrap) modes.

### Data structure

```json
{
  "uuid": "grid_abc123",
  "type": "grid",
  "parent": "container_id",
  "children": ["card_1", "card_2", "card_3"],
  "props": {
    "mode": "grid",      // "grid" | "flex"
    "columns": 3,        // 1-6, used in grid mode
    "gap": "16"          // px
  }
}
```

### Rendering in renderNode

```js
} else if(node.type === 'card' || node.type === 'container' || node.type === 'section' || node.type === 'grid'){
  (node.children || []).forEach(cid => {
    if(this.nodes[cid]) body.appendChild(this.renderNode(this.nodes[cid]));
  });
  if(node.type === 'grid'){
    const p = node.props || {};
    if(p.mode === 'flex'){
      body.classList.add('grid-mode-flex');   // display:flex; flex-wrap:wrap
    } else {
      const cols = parseInt(p.columns) || 3;
      body.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
    }
    if(p.gap) body.style.gap = p.gap + 'px';
  }
}
```

### CSS

```css
.block-grid > .block-body{display:grid;gap:16px}
.block-grid > .block-body.grid-mode-flex{display:flex;flex-wrap:wrap}
.block-grid > .block-body.grid-mode-flex > .canvas-block{flex:1;min-width:250px}
.block-grid > .block-body > .canvas-block{margin:0}
```

### Settings panel (renderBlockSettings)

When a grid block is selected, the sidebar shows controls:
- **Mode dropdown**: Grid / Flex
- **Columns slider**: range 1-6, updates `grid-template-columns` in real-time
- **Gap slider**: range 0-48px

All changes go through `UpdateCommand` for undo/redo support.

### Registering grid

```js
containerTypes: ['section','container','card','grid'],

defaultProps(type){
  // ...
  grid: { mode:'grid', columns:3, gap:'16', style: {} }
}
```

### Palette item

```html
<div class="palette-item" data-type="grid" draggable="true"><span class="icon">⊞</span> Сетка</div>
```

### Grid info in block header

The block header should show current column/mode info so the user sees changes immediately without opening settings:

```js
// In renderNode(), when building hdr:
let hdrLabel = '<span class="type-label">'+node.type+'</span> '+(node.meta?.label||'');
if(node.type === 'grid'){
  const mode = node.props?.mode || 'grid';
  const cols = node.props?.columns || 3;
  hdrLabel += ' <span style="color:#888;font-size:10px;">['+mode+' '+cols+'col]</span>';
}
hdr.innerHTML = hdrLabel + '<span class="del-btn" data-action="delete">✕</span>';
```

This produces headers like `GRID mygrid [grid 3col] ✕` or `GRID [flex 2col] ✕`. The `render()` rebuilds headers on every change, so the info stays in sync.

## Block settings panel pattern (renderBlockSettings)

Added July 2026 session. Dynamic HTML-based settings panel in the sidebar that shows per-block-type controls.

### Method pattern

```js
renderBlockSettings(uuid){
  const panel = document.getElementById('blockSettings');
  const node = this.nodes[uuid];
  if(!node) { panel.innerHTML = '<div>Выберите блок</div>'; return; }
  
  let html = '<div>';
  // Per-type controls
  if(node.type === 'grid'){
    html += '<select id="set-grid-mode">...</select>';
    html += '<input id="set-grid-cols" type="range" ...>';
  }
  panel.innerHTML = html;
  
  // Bind events AFTER innerHTML
  if(node.type === 'grid'){
    document.getElementById('set-grid-mode').addEventListener('change', ...);
  }
}
```

**Key pattern:** Build HTML string → set `panel.innerHTML` → bind event listeners. Always use `document.getElementById(...)` after innerHTML since the elements don't exist before.

### updateGridProp — property changes through Command Bus

```js
updateGridProp(uuid, key, val){
  if(key === 'columns') val = parseInt(val);
  if(key === 'gap') val = String(val);
  this.execute(new UpdateCommand(uuid, { [key]: val }));
  this.selectBlock(uuid);  // re-select after render
}
```

### UpdateCommand class

```js
class UpdateCommand {
  constructor(uuid, props) {
    this.uuid = uuid; this.props = props; this.oldProps = null;
  }
  execute(n){
    const node = n[this.uuid]; if(!node) return;
    this.oldProps = JSON.parse(JSON.stringify(node.props || {}));
    node.props = { ...node.props, ...this.props };
  }
  rollback(n){
    const node = n[this.uuid]; if(!node || !this.oldProps) return;
    node.props = this.oldProps;
  }
}
```

## Prior art from this project

- The PHP CMS (port 8093) already stores sections as JSON with full CRUD API
- Current GrapesJS editor will be replaced piece by piece
- Material 3 design tokens (design-tokens.css) are already deployed for consistent theming
- SortableJS is already used in the admin panel for section reordering

## Concrete implementation (port 8094 / Docker `builder`)

The actual implementation lives at port 8094 in the Docker container **`builder`**.

**SSH:** `ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16`

### ⚠️ Container-internal filesystem (NO bind mount as of July 2026)

The `builder` container has its **own overlay filesystem** at `/var/www/html/` that is NOT connected to the host's `/var/www/html/`. SCP'ing to the host doesn't update the container.

```bash
# ❌ WRONG — copies to host filesystem, NOT the container (wasted effort)
scp -i ~/.ssh/id_ed25519 editor.html root@91.132.57.16:/var/www/html/editor.html

# ✅ CORRECT — pipe directly into container (no temp file, most reliable)
cat /opt/data/builder/editor.html | \
  ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@91.132.57.16 \
  "docker exec -i builder sh -c 'cat > /var/www/html/editor.html'"

# ✅ ALSO CORRECT — scp to host then docker cp into container
scp -i ~/.ssh/id_ed25519 editor.html root@91.132.57.16:/tmp/editor.html
ssh root@91.132.57.16 "docker cp /tmp/editor.html builder:/var/www/html/editor.html"
```

### Reload Apache + verify

```bash
ssh root@91.132.57.16 "docker exec builder apachectl graceful"

# Verify HTTP serves the correct file
curl -s -o /dev/null -w '%{http_code}' http://91.132.57.16:8094/editor
curl -s http://91.132.57.16:8094/editor | wc -c
curl -s http://91.132.57.16:8094/editor | grep -c 'OUTPUT TRUNCATED'
# → must be 0

# Check browser console (test in browser)
location.reload(true)  # hard refresh
```

### Diagnosis table

| Symptom | Likely cause | Fix |
|---------|------------|------|
| HTTP serves old version despite scp | SCP went to host, not container | Use `docker exec -i` pipe instead |
| HTTP size matches disk but browser shows old | Browser cache | `Ctrl+Shift+R` or `location.reload(true)` |
| HTTP 0 bytes or empty | Wrong deployment path | Verify with `docker exec builder cat file | wc -c` |

## ⚠️ Container nesting rules (Фёдор, July 2026)

**Section — только корневой.** Section НЕ может быть вложен ни в какой другой блок. Это единственное ограничение.

Всё остальное — **полная свобода вложенности:**
- Card → Card ✅
- Card → Columns → Heading ✅
- Grid → Card → Container → Columns → Text ✅
- Heading и Text можно менять местами внутри Card
- Карточки в Grid можно переставлять
- Любые блоки можно перетаскивать в любом порядке

### 🚨 CRITICAL: clearDragHover() ordering (July 2026 session bug)

`clearDragHover()` sets `this._hoverTarget = null`. There are **two distinct bug patterns**:

**Pattern A: Clear-before-set (handleDragOver internal)**

`clearDragHover()` MUST be called **BEFORE** setting the new `_hoverTarget`.

**WRONG (blocks all DnD):**
```js
this._hoverTarget = { uuid, position };
this.clearDragHover();   // ← resets _hoverTarget to null!
const isValid = this.canDrop(data, node, position);
```

**CORRECT:**
```js
this.clearDragHover();          // ← clears old _hoverTarget
this._hoverTarget = { uuid, position };  // ← sets new target
this._hoverElement = block;
const data = editor._dragData || '';
const isValid = this.canDrop(data, node, position);
```

**Pattern B: Clear before handleDrop (drop event listener)**

**NEVER call `clearDragHover()` in the `drop` event listener before `handleDrop()`.**
`handleDrop()` checks `this._hoverTarget` — if it was already cleared, the drop silently does nothing. Visual feedback looks correct (green zones) but no actual DnD executes.

**WRONG (blocks all DnD silently):**
```js
canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    dragCounter = 0;
    this.clearDragHover();  // ← BUG: sets _hoverTarget = null
    this.handleDrop(e);     // ← checks _hoverTarget → null → returns!
});
```

**CORRECT:**
```js
canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    dragCounter = 0;
    // DO NOT clearDragHover here — handleDrop does it internally
    this.handleDrop(e);
});
```

**Diagnosis:** If visual zones (green/red borders) show correctly during drag but drop does nothing, check the drop event listener — it's likely clearing `_hoverTarget` before `handleDrop`.

### 🚨 CRITICAL: Section drag — visual AND logical layers must both forbid `inside`

When implementing "Section-only-root" (section cannot be nested), the fix must be applied at **both** layers:

**Layer 1 — Logical (canDrop):** `canDropMove` and `canDropPalette` must reject `position === 'inside'` for sections. This alone causes a confusing UX: green zones appear for a forbidden drop, then the drop silently does nothing.

**Layer 2 — Visual (handleDragOver):** If the dragged element is a section, `handleDragOver` must NEVER produce `position === 'inside'` for ANY target block. Always split the block into `before`/`after`.

```js
handleDragOver(e) {
    // ... get block, rect, y ...

    // Detect if we're dragging a section
    const dragData = editor._dragData || '';
    const parts = dragData.split(':');
    const action = parts[0];
    const typeOrUuid = parts[1];
    const sourceNode = action === 'move' && typeOrUuid ? this.nodes[typeOrUuid] : null;
    const isDraggingSection = (action === 'move' && sourceNode && sourceNode.type === 'section') ||
                              (action === 'palette' && typeOrUuid === 'section');

    let position;
    if (isDraggingSection) {
        // Section — ONLY before/after on ANY block
        position = y < height / 2 ? 'before' : 'after';
    } else if (y < threshold) {
        position = 'before';
    } else if (y > height - threshold) {
        position = 'after';
    } else if (this.isContainerType(node.type)) {
        position = 'inside';
    } else {
        position = y < height / 2 ? 'before' : 'after';
    }

    // ... set _hoverTarget, apply CSS classes ...
}
```

**Test checklist for section DnD:**
- [ ] Drag existing section over inner container of another section → shows `before`/`after`, never `inside`
- [ ] Drag section from palette onto non-section block → `canDrop('palette:section', ...)` returns false for `inside`
- [ ] Section reorder (before/after another section) → works
- [ ] Section drop on empty canvas → creates new section at root

### 🚨 Block selection on click — `mousedown` + `stopPropagation` required with contenteditable

**Symptom:** Clicking on a heading or text block (contenteditable) does not select it. The selection jumps to a parent container block instead. The settings panel in the sidebar never shows the clicked block's controls.

**Cause:** `contenteditable` elements inside a block intercept the `click` event for cursor placement. The `click` handler on `.canvas-block` never fires for the inner block. Additionally, `click` events bubble up through nested blocks — clicking a heading inside a card will fire `click` on the card AND on the section containing it.

**Fix — use `mousedown` (fires before focus) + `stopPropagation` (prevents parent blocks from stealing selection):**

```js
// In renderNode():
el.addEventListener('mousedown', (e) => {
  // Don't select when clicking delete button
  if(e.target.closest('[data-action="delete"]')) return;
  e.stopPropagation();  // ← CRITICAL: prevents parent block from stealing selection
  this.selectBlock(node.uuid);
});
```

**Why mousedown instead of click:**
- `mousedown` fires BEFORE the browser focuses the contenteditable
- `click` fires AFTER focus — and the focused contenteditable swallows the event
- With `mousedown`, the block gets selected, AND the contenteditable still gets focus for editing
- Both actions work together: select block (mousedown) → edit text (click/focus)

**Why stopPropagation:**
- Without it, clicking a heading inside card_feature1 would:
  1. Fire `mousedown` on heading → select heading ✅
  2. Bubble to card → select card ❌ (overwrites heading selection)
  3. Bubble to section → select section ❌ (overwrites again)
- With `stopPropagation`, only the innermost block gets selected
- Each block-level element (heading, card, container, section) has its own `mousedown` listener

HTML5 `DragEvent.dataTransfer.getData('text/plain')` returns **empty string** during synthetic `dragover` events and in some browser implementations. The fix is to store drag data in a plain JS variable at `dragstart` time.

**Store at dragstart:**
```js
// Palette
item.addEventListener('dragstart', (e) => {
    e.dataTransfer.setData('text/plain', 'palette:' + item.dataset.type);
    editor._dragData = 'palette:' + item.dataset.type;  // ← fallback
});

// Grip handle
canvas.addEventListener('dragstart', (e) => {
    editor._dragData = 'move:' + block.dataset.uuid;  // ← fallback
});

// Cleanup
canvas.addEventListener('dragend', () => {
    editor._dragData = null;
});
```

**Read with fallback:**
```js
handleDragOver(e) {
    const data = e.dataTransfer.getData('text/plain') || editor._dragData || '';
}

handleDrop(e) {
    const data = e.dataTransfer.getData('text/plain') || editor._dragData || '';
}
```

### 🚨 CRITICAL: Verify before reporting (Фёдор's workflow rule)

Фёдор explicitly stated: *"ты можешь, если что-то делаешь, то тестировать, потому что че толку, что я проверяю. Может, ты сначала будешь проверять?"* — "Can you actually TEST things when you say they're fixed, because what's the point of me checking?"

**The rule:** NEVER tell Фёдор "it's fixed" or "check now" without independently verifying the fix works.

**CRITICAL: When the user reports a bug persists — verify DEPLOYMENT first, not code.** If the server is still serving the old file (different byte count, changes absent from HTTP), the code fix is irrelevant. This session wasted many iterations debugging correct code while the real problem was a stale Docker container.

**Verification order when user reports bug persists:**
1. `curl -s http://91.132.57.16:8094/editor | wc -c` — compare with disk file size
2. `curl -s http://91.132.57.16:8094/editor | grep -c 'unique-string'` — check changes present
3. If sizes differ or changes absent → fix deployment (scp + docker cp + graceful), NOT code
4. Only if HTTP matches disk → then debug code/logic

**Full test checklist before reporting:**
- [ ] **Deployment verification:** Check that file is actually deployed (curl | grep -c 'new-change-string') — NOT just that the file on disk is updated
- [ ] **Container OPcache:** Run `apache2ctl graceful` after every deploy, then verify via HTTP
- [ ] **DnD event listeners verified:** `grep -c 'addEventListener.*dragover\|addEventListener.*drop' editor.html` > 0 (if 0, DnD is dead regardless of method code)
- [ ] Load the editor page (no 500 errors, no JS exceptions)
- [ ] `_dragData` is set on palette/grip dragstart
- [ ] `handleDragOver()` sets `_hoverTarget` with correct position
- [ ] Green visual feedback CSS class is applied (drag-inside/before/after with #27ae60 color)
- [ ] Фёдор's green line indicators: `.drag-before` = 4px green top border, `.drag-after` = 4px green bottom border, `.drag-inside` = 3px dashed green outline
- [ ] `canDrop()` returns correct boolean for the scenario
- [ ] `handleDrop()` actually modifies editor.nodes (block added/moved)
- [ ] Test both palette drops AND existing block moves
- [ ] Test invalid cases (section inside block, self-drop, descendant drop)
- [ ] Test root-level section reorder (no parent scenario)
- [ ] Test undo/redo for every operation type (insert, move, delete, reorder)
- [ ] Check browser console: no JS errors, no color warnings

### isDescendant check — CRITICAL: parameter order

```js
// ❌ НЕПРАВИЛЬНО — проверяет, является ли target потомком source
isDescendant(sourceUuid, targetNode.uuid)  // block.move between root sections → FALSE

// ✅ ПРАВИЛЬНО — проверяет, является ли source потомком target (нельзя предка в потомка)
isDescendant(targetNode.uuid, sourceUuid)  // section → container inside it → FALSE → allow move
```

Rule: isDescendant(ANCESTOR_candidate, NODE_to_check) returns true if NODE_to_check is inside ANCESTOR_candidate.

For DnD: we ask "is the source a descendant of the target?" — if yes, blocking the move (can't put parent into child).

### 🚨 `this` context lost in `renderChildren` (nested function bug)

**Symptom:** Canvas renders empty. Browser console shows `TypeError: this.renderNode is not a function`. `editor.nodes` has data but `canvas-frame` has 0 children.

**Cause:** The `renderChildren` helper function is defined inside `renderNode` using `function renderChildren(...)` (not arrow function). When called as a standalone function:
```js
renderChildren(el, node, allNodes);  // ← this = undefined (strict) or window
```

The `forEach` at line 774 tries to pass `this` as context:
```js
parentNode.children.forEach(childId => {
    parentEl.appendChild(this.renderNode(child, allNodes));
}, this);  // ← this is already undefined here
```

But `this` inside `renderChildren` is evaluated at call time. Since `renderChildren()` is called without `.call()` or `.bind()`, `this` is `undefined` (strict mode). The `this` passed to `forEach` is `undefined`, not `editor`.

**Fix — capture `self = this` at the top of `renderNode`:**

```js
renderNode(node, nodes) {
    const el = document.createElement('div');
    // ...
    const self = this;  // ← capture editor context

    // ...
    function renderChildren(parentEl, parentNode, allNodes) {
        parentNode.children.forEach(childId => {
            const child = allNodes[childId];
            if (child) {
                parentEl.appendChild(self.renderNode(child, allNodes));  // ← use self, not this
            }
        });  // ← remove the `, this` arg — not needed with closure
    }
}
```

**Prevention:** Any nested function inside a method that references `this` should either:
- Capture `const self = this` and use `self.method()` (closure approach)
- Be an arrow function: `const renderChildren = (parentEl, parentNode, allNodes) => { ... }`
- Be explicitly bound: `renderChildren = renderChildren.bind(this)`

**Always verify rendering with:** `document.getElementById('canvas-frame').children.length > 0`

### 🚨 DnD methods defined but NOT connected (missing event listeners)

**Symptom:** All DnD methods (`handleDragOver`, `handleDrop`, `handlePaletteDrop`, `handleMoveDrop`) are correctly implemented. Visual feedback appears (green/red borders). But dropping does nothing — blocks don't move.

**Root cause:** The methods exist but are NEVER registered as DOM event listeners. There's no `canvas.addEventListener('dragover', ...)` or `canvas.addEventListener('drop', ...)` in the `init()` function. This is THE most common DnD bug in custom editors — the methods look ready but the browser never calls them.

**Detection:** Run `grep -c 'addEventListener.*dragover\|addEventListener.*drop' editor.html`. If it returns 0, DnD is entirely dead — no event handlers registered.

**Every DnD method needs a matching event registration:**

| Event | Purpose | Required? |
|-------|---------|-----------|
| `dragstart` | Set `_dragData` and `dataTransfer` | ✅ Always needed |
| `dragover` | Call `e.preventDefault()` (allows drop) + visual feedback | ✅ Always needed |
| `drop` | Execute the actual block move/create | ✅ Always needed |
| `dragenter` | `e.preventDefault()` (browser compatibility) | ✅ Recommended |
| `dragend` | Cleanup: clear `_dragData`, remove ghost classes | ✅ Always needed |

**Diagnosis table:**

| Symptom | What to check | Fix |
|---------|--------------|-----|
| Green zones appear, drop does nothing | `grep -c 'addEventListener.*dragover' editor.html` | Add `dragover` + `drop` listeners |
| `_hoverTarget` is null at drop | Check if `handleDragOver` is ever called | Register listener |
| Blocks render, drag starts, no indicators | No `dragover` → browser never fires visual feedback | Register `dragover` with `e.preventDefault()` |
| Palette drag works, existing blocks don't | Missing `dragstart` handler for canvas blocks | Add delegated `dragstart` listener |

**Complete minimal event wiring for canvas:**

```js
// In init():
const canvas = document.getElementById('canvas-frame');

canvas.addEventListener('dragover', (e) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = editor._dragData?.startsWith('move:') ? 'move' : 'copy';
    this.handleDragOver(e);
});

canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    // DO NOT clearDragHover() here — handleDrop does it internally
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

### 🚨 `reorderRoot` — delete+re-add ignores calculated position (broken root reorder)

**Symptom:** DnD shows correct green indicators for root-level (no-parent) blocks. Drop fires. Target position is calculated correctly. But the block always ends up at the END of the root list regardless of where the green indicator was.

**Cause:** The old implementation:
```js
// ❌ BROKEN — always puts source at the end
const temp = this.nodes[sourceUuid];
delete this.nodes[sourceUuid];
this.nodes[sourceUuid] = temp;
```

`delete + re-assign` moves the key to the end of the JS object, which `Object.keys()` reflects as insertion order. The correctly calculated `rootUuids` array is computed but NEVER used.

**Fix — rebuild the entire `nodes` object in the correct order + use Command Bus for undo/redo.**

Create a `ReorderCommand` class that:
- Stores the desired root UUID order
- On `execute()`: rebuilds the nodes object with root nodes first in the target order, then non-root nodes
- On `rollback()`: restores the previous `Object.keys()` order
- Clears and re-assigns keys on the SAME reference (not `this.nodes = reordered`) to preserve references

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
        // Replace keys on SAME reference (preserve this.nodes identity)
        Object.keys(nodes).forEach(key => delete nodes[key]);
        Object.keys(reordered).forEach(key => { nodes[key] = reordered[key]; });
    }
    rollback(nodes) {
        if (!this.previousKeys) return;
        const reordered = {};
        this.previousKeys.forEach(key => { if (nodes[key]) reordered[key] = nodes[key]; });
        Object.keys(nodes).forEach(key => { if (!reordered[key]) reordered[key] = nodes[key]; });
        Object.keys(nodes).forEach(key => delete nodes[key]);
        Object.keys(reordered).forEach(key => { nodes[key] = reordered[key]; });
    }
}
```

Then use it in `reorderRoot`:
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
    this.execute(cmd);  // ← goes through Command Bus for undo/redo
}
```

**Registration:** Add `cmdReorder()` to the editor:
```js
cmdReorder(orderedRootUuids) {
    return new ReorderCommand(orderedRootUuids);
},
```

### 🚨 `addBlock()` — called but undefined

**Symptom:** Palette drag-drop appears to work (green indicators show) but no new block is created. `handlePaletteDrop` calls `this.addBlock(type, targetUuid, -1)` and silently does nothing.

**Diagnosis:** Search for `addBlock` in the editor file. If it only appears as a call-site (inside `handlePaletteDrop`, `handleDrop`) but has no `addBlock() { ... }` method definition, this is the bug. This method is easy to lose during refactoring or when consolidating the editor object.

**Cause:** The `addBlock` method is called throughout `handlePaletteDrop` and `handleDrop` but was never defined on the editor object. When `addBlock` was part of an earlier version and got lost during refactoring, the palette drop silently breaks.

**Fix:** Add the missing method:
```js
addBlock(type, parentId, position) {
    const cmd = this.cmdInsert(type, parentId, position);
    this.execute(cmd);
},
```

### 🚨 Root-level section reordering

Sections have no parent (`parent === null`). Moving them `before/after` another section requires special handling because there's no parent container to insert into:

```js
reorderRoot(sourceUuid, targetUuid, position) {
    const rootUuids = Object.keys(this.nodes).filter(id => this.nodes[id] && !this.nodes[id].parent);
    const srcIdx = rootUuids.indexOf(sourceUuid);
    const tgtIdx = rootUuids.indexOf(targetUuid);
    if (srcIdx === -1 || tgtIdx === -1) return;
    rootUuids.splice(srcIdx, 1);
    const newTgtIdx = rootUuids.indexOf(targetUuid);
    const insertPos = position === 'before' ? newTgtIdx : newTgtIdx + 1;
    rootUuids.splice(insertPos, 0, sourceUuid);
    // Re-order by deleting + re-adding (JS Object.keys follows insertion order)
    const temp = this.nodes[sourceUuid];
    delete this.nodes[sourceUuid];
    this.nodes[sourceUuid] = temp;
    this.render();
}
```

### canDropMove logic

```js
canDropMove(sourceUuid, targetNode, position) {
    if (sourceUuid === targetNode.uuid) return false;           // self
    if (isDescendant(targetNode.uuid, sourceUuid)) return false; // circle
    if (sourceNode.type === 'section') return position !== 'inside';  // section: only before/after
    if (position === 'inside') return this.isContainerType(targetNode.type);
    return true;  // before/after always allowed
}
```

### isContainerType helper (centralize list)

```js
isContainerType(type) {
    return ['section', 'container', 'grid', 'card', 'columns', 'accordion'].includes(type);
}
```

### Handle drop on empty area

When user drops a block from palette onto empty canvas (no target block under cursor):

```js
handleDrop(e) {
    if (!this._hoverTarget) {
        if (action === 'palette') this.addBlock(typeOrUuid, null, -1);
        return;
    }
}
```

### handlePaletteDrop for root-level targets

```js
handlePaletteDrop(type, targetUuid, targetNode, position) {
    if (position === 'inside') {
        this.addBlock(type, targetUuid, -1);
    } else if (position === 'before' || position === 'after') {
        const parentId = targetNode.parent;
        if (parentId) {
            // Normal: insert into parent
            const parent = this.nodes[parentId];
            // ...
        } else {
            // Root-level (no parent): create at root
            this.addBlock(type, null, -1);
        }
    }
}
```

## Drag & Drop implementation (v3)

Grip-handle MUST be in the **top-left corner** of the block, NOT offset to the left:

```css
.canvas-block .grip-handle {
    position: absolute;
    top: 0;          /* NOT top: 50% */
    left: 0;         /* NOT left: -28px */
    width: 24px;
    height: 24px;
    border-radius: 0 0 4px 0;  /* rounded only bottom-right corner */
    z-index: 20;
    cursor: grab;
}
```

### Drop zone detection (25% thresholds)

When user drags over a block, split its height into zones:

```
┌────────────────┐
│   before       │  ← top 25% — insert before this block
├────────────────┤
│                │
│   inside       │  ← middle 50% — insert inside (only if container)
│                │
├────────────────┤
│   after        │  ← bottom 25% — insert after this block
└────────────────┘
```

Code pattern:

```js
handleDragOver(e) {
    const block = e.target.closest('.canvas-block[data-uuid]');
    if (!block) return;
    const rect = block.getBoundingClientRect();
    const y = e.clientY - rect.top;
    const height = rect.height;
    const threshold = height * 0.25;

    let position;
    if (y < threshold) position = 'before';
    else if (y > height - threshold) position = 'after';
    else position = node.children ? 'inside' : 'before';
}
```

### Data transfer format

```js
// From palette (block panel):
e.dataTransfer.setData('text/plain', 'palette:' + item.dataset.type);

// From existing block (grip handle drag):
e.dataTransfer.setData('text/plain', 'move:' + block.dataset.uuid);
```

### Validation rules

```js
canDrop(data, targetNode, position) {
    if (action === 'palette') {
        // From palette — any container accepts inside drop
        // before/after only if target has a parent
    }
    if (action === 'move') {
        // Cannot drop on itself
        if (uuid === targetUuid) return false;
        // Cannot drop into own descendant (circle check)
        if (isDescendant(uuid, targetUuid)) return false;
    }
}
```

### Visual feedback CSS classes

### Visual feedback CSS classes (Фёдор's green lines)

**Фёдор explicitly requested** яркие зелёные линии при перетаскивании, чтобы было видно куда встанет блок. Не синие, не серые — именно зелёные (#27ae60).

```css
/* DnD indicators — яркие зелёные линии */
.canvas-block.drag-before{
    border-top: 4px solid #27ae60 !important;
    background: linear-gradient(180deg, rgba(39,174,96,.08) 0%, transparent 30%) !important;
}
.canvas-block.drag-after{
    border-bottom: 4px solid #27ae60 !important;
    background: linear-gradient(0deg, rgba(39,174,96,.08) 0%, transparent 30%) !important;
}
.canvas-block.drag-inside{
    outline: 3px dashed #27ae60 !important;
    outline-offset: -3px;
    background: rgba(39,174,96,.06) !important;
    border-radius: 8px !important;
}
.canvas-block.drag-invalid{
    opacity: .4;
    border-color: #e74c3c !important;
}
.canvas-block.drag-origin{
    opacity: .3;  /* source block during drag */
}
```

| Class | Visual | Meaning | Color |
|---|---|---|---|
| `.drag-before` | 4px green top border + gradient tint | Drop before this block | 🟩 #27ae60 |
| `.drag-after` | 4px green bottom border + gradient tint | Drop after this block | 🟩 #27ae60 |
| `.drag-inside` | 3px dashed green outline + tint bg | Drop inside this container | 🟩 #27ae60 |
| `.drag-invalid` | Faded block + red border | Cannot drop here | 🔴 #e74c3c |
| `.drag-origin` | 30% opacity | Source block being dragged | — |

**Key requirement:** Each `.canvas-block` must already have `border: 2px solid transparent` so the border change is visible:
```css
.canvas-block{
    border: 2px solid transparent;
    transition: border-color .15s;
}
```

| Class | Color | Meaning |
|---|---|---|
| `.drag-hover-inside` | Green outline + bg | Drop inside this container |
| `.drag-hover-before` | Green top border | Drop before this block |
| `.drag-hover-after` | Green bottom border | Drop after this block |
| `.drag-hover-invalid` | Red outline | Cannot drop here |
| `.drag-ghost` | 50% opacity + dashed | Source block during drag |

### Drop position calculation

```js
// Moving inside:
const cmd = this.cmdMove(sourceUuid, targetUuid, -1);

// Moving before:
const pos = parent.children.indexOf(targetUuid);
const cmd = this.cmdMove(sourceUuid, targetNode.parent, pos);

// Moving after:
const pos = parent.children.indexOf(targetUuid);
const cmd = this.cmdMove(sourceUuid, targetNode.parent, pos + 1);
```

### Canvas delegates events (not per-block listeners)

The preferred pattern — attach ALL drag events to the canvas element, use `e.target.closest()` to find the target block. This avoids the `_rebindGrips()` maintenance problem entirely:

```js
const canvas = document.getElementById('canvas-frame');
let dragCounter = 0;

canvas.addEventListener('dragenter', () => dragCounter++);
canvas.addEventListener('dragleave', () => {
    dragCounter--;
    if (dragCounter <= 0) { dragCounter = 0; this.clearDragHover(); }
});

canvas.addEventListener('dragover', (e) => {
    e.preventDefault();
    // Match dropEffect to the drag type (move vs copy)
    const dd = editor._dragData || e.dataTransfer.getData('text/plain') || '';
    e.dataTransfer.dropEffect = dd.startsWith('move:') ? 'move' : 'copy';
    this.handleDragOver(e);
});

canvas.addEventListener('drop', (e) => {
    e.preventDefault();
    dragCounter = 0;
    // DO NOT clearDragHover here — handleDrop does it internally
    this.handleDrop(e);
});

// Single dragstart delegation — covers grip, label, any draggable inside canvas
canvas.addEventListener('dragstart', (e) => {
    const block = e.target.closest('.canvas-block[data-uuid]');
    if (!block) return;
    const uuid = block.dataset.uuid;
    const dragData = 'move:' + uuid;
    e.dataTransfer.setData('text/plain', dragData);
    e.dataTransfer.effectAllowed = 'move';
    editor._dragData = dragData;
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

### Quick file tree (v3, July 2026)

```
builder/
├── api.php                     ← единый API роутер
├── index.html                  ← публичный рендер
├── admin.html                  ← админ-панель (список страниц)
├── editor.html                 ← SPA редактор (vanilla JS)
├── index.php                   ← роутер /admin, /editor
├── .htaccess                   ← RewriteRule ^api/(.+) api.php
│
├── src/
│   ├── Core/
│   │   ├── Node.php            ← элемент дерева (UUID, тип, дети, Props)
│   │   ├── Document.php        ← модель страницы (дерево узлов)
│   │   ├── Command.php         ← 5 команд (Insert, Delete, Move, Update, Duplicate)
│   │   └── CommandBus.php      ← шина команд + History (undo/redo)
│   │
│   └── Storage/
│       └── FileStorage.php     ← JSON-файлы (страницы, компоненты, пресеты)
│
├── api/
│   ├── helpers.php
│   ├── PageController.php
│   ├── BlockController.php
│   ├── BuildController.php
│   ├── ComponentController.php
│   ├── PresetController.php
│   └── HistoryController.php
│
├── assets/
│   └── style.css               ← базовые стили
│
└── projects/current/
    ├── meta.json
    ├── pages/{slug}.json       ← страницы
    ├── components/{uuid}.json  ← компоненты
    ├── presets/{slug}.json     ← пресеты
    ├── assets/images/
    └── build/dist/             ← результат сборки
```

### API endpoints (v3)

```
GET    /api/page/list           → список страниц
GET    /api/page/get/{slug}     → JSON страницы
POST   /api/page/create         → создать страницу
POST   /api/page/save           → сохранить
DELETE /api/page/delete/{slug}

POST   /api/block/insert        → вставить блок (type, parentId, position, props)
POST   /api/block/delete        → удалить блок
POST   /api/block/move          → переместить
POST   /api/block/update        → обновить props
POST   /api/block/duplicate     → дублировать
POST   /api/block/undo          → undo
POST   /api/block/redo          → redo

POST   /api/build/start         → запустить сборку
GET    /api/component/list      → список компонентов
GET    /api/preset/list         → список пресетов
```

## Templates

- `templates/compact-editor.html` — **Complete working editor (~600 lines):** 7 block types (section, container, heading, text, button, card, grid), canvas-delegated DnD with Фёдор's green line indicators, Command Bus with 5 commands (Insert/Move/Delete/Reorder/Update), contenteditable inline editing, grid settings panel with mode/columns/gap sliders, palette drag-to-create, undo/redo with Ctrl+Z/Ctrl+Shift+Z. Copy and modify for new projects. This is the known-good reference from the July 2026 rewrite that actually works.

## Reference files

- `references/elementor-ux-patterns.md` — detailed breakdown of Elementor-inspired UX patterns
- `references/block-schemas.md` — JSON schemas for each block type (deprecated — see v3 Document Model)
- `references/block-architecture-conventions.md` — container vs leaf blocks, widgets defaults, cards refactoring, CONTAINER_TYPES, properties panel, migration from `items[]`
- `references/builder-port-8094.md` — concrete implementation details, deploy commands, verification
- `references/v3-architecture.md` — **NEW (July 2026):** full v3 architecture, file tree, API, Document Model, deploy, pitfalls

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
