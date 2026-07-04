/**
 * Render: Spacer block
 */
function renderSpacerBlock(settings, content, id, editorMode) {
    const h = settings.height || '40';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="spacer" class="ed-block"` : '';
    
    return `${handleHtml}<div${prefix} class="ed-block" style="height:${h}px;pointer-events:none"></div>`;
}
