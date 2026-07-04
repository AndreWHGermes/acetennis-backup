/**
 * AI Page Builder — Navigator (tree & floating)
 */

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
        
        if (block.type === 'section' && block.columns) {
            html += '<div class="nav-children">';
            block.columns.forEach(col => {
                const colSelected = col.id === selectedId;
                html += `<div class="nav-item${colSelected ? ' active' : ''}" onclick="selectColumn('${col.id}')">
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
