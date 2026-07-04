/**
 * Render: Cards block
 */
function renderCardsBlock(settings, content, id, editorMode) {
    const cols = parseInt(settings.columns) || 3;
    const items = settings.items || [];
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="cards" class="ed-block"` : '';
    
    let out = `${handleHtml}<div${prefix} class="ed-block" style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:24px">`;
    items.forEach(item => {
        out += `<div class="card" style="border:1px solid #eee;border-radius:12px;padding:20px;text-align:center">`;
        if (item.image) out += `<img src="${item.image}" style="width:100%;height:160px;object-fit:cover;border-radius:8px;margin-bottom:12px">`;
        if (item.title) out += `<h3 style="margin-bottom:8px">${escHtml(item.title)}</h3>`;
        if (item.description) out += `<p style="color:#666;font-size:0.9rem">${escHtml(item.description)}</p>`;
        out += '</div>';
    });
    return out + '</div>';
}
