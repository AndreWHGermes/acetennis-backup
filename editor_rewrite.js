/**
 * AI Page Builder — Editor Engine v2
 * Arbitrary nesting: Section > Columns > Card/Columns > children
 */
let pageData = JSON.parse(JSON.stringify(PAGE_DATA));
let selectedEl = null;
let selectedType = null;
let selectedId = null;
let contextTarget = null;
let history = [];
let historyIndex = -1;
let deviceMode = 'desktop';
let saveTimeout = null;
let sortableInstances = [];

// Container types (have children[] or column[])
const CONTAINER_TYPES = ['card', 'columns'];
const LEAF_TYPES = ['heading', 'text', 'image', 'button', 'divider', 'spacer'];
// Section is special: has columns[] with blocks[] inside each column

document.addEventListener('DOMContentLoaded', () => {
    renderPage();
    initSortable();
    initWidgetDrag();
    initCanvasEvents();
    initKeyboard();
    initPropertiesPanel();
    updateNavigator();
    pushHistory();
});

/* ===== DATA HELPERS ===== */

/** Get the children array for a given container ID */
function getContainerData(containerId) {
    if (containerId === '__page__') return pageData.blocks;
    const block = findBlockById(containerId);
    if (!block) return null;
    if (block.type === 'section') {
        // Section: each column has blocks[]
        // For simplicity, return the first column's blocks or null
        if (block.columns && block.columns.length > 0) {
            return block.columns; // return columns array so we can add to first/last
        }
        return null;
    }
    if (block.children && Array.isArray(block.children)) return block.children;
    return null;
}

/** Get the blocks[] array for a specific column inside a section */
function getColumnBlocks(colId) {
    for (const block of pageData.blocks) {
        if (block.type === 'section' && block.columns) {
            for (const col of block.columns) {
                if (col.id === colId) return col.blocks || [];
            }
        }
    }
    return null;
}

/** Recursive find block by ID */
function findBlockById(id) {
    function search(list) {
        for (const b of list) {
            if (b.id === id) return b;
            if (b.type === 'section' && b.columns) {
                for (const col of b.columns) {
                    if (col.id === id) return col;
                    if (col.blocks) {
                        const found = search(col.blocks);
                        if (found) return found;
                    }
                }
            }
            if (b.children) {
                const found = search(b.children);
                if (found) return found;
            }
        }
        return null;
    }
    return search(pageData.blocks);
}

/** Recursive find with path info */
function findBlockDeep(id) {
    function search(list, path) {
        for (const b of list) {
            if (b.id === id) return { block: b, path, parentList: list };
            if (b.type === 'section' && b.columns) {
                for (const col of b.columns) {
                    if (col.id === id) return { block: col, path: [...path, b], parentList: b.columns };
                    if (col.blocks) {
                        const found = search(col.blocks, [...path, b, col]);
                        if (found) return found;
                    }
                }
            }
            if (b.children) {
                const found = search(b.children, [...path, b]);
                if (found) return found;
            }
        }
        return null;
    }
    return search(pageData.blocks, []);
}

/** Get the parent list for a block — the array that contains it */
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

/** Remove a block by ID from wherever it is */
function removeBlockById(id) {
    const list = getParentList(id);
    if (!list) return false;
    const idx = list.findIndex(b => b.id === id);
    if (idx === -1) return false;
    list.splice(idx, 1);
    return true;
}

/* ===== RENDER ===== */
function renderPage() {
    const page = document.getElementById('canvasPage');
    page.innerHTML = '';
    const blocks = pageData.blocks || [];

    blocks.forEach((block) => {
        const el = renderBlock(block);
        if (el) page.appendChild(el);
    });

    if (blocks.length === 0) {
        page.innerHTML = '<div class="empty-canvas" style="padding:80px 20px;text-align:center;color:#999">Drop blocks here to build your page</div>';
    }
    updateNavigator();
}

function renderBlock(block) {
    if (block.type === 'section') return renderSection(block);
    if (CONTAINER_TYPES.includes(block.type)) return renderContainerBlock(block);
    return renderLeafBlock(block);
}

/* ---- SECTION ---- */
function renderSection(section) {
    const el = document.createElement('section');
    el.className = 'ed-section';
    el.dataset.sectionId = section.id;

    const settings = section.settings || {};
    const style = [];
    if (settings.bgColor) style.push(`background-color:${settings.bgColor}`);
    if (settings.bgImage) style.push(`background-image:url(${settings.bgImage});background-size:cover`);
    const pt = settings.paddingTop || '40';
    const pb = settings.paddingBottom || '40';
    style.push(`padding-top:${pt}px`);
    style.push(`padding-bottom:${pb}px`);
    if (style.length) el.style.cssText = style.join(';');

    const handle = createDragHandle();
    el.appendChild(handle);

    const container = document.createElement('div');
    container.style.cssText = 'max-width:1200px;margin:0 auto;padding:0 20px';

    const cols = section.columns || [];
    const gridCols = cols.length > 0
        ? cols.map(c => `${c.width || 1}fr`).join(' ')
        : '1fr';

    const grid = document.createElement('div');
    grid.className = 'section-grid';
    grid.style.cssText = `display:grid;grid-template-columns:${gridCols};gap:24px`;

    cols.forEach((col) => {
        const colEl = document.createElement('div');
        colEl.className = 'ed-column';
        colEl.dataset.colId = col.id;

        const colBlocks = col.blocks || [];
        colBlocks.forEach(b => {
            const child = renderBlock(b);
            if (child) colEl.appendChild(child);
        });

        grid.appendChild(colEl);
    });

    container.appendChild(grid);
    el.appendChild(container);
    return el;
}

