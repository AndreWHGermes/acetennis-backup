# Elementor-Inspired Custom Page Builder (GrapesJS replacement)

## Context

Фёдор (теннисная школа «Эйс») отказался от GrapesJS в пользу собственного визуального редактора. Причины:

- GrapesJS не имеет встроенной сетки (CSS Grid)
- Трудно добавлять кастомные блоки (аккордеон, карточки)
- GrapesJS — универсальный HTML-редактор, а нужен сфокусированный редактор под ~15 типов блоков
- Свой редактор даёт полный контроль над UX

## Стек

```
PHP 8.x + Apache    — бэкенд (portable — на любой хостинг)
vanilla JS          — фронтенд редактора (никакого React/Node)
SortableJS (6KB)    — drag-and-drop (CDN или локальный файл)
JSON-файлы          — хранение страниц и блоков (никакой БД)
```

**Ключевое решение:** весь проект — это одна папка с PHP + JS + JSON. Можно закинуть на любой хостинг.

## Архитектура (один порт, три точки входа)

```
http://91.132.57.16:XXXX/
├── /                — публичный сайт (рендер страницы из JSON)
├── /admin           — админка (список страниц + управление)
└── /editor?id=X     — редактор (только если logged in)
```

### Структура файлов

```
/var/www/html/
├── index.php              # Фронт-контроллер (роутинг)
├── config.php             # DEV_MODE, константы, функции
├── .htaccess              # RewriteRule → index.php
├── admin/
│   └── index.php          # Админка (список страниц)
├── editor/
│   └── index.php          # Редактор (загружает editor.js)
├── api/
│   └── pages.php          # CRUD: list/get/save/create/delete
├── data/
│   └── pages/
│       └── index.json     # JSON страницы
├── js/
│   ├── editor.js          # ~35KB — весь редактор
│   ├── preview.js         # 0.5KB — скрипты публичной страницы
│   └── sortable.min.js    # SortableJS (45KB v1.15.6)
└── css/
    ├── editor.css          # ~11KB — все стили редактора
    └── site.css            # ~2KB — стили публичного сайта
```

## Auth gate

Одна константа в config.php:

```php
define('DEV_MODE', true);    // true = без пароля, false = требуется
```

| Режим | Поведение |
|-------|-----------|
| `DEV_MODE = true` | Любой может открыть /editor и /admin |
| `DEV_MODE = false` | PHP-сессия + bcrypt-пароль (ADMIN_PASSWORD_HASH) |

## Маршрутизация (index.php)

Фронт-контроллер через .htaccess + PHP:

```php
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);

if (strpos($path, '/api/') === 0)     require __DIR__ . '/api/pages.php';
if ($path === '/editor')              require __DIR__ . '/editor/index.php';
if ($path === '/admin')               require __DIR__ . '/admin/index.php';

// По умолчанию — публичный рендер
$slug = isset($_GET['page']) ? $_GET['page'] : 'index';
$page = load_page($slug);
```

## API (api/pages.php)

CRUD через query-параметр `action`:

| action | Method | Параметры | Результат |
|--------|--------|-----------|-----------|
| list | GET | — | Массив `[{slug, title, updated}]` |
| get | GET | `slug` | Полный JSON страницы |
| save | POST | `slug` + body `{title, blocks, seo}` | `{success: true}` |
| create | GET | `slug, title` | Новая страница (201) |
| delete | GET | `slug` | `{success: true}` |

Все эндпоинты проверяют `is_logged_in()`.

## Data model

### Страница (data/pages/{slug}.json)

```json
{
  "id": "index",
  "title": "Home",
  "slug": "index",
  "seo": { "title": "", "description": "" },
  "blocks": [
    {
      "type": "section",
      "id": "s_1",
      "settings": { "bgColor": "#1d3454", "paddingTop": "80", "paddingBottom": "80" },
      "columns": [
        {
          "id": "c_1",
          "width": 12,
          "blocks": [
            { "type": "heading", "id": "b_1", "content": "Welcome", "settings": { "level": "h1", "align": "center" } }
          ]
        }
      ]
    }
  ]
}
```

### Иерархия: Section → Columns → Blocks

