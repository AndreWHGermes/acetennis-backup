/**
 * AI Page Builder — History, Save & Keyboard
 */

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