/* ---- CONTAINER BLOCKS (card, columns) ---- */
function renderContainerBlock(block) {
    const el = document.createElement('div');
    el.className = `ed-block container-block ${block.type}-block`;
    el.dataset.blockId = block.id;
    el.dataset.type = block.type;

    const handle = createDragHandle();
    el.appendChild(handle);

    const children = block.children || [];

    if (block.type === 'columns') {
        const count = parseInt(block.settings?.count) || 2;
        const gap = block.settings?.gap || '24';
        el.style.cssText = `margin:4px 0;padding:8px 12px;border:2px solid transparent;border-radius:8px;position:relative;`;

        const label = document.createElement('div');
        label.className = 'container-label';
        label.textContent = `Columns (${count})`;
        el.appendChild(label);

        const inner = document.createElement('div');
        inner.className = 'columns-inner sortable-container';
        inner.dataset.containerId = block.id;
        inner.style.cssText = `display:grid;grid-template-columns:repeat(${count},1fr);gap:${gap}px;min-height:60px;padding:8px 0;`;

        children.forEach(child => {
            const cell = document.createElement('div');
            cell.className = 'column-cell';
            const childEl = renderBlock(child);
            if (childEl) cell.appendChild(childEl);
            inner.appendChild(cell);
        });

        // Empty state
        if (children.length === 0) {
            const placeholder = document.createElement('div');
            placeholder.className = 'drop-placeholder';
            placeholder.textContent = 'Drop blocks here';
            inner.appendChild(placeholder);
        }

        el.appendChild(inner);
    } else if (block.type === 'card') {
        const bg = block.settings?.bgColor || '';
        const pd = block.settings?.padding || '20';
        el.style.cssText = `margin:4px 0;padding:0;border:2px solid transparent;border-radius:12px;position:relative;${bg ? 'background-color:'+bg+';' : ''}`;

        const label = document.createElement('div');
        label.className = 'container-label';
        label.textContent = 'Card';
        el.appendChild(label);

        const body = document.createElement('div');
        body.className = 'card-body sortable-container';
        body.dataset.containerId = block.id;
        body.style.cssText = `padding:${pd}px;min-height:60px;border-radius:0 0 12px 12px;`;

        children.forEach(child => {
            const childEl = renderBlock(child);
            if (childEl) body.appendChild(childEl);
        });

        if (children.length === 0) {
            const placeholder = document.createElement('div');
            placeholder.className = 'drop-placeholder';
            placeholder.textContent = 'Drop blocks here';
            body.appendChild(placeholder);
        }

        el.appendChild(body);
    }

    return el;
}

/* ---- LEAF BLOCKS ---- */
function renderLeafBlock(block) {
    const type = block.type;
    const settings = block.settings || {};
    const content = block.content || '';

    const el = document.createElement('div');
    el.className = 'ed-block';
    el.dataset.blockId = block.id;
    el.dataset.type = type;

    const handle = createDragHandle();
    el.appendChild(handle);

    const inner = document.createElement('div');
    inner.className = 'block-inner';

    switch (type) {
        case 'heading': {
            const level = settings.level || 'h2';
            const align = settings.align || 'left';
            const color = settings.color || '';
            const size = settings.size || '';
            const s = `text-align:${align};${color ? 'color:'+color+';' : ''}${size ? 'font-size:'+size+';' : ''}`;
            const h = document.createElement(level);
            h.style.cssText = s;
            h.contentEditable = true;
            h.dataset.editable = '1';
            h.innerHTML = escHtml(content);
            h.addEventListener('blur', () => { block.content = h.innerHTML; markDirty(); });
            inner.appendChild(h);
            break;
        }
        case 'text': {
            const align = settings.align || 'left';
            const div = document.createElement('div');
            div.style.textAlign = align;
            div.contentEditable = true;
            div.dataset.editable = '1';
            div.innerHTML = content || '<p>Click to edit this text.</p>';
            div.addEventListener('blur', () => { block.content = div.innerHTML; markDirty(); });
            inner.appendChild(div);
            break;
        }
        case 'image': {
            const src = settings.src || '';
            const alt = settings.alt || '';
            const w = settings.width || '100%';
            const cap = settings.caption || '';
            const figure = document.createElement('figure');
            figure.style.textAlign = 'center';
            if (src) {
                const img = document.createElement('img');
                img.src = src;
                img.alt = alt;
                img.style.cssText = `max-width:${w};height:auto;border-radius:8px`;
                figure.appendChild(img);
            } else {
                const placeholder = document.createElement('div');
                placeholder.style.cssText = 'background:#f0f0f0;border-radius:8px;padding:40px;color:#999;text-align:center';
                placeholder.textContent = 'Click to set image';
                figure.appendChild(placeholder);
            }
            if (cap) {
                const figcap = document.createElement('figcaption');
                figcap.style.cssText = 'margin-top:8px;color:#666';
                figcap.textContent = cap;
                figure.appendChild(figcap);
            }
            inner.appendChild(figure);
            break;
        }
        case 'button': {
            const text = settings.text || 'Button';
            const url = settings.url || '#';
            const styleType = settings.style || 'solid';
            const align = settings.align || 'center';
            const div = document.createElement('div');
            div.style.textAlign = align;
            const a = document.createElement('a');
            a.href = url;
            a.className = styleType === 'outline' ? 'btn-outline' : 'btn-solid';
            a.textContent = text;
            div.appendChild(a);
            inner.appendChild(div);
            break;
        }
        case 'divider': {
            const dstyle = settings.style || 'solid';
            const color = settings.color || '#ccc';
            const width = settings.width || '100';
            const hr = document.createElement('hr');
            hr.style.cssText = `border:none;border-top:2px ${dstyle} ${color};width:${width}%;margin:20px auto`;
            inner.appendChild(hr);
            break;
        }
        case 'spacer': {
            const h = settings.height || '40';
            const spacer = document.createElement('div');
            spacer.style.cssText = `height:${h}px;pointer-events:none`;
            inner.appendChild(spacer);
            break;
        }
        default: {
            inner.innerHTML = `<div>Unknown: ${type}</div>`;
        }
    }

    el.appendChild(inner);
    return el;
}