```
Section (flex-контейнер, background, padding)
  ├── Column (grid-column-width fr)
  │   ├── Block (heading/text/image/button/divider/spacer)
  │   └── Block
  └── Column
      └── Block
```

### Типы блоков (все 10, MVP)

| type | Ключевые поля | Примечание |
|------|--------------|------------|
| `heading` | content, level(h1-h6), align, color, size | Inline-editable |
| `text` | content (HTML), align | Inline-editable |
| `image` | src, alt, width, caption | Только URL (не загрузка) |
| `button` | text, url, style(solid/outline), align | |
| `section` | bgColor, bgImage, paddingTop, paddingBottom | Контейнер для колонок |
| `divider` | style(solid/dashed/dotted), color, width% | |
| `spacer` | height(px) | Пустое пространство |
| `cards` | columns(1-6), items[{image,title,description}] | CSS Grid с карточками |
| `accordion` | items[{title,content}] | `<details>` элемент |
| `grid` | columns(1-6), gap(px), items[{content, bg}] | Свободная CSS Grid |

## Drag & Drop Pattern

### 🚨 Архитектурный выбор: единая контейнерная модель (v2 — 2026-07-03)

**Отказ от двух групп в пользу единой контейнерной модели.**

Первая версия (v1) использовала две раздельные группы SortableJS (`sections` для page, `blocks` для column-level). Это работало, но:
- Нельзя было таскать блоки между колонками
- Нельзя было вкладывать контейнеры (Columns, Card) друг в друга
- Добавление нового типа контейнера требовало новых Sortable-инстансов

**v2: единая группа `builder` с контейнерной моделью.** Каждый контейнер (Section, Columns, Card) — свой SortableJS-инстанс, все в одной группе `builder`.

### User-requested container model (Фёдор, 2026-07-03)

```
Section (базовый контейнер, бэкграунд + паддинги)
  └── Columns (flex, 1-6 колонок, настраивается count)
  └── Card (одиночная карточка-контейнер с children[])
  └── Heading, Text, Image, Button, Divider, Spacer (листовые — не имеют children)
  └── Grid (in-situ сетка с items[])
  └── Accordion (in-situ с items[])
```

**Ключевые решения:**
- **Section** остаётся базовым блоком, содержит `columns[]` для разметки
- **Columns** — самостоятельный flex-контейнер, можно вкладывать в Card, в другой Columns
- **Card** — одиночный контейнер (НЕ мульти-карточка), имеет `children[]`
- Листовые блоки не содержат дочерних
- Drag-and-drop: только за grip-handle (6 точек), forceFallback: true, единая группа

#### 🚨 Эволюция: от двух групп к единой контейнерной модели

**v1 (первая версия):** две раздельные группы SortableJS (`sections` для page, `blocks` для column-level). Работало, но нельзя было таскать блоки между колонками и вложенными контейнерами.

**v2 (текущая, 2026-07-03):** единая группа `builder` с контейнерной моделью. Каждый контейнер (Section, Columns, Cards, Grid, Accordion) — свой SortableJS-инстанс, все в одной группе.

Ключевые изменения от v1 к v2:
- `forceFallback: true` — HTML5 drag-off заменён на стабильный фолбэк
- `fallbackTolerance: 5` — устойчивость к дрожанию мыши
- Контейнеры определяются через `data-container-id` атрибут на DOM-элементах
- `getContainerChildren(containerId)` — универсальный доступ к children любого контейнера
- `findBlockDeep(id)` — рекурсивный поиск с возвратом `{block, path}`

