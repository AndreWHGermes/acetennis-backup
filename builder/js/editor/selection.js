/**
 * AI Page Builder — Selection & Context Menu
 */

/* ===== CANVAS EVENTS ===== */
function initCanvasEvents() {
    const canvas = document.getElementById('editorCanvas');
    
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
    
    // Right-click → context menu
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

/* ===== HELPERS ===== */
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

function selectParentSection() {
    if (!selectedId) return;
    const deep = findBlockDeep(selectedId);
    if (!deep) return;
    const block = deep.block;
    const path = deep.path;
    if (path.length >= 2) {
        const section = path[path.length - 2];
        if (section && section.type === 'section') {
            selectSection(section.id);
        }
    }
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
