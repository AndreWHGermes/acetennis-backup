/**
 * Render: Text block
 */
function renderTextBlock(settings, content, id, editorMode) {
    const align = settings.align || 'left';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="text" class="ed-block"` : '';
    return `${handleHtml}<div${prefix} style="text-align:${align}" data-editable>${content}</div>`;
}
