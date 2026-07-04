/**
 * Render: Heading block
 */
function renderHeadingBlock(settings, content, id, editorMode) {
    const level = settings.level || 'h2';
    const align = settings.align || 'left';
    const color = settings.color || '';
    const size = settings.size || '';
    const s = `text-align:${align};${color ? 'color:'+color+';' : ''}${size ? 'font-size:'+size+';' : ''}`;
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="heading" class="ed-block"` : '';
    return `${handleHtml}<${level}${prefix} style="${s}" data-editable>${escHtml(content)}</${level}>`;
}
