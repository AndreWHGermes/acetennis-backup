/**
 * AI Page Builder — Render Engine
 * Рендер страницы и блоков (диспетчер для блоков/*.js)
 */

/* ===== RENDER PAGE ===== */
function renderPage() {
    const page = document.getElementById('canvasPage');
    page.innerHTML = '';
    page.dataset.containerId = '__page__';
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
    
    const el = document.createElement('div');
    el.className = 'ed-block';
    el.dataset.blockId = block.id;
    el.dataset.type = block.type;
    el.dataset.index = idx;
    el.dataset.containerId = block.id;
    
    const html = renderBlockContent(block, true);
    el.innerHTML = html;
    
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

/* ===== RENDER BLOCK CONTENT (dispatcher) ===== */
function renderBlockContent(block, editorMode) {
    const type = block.type;
    const settings = block.settings || {};
    const content = block.content || '';
    const id = block.id;
    
    switch (type) {
        case 'heading':   return renderHeadingBlock(settings, content, id, editorMode);
        case 'text':      return renderTextBlock(settings, content, id, editorMode);
        case 'image':     return renderImageBlock(settings, content, id, editorMode);
        case 'button':    return renderButtonBlock(settings, content, id, editorMode);
        case 'divider':   return renderDividerBlock(settings, content, id, editorMode);
        case 'spacer':    return renderSpacerBlock(settings, content, id, editorMode);
        case 'cards': {
            return renderCardsBlock(block, editorMode);
        }
        case 'grid':      return renderGridBlock(settings, content, id, editorMode);
        case 'accordion': return renderAccordionBlock(settings, content, id, editorMode);
        case 'card': {
            const bg = block.settings?.bgColor || 'transparent';
            const padding = block.settings?.padding || '20';
            const children = block.children || [];
            const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
            const prefix = editorMode ? ` data-block-id="${id}" data-type="card" class="ed-block"` : '';
            let h = `${handleHtml}<div${prefix} style="background:${bg};padding:${padding}px;border-radius:12px">`;
            children.forEach(child => { h += renderBlockContent(child, editorMode); });
            return h + '</div>';
        }
        case 'columns': {
            const count = block.settings?.count || 2;
            const gap = block.settings?.gap || '16';
            const children = block.children || [];
            const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
            const prefix = editorMode ? ` data-block-id="${id}" data-type="columns" class="ed-block"` : '';
            let h = `${handleHtml}<div${prefix} style="display:grid;grid-template-columns:repeat(${count},1fr);gap:${gap}px">`;
            children.forEach(child => {
                h += `<div style="min-height:30px">${renderBlockContent(child, editorMode)}</div>`;
            });
            return h + '</div>';
        }
        default:
            return `<div${editorMode ? ` data-block-id="${id}" data-type="${type}" class="ed-block"` : ''}>Unknown: ${type}</div>`;
    }
}