```javascript
// v2: единая группа builder
const commonOpts = {
    group: 'builder',
    animation: 150,
    ghostClass: 'sortable-ghost',
    dragClass: 'sortable-drag',
    handle: '.drag-handle',
    forceFallback: true,       // ← ключевое улучшение
    fallbackTolerance: 5,      // ← устойчивость
    scroll: true,
    bubbleScroll: true,
    onSort: function(evt) {
        const cid = evt.from.closest('[data-container-id]').dataset.containerId;
        const children = getContainerChildren(cid);
        const moved = children.splice(evt.oldIndex, 1)[0];
        if (moved) children.splice(evt.newIndex, 0, moved);
        markDirty(); updateNavigator(); pushHistory();
    },
    onAdd: function(evt) {
        const fromId = evt.from.closest('[data-container-id]').dataset.containerId;
        const toId = evt.to.closest('[data-container-id]').dataset.containerId;
        const blockId = evt.item.dataset.blockId;
        
        if (!blockId) { handleWidgetDrop(evt, toId); return; }
        
        // Remove from source
        getContainerChildren(fromId).splice(
            getContainerChildren(fromId).findIndex(b => b.id === blockId), 1);
        
        // Add to target
        const info = findBlockDeep(blockId);
        getContainerChildren(toId).splice(evt.newIndex, 0, info.block);
        
        cleanupDrop(evt);
    }
};
```

### Container-based block model (v2)

Каждый блок может быть контейнером (иметь `children`) или листовым. Определяется через:

```javascript
const CONTAINER_TYPES = ['section', 'columns', 'card', 'grid', 'accordion'];
const LEAF_TYPES = ['heading', 'text', 'image', 'button', 'divider', 'spacer'];
```

**v2 блоки:**

| type | Контейнер? | children | Примечание |
|------|-----------|----------|------------|
| `section` | Да (специальный) | `columns[]` | Каждая колонка имеет `blocks[]` |
| `columns` | Да | `children[]` | CSS Grid, columns count из settings.count |
| `card` | Да | `children[]` | Одиночная карточка, настраиваемый padding/bg |
| `heading` | Нет | — | Inline-editable |
| `text` | Нет | — | Inline-editable (HTML) |
| `image` | Нет | — | Только URL |
| `button` | Нет | — | |
| `divider` | Нет | — | |
| `spacer` | Нет | — | |
| `grid` | Нет (in-situ) | settings.items[] | Свободная CSS Grid |
| `accordion` | Нет (in-situ) | settings.items[] | `<details>` элементы |

### v2: renderBlock dispatcher

```javascript
function renderBlock(block) {
    if (block.type === 'section') return renderSection(block);
    if (CONTAINER_TYPES.includes(block.type)) return renderContainerBlock(block);
    return renderLeafBlock(block);
}

function renderContainerBlock(block) {
    if (block.type === 'columns') {
        const count = parseInt(block.settings?.count) || 2;
        const gap = block.settings?.gap || '24';
        const inner = document.createElement('div');
        inner.className = 'columns-inner sortable-container';
        inner.dataset.containerId = block.id;
        inner.style.cssText = `display:grid;grid-template-columns:repeat(${count},1fr);gap:${gap}px;min-height:60px`;
        (block.children || []).forEach(child => {
            const cell = document.createElement('div');
            cell.className = 'column-cell';
            cell.appendChild(renderBlock(child));
            inner.appendChild(cell);
        });
        el.appendChild(inner);
    } else if (block.type === 'card') {
        const body = document.createElement('div');
        body.className = 'card-body sortable-container';
        body.dataset.containerId = block.id;
        body.style.cssText = `padding:${block.settings?.padding || '20'}px;min-height:60px`;
        (block.children || []).forEach(child => {
            body.appendChild(renderBlock(child));
        });
        el.appendChild(body);
    }
}
```

### v2: getParentList (simpler than findBlockDeep)

```javascript
/** Get the parent array containing a block by ID */
function getParentList(id) {
    function search(list) {
        for (let i = 0; i < list.length; i++) {
            if (list[i].id === id) return list;
            if (list[i].type === 'section' && list[i].columns) {
                for (const col of list[i].columns) {
                    if (col.id === id) return list[i].columns;
                    if (col.blocks) {
                        const found = search(col.blocks);
                        if (found) return found;
                    }
                }
            }
            if (list[i].children) {
                const found = search(list[i].children);
                if (found) return found;
            }
        }
        return null;
    }
    return search(pageData.blocks);
}
```

Используется в `removeBlockById`, `duplicateBlock`, `moveBlockUp`, `moveBlockDown` — проще и надёжнее, чем findBlockDeep для этих операций.

