/**
 * Render: Button block
 */
function renderButtonBlock(settings, content, id, editorMode) {
    const text = settings.text || 'Button';
    const url = settings.url || '#';
    const style_type = settings.style || 'solid';
    const align = settings.align || 'center';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="button" class="ed-block"` : '';
    const cls = style_type === 'outline' ? 'btn-outline' : 'btn-solid';
    
    return `${handleHtml}<div${prefix} class="ed-block" style="text-align:${align}"><a href="${url}" class="${cls}">${text}</a></div>`;
}
