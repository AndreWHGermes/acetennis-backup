/**
 * AI Page Builder — Editor Engine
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

// Types that can contain children
const CONTAINER_TYPES = ['section', 'columns', 'cards', 'grid', 'accordion'];
const LEAF_TYPES = ['heading', 'text', 'image', 'button', 'divider', 'spacer'];

document.addEventListener('DOMContentLoaded', () => {
    renderPage();
    initSortable();
    initWidgetDrag();
    initCanvasEvents();
    initKeyboard();
    initPropertiesPanel();
    updateNavigator();
    pushHistory();
    document.querySelectorAll('[data-editable]').forEach(el => {
        el.contentEditable = true;
    });
    
    initFloatingNavigator();
});

/* ===== RENDER ===== */
function renderPage() {
    const page = document.getElementById('canvasPage');
    page.innerHTML = '';
    const blocks = pageData.blocks || [];
    
    blocks.forEach((block, idx) => {
        const el = renderBlockElement(block, idx);
        if (el) page.appendChild(el);
    });
    
    // Empty state
    if (blocks.length === 0) {
        page.innerHTML = '<div class="empty-canvas" style="padding:80px 20px;text-align:center;color:#999">Drop blocks here to build your page</div>';
    }
    
    updateNavigator();
}

function renderBlockElement(block, idx) {
    if (block.type === 'section') {
        return renderSectionElement(block, idx);
    }
    
    const el = document.createElement('div');
    el.className = 'ed-block';
    el.dataset.blockId = block.id;
    el.dataset.type = block.type;
    el.dataset.index = idx;
    
    const handle = document.createElement('div');
    handle.className = 'drag-handle';
    handle.innerHTML = '<span></span><span></span><span></span>';
    el.appendChild(handle);
    
    const html = renderBlockContent(block);
    el.innerHTML += html;
    
    // Make text blocks inline-editable
    if (['heading', 'text'].includes(block.type)) {
        const textEl = el.querySelector('[data-editable]');
        if (textEl) {
            textEl.contentEditable = true;
            textEl.addEventListener('blur', () => {
                block.content = textEl.innerHTML;
                markDirty();
            });
        }
    }
    
    return el;
}

function renderSectionElement(section, idx) {
    const el = document.createElement('section');
    el.className = 'ed-section';
    el.dataset.sectionId = section.id;
    el.dataset.index = idx;
    
    const settings = section.settings || {};
    const style = [];
    if (settings.bgColor) style.push(`background-color:${settings.bgColor}`);
    if (settings.bgImage) style.push(`background-image:url(${settings.bgImage});background-size:cover`);
    const pt = settings.paddingTop || '40';
    const pb = settings.paddingBottom || '40';
    style.push(`padding-top:${pt}px`);
    style.push(`padding-bottom:${pb}px`);
    if (style.length) el.style.cssText = style.join(';');
    
    const cols = section.columns || [];
    const gridCols = cols.length > 0 
        ? cols.map(c => `${c.width || 1}fr`).join(' ')
        : '1fr';
    
    el.innerHTML = `<div class="drag-handle"><span></span><span></span><span></span></div>
        <div class="container" style="max-width:1200px;margin:0 auto;padding:0 20px">
            <div class="section-grid" style="display:grid;grid-template-columns:${gridCols};gap:24px">
                ${cols.map((col, ci) => `
                    <div class="ed-column" data-col-id="${col.id}" data-col-index="${ci}">
                        ${(col.blocks || []).map(b => renderBlockContent(b, true)).join('')}
                    </div>
                `).join('')}
            </div>
        </div>
    `;
    
    return el;
}