**Как это работает:**
- `renderPage()` рендерит все блоки, для контейнеров устанавливает `data-container-id`
- `initSortable()` находит все `[data-container-id]` элементы и создаёт Sortable-инстансы
- `getContainerChildren(containerId)` возвращает массив children для любого контейнера (включая `__page__` для top-level)

```javascript
function getContainerChildren(containerId) {
    if (containerId === '__page__') return pageData.blocks;
    const c = findBlockDeep(containerId);
    if (!c) return null;
    const t = c.block;
    if (t.columns && t.columns.length > 0) {
        const lastCol = t.columns[t.columns.length - 1];
        return lastCol && lastCol.blocks ? lastCol.blocks : null;
    }
    if (t.blocks) return t.blocks;
    if (Array.isArray(t.children)) return t.children;
    return null;
}
```

### Data helpers (v2)

**`findBlockDeep(id)`** — рекурсивный обход всей структуры с возвратом пути:

```javascript
function findBlockDeep(id) {
    function search(list, path) {
        for (const block of list) {
            if (block.id === id) return { block, path: [...path, block] };
            if (block.columns) {
                for (const col of block.columns) {
                    if (col.id === id) return { block: col, path: [...path, block, col] };
                    if (col.blocks) {
                        const found = search(col.blocks, [...path, block, col]);
                        if (found) return found;
                    }
                }
            }
            if (block.children) {
                const found = search(block.children, [...path, block]);
                if (found) return found;
            }
        }
        return null;
    }
    return search(pageData.blocks, []);
}
```

**`removeBlockById(id)`** — рекурсивное удаление из любого уровня вложенности:

```javascript
function removeBlockById(id) {
    function remove(list) {
        for (let i = 0; i < list.length; i++) {
            if (list[i].id === id) { list.splice(i, 1); return true; }
            if (list[i].columns) {
                for (const col of list[i].columns) {
                    if (col.blocks && remove(col.blocks)) return true;
                }
            }
            if (list[i].children && remove(list[i].children)) return true;
        }
        return false;
    }
    return remove(pageData.blocks);
}
```

```javascript
// Page-level: group 'sections'
Sortable.create(page, {
    group: 'sections',
    animation: 200,
    handle: '.drag-handle',
    filter: '.empty-canvas',
    onEnd: (evt) => { /* reorder pageData.blocks */ },
    onAdd: (evt) => { handleWidgetDrop(evt, 'page', null); }
});

// Column-level: group 'blocks'
document.querySelectorAll('.ed-column').forEach(colEl => {
    Sortable.create(colEl, {
        group: 'blocks',
        animation: 200,
        handle: '.drag-handle',
        onEnd: (evt) => { /* reorder column.blocks */ },
        onAdd: (evt) => {
            // Cross-column drag or widget drop
            if (evt.item.dataset.blockType) {
                handleWidgetDrop(evt, 'column', colId);
                return;
            }
            // Remove from old column, add to new
            const srcInfo = findBlockDeep(blockId);
            // ... splice from srcCol.blocks, push to col.blocks ...
        }
    });
});
```

**handleWidgetDrop()** — универсальная функция для вставки нового блока из панели виджетов:

```javascript
function handleWidgetDrop(evt, containerType, containerId) {
    const newBlock = createBlock(evt.item.dataset.blockType);
    if (containerType === 'page') {
        pageData.blocks.splice(evt.newIndex, 0, newBlock);
    } else if (containerType === 'column') {
        // findSectionByColumnId → col.blocks.splice()
    }
    evt.item.remove();
    renderPage(); reinitAll(); selectBlock(newBlock.id); pushHistory();
}
```

**findBlockDeep()** — рекурсивный поиск с возвратом контекста `{block, parent, section?, colId?}`. Нужен для cross-column drag.

### Drag Handle (6 точек) — обязательный паттерн

Фёдор чётко сформулировал требование: **перетаскивать можно ТОЛЬКО за 6-точечный grip**. Клик по содержимому блока — выделение/редактирование, не перетаскивание.

У каждого блока и секции в редакторе есть `<div class="drag-handle">`:

```html
<div class="drag-handle"><span></span><span></span><span></span></div>
```

Три `<span>` создают 6 точек (3 строки по 2 точки).

**Ключевые CSS-правила (проверено на production):**