function createDragHandle() {
    const handle = document.createElement('div');
    handle.className = 'drag-handle';
    for (let i = 0; i < 6; i++) {
        const dot = document.createElement('span');
        handle.appendChild(dot);
    }
    return handle;
}

function escHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

/* ===== FIND SORTABLE CONTAINERS ===== */

/** Get all elements that should be Sortable containers */
function getSortableElements() {
    const els = [];

    // Page level
    const page = document.getElementById('canvasPage');
    els.push({ el: page, id: '__page__' });

    // Section columns
    document.querySelectorAll('.ed-column').forEach(col => {
        els.push({ el: col, id: col.dataset.colId });
    });

    // Container blocks (card, columns) inner areas
    document.querySelectorAll('.sortable-container').forEach(inner => {
        els.push({ el: inner, id: inner.dataset.containerId });
    });

    return els;
}

/** Get the Sortable options for a given container element */
function getSortableOptions(el, containerId) {
    // Determine if this is a column (already has column structure) or a container
    const isColumn = el.classList.contains('ed-column');

    return {
        group: {
            name: 'builder',
            pull: true,
            put: true
        },
        animation: 200,
        ghostClass: 'sortable-ghost',
        dragClass: 'sortable-drag',
        handle: '.drag-handle',
        filter: '.empty-canvas, .drop-placeholder',
        forceFallback: true,
        fallbackTolerance: 5,

        onEnd: (evt) => {
            if (evt.from === evt.to) {
                // Reorder within same container
                const targetContainer = evt.to.dataset.containerId || evt.to.id;
                let data;
                if (isColumn) {
                    data = getColumnBlocks(containerId);
                } else {
                    data = getContainerData(targetContainer);
                }
                if (!data || !Array.isArray(data)) return;

                const blockId = evt.item.dataset.blockId;
                const idx = data.findIndex(b => b.id === blockId);
                if (idx !== -1) {
                    const [moved] = data.splice(evt.oldIndex, 1);
                    if (moved) data.splice(evt.newIndex, 0, moved);
                    markDirty();
                    updateNavigator();
                    pushHistory();
                }
            }
        },

        onAdd: (evt) => {
            const targetContainer = evt.to.dataset.containerId || (evt.to.id === 'canvasPage' ? '__page__' : null);
            if (!targetContainer) return;

            const newIndex = evt.newIndex;
            const blockId = evt.item.dataset.blockId;
            const widgetType = evt.item.dataset.blockType;

            if (widgetType) {
                // Widget drop — create new block
                const newBlock = createBlock(widgetType);
                let data;
                if (isColumn) {
                    data = getColumnBlocks(containerId);
                    if (!data) data = [];
                    data.splice(newIndex, 0, newBlock);
                } else if (targetContainer === '__page__') {
                    pageData.blocks.splice(newIndex, 0, newBlock);
                } else {
                    data = getContainerData(targetContainer);
                    if (data && Array.isArray(data)) {
                        data.splice(newIndex, 0, newBlock);
                    }
                }
                evt.item.remove();
                renderPage();
                reinitAll();
                selectBlock(newBlock.id);
                markDirty();
                pushHistory();
                return;
            }

            if (blockId) {
                // Block moved from another container
                const targetData = isColumn ? getColumnBlocks(containerId) : getContainerData(targetContainer);
                if (!targetData || !Array.isArray(targetData)) {
                    evt.item.remove();
                    renderPage();
                    reinitAll();
                    return;
                }

                // Remove from old location
                removeBlockById(blockId);

                // Add to new location
                const blockData = findBlockById(blockId);
                if (blockData) {
                    targetData.splice(newIndex, 0, blockData);
                }

                evt.item.remove();
                renderPage();
                reinitAll();
                markDirty();
                pushHistory();
            }
        },

        onStart: () => {
            document.getElementById('dropIndicator')?.classList.add('active');
        },

        onEnd: () => {
            document.getElementById('dropIndicator')?.classList.remove('active');
        }
    };
}

/* ===== WIDGET DRAG ===== */
function initWidgetDrag() {
    document.querySelectorAll('.widget-item').forEach(item => {
        item.setAttribute('draggable', 'true');
        item.addEventListener('dragstart', (e) => {
            e.dataTransfer.setData('text/plain', item.dataset.type);
            e.dataTransfer.effectAllowed = 'copy';
            item.classList.add('dragging');
        });
        item.addEventListener('dragend', () => {
            item.classList.remove('dragging');
        });
    });
}