function renderBlockContent(block, editorMode) {
    const type = block.type;
    const settings = block.settings || {};
    const content = block.content || '';
    const id = block.id;
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="${type}" class="ed-block"` : '';
    
    switch (type) {
        case 'heading': {
                    const level = settings.level || 'h2';
                    const align = settings.align || 'left';
                    const color = settings.color || '';
                    const size = settings.size || '';
                    const s = `text-align:${align};${color ? 'color:'+color+';' : ''}${size ? 'font-size:'+size+';' : ''}`;
                    return `${handleHtml}<${level}${prefix} style="${s}" data-editable>${escHtml(content)}</${level}>`;
        }
        case 'text': {
                    const align = settings.align || 'left';
                    return `${handleHtml}<div${prefix} style="text-align:${align}" data-editable>${content}</div>`;
        }
        case 'image': {
            const src = settings.src || '';
            const alt = settings.alt || '';
            const w = settings.width || '100%';
            const cap = settings.caption || '';
            let out = `${handleHtml}<figure${prefix} class="ed-block" style="text-align:center">`;
            if (src) {
                out += `<img src="${src}" alt="${alt}" style="max-width:${w};height:auto;border-radius:8px">`;
            } else {
                out += `<div style="background:#f0f0f0;border-radius:8px;padding:40px;color:#999;text-align:center">Click to set image</div>`;
            }
            if (cap) out += `<figcaption style="margin-top:8px;color:#666">${cap}</figcaption>`;
            return out + '</figure>';
        }
        case 'button': {
            const text = settings.text || 'Button';
            const url = settings.url || '#';
            const style_type = settings.style || 'solid';
            const align = settings.align || 'center';
            const cls = style_type === 'outline' ? 'btn-outline' : 'btn-solid';
            return `${handleHtml}<div${prefix} class="ed-block" style="text-align:${align}"><a href="${url}" class="${cls}">${text}</a></div>`;
        }
        case 'divider': {
            const dstyle = settings.style || 'solid';
            const color = settings.color || '#ccc';
            const width = settings.width || '100';
            return `${handleHtml}<hr${prefix} class="ed-block" style="border:none;border-top:2px ${dstyle} ${color};width:${width}%;margin:20px auto">`;
        }
        case 'spacer': {
            const h = settings.height || '40';
            return `${handleHtml}<div${prefix} class="ed-block" style="height:${h}px;pointer-events:none"></div>`;
        }
        case 'cards': {
            const cols = parseInt(settings.columns) || 3;
            const items = settings.items || [];
            let out = `${handleHtml}<div${prefix} class="ed-block" style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:24px">`;
            items.forEach(item => {
                out += `<div class="card" style="border:1px solid #eee;border-radius:12px;padding:20px;text-align:center">`;
                if (item.image) out += `<img src="${item.image}" style="width:100%;height:160px;object-fit:cover;border-radius:8px;margin-bottom:12px">`;
                if (item.title) out += `<h3 style="margin-bottom:8px">${escHtml(item.title)}</h3>`;
                if (item.description) out += `<p style="color:#666;font-size:0.9rem">${escHtml(item.description)}</p>`;
                out += '</div>';
            });
            return out + '</div>';
        }
        case 'grid': {
            const gridCols = parseInt(settings.columns) || 3;
            const gridGap = settings.gap || '24';
            const gridItems = settings.items || [];
            let out = `${handleHtml}<div${prefix} class="ed-block"><div style="display:grid;grid-template-columns:repeat(${gridCols},1fr);gap:${gridGap}px">`;
            gridItems.forEach(item => {
                out += `<div style="background:${item.bg || '#f8f9fa'};border-radius:8px;padding:20px;text-align:center;border:1px solid #eee">${item.content || ''}</div>`;
            });
            return out + '</div></div>';
        }
        case 'accordion': {
            const accItems = settings.items || [];
            let out = `${handleHtml}<div${prefix} class="ed-block accordion">`;
            accItems.forEach((item, i) => {
                out += `<details${i===0?' open':''} style="border:1px solid #ddd;border-radius:8px;margin-bottom:8px;overflow:hidden">`;
                out += `<summary style="padding:14px 18px;cursor:pointer;font-weight:600;background:#f9f9f9">${escHtml(item.title || 'Item')}</summary>`;
                out += `<div style="padding:14px 18px;color:#555">${item.content || ''}</div>`;
                out += '</details>';
            });
            return out + '</div>';
        }
        default:
            return `<div${prefix} class="ed-block">Unknown: ${type}</div>`;
    }
}

function escHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

/* ===== SORTABLE ===== */