```css
.drag-handle {
    position: absolute; left: 0px; top: 0px;
    display: flex; flex-direction: column; gap: 2px;
    padding: 12px 10px;
    cursor: grab;
    opacity: 0.7;                              /* всегда виден */
    background: rgba(0,0,0,0.04);
    border-radius: 0 0 8px 0; z-index: 10;
    min-height: 44px; min-width: 28px;        /* "мясо" — хватательная зона */
    align-items: center; justify-content: center;
    border-right: 1px solid rgba(0,0,0,0.06);
    border-bottom: 1px solid rgba(0,0,0,0.06);
}
.drag-handle span {
    display: block; width: 5px; height: 5px;
    background: #888; border-radius: 50%;
}
.drag-handle span + span { margin-top: 3px; }
.ed-block:hover > .drag-handle,
.ed-section:hover > .drag-handle { opacity: 0.8; }
.drag-handle:active { cursor: grabbing; opacity: 1; }
```

**Добавление handle в DOM:**
- Top-level блоки — через `renderBlockElement()`: `appendChild` к элементу
- Top-level секции — через `renderSectionElement()`: handle вставляется в `innerHTML` до `.container`
- Блоки внутри секций — через `renderBlockContent()`: константа `handleHtml` добавляется в начало каждого return

### Drop indicator

```css
.drop-indicator {
    position: absolute; left: 20px; right: 20px; height: 3px;
    background: var(--accent); border-radius: 2px;
    opacity: 0; pointer-events: none; z-index: 50;
}
.drop-indicator.active { opacity: 1; }
```

## Editor (editor.js — ~950 строк)

### Структура:

```
DOMContentLoaded:
  1. renderPage()           — рендер всех блоков из pageData
  2. initSortable()         — SortableJS на canvas + колонки
  3. initWidgetDrag()       — dragstart/end на widget items
  4. initCanvasEvents()     — click, contextmenu, dragover/drop на canvas
  5. initKeyboard()         — Ctrl+Z, Ctrl+Shift+Z, Delete
  6. initPropertiesPanel()  — переключение Navigator/Properties/SEO табов
  7. updateNavigator()      — рендер дерева страницы
  8. pushHistory()          — первый снимок для undo
  9. Бинд contentEditable   — querySelectorAll('[data-editable]')
```

### Рендер блоков

Две функции:

1. **`renderBlockElement(block, idx)`** — для top-level блоков. Создаёт DOM-элемент с `ed-block` классом, data-атрибутами и drag-handle

2. **`renderBlockContent(block, editorMode)`** — возвращает HTML-строку. Используется как для top-level, так и для блоков внутри секций. При `editorMode=true` добавляет `class="ed-block"`, `data-block-id`, `data-type`, и drag-handle

### Поиск блоков (критический баг-фикс)

`findBlockById(id)` должен искать **рекурсивно** — не только в top-level `pageData.blocks`, но и внутри `block.columns[].blocks[]`:

```javascript
function findBlockById(id) {
  for (const block of pageData.blocks) {
    if (block.id === id) return block;
    if (block.type === 'section' && block.columns) {
      for (const col of block.columns) {
        if (col.id === id) return col;
        if (col.blocks) {
          for (const inner of col.blocks) {
            if (inner.id === id) return inner;
          }
        }
      }
    }
  }
  return null;
}
```

### Inline editing

```javascript
// На top-level блоках — в renderBlockElement:
if (['heading', 'text'].includes(block.type)) {
  const textEl = el.querySelector('[data-editable]');
  textEl.contentEditable = true;
  textEl.addEventListener('blur', () => {
    block.content = textEl.innerHTML;
    markDirty();
  });
}

// На nested блоках (внутри секций) — через reinitAll():
document.querySelectorAll('[data-editable]').forEach(el => {
  el.contentEditable = true;
});
```

### reinitAll (после каждого renderPage)

```javascript
function reinitAll() {
  initSortable();  // Sortable пересоздаётся
  document.querySelectorAll('[data-editable]').forEach(el => {
    el.contentEditable = true;
  });
  // НЕ вызывает initCanvasEvents — это добавило бы дублирующие обработчики!
}
```

### Context Menu