/* ===== SORTABLE ===== */
function initSortable() {
    // Destroy old instances
    sortableInstances.forEach(s => {
        try { s.destroy(); } catch(e) {}
    });
    sortableInstances = [];

    // Create Sortable on all containers
    const containers = getSortableElements();
    containers.forEach(({ el, id }) => {
        if (!el) return;
        // Don't create sortable on page if it's empty (no children)
        const opts = getSortableOptions(el, id);
        const s = Sortable.create(el, opts);
        sortableInstances.push(s);
    });
}

/* ===== CANVAS EVENTS ===== */
function initCanvasEvents() {
    const canvas = document.getElementById('editorCanvas');

    // Allow drops on canvas (widget drops on empty page)
    canvas.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.dataTransfer.dropEffect = 'copy';
        const indicator = document.getElementById('dropIndicator');
        if (indicator) {
            const rect = canvas.getBoundingClientRect();
            const y = e.clientY - rect.top + canvas.scrollTop;
            indicator.style.top = y + 'px';
            indicator.classList.add('active');
        }
    });

    canvas.addEventListener('dragleave', (e) => {
        if (!canvas.contains(e.relatedTarget)) {
            document.getElementById('dropIndicator')?.classList.remove('active');
        }
    });

    canvas.addEventListener('drop', (e) => {
        e.preventDefault();
        document.getElementById('dropIndicator')?.classList.remove('active');
        const type = e.dataTransfer.getData('text/plain');
        if (!type) return;

        // Check if we dropped on a specific container
        const target = document.elementFromPoint(e.clientX, e.clientY);
        if (target) {
            const sortableContainer = target.closest('.sortable-container, .ed-column');
            if (sortableContainer) {
                // The Sortable 'onAdd' will handle this
                return;
            }
        }

        // Drop on empty page area
        const newBlock = createBlock(type);
        pageData.blocks.push(newBlock);
        renderPage();
        reinitAll();
        selectBlock(newBlock.id);
        markDirty();
        pushHistory();
    });

    // Click to select
    canvas.addEventListener('click', (e) => {
        const blockEl = e.target.closest('.ed-block');
        const sectionEl = e.target.closest('.ed-section');
        const colEl = e.target.closest('.ed-column');

        if (blockEl && blockEl.dataset.blockId) {
            selectBlock(blockEl.dataset.blockId);
            e.stopPropagation();
        } else if (colEl && colEl.dataset.colId) {
            selectColumn(colEl.dataset.colId);
            e.stopPropagation();
        } else if (sectionEl && sectionEl.dataset.sectionId) {
            selectSection(sectionEl.dataset.sectionId);
            e.stopPropagation();
        } else {
            deselectAll();
        }
    });

    // Right click
    canvas.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        const blockEl = e.target.closest('.ed-block');
        const sectionEl = e.target.closest('.ed-section');

        if (blockEl && blockEl.dataset.blockId) {
            contextTarget = { type: 'block', id: blockEl.dataset.blockId };
            selectBlock(blockEl.dataset.blockId);
        } else if (sectionEl && sectionEl.dataset.sectionId) {
            contextTarget = { type: 'section', id: sectionEl.dataset.sectionId };
            selectSection(sectionEl.dataset.sectionId);
        } else {
            contextTarget = null;
        }
        showContextMenu(e.clientX, e.clientY);
    });

    document.addEventListener('click', () => {
        document.getElementById('contextMenu')?.classList.remove('show');
    });
}