function initSortable() {
    sortableInstances.forEach(s => { try { s.destroy(); } catch(e) {} });
    sortableInstances = [];
    
    const page = document.getElementById('canvasPage');
    
    // Page-level: only sections/top-level blocks
    const mainSortable = Sortable.create(page, {
        group: 'sections',
        animation: 200,
        ghostClass: 'sortable-ghost',
        dragClass: 'sortable-drag',
        handle: '.drag-handle',
        filter: '.empty-canvas',
        onEnd: (evt) => {
            if (evt.from === evt.to) {
                const blocks = pageData.blocks;
                const moved = blocks.splice(evt.oldIndex, 1)[0];
                if (moved) blocks.splice(evt.newIndex, 0, moved);
                markDirty();
                updateNavigator();
                pushHistory();
            }
        },
        onAdd: (evt) => { handleWidgetDrop(evt, 'page', null); },
        onStart: () => { document.getElementById('dropIndicator').classList.add('active'); }
    });
    sortableInstances.push(mainSortable);
    
    // Column-level: blocks inside each column
    document.querySelectorAll('.ed-column').forEach(colEl => {
        const colId = colEl.dataset.colId;
        if (!colId) return;
        
        const colSortable = Sortable.create(colEl, {
            group: 'blocks',
            animation: 200,
            ghostClass: 'sortable-ghost',
            dragClass: 'sortable-drag',
            handle: '.drag-handle',
            onEnd: (evt) => {
                if (evt.from === evt.to) {
                    // Reorder within same column
                    const section = findSectionByColumnId(colId);
                    if (!section) return;
                    const col = section.columns.find(c => c.id === colId);
                    if (!col || !col.blocks) return;
                    const moved = col.blocks.splice(evt.oldIndex, 1)[0];
                    if (moved) col.blocks.splice(evt.newIndex, 0, moved);
                    markDirty();
                    updateNavigator();
                    pushHistory();
                }
            },
            onAdd: (evt) => {
                // Block moved from another column or from widget panel
                const widgetType = evt.item.dataset.blockType;
                if (widgetType) {
                    // From widget panel
                    handleWidgetDrop(evt, 'column', colId);
                    return;
                }
                // From another column — find source column
                const blockId = evt.item.dataset.blockId;
                if (!blockId) return;
                
                // Remove from old column
                const sourceInfo = findBlockDeep(blockId);
                if (sourceInfo && sourceInfo.parent === 'column') {
                    const srcCol = sourceInfo.section.columns.find(c => c.id === sourceInfo.colId);
                    if (srcCol && srcCol.blocks) {
                        const idx = srcCol.blocks.findIndex(b => b.id === blockId);
                        if (idx !== -1) srcCol.blocks.splice(idx, 1);
                    }
                }
                
                // Add to new column
                const section = findSectionByColumnId(colId);
                if (section) {
                    const col = section.columns.find(c => c.id === colId);
                    if (col) {
                        const blockData = findBlockById(blockId);
                        if (blockData && !col.blocks.includes(blockData)) {
                            col.blocks.splice(evt.newIndex, 0, blockData);
                        }
                    }
                }
                
                renderPage();
                reinitAll();
                markDirty();
                pushHistory();
                evt.item.remove();
            },
            onStart: () => { document.getElementById('dropIndicator').classList.add('active'); }
        });
        sortableInstances.push(colSortable);
    });
}

function handleWidgetDrop(evt, containerType, containerId) {
    const type = evt.item.dataset.blockType;
    if (!type) return;
    
    const newBlock = createBlock(type);
    
    if (containerType === 'page') {
        pageData.blocks.splice(evt.newIndex, 0, newBlock);
    } else if (containerType === 'column') {
        const section = findSectionByColumnId(containerId);
        if (section) {
            const col = section.columns.find(c => c.id === containerId);
            if (col) {
                if (!col.blocks) col.blocks = [];
                col.blocks.splice(evt.newIndex, 0, newBlock);
            }
        }
    }
    
    evt.item.remove();
    renderPage();
    reinitAll();
    selectBlock(newBlock.id);
    markDirty();
    pushHistory();
    document.getElementById('dropIndicator').classList.remove('active');
}

function findBlockDeep(id) {
    // Top-level
    for (const block of pageData.blocks) {
        if (block.id === id) return { block, parent: 'page' };
        // Inside sections
        if (block.type === 'section' && block.columns) {
            for (const col of block.columns) {
                if (col.id === id) return { block: col, parent: 'column', section: block, colId: col.id };
                if (col.blocks) {
                    for (const inner of col.blocks) {
                        if (inner.id === id) return { block: inner, parent: 'column', section: block, colId: col.id };
                    }
                }
            }
        }
    }
    return null;
}