Правый клик → show/hide контекстного меню с позиционированием:

```javascript
canvas.addEventListener('contextmenu', (e) => {
  e.preventDefault();
  const blockEl = e.target.closest('.ed-block');
  const sectionEl = e.target.closest('.ed-section');
  if (blockEl) { selectBlock(blockEl.dataset.blockId); }
  else if (sectionEl) { selectSection(sectionEl.dataset.sectionId); }
  showContextMenu(e.clientX, e.clientY);
});
```

Функции: duplicateBlock, deleteBlock, moveBlockUp, moveBlockDown — работают с `pageData.blocks.splice()`.

### Floating Navigator (2026-07-03 addition)

Плавающая панель навигатора, открываемая/закрываемая кнопкой `≡ Nav` в топбаре. НЕ фиксированная панель справа (Фёдор попросил сворачиваемый навигатор, который не занимает место постоянно):

```javascript
function initFloatingNavigator() {
    const btn = document.createElement('button');
    btn.className = 'tb-btn nav-toggle';
    btn.textContent = '≡ Nav';
    btn.onclick = toggleNavigator;
    topbar.appendChild(btn);

    const panel = document.createElement('div');
    panel.id = 'floatingNavigator';
    panel.className = 'floating-nav hidden';
    panel.innerHTML = `<div class="floating-nav-header">
        <span>Navigator</span>
        <button onclick="toggleNavigator()">✕</button>
    </div>
    <div class="floating-nav-body" id="floatingNavBody"></div>`;
    document.body.appendChild(panel);
}

function toggleNavigator() {
    navOpen = !navOpen;
    document.getElementById('floatingNavigator')
        .classList.toggle('hidden', !navOpen);
    if (navOpen) updateNavigator();
}
```

CSS:
```css
.floating-nav {
    position: fixed; top: 60px; right: 20px;
    width: 280px; max-height: 60vh;
    background: var(--bg-primary);
    border: 1px solid var(--border); border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    z-index: 500; display: flex; flex-direction: column;
    overflow: hidden;
    transition: opacity .2s, transform .2s;
}
.floating-nav.hidden {
    opacity: 0; transform: translateY(-10px);
    pointer-events: none;
}
```

### Navigator (дерево)

```javascript
pageData.blocks.forEach((block, i) => {
  html += `<div class="nav-item" onclick="selectBlock('${block.id}')">${icon} ${label}</div>`;
  if (block.type === 'section' && block.columns) {
    html += '<div class="nav-children">';
    block.columns.forEach(col => {
      html += `<div class="nav-item" onclick="selectColumn('${col.id}')">Column (${col.width}fr)</div>`;
    });
    html += '</div>';
  }
});
```

`updateNavigator()` обновляет сразу оба: встроенный в правую панель + плавающий.

### Properties Panel — "Select Section" button

Когда выбран блок внутри колонки, в свойствах появляется кнопка "↑ Select Section":

```javascript
const deepInfo = findBlockDeep(id);
if (deepInfo && deepInfo.parent === 'column' && deepInfo.section) {
    html += `<button onclick="selectParentSection()" style="...">↑ Select Section</button>`;
}

function selectParentSection() {
    const deep = findBlockDeep(selectedId);
    if (deep && deep.parent === 'column' && deep.section) {
        selectSection(deep.section.id);
    }
}
```

### Properties Panel (поля)

Для каждого типа блока — своя форма. Изменение → `onPropChange(blockId, el)` → обновляет `block.settings[key]` → `renderPage()` → `reinitAll()` → `markDirty()`.

Для вложенных полей (`items[0].title`):
```javascript
if (name.includes('[')) {
    const parts = name.split(/[\[\].]+/).filter(Boolean);
    let obj = block.settings;
    for (let i = 0; i < parts.length - 1; i++) {
        obj = obj[parts[i]];
    }
    obj[parts[parts.length - 1]] = value;
}
```

### Сохранение

```javascript
function savePage() {
  fetch(API_SAVE, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, blocks, seo })
  }).then(r => r.json());
}
```

Автосохранение через 30 секунд после последнего изменения (debounced). Кнопка показывает «💾 Save» → «⏳ Saving...» → «✅ Saved» → «💾 Save».

