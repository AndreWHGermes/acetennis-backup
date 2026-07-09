# Builder @ port 8094 — v3 Architecture (July 2026)

**⚠️ ARCHITECTURE REWRITTEN July 8, 2026.** This is the new v3 architecture.
Old v2 files (lib/blocks/, js/editor/blocks/, editor/index.php) are DEPRECATED and removed.
See `references/v3-architecture.md` for full details.

## Quick reference

Docker container: `builder` on `91.132.57.16`
Mount: `/var/www/html/` in container ← `/opt/data/builder/` on host

URLs:
- Public: http://91.132.57.16:8094/
- Admin: http://91.132.57.16:8094/admin
- Editor: http://91.132.57.16:8094/editor?page={slug}
- API: http://91.132.57.16:8094/api/page/list

## Deploy command

```bash
cd /opt/data/builder && \
tar czf - src/ api/ api.php editor.html admin.html index.html index.php .htaccess assets/style.css projects/ | \
ssh -i /opt/data/home/.ssh/id_rsa -o StrictHostKeyChecking=no root@172.17.0.1 \
  'docker exec -i builder tar xzf - -C /var/www/html/ && docker exec builder chown -R www-data:www-data /var/www/html/ && docker exec builder apache2ctl restart 2>/dev/null && echo OK'
```

## Verification

```bash
# API работает
curl -s http://91.132.57.16:8094/api/page/list | python3 -m json.tool

# Создать тестовую страницу
curl -s -X POST http://91.132.57.16:8094/api/page/create \
  -H 'Content-Type: application/json' \
  -d '{"title":"Test"}' | python3 -m json.tool

# Вставить блок
curl -s -X POST http://91.132.57.16:8094/api/block/insert \
  -H 'Content-Type: application/json' \
  -d '{"slug":"test","type":"section"}' | python3 -m json.tool
```

## Container management

```bash
# Запустить если упал
docker start builder

# Проверить статус
docker ps --filter name=builder --format "{{.Names}} {{.Status}}"

# Перезапустить Apache
docker exec builder apache2ctl restart

# Смотреть ошибки PHP
docker exec builder tail -f /var/log/apache2/error.log
```

## Common pitfalls

| Issue | Fix |
|---|---|
| Container stopped after apache restart | `docker start builder` |
| API returns "Unknown action" | Check .htaccess `AllowOverride` in Apache config |
| `Typed property Node::$type must not be accessed before initialization` | Swap order in Node constructor: set `$this->type` BEFORE `$this->uuid` |
| Old files still appearing | Old v2 files may be in container. Clean: `docker exec builder rm -rf /var/www/html/lib /var/www/html/editor /var/www/html/js /var/www/html/admin /var/www/html/css` |
Editor URL: `http://91.132.57.16:8094/editor/?page=index`  
Public: `http://91.132.57.16:8094/`  
API: `http://91.132.57.16:8094/api/pages?action=list`  
Admin: `http://91.132.57.16:8094/admin`

## File Tree (post-modularization, July 2026)

```
builder/
├── MAP.md                  ← карта проекта (читать перед любой правкой)
├── config.php              ← константы, БД-конфиг
├── index.php               ← роутер (не трогать — Фёдор правил)
├── Dockerfile              ← alpine + php + apache
│
├── lib/
│   ├── helpers.php         ← CRUD, транслитерация, JSON-валидация
│   ├── render.php          ← render_block() диспетчер (switch по type)
│   └── blocks/             ← по файлу на тип блока
│       ├── heading.php
│       ├── text.php
│       ├── image.php
│       ├── button.php
│       ├── section.php
│       ├── divider.php
│       ├── spacer.php
│       ├── cards.php
│       ├── card.php        ← NEW (July 4)
│       ├── columns.php     ← NEW (July 4)
│       ├── grid.php
│       └── accordion.php
│
├── admin/index.php
├── editor/index.php        ← подключает 20+ JS-скриптов (все блоки + ядро)
│
├── api/pages.php
│
└── js/editor/
    ├── utils.js            ← createBlock(), filterWidgets(), escHtml(), дефолты
    ├── render.js           ← renderPage(), renderBlockElement() — диспетчер
    ├── init.js             ← DOMContentLoaded, CONTAINER_TYPES, LEAF_TYPES
    ├── sortable.js         ← drag & drop (SortableJS)
    ├── selection.js        ← выделение блоков, клик, data-атрибуты
    ├── properties.js       ← панель свойств (202 строки, switch по type)
    ├── history.js          ← undo/redo (Ctrl+Z)
    ├── navigator.js        ← дерево блоков (правая панель)
    └── blocks/             ← по файлу на тип блока
        ├── heading.js
        ├── text.js
        ├── image.js
        ├── button.js
        ├── section.js
        ├── divider.js
        ├── spacer.js
        ├── cards.js
        ├── card.js         ← NEW (July 4)
        ├── columns.js      ← NEW (July 4)
        ├── grid.js
        └── accordion.js
```

## Deploy Commands

### Full deploy (from local dev to Docker container)

```bash
cd /opt/data/builder && \
tar -cf - \
  lib/blocks/card.php lib/blocks/columns.php \
  lib/render.php \
  js/editor/blocks/card.js js/editor/blocks/columns.js \
  js/editor/render.js js/editor/init.js \
  editor/index.php | \
ssh -o StrictHostKeyChecking=no -o BatchMode=yes \
  -i ~/.ssh/id_rsa root@91.132.57.16 \
  "docker exec -i builder sh -c 'cd /var/www/html && tar -xvf - && chmod 644 <all-files> && echo OK'" 2>&1
```