function findSectionByColumnId(colId) {
    for (const block of pageData.blocks) {
        if (block.type === 'section' && block.columns) {
            for (const col of block.columns) {
                if (col.id === colId) return block;
            }
        }
    }
    return null;
}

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
        case 'section': {
            block.content = '';
            const colId1 = 'c_' + Date.now() + '_1';
            const colId2 = 'c_' + Date.now() + '_2';
            block.settings = { bgColor: '', bgImage: '', paddingTop: '40', paddingBottom: '40' };
            block.columns = [
                { id: colId1, width: 6, blocks: [{ type: 'heading', id: 'h_' + Date.now(), content: 'Column 1', settings: { level: 'h3', align: 'left' } }] },
                { id: colId2, width: 6, blocks: [{ type: 'text', id: 't_' + Date.now(), content: '<p>Column 2 content</p>', settings: { align: 'left' } }] }
            ];
            break;
        }
        case 'cards':
            block.settings = { columns: '3', items: [
                { image: '', title: 'Card 1', description: 'Description for card 1', button: '', button_url: '#' },
                { image: '', title: 'Card 2', description: 'Description for card 2', button: '', button_url: '#' },
                { image: '', title: 'Card 3', description: 'Description for card 3', button: '', button_url: '#' }
            ] };
            break;
        case 'accordion':
            block.settings = { items: [
                { title: 'Item 1', content: 'Content for item 1' },
                { title: 'Item 2', content: 'Content for item 2' }
            ] };
            break;
        case 'grid':
            block.settings = { columns: '3', gap: '24', items: [
                { content: '<h4>Item 1</h4><p>Content</p>', bg: '#f8f9fa' },
                { content: '<h4>Item 2</h4><p>Content</p>', bg: '#f8f9fa' },
                { content: '<h4>Item 3</h4><p>Content</p>', bg: '#f8f9fa' }
            ] };
            break;
    }
    
    return block;
}

