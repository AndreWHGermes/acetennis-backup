/**
 * Render: Grid block
 */
function renderGridBlock(settings, content, id, editorMode) {
    const gridCols = parseInt(settings.columns) || 3;
    const gridGap = settings.gap || '24';
    const gridItems = settings.items || [];
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="grid" class="ed-block"` : '';
    
    let out = `${handleHtml}<div${prefix} class="ed-block"><div style="display:grid;grid-template-columns:repeat(${gridCols},1fr);gap:${gridGap}px">`;
    gridItems.forEach(item => {
        out += `<div style="background:${item.bg || '#f8f9fa'};border-radius:8px;padding:20px;text-align:center;border:1px solid #eee">${item.content || ''}</div>`;
    });
    return out + '</div></div>';
}
