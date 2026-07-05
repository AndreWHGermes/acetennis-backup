/**
 * AI Page Builder — Sortable & Drag/Drop
 */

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
            if (evt.from === evt.to) return;
        },
        onSort: function(evt) {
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
            const fromEl = evt.from.closest('[data-container-id]');
            const toEl = evt.to.closest('[data-container-id]');
            if (!fromEl || !toEl) { cleanupDrop(evt); return; }
            const fromId = fromEl.dataset.containerId;
            const toId = toEl.dataset.containerId;
            const blockId = evt.item.dataset.blockId;
            
            if (!blockId) {
                handleWidgetDrop(evt, toId);
                return;
            }
            
            const srcChildren = getContainerChildren(fromId);
            if (srcChildren) {
                const idx = srcChildren.findIndex(b => b.id === blockId);
                if (idx !== -1) srcChildren.splice(idx, 1);
            }
            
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

function handleWidgetDrop(evt, targetContainerId) {
    const type = evt.item.dataset.blockType || evt.item.dataset.type;
    if (!type) return;
    
    const newBlock = createBlock(type);
    const children = getContainerChildren(targetContainerId);
    if (children) {
        children.splice(evt.newIndex, 0, newBlock);
    }
    
    cleanupDrop(evt);
    setTimeout(() => selectBlock(newBlock.id), 50);
}

function cleanupDrop(evt) {
    evt.item.remove();
    renderPage();
    reinitAll();
    markDirty();
    pushHistory();
    document.getElementById('dropIndicator').classList.remove('active');
}

function reinitAll() {
    initSortable();
    document.querySelectorAll('[data-editable]').forEach(el => {
        el.contentEditable = true;
    });
}