/* ===== SELECTION ===== */
function selectBlock(id) {
    deselectAll();
    selectedType = 'block';
    selectedId = id;
    selectedEl = document.querySelector(`[data-block-id="${id}"]`);
    if (selectedEl) {
        selectedEl.classList.add('selected');
        selectedEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    showBlockProperties(id);
    updateNavigator();
}

function selectSection(id) {
    deselectAll();
    selectedType = 'section';
    selectedId = id;
    selectedEl = document.querySelector(`[data-section-id="${id}"]`);
    if (selectedEl) {
        selectedEl.classList.add('selected');
        selectedEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    showSectionProperties(id);
    updateNavigator();
}

function selectColumn(id) {
    deselectAll();
    selectedType = 'column';
    selectedId = id;
    selectedEl = document.querySelector(`[data-col-id="${id}"]`);
    if (selectedEl) {
        selectedEl.classList.add('selected');
    }
    showColumnProperties(id);
    updateNavigator();
}

function deselectAll() {
    document.querySelectorAll('.ed-block.selected, .ed-section.selected, .ed-column.selected').forEach(el => {
        el.classList.remove('selected');
    });
    selectedType = null;
    selectedId = null;
    selectedEl = null;
    document.getElementById('propsForm').innerHTML = '<div class="props-empty">Select a block to edit</div>';
    updateNavigator();
}

/* ===== CONTEXT MENU ===== */
function showContextMenu(x, y) {
    const menu = document.getElementById('contextMenu');
    menu.style.left = x + 'px';
    menu.style.top = y + 'px';
    menu.classList.add('show');
    const rect = menu.getBoundingClientRect();
    if (rect.right > window.innerWidth) menu.style.left = (window.innerWidth - rect.width - 10) + 'px';
    if (rect.bottom > window.innerHeight) menu.style.top = (window.innerHeight - rect.height - 10) + 'px';
}

function duplicateBlock() {
    if (!contextTarget) return;
    const list = getParentList(contextTarget.id);
    if (!list) return;
    const idx = list.findIndex(b => b.id === contextTarget.id);
    if (idx === -1) return;
    const clone = JSON.parse(JSON.stringify(list[idx]));
    clone.id = clone.type + '_' + Date.now() + '_' + Math.random().toString(36).slice(2, 4);
    list.splice(idx + 1, 0, clone);
    renderPage();
    reinitAll();
    selectBlock(clone.id);
    markDirty();
    pushHistory();
    document.getElementById('contextMenu').classList.remove('show');
}

function deleteBlock() {
    if (!contextTarget) return;
    if (confirm('Delete this block?')) {
        removeBlockById(contextTarget.id);
        renderPage();
        reinitAll();
        deselectAll();
        markDirty();
        pushHistory();
    }
    document.getElementById('contextMenu').classList.remove('show');
}

function moveBlockUp() {
    if (!contextTarget) return;
    const list = getParentList(contextTarget.id);
    if (!list) return;
    const idx = list.findIndex(b => b.id === contextTarget.id);
    if (idx <= 0) return;
    [list[idx - 1], list[idx]] = [list[idx], list[idx - 1]];
    renderPage();
    reinitAll();
    selectBlock(contextTarget.id);
    markDirty();
    pushHistory();
    document.getElementById('contextMenu').classList.remove('show');
}

function moveBlockDown() {
    if (!contextTarget) return;
    const list = getParentList(contextTarget.id);
    if (!list) return;
    const idx = list.findIndex(b => b.id === contextTarget.id);
    if (idx === -1 || idx >= list.length - 1) return;
    [list[idx], list[idx + 1]] = [list[idx + 1], list[idx]];
    renderPage();
    reinitAll();
    selectBlock(contextTarget.id);
    markDirty();
    pushHistory();
    document.getElementById('contextMenu').classList.remove('show');
}

/* ===== PROPERTIES PANEL ===== */
function initPropertiesPanel() {
    document.querySelectorAll('.panel-tabs .tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.panel-tabs .tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById('tab' + tab.dataset.tab.charAt(0).toUpperCase() + tab.dataset.tab.slice(1)).classList.add('active');
        });
    });
}

function showBlockProperties(id) {
    const block = findBlockById(id);
    if (!block) return;
    const def = BLOCKS_DEFS[block.type];
    if (!def) return;

    const form = document.getElementById('propsForm');
    let html = `<h3 style="color:#fff;font-size:0.95rem;font-weight:600;margin-bottom:8px">${def.label} Settings</h3>`;

    switch (block.type) {
        case 'heading':
            html += fieldSelect('Level', 'level', ['h1','h2','h3','h4','h5','h6'], block.settings.level || 'h2');
            html += fieldText('Content', 'content', block.content);
            html += fieldSelect('Align', 'align', ['left','center','right'], block.settings.align || 'left');
            html += fieldColor('Color', 'color', block.settings.color);
            html += fieldText('Font Size', 'size', block.settings.size, 'e.g. 2rem');
            break;
        case 'text':
            html += fieldTextarea('Content', 'content', block.content);
            html += fieldSelect('Align', 'align', ['left','center','right'], block.settings.align || 'left');
            break;
        case 'image':
            html += fieldText('Image URL', 'src', block.settings.src);
            html += fieldText('Alt Text', 'alt', block.settings.alt);
            html += fieldText('Width', 'width', block.settings.width, 'e.g. 100% or 500px');
            html += fieldText('Caption', 'caption', block.settings.caption);
            break;
        case 'button':
            html += fieldText('Button Text', 'text', block.settings.text);
            html += fieldText('URL', 'url', block.settings.url);
            html += fieldSelect('Style', 'style', ['solid', 'outline'], block.settings.style || 'solid');
            html += fieldSelect('Align', 'align', ['left','center','right'], block.settings.align || 'center');
            break;
        case 'divider':
            html += fieldSelect('Style', 'style', ['solid', 'dashed', 'dotted'], block.settings.style || 'solid');
            html += fieldColor('Color', 'color', block.settings.color);
            html += fieldText('Width %', 'width', block.settings.width);
            break;
        case 'spacer':
            html += fieldText('Height (px)', 'height', block.settings.height);
            break;
        case 'card':
            html += fieldColor('Background Color', 'bgColor', block.settings.bgColor);
            html += fieldText('Padding (px)', 'padding', block.settings.padding || '20');
            html += `<div style="margin-top:12px;padding:10px;background:rgba(255,255,255,0.05);border-radius:6px;color:var(--text-secondary);font-size:0.85rem">
                This block has <strong>${(block.children||[]).length}</strong> child element(s). Drag blocks inside the card to add more.
            </div>`;
            break;
        case 'columns':
            html += fieldSelect('Columns', 'count', ['1','2','3','4','5','6'], String(block.settings.count || '2'));
            html += fieldText('Gap (px)', 'gap', block.settings.gap || '24');
            html += `<div style="margin-top:12px;padding:10px;background:rgba(255,255,255,0.05);border-radius:6px;color:var(--text-secondary);font-size:0.85rem">
                This block has <strong>${(block.children||[]).length}</strong> child element(s). Each child is one column.
            </div>`;
            break;
        case 'grid':
            html += fieldText('Columns', 'columns', String(block.settings.columns || '3'));
            html += fieldText('Gap (px)', 'gap', block.settings.gap || '24');
            html += `<div style="margin-top:16px"><strong style="color:#fff;font-size:0.85rem">Grid Items</strong></div>`;
            (block.settings.items || []).forEach((item, i) => {
                html += `<div style="background:rgba(255,255,255,0.05);border-radius:6px;padding:10px;margin-top:8px">
                    <div style="color:var(--text-secondary);font-size:0.75rem;margin-bottom:4px">Item ${i+1}</div>
                    ${fieldTextarea('Content', `items[${i}].content`, item.content)}
                    ${fieldColor('Background', `items[${i}].bg`, item.bg || '#f8f9fa')}
                </div>`;
            });
            break;
        case 'accordion':
            html += `<div style="margin-top:8px"><strong style="color:#fff;font-size:0.85rem">Accordion Items</strong></div>`;
            (block.settings.items || []).forEach((item, i) => {
                html += `<div style="background:rgba(255,255,255,0.05);border-radius:6px;padding:10px;margin-top:8px">
                    <div style="color:var(--text-secondary);font-size:0.75rem;margin-bottom:4px">Item ${i+1}</div>
                    ${fieldText('Title', `acc_items[${i}].title`, item.title)}
                    ${fieldTextarea('Content', `acc_items[${i}].content`, item.content)}
                </div>`;
            });
            break;
    }

    html += `<button onclick="deleteSelectedBlock()" style="margin-top:20px;padding:8px 16px;background:var(--danger);color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:0.85rem;width:100%">🗑 Delete Block</button>`;
    form.innerHTML = html;

    form.querySelectorAll('input, select, textarea').forEach(el => {
        el.addEventListener('change', () => onPropChange(id, el));
        if (el.tagName === 'INPUT' && el.type === 'text') {
            el.addEventListener('input', () => onPropChange(id, el));
        }
        if (el.tagName === 'TEXTAREA') {
            el.addEventListener('input', () => onPropChange(id, el));
        }
    });
}