/* ===== WIDGET DRAG ===== */
function initWidgetDrag() {
    document.querySelectorAll('.widget-item').forEach(item => {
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

/* ===== CANVAS EVENTS ===== */
function initCanvasEvents() {
    const canvas = document.getElementById('editorCanvas');
    
    // Allow drops on canvas
    canvas.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.dataTransfer.dropEffect = 'copy';
        
        const indicator = document.getElementById('dropIndicator');
        const rect = canvas.getBoundingClientRect();
        const y = e.clientY - rect.top + canvas.scrollTop;
        indicator.style.top = y + 'px';
        indicator.classList.add('active');
    });
    
    canvas.addEventListener('dragleave', (e) => {
        if (!canvas.contains(e.relatedTarget)) {
            document.getElementById('dropIndicator').classList.remove('active');
        }
    });
    
    canvas.addEventListener('drop', (e) => {
        e.preventDefault();
        document.getElementById('dropIndicator').classList.remove('active');
        
        const type = e.dataTransfer.getData('text/plain');
        if (!type) return;
        
        const newBlock = createBlock(type);
        pageData.blocks.push(newBlock);
        renderPage();
        reinitAll();
        selectBlock(newBlock.id);
        markDirty();
        pushHistory();
    });
    
    // Click to select blocks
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
    
    // Right-click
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
    
    // Close context menu on click elsewhere
    document.addEventListener('click', () => {
        document.getElementById('contextMenu').classList.remove('show');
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
    
    // Keep in viewport
    const rect = menu.getBoundingClientRect();
    if (rect.right > window.innerWidth) menu.style.left = (window.innerWidth - rect.width - 10) + 'px';
    if (rect.bottom > window.innerHeight) menu.style.top = (window.innerHeight - rect.height - 10) + 'px';
}

function duplicateBlock() {
    if (!contextTarget) return;
    const blocks = pageData.blocks;
    const idx = blocks.findIndex(b => b.id === contextTarget.id);
    if (idx === -1) return;
    
    const clone = JSON.parse(JSON.stringify(blocks[idx]));
    clone.id = clone.type + '_' + Date.now() + '_' + Math.random().toString(36).slice(2, 4);
    blocks.splice(idx + 1, 0, clone);
    
    renderPage();
    reinitAll();
    selectBlock(clone.id);
    markDirty();
    pushHistory();
    document.getElementById('contextMenu').classList.remove('show');
}

function deleteBlock() {
    if (!contextTarget) return;
    const blocks = pageData.blocks;
    const idx = blocks.findIndex(b => b.id === contextTarget.id);
    if (idx === -1) return;
    
    if (confirm('Delete this block?')) {
        blocks.splice(idx, 1);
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
    const blocks = pageData.blocks;
    const idx = blocks.findIndex(b => b.id === contextTarget.id);
    if (idx <= 0) return;
    
    [blocks[idx - 1], blocks[idx]] = [blocks[idx], blocks[idx - 1]];
    renderPage();
    reinitAll();
    selectBlock(contextTarget.id);
    markDirty();
    pushHistory();
    document.getElementById('contextMenu').classList.remove('show');
}

function moveBlockDown() {
    if (!contextTarget) return;
    const blocks = pageData.blocks;
    const idx = blocks.findIndex(b => b.id === contextTarget.id);
    if (idx === -1 || idx >= blocks.length - 1) return;
    
    [blocks[idx], blocks[idx + 1]] = [blocks[idx + 1], blocks[idx]];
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
        case 'cards':
            html += fieldSelect('Columns', 'columns', ['1','2','3','4','6'], String(block.settings.columns || '3'));
            html += `<div style="margin-top:16px"><strong style="color:#fff;font-size:0.85rem">Card Items</strong></div>`;
            (block.settings.items || []).forEach((item, i) => {
                html += `<div style="background:rgba(255,255,255,0.05);border-radius:6px;padding:10px;margin-top:8px">
                    <div style="color:var(--text-secondary);font-size:0.75rem;margin-bottom:4px">Card ${i+1}</div>
                    ${fieldText('Title', `items[${i}].title`, item.title)}
                    ${fieldTextarea('Description', `items[${i}].description`, item.description)}
                </div>`;
            });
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
    
    // Add "Select Section" button if this block is inside a section
    const deepInfo = findBlockDeep(id);
    if (deepInfo && deepInfo.parent === 'column' && deepInfo.section) {
        html += `<button onclick="selectParentSection()" style="margin-top:6px;padding:8px 16px;background:var(--bg-surface);color:#e0e0e0;border:none;border-radius:6px;cursor:pointer;font-size:0.85rem;width:100%">↑ Select Section</button>`;
    }
    
    form.innerHTML = html;
    
    // Bind change events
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
    
    // Handle nested paths like items[0].title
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
        const blocks = pageData.blocks;
        const idx = blocks.findIndex(b => b.id === selectedId);
        if (idx !== -1) {
            blocks.splice(idx, 1);
            renderPage();
            reinitAll();
            deselectAll();
            markDirty();
            pushHistory();
        }
    }
}

/* ===== FIND BLOCK ===== */
function findBlockById(id) {
    function search(list) {
        for (const b of list) {
            if (b.id === id) return b;
            if (b.columns) {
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
function updateNavigator() {
    const tree = document.getElementById('navigatorTree');
    const floatingBody = document.getElementById('floatingNavBody');
    let html = '';
    
    pageData.blocks.forEach((block, i) => {
        const isSelected = block.id === selectedId;
        const icon = block.type === 'section' ? '▣' : (BLOCKS_DEFS[block.type]?.icon || '•');
        html += `<div class="nav-item${isSelected ? ' active' : ''}" onclick="selectBlock('${block.id}')">
            <span class="nav-icon">${icon}</span>
            <span class="nav-label">${BLOCKS_DEFS[block.type]?.label || block.type}</span>
        </div>`;
        
        // Show columns for sections
        if (block.type === 'section' && block.columns) {
            html += '<div class="nav-children">';
            block.columns.forEach(col => {
                html += `<div class="nav-item${col.id === selectedId ? ' active' : ''}" onclick="selectColumn('${col.id}')">
                    <span class="nav-icon">⊞</span>
                    <span class="nav-label">Column (${col.width || 1}fr)</span>
                </div>`;
            });
            html += '</div>';
        }
    });
    
    const emptyMsg = '<div style="color:var(--text-secondary);font-size:0.8rem;padding:8px">No blocks</div>';
    const content = html || emptyMsg;
    tree.innerHTML = content;
    if (floatingBody) floatingBody.innerHTML = content;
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
    // Update SEO fields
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
    saveTimeout = setTimeout(savePage, 30000); // Auto-save after 30s of inactivity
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
            e.preventDefault();
            undo();
        }
        if (e.ctrlKey && e.key === 'z' && e.shiftKey) {
            e.preventDefault();
            redo();
        }
        if (e.ctrlKey && e.key === 's') {
            e.preventDefault();
            savePage();
        }
        if (e.key === 'Delete' || e.key === 'Backspace') {
            if (selectedId && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA' && !document.activeElement.isContentEditable) {
                if (selectedType === 'block' || selectedType === 'section') {
                    const blocks = pageData.blocks;
                    const idx = blocks.findIndex(b => b.id === selectedId);
                    if (idx !== -1) {
                        blocks.splice(idx, 1);
                        renderPage();
                        reinitAll();
                        deselectAll();
                        markDirty();
                        pushHistory();
                    }
                }
            }
        }
    });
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
    
    // Create floating panel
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

/* ===== SELECT PARENT SECTION ===== */
function selectParentSection() {
    if (!selectedId) return;
    const deep = findBlockDeep(selectedId);
    if (!deep) return;
    if (deep.parent === 'column' && deep.section) {
        selectSection(deep.section.id);
    }
}
function reinitAll() {
    initSortable();
    // Re-bind inline editing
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
