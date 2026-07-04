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

/* ===== DATA HELPERS ===== */
function findBlockDeep(id) {
    function search(list) {
        for (const block of list) {
            if (block.id === id) return { block, path: [block] };
            if (block.columns) {
                for (const col of block.columns) {
                    if (col.id === id) return { block: col, path: [block, col] };
                    if (col.blocks) {
                        const found = search(col.blocks);
                        if (found) return { block: found.block, path: [block, col, ...found.path] };
                    }
                }
            }
            if (block.children) {
                const found = search(block.children);
                if (found) return { block: found.block, path: [block, ...found.path] };
            }
        }
        return null;
    }
    return search(pageData.blocks);
}

function removeBlockById(id) {
    function remove(list) {
        for (let i = 0; i < list.length; i++) {
            if (list[i].id === id) { list.splice(i, 1); return true; }
            if (list[i].columns) {
                for (const col of list[i].columns) {
                    if (col.id === id) { /* column itself — can't remove */ continue; }
                    if (col.blocks && remove(col.blocks)) return true;
                }
            }
            if (list[i].children && remove(list[i].children)) return true;
        }
        return false;
    }
    return remove(pageData.blocks);
}

function insertBlockAt(block, containerId, index) {
    const container = findBlockDeep(containerId);
    if (!container) return false;
    const target = container.block;
    if (target.columns) {
        // Insert into last column
        const lastCol = target.columns[target.columns.length - 1];
        if (lastCol && lastCol.blocks) {
            lastCol.blocks.splice(index, 0, block);
            return true;
        }
    }
    if (target.blocks) {
        target.blocks.splice(index, 0, block);
        return true;
    }
    if (Array.isArray(target.children)) {
        target.children.splice(index, 0, block);
        return true;
    }
    return false;
}

function getContainerChildren(containerId) {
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

function getParentContainer(blockId) {
    const info = findBlockDeep(blockId);
    if (!info || info.path.length < 2) return null;
    return info.path[info.path.length - 2];
}

function isContainer(type) {
    return CONTAINER_TYPES.includes(type);
}

function blockHasChildren(block) {
    return block && (Array.isArray(block.children) || Array.isArray(block.columns) || Array.isArray(block.blocks));
}

/* ===== SORTABLE ===== */
function initSortable() {
    sortableInstances.forEach(s => { try { s.destroy(); } catch(e) {} });
    sortableInstances = [];
    
    const commonOpts = {
        group: 'builder',
        animation: 150,
        ghostClass: 'sortable-ghost',
        dragClass: 'sortable-drag',
        handle: '.drag-handle',
        forceFallback: true,
        fallbackTolerance: 5,
        scroll: true,
        bubbleScroll: true,
        onEnd: function(evt) {
            document.getElementById('dropIndicator').classList.remove('active');
            if (evt.from === evt.to) return; // Handled by onSort
        },
        onSort: function(evt) {
            // Reorder within same container
            const containerEl = evt.from.closest('[data-container-id]');
            if (!containerEl) return;
            const cid = containerEl.dataset.containerId;
            const children = getContainerChildren(cid);
            if (!children) return;
            const moved = children.splice(evt.oldIndex, 1)[0];
            if (moved) children.splice(evt.newIndex, 0, moved);
            markDirty();
            updateNavigator();
            pushHistory();
        },
        onAdd: function(evt) {
            // Block moved from another container
            const fromEl = evt.from.closest('[data-container-id]');
            const toEl = evt.to.closest('[data-container-id]');
            if (!fromEl || !toEl) { cleanupDrop(evt); return; }
            const fromId = fromEl.dataset.containerId;
            const toId = toEl.dataset.containerId;
            const blockId = evt.item.dataset.blockId;
            
            if (!blockId) { // Widget panel drop
                handleWidgetDrop(evt, toId);
                return;
            }
            
            // Remove from source
            const srcChildren = getContainerChildren(fromId);
            if (srcChildren) {
                const idx = srcChildren.findIndex(b => b.id === blockId);
                if (idx !== -1) srcChildren.splice(idx, 1);
            }
            
            // Add to target
            const tgtChildren = getContainerChildren(toId);
            const blockData = findBlockDeep(blockId);
            if (tgtChildren && blockData) {
                tgtChildren.splice(evt.newIndex, 0, blockData.block);
            }
            
            cleanupDrop(evt);
        },
        onStart: function(evt) {
            document.getElementById('dropIndicator').classList.add('active');
        }
    };
    
    // Page-level container
    const pageEl = document.getElementById('canvasPage');
    pageEl.dataset.containerId = '__page__';
    sortableInstances.push(Sortable.create(pageEl, commonOpts));
    
    // All child containers
    document.querySelectorAll('[data-container-id]').forEach(el => {
        const id = el.dataset.containerId;
        if (id === '__page__') return;
        sortableInstances.push(Sortable.create(el, commonOpts));
    });
}

function cleanupDrop(evt) {
    evt.item.remove();
    renderPage();
    reinitAll();
    markDirty();
    pushHistory();
    document.getElementById('dropIndicator').classList.remove('active');
}

function handleWidgetDrop(evt, targetContainerId) {
    const type = evt.item.dataset.blockType;
    if (!type) return;
    
    const newBlock = createBlock(type);
    const children = getContainerChildren(targetContainerId);
    if (children) {
        children.splice(evt.newIndex, 0, newBlock);
    }
    
    cleanupDrop(evt);
    // The cleanupDrop already rerenders, but we need to select the new block
    setTimeout(() => selectBlock(newBlock.id), 50);
}

/* ===== FINDER ===== */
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