### Undo/Redo

`pushHistory()` — deep clone `pageData.blocks` (лимит 50). Вызывается после каждого изменения структуры.

```
Ctrl+Z         → undo()
Ctrl+Shift+Z   → redo()
```

### Section: column width adjustment

```javascript
function changeColumnWidth(sectionId, colIndex, delta) {
    const col = block.columns[colIndex];
    col.width = Math.max(1, Math.min(12, (col.width || 1) + delta));
    renderPage(); reinitAll(); selectSection(sectionId); markDirty(); pushHistory();
}
```

### Column: add/remove columns

```javascript
function addColumn(sectionId) {
    block.columns.push({
        id: 'c_' + Date.now(), width: 1,
        blocks: [{ type: 'text', id: 't_' + Date.now(), content: '<p>New column</p>', settings: {} }]
    });
    renderPage(); reinitAll(); selectSection(sectionId); markDirty(); pushHistory();
}
```

## Grid block (добавлен по запросу)

Тип `grid` — свободная CSS Grid, не карточки (в отличие от `cards`):

```javascript
case 'grid': {
    const gridCols = parseInt(settings.columns) || 3;
    const gridGap = settings.gap || '24';
    const gridItems = settings.items || [];
    let out = `<div${prefix}><div style="display:grid;grid-template-columns:repeat(${gridCols},1fr);gap:${gridGap}px">`;
    gridItems.forEach(item => {
        out += `<div style="background:${item.bg};border-radius:8px;padding:20px">${item.content}</div>`;
    });
    return out + '</div></div>';
}
```

Properties: Columns (select), Gap (text), массив items с Content (textarea) и Background (color).

## Cyrillic slug transliteration

При создании страницы slug фильтруется `preg_replace('/[^a-z0-9-_]/', ...)`. Если slug пустой — генерируется из title:

```php
function transliterate(string $text): string {
    $map = [
        'а'=>'a','б'=>'b','в'=>'v','г'=>'g','д'=>'d','е'=>'e','ё'=>'e',
        'ж'=>'zh','з'=>'z','и'=>'i','й'=>'y','к'=>'k','л'=>'l','м'=>'m',
        'н'=>'n','о'=>'o','п'=>'p','р'=>'r','с'=>'s','т'=>'t','у'=>'u',
        'ф'=>'f','х'=>'kh','ц'=>'ts','ч'=>'ch','ш'=>'sh','щ'=>'shch',
        'ъ'=>'','ы'=>'y','ь'=>'','э'=>'e','ю'=>'yu','я'=>'ya',
        'А'=>'a','Б'=>'b','В'=>'v','Г'=>'g','Д'=>'d','Е'=>'e','Ё'=>'e',
        'Ж'=>'zh','З'=>'z','И'=>'i','Й'=>'y','К'=>'k','Л'=>'l','М'=>'m',
        'Н'=>'n','О'=>'o','П'=>'p','Р'=>'r','С'=>'s','Т'=>'t','У'=>'u',
        'Ф'=>'f','Х'=>'kh','Ц'=>'ts','Ч'=>'ch','Ш'=>'sh','Щ'=>'shch',
        'Ъ'=>'','Ы'=>'y','Ь'=>'','Э'=>'e','Ю'=>'yu','Я'=>'ya',
        ' '=>'-','–'=>'-','—'=>'-'
    ];
    $text = strtr($text, $map);
    $text = preg_replace('/[^a-z0-9-_]/i', '', $text);
    $text = preg_replace('/-+/', '-', $text);
    return strtolower(trim($text, '-'));
}
```

## Elementor UX patterns (реализовано — 2026-07-03)

