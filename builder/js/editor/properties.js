/**
 * AI Page Builder — Properties Panel
 */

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
    
    // "Select Section" button if inside a section
    const deepInfo = findBlockDeep(id);
    if (deepInfo && deepInfo.path && deepInfo.path.length >= 2) {
        const parent = deepInfo.path[deepInfo.path.length - 2];
        if (parent && parent.type === 'section') {
            html += `<button onclick="selectParentSection()" style="margin-top:6px;padding:8px 16px;background:var(--bg-surface);color:#e0e0e0;border:none;border-radius:6px;cursor:pointer;font-size:0.85rem;width:100%">↑ Select Section</button>`;
        }
    }
    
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

/* ===== FIELD HELPERS ===== */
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

/* ===== PROP CHANGE ===== */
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
