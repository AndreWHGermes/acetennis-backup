/**
 * Render: Card block (single card wrapper with children)
 */
function renderCardBlock(settings, content, id, editorMode) {
    const bg = settings.bgColor || 'transparent';
    const padding = settings.padding || '20';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="card" class="ed-block"` : '';
    
    return `${handleHtml}<div${prefix} class="ed-block" style="background:${bg};padding:${padding}px;border-radius:12px"></div>`;
}