**Pattern:** `tar -cf - <files>` → `ssh target` → `docker exec -i builder tar -xvf -`

### Incremental deploy (subset of files)

```bash
cd /opt/data/builder && \
tar -cf - js/editor/render.js js/editor/blocks/section.js | \
ssh -o StrictHostKeyChecking=no -o BatchMode=yes \
  -i ~/.ssh/id_rsa root@91.132.57.16 \
  "docker exec -i builder sh -c 'cd /var/www/html && tar -xvf - && chmod 644 js/editor/render.js js/editor/blocks/section.js && echo OK'" 2>&1
```

### Verification after deploy

```bash
# Public page renders without errors
curl -sL http://91.132.57.16:8094/ 2>&1 | grep -i 'error\|warning\|fatal\|Unknown' || echo "✓ Public page clean"

# Admin panel returns expected content
curl -sL http://91.132.57.16:8094/admin/ 2>&1 | grep -c 'AI Page Builder' && echo "✓ Admin OK" || echo "✗ Admin FAIL"

# API returns pages
curl -s http://91.132.57.16:8094/api/pages?action=list 2>&1 | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(f'✓ {len(d)} page(s): {[p[\"slug\"] for p in d]}')"

# Browser check — open editor and render
# 1. Navigate to http://91.132.57.16:8094/editor/?page=index
# 2. Check browser console for JS errors
# 3. Run: renderPage() → canvas should show blocks
```

## Key Implementations from Sessions

### 1. Module splitting (282 messages, Jul 3–4)

**Driver:** Фёдор: "разбить на файлы и модули на редактор новый на почту 8094"

**Done:**
- Split monolithic `editor.js` (~1200 lines) into 12 per-type files + 8 core files
- Created `MAP.md` — project map (read before any edit)
- Split `config.php` into modular includes
- Created `lib/blocks/` (PHP renderers) and `js/editor/blocks/` (JS renderers)
- Updated `editor/index.php` to include all new script tags
- Deployed and verified

**Pitfall:** Old `editor.js` (1200 lines) remained on server as backup. Don't edit it — it's unused. Always edit individual files in `js/editor/blocks/<type>.js`.

### 2. Cards → container refactoring (66 messages, Jul 4)

**Driver:** Фёдор: "мне сейчас не нравится, что карточки идут целым блоком, они отдельно карточкой"

**Done:**
- Refactored `cards` from monolithic `items[]` to container with `children[]` (child = `card` blocks)
- Created new `card` and `columns` blocks (both container types with `children[]`)
- Added both to `CONTAINER_TYPES` in `init.js`
- Updated `render.js`: added `card` and `columns` to dispatch
- Updated `properties.js`: removed inline card item editor, added structural controls only
- Updated `utils.js` `createBlock()`: minimal defaults (1 card or empty)
- Updated `lib/blocks/card.php`, `lib/blocks/columns.php`, `lib/render.php`
- Fixed section template rendering (drag-handle positioning)

**Migration from items[] to children[]:** See `references/block-architecture-conventions.md` for the conversion pattern.

### 3. Render section fix (same session, 282 msg)

**Problem:** `renderSectionBlock()` returned an HTML string, but `renderBlockElement()` used `appendChild()` which expects a DOM node. Error:
```
TypeError: Failed to execute 'appendChild' on 'Node': parameter 1 is not of type 'Node'
```

**Fix in `render.js`:**
```js
function renderBlockElement(block, idx) {
    if (block.type === 'section') {
        const el = document.createElement('div');
        el.innerHTML = renderSectionBlock(block, idx, true);
        const sectionEl = el.firstElementChild;
        if (sectionEl) {
            sectionEl.dataset.blockId = block.id;
            sectionEl.dataset.index = idx;
            sectionEl.dataset.containerId = block.id;
        }
        return sectionEl || el;
    }
    // ... other types return DOM elements directly
}
```

**Fix in `section.js`:**
- Moved `<section>` wrapper to be the outermost element
- Moved `<div class="drag-handle">` inside `<section>` (was outside, causing layout break)

## Session-Tested Pitfalls

| Pitfall | Resolution |
|---------|-----------|
| **appendChild on HTML string** | When `renderSectionBlock()` returns string but caller passes to `appendChild()` — wrap in `createElement('div')`, assign `innerHTML`, then grab `.firstElementChild` |
| **Section template order** | `<section>` must be outermost; drag-handle and container go inside. Wrong order breaks both preview and editor |
| **Duplicate `columns` in CONTAINER_TYPES** | After adding `columns` as new block, check `CONTAINER_TYPES` for duplicates — `'columns'` may appear twice after merge |
| **Old JSON data has `items[]` but new code expects `children[]`** | Always check for both formats in render: `const cards = block.children || block.settings.items?.map(...)` with runtime conversion |
| **Missing script include in editor/index.php** | Every new block file needs a `<script src="/js/editor/blocks/<type>.js">` tag. Easy to forget. |
| **Deploy without cache-busting query param** | Editor may serve stale JS from browser cache. Add `?nocache=1` or unique `?v=<timestamp>` to URL |
| **Editor loads empty canvas with no JS errors** | Usually means `createBlock()` defaults are broken (missing `settings` or `children` field) or `CONTAINER_TYPES` mismatch |
| **Docker exec `tar` fails silently** | Always check for `echo OK` at the end of the remote command. If missing, pipe or decompress failed |