function fieldText(label, key, value, placeholder) {
    return `<label>${label}</label><input type="text" name="${key}" value="${escHtml(value || '')}" placeholder="${placeholder || ''}">`;
}
function fieldTextarea(label, key, value) {
    return `<label>${label}</label><textarea name="${key}" rows="3">${escHtml(value || '')}</textarea>`;
}
function fieldSelect(label, key, options, current) {
    let html = `<label>${label}</label><select name="${key}">`;
    options.forEach(opt => {
        html += `<option value="${opt}"${opt === current ? ' selected' : ''}>${opt}</option>`;
    });
    return html + '</select>';
}
function fieldColor(label, key, value) {
    return `<label>${label}</label><input type="color" name="${key}" value="${value || '#000000'}">`;
}

function showSectionProperties(id) {
    const block = findBlockById(id);
    if (!block) return;
    const form = document.getElementById('propsForm');
    const settings = block.settings || {};

    let html = `<h3 style="color:#fff;font-size:0.95rem;font-weight:600;margin-bottom:8px">Section Settings</h3>`;
    html += fieldColor('Background Color', 'bgColor', settings.bgColor);
    html += fieldText('Background Image URL', 'bgImage', settings.bgImage);
    html += fieldText('Padding Top (px)', 'paddingTop', settings.paddingTop);
    html += fieldText('Padding Bottom (px)', 'paddingBottom', settings.paddingBottom);
    html += `<label>Columns</label><div style="display:flex;gap:4px;flex-wrap:wrap">`;
    (block.columns || []).forEach((col, i) => {
        html += `<button onclick="changeColumnWidth('${id}', ${i}, -1)" style="padding:4px 8px;background:var(--bg-primary);color:#fff;border:1px solid var(--border);border-radius:4px;cursor:pointer">−</button>`;
        html += `<span style="padding:4px 8px;color:#fff;font-size:0.85rem;min-width:30px;text-align:center">${col.width || 1}</span>`;
        html += `<button onclick="changeColumnWidth('${id}', ${i}, 1)" style="padding:4px 8px;background:var(--bg-primary);color:#fff;border:1px solid var(--border);border-radius:4px;cursor:pointer">+</button>`;
    });
    html += `</div>`;
    html += `<button onclick="addColumn('${id}')" style="margin-top:8px;padding:6px 12px;background:var(--bg-surface);color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:0.8rem">+ Add Column</button>`;
    html += `<button onclick="deleteSelectedBlock()" style="margin-top:12px;display:block;width:100%;padding:8px 16px;background:var(--danger);color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:0.85rem">🗑 Delete Section</button>`;
    form.innerHTML = html;
    form.querySelectorAll('input, select').forEach(el => {
        el.addEventListener('change', () => onPropChange(id, el));
        if (el.tagName === 'INPUT' && el.type === 'text') {
            el.addEventListener('input', () => onPropChange(id, el));
        }
    });
}

function showColumnProperties(id) {
    const form = document.getElementById('propsForm');
    form.innerHTML = `<h3 style="color:#fff;font-size:0.95rem;font-weight:600;margin-bottom:8px">Column</h3>
        <div style="color:var(--text-secondary);font-size:0.85rem">Edit column settings in the section properties.</div>`;
}