| № | Паттерн | Статус | Примечание |
|---|---------|--------|------------|
| 1 | Section → Column → Block (CSS Grid) | ✅ | |
| 2 | Inline editing (contenteditable) | ✅ | |
| 3 | Widget Panel (SortableJS, левая панель) | ✅ | |
| 4 | Right-click context menu | ✅ | |
| 5 | Navigator (дерево слоёв) | ✅ | Плавающая панель (≡ Nav) |
| 6 | Properties Panel (per-type форма) | ✅ | + Select Section для nested |
| 7 | 6-dot drag handle (всегда виден, 44px) | ✅ | Только за handle |
| 8 | Duplicate / Move Up / Move Down / Delete | ✅ | |
| 9 | Responsive Preview (desktop/tablet/mobile) | ✅ | |
| 10 | SEO-поля (title, description) | ✅ | |
| 11 | Поиск по блокам (фильтр виджетов) | ✅ | |
| 12 | Undo/Redo (Ctrl+Z / Ctrl+Shift+Z) | ✅ | |
| 13 | Автосохранение 30 сек (debounced) | ✅ | |
| 14 | Grid block (свободная сетка) | ✅ | |
| 15 | Transparent dev-mode auth gate | ✅ | |
| 16 | SortableJS: separate groups per level | ✅ | sections vs blocks |
| 17 | Cross-column block drag | ✅ | Через findBlockDeep |
| 18 | Floating Navigator toggle | ✅ | Кнопка ≡ Nav |

## Pitfalls (специфичные для этого подхода)

### 1. `findBlockById` должен быть рекурсивным

Без рекурсии блоки внутри секций не найдутся → properties panel показывает «Select a block to edit» даже при клике.

### 2. `reinitAll()` не должен вызывать `initCanvasEvents()`

Иначе каждый `renderPage()` → `reinitAll()` добавляет дублирующие обработчики.

### 3. `renderBlockContent()` vs `renderBlockElement()`

- `renderBlockElement()` — для top-level. Создаёт DOM-элемент
- `renderBlockContent()` — для блоков внутри секций. Возвращает HTML-строку с `class="ed-block"`, `data-block-id`, drag-handle

### 4. contentEditable нужно вешать после монтирования в DOM

```javascript
// В DOMContentLoaded — обязательно:
document.querySelectorAll('[data-editable]').forEach(el => {
  el.contentEditable = true;
});
```

### 5. SortableJS + widget drag — два разных механизма

- Widget panel: native HTML5 drag (dragstart/dragover/drop)
- Canvas: SortableJS (для reorder)
- Column: отдельные SortableJS-инстансы

### 6. Разные группы SortableJS для разных уровней

`sections` для page-level, `blocks` для column-level. Иначе блоки и секции таскаются вместе.

### 7. API save перезаписывает blocks целиком

Не мерджит — заменяет. Если протестировать API с пустым массивом блоков — страница очистится.

### 8. CSS-специфичность drag-handle

Если drag-handle не виден — проверить opacity, display, z-index, position:relative на родителе.

### 9. Кириллические slug

При создании страницы slug фильтруется regexp. Если пустой — транслитерация из title.

### 10. Sections have padding, handles at top:0

Handle в `top: 0; left: 0`. Секция может иметь `padding-top: 80px`. Handle в padding-зоне — это нормально.

### 11. Деплой через tar сбрасывает права

После `tar xzf` — обязательно:
```bash
docker exec builder chown -R www-data:www-data /var/www/html/
docker exec builder find /var/www/html -type f -exec chmod 644 {} \;
```

Лучше: деплой через `cat file | ssh "docker exec -i builder sh -c 'cat > /var/www/html/path'"` — права сохраняются.

## Dev workflow

1. Редактируешь файлы локально (write_file)
2. Деплоишь на сервер (ssh pipe или tar)
3. Проверяешь через браузер на порту 8094
4. Ошибки → `docker exec builder cat /var/log/apache2/error.log`
5. Тест API → `curl -s http://localhost:8094/api/pages?action=get&slug=index`

## Docker Deployment

```bash
docker run -d --name builder -p 8094:80 -v /opt/data/builder:/var/www/html php:8.2-apache
docker exec builder a2enmod rewrite
docker exec builder service apache2 restart
```

Потребление: ~41 MB RAM (php:8.2-apache).

## Что не реализовано (можно добавить позже)

- Загрузка изображений (только URL)
- Multi-select + bulk edit
- Duplicate через Ctrl+D
- Global Styles (дизайн-токены из Material 3)
- Экспорт в чистый HTML
- Finder (Ctrl+E поиск)
- Nested block drag within sections via column drop zones (сейчас только top-level секции)
