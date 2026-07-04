/**
 * Render: Columns block (flex columns container with children)
 */
function renderColumnsBlock(settings, content, id, editorMode) {
    const count = settings.count || 2;
    const gap = settings.gap || '16';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="columns" class="ed-block"` : '';
    
    return `${handleHtml}<div${prefix} class="ed-block" style="display:grid;grid-template-columns:repeat(${count},1fr);gap:${gap}px"></div>`;
}