function onPropChange(blockId, el) {
    const block = findBlockById(blockId);
    if (!block) return;
    const name = el.name;
    const value = el.value;

    if (name.includes('[')) {
        const parts = name.split(/[\[\].]+/).filter(Boolean);
        let obj = block.settings;
        for (let i = 0; i < parts.length - 1; i++) {
            obj = obj[parts[i]];
            if (!obj) return;
        }
        obj[parts[parts.length - 1]] = value;
    } else if (name === 'content') {
        block.content = value;
    } else {
        block.settings[name] = value;
    }

    renderPage();
    reinitAll();
    selectBlock(blockId);
    markDirty();
}

function changeColumnWidth(sectionId, colIndex, delta) {
    const block = findBlockById(sectionId);
    if (!block || !block.columns) return;
    const col = block.columns[colIndex];
    if (!col) return;
    const newWidth = Math.max(1, Math.min(12, (col.width || 1) + delta));
    col.width = newWidth;
    renderPage();
    reinitAll();
    selectSection(sectionId);
    markDirty();
    pushHistory();
}

function addColumn(sectionId) {
    const block = findBlockById(sectionId);
    if (!block || !block.columns) return;
    block.columns.push({
        id: 'c_' + Date.now(),
        width: 1,
        blocks: [{ type: 'text', id: 't_' + Date.now(), content: '<p>New column</p>', settings: { align: 'left' } }]
    });
    renderPage();
    reinitAll();
    selectSection(sectionId);
    markDirty();
    pushHistory();
}

function deleteSelectedBlock() {
    if (!selectedId || !selectedType) return;
    if (selectedType === 'block' || selectedType === 'section') {
        removeBlockById(selectedId);
        renderPage();
        reinitAll();
        deselectAll();
        markDirty();
        pushHistory();
    }
}

/* ===== CREATE BLOCK ===== */
function createBlock(type) {
    const id = type + '_' + Date.now() + '_' + Math.random().toString(36).slice(2, 6);
    const block = { type, id, content: '', settings: {} };

    switch (type) {
        case 'heading':
            block.content = 'New Heading';
            block.settings = { level: 'h2', align: 'left', color: '', size: '' };
            break;
        case 'text':
            block.content = '<p>Click to edit this text.</p>';
            block.settings = { align: 'left' };
            break;
        case 'image':
            block.settings = { src: '', alt: '', width: '100%', caption: '' };
            break;
        case 'button':
            block.settings = { text: 'Button', url: '#', style: 'solid', align: 'center' };
            break;
        case 'divider':
            block.settings = { style: 'solid', color: '#ccc', width: '100' };
            break;
        case 'spacer':
            block.settings = { height: '40' };
            break;
        case 'section':
            block.settings = { bgColor: '', bgImage: '', paddingTop: '40', paddingBottom: '40' };
            block.columns = [
                { id: 'c_' + Date.now() + '_1', width: 6, blocks: [{ type: 'heading', id: 'h_' + Date.now(), content: 'Column 1', settings: { level: 'h3', align: 'left' } }] },
                { id: 'c_' + Date.now() + '_2', width: 6, blocks: [{ type: 'text', id: 't_' + Date.now(), content: '<p>Column 2 content</p>', settings: { align: 'left' } }] }
            ];
            break;
        case 'card':
            block.settings = { bgColor: '', padding: '20' };
            block.children = [];
            break;
        case 'columns':
            block.settings = { count: '2', gap: '24' };
            block.children = [
                { type: 'heading', id: 'h_' + Date.now() + '_a', content: 'Column 1', settings: { level: 'h3', align: 'left' } },
                { type: 'text', id: 't_' + Date.now() + '_b', content: '<p>Column 2 content</p>', settings: { align: 'left' } }
            ];
            break;
        case 'grid':
            block.settings = { columns: '3', gap: '24', items: [
                { content: '<h4>Item 1</h4><p>Content</p>', bg: '#f8f9fa' },
                { content: '<h4>Item 2</h4><p>Content</p>', bg: '#f8f9fa' },
                { content: '<h4>Item 3</h4><p>Content</p>', bg: '#f8f9fa' }
            ] };
            break;
        case 'accordion':
            block.settings = { items: [
                { title: 'Item 1', content: 'Content for item 1' },
                { title: 'Item 2', content: 'Content for item 2' }
            ] };
            break;
    }
    return block;
}

/* ===== NAVIGATOR ===== */
function updateNavigator() {
    const tree = document.getElementById('navigatorTree');
    const floatingBody = document.getElementById('floatingNavBody');
    const html = buildNavTree(pageData.blocks, 0);
    const content = html || '<div style="color:var(--text-secondary);font-size:0.8rem;padding:8px">No blocks</div>';
    tree.innerHTML = content;
    if (floatingBody) floatingBody.innerHTML = content;
}

function buildNavTree(blocks, depth) {
    let html = '';
    const indent = depth > 0 ? ` style="padding-left:${depth * 16}px"` : '';
    blocks.forEach(b => {
        const isSelected = b.id === selectedId;
        const icon = BLOCKS_DEFS[b.type]?.icon || '•';
        html += `<div class="nav-item${isSelected ? ' active' : ''}" ${indent} onclick="selectBlock('${b.id}')" title="${b.id}">
            <span class="nav-icon">${icon}</span>
            <span class="nav-label">${BLOCKS_DEFS[b.type]?.label || b.type}</span>
        </div>`;

        if (b.type === 'section' && b.columns) {
            b.columns.forEach(col => {
                const colSel = col.id === selectedId;
                html += `<div class="nav-item${colSel ? ' active' : ''}" style="padding-left:${(depth+1)*16}px" onclick="selectColumn('${col.id}')">
                    <span class="nav-icon">⊞</span>
                    <span class="nav-label">Column (${col.width || 1}fr)</span>
                </div>`;
                if (col.blocks) {
                    html += buildNavTree(col.blocks, depth + 2);
                }
            });
        }
        if (b.children) {
            html += buildNavTree(b.children, depth + 1);
        }
    });
    return html;
}

