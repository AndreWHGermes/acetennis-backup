/**
 * Render: Image block
 */
function renderImageBlock(settings, content, id, editorMode) {
    const src = settings.src || '';
    const alt = settings.alt || '';
    const w = settings.width || '100%';
    const cap = settings.caption || '';
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="image" class="ed-block"` : '';
    
    let out = `${handleHtml}<figure${prefix} class="ed-block" style="text-align:center">`;
    if (src) {
        out += `<img src="${src}" alt="${alt}" style="max-width:${w};height:auto;border-radius:8px">`;
    } else {
        out += `<div style="background:#f0f0f0;border-radius:8px;padding:40px;color:#999;text-align:center">Click to set image</div>`;
    }
    if (cap) out += `<figcaption style="margin-top:8px;color:#666">${cap}</figcaption>`;
    return out + '</figure>';
}
