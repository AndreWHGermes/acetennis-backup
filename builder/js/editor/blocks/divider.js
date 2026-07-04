/**
 * Render: Divider block
 */
function renderDividerBlock(settings, content, id, editorMode) {
    const dstyle = settings.style || 'solid';
    const color = settings.color || '#ccc';
    const width = settings.width || '100';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="divider" class="ed-block"` : '';
    
    return `${handleHtml}<hr${prefix} class="ed-block" style="border:none;border-top:2px ${dstyle} ${color};width:${width}%;margin:20px auto">`;
}