/* ===== RESPONSIVE ===== */
function toggleResponsive(device) {
    deviceMode = device;
    document.querySelectorAll('.topbar-center .tb-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.device === device);
    });
    const frame = document.getElementById('canvasFrame');
    frame.classList.remove('desktop', 'tablet', 'mobile');
    frame.classList.add(device);
}

/* ===== SAVE ===== */
function savePage() {
    pageData.seo = {
        title: document.getElementById('seoTitle')?.value || '',
        description: document.getElementById('seoDesc')?.value || ''
    };
    const btn = document.querySelector('.btn-save');
    btn.textContent = '⏳ Saving...';
    btn.disabled = true;

    fetch(API_SAVE, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            title: pageData.title,
            blocks: pageData.blocks,
            seo: pageData.seo
        })
    })
    .then(r => r.json())
    .then(data => {
        btn.textContent = '✅ Saved';
        setTimeout(() => { btn.textContent = '💾 Save'; btn.disabled = false; }, 2000);
        showToast('Page saved!');
    })
    .catch(err => {
        btn.textContent = '❌ Error';
        setTimeout(() => { btn.textContent = '💾 Save'; btn.disabled = false; }, 3000);
    });
}

function markDirty() {
    if (saveTimeout) clearTimeout(saveTimeout);
    saveTimeout = setTimeout(savePage, 30000);
    document.querySelector('.btn-save').textContent = '💾 Save';
}

function showToast(msg) {
    let toast = document.querySelector('.save-toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.className = 'save-toast';
        document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.remove('hidden');
    setTimeout(() => toast.classList.add('hidden'), 3000);
}

/* ===== UNDO / REDO ===== */
function pushHistory() {
    historyIndex++;
    history = history.slice(0, historyIndex);
    history.push(JSON.parse(JSON.stringify(pageData.blocks)));
    if (history.length > 50) history.shift();
}

function undo() {
    if (historyIndex > 0) {
        historyIndex--;
        pageData.blocks = JSON.parse(JSON.stringify(history[historyIndex]));
        renderPage();
        reinitAll();
        deselectAll();
        updateNavigator();
    }
}

function redo() {
    if (historyIndex < history.length - 1) {
        historyIndex++;
        pageData.blocks = JSON.parse(JSON.stringify(history[historyIndex]));
        renderPage();
        reinitAll();
        deselectAll();
        updateNavigator();
    }
}

/* ===== KEYBOARD ===== */
function initKeyboard() {
    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'z' && !e.shiftKey) {
            e.preventDefault(); undo();
        }
        if (e.ctrlKey && e.key === 'z' && e.shiftKey) {
            e.preventDefault(); redo();
        }
        if (e.ctrlKey && e.key === 's') {
            e.preventDefault(); savePage();
        }
        if ((e.key === 'Delete' || e.key === 'Backspace') && selectedId && !isEditing()) {
            if (selectedType === 'block' || selectedType === 'section') {
                removeBlockById(selectedId);
                renderPage();
                reinitAll();
                deselectAll();
                markDirty();
                pushHistory();
            }
        }
    });
}

function isEditing() {
    const active = document.activeElement;
    return active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA' || active.isContentEditable);
}

/* ===== FLOATING NAVIGATOR ===== */
let navOpen = false;

function initFloatingNavigator() {
    const topbar = document.querySelector('.editor-topbar');
    const btn = document.createElement('button');
    btn.className = 'tb-btn nav-toggle';
    btn.textContent = '≡ Nav';
    btn.title = 'Toggle Navigator';
    btn.onclick = toggleNavigator;
    topbar.querySelector('.topbar-center').after(btn);
    const panel = document.createElement('div');
    panel.id = 'floatingNavigator';
    panel.className = 'floating-nav hidden';
    panel.innerHTML = `<div class="floating-nav-header">
        <span>Navigator</span>
        <button class="tb-btn" onclick="toggleNavigator()">✕</button>
    </div>
    <div class="floating-nav-body" id="floatingNavBody"></div>`;
    document.body.appendChild(panel);
}

function toggleNavigator() {
    navOpen = !navOpen;
    const panel = document.getElementById('floatingNavigator');
    panel.classList.toggle('hidden', !navOpen);
    if (navOpen) updateNavigator();
}

function selectParentSection() {
    if (!selectedId) return;
    const depth = findBlockDeep(selectedId);
    if (!depth || !depth.path) return;
    // Find nearest section in path
    for (let i = depth.path.length - 1; i >= 0; i--) {
        if (depth.path[i].type === 'section') {
            selectSection(depth.path[i].id);
            return;
        }
    }
}

/* ===== REINIT ===== */
function reinitAll() {
    initSortable();
    document.querySelectorAll('[data-editable]').forEach(el => {
        el.contentEditable = true;
    });
}

/* ===== WIDGET FILTER ===== */
function filterWidgets(query) {
    const q = query.toLowerCase();
    document.querySelectorAll('.widget-item').forEach(item => {
        const label = item.querySelector('.widget-label').textContent.toLowerCase();
        item.style.display = label.includes(q) ? 'flex' : 'none';
    });
}
