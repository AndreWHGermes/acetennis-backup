/**
 * Render: Accordion block
 */
function renderAccordionBlock(settings, content, id, editorMode) {
    const accItems = settings.items || [];
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="accordion" class="ed-block"` : '';
    
    let out = `${handleHtml}<div${prefix} class="ed-block accordion">`;
    accItems.forEach((item, i) => {
        out += `<details${i===0?' open':''} style="border:1px solid #ddd;border-radius:8px;margin-bottom:8px;overflow:hidden">`;
        out += `<summary style="padding:14px 18px;cursor:pointer;font-weight:600;background:#f9f9f9">${escHtml(item.title || 'Item')}</summary>`;
        out += `<div style="padding:14px 18px;color:#555">${item.content || ''}</div>`;
        out += '</details>';
    });
    return out + '</div>';
}
