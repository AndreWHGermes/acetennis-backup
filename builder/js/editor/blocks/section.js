/**
 * Render: Section element
 */
function renderSectionBlock(section, idx, editorMode) {
    const settings = section.settings || {};
    const style = [];
    if (settings.bgColor) style.push(`background-color:${settings.bgColor}`);
    if (settings.bgImage) style.push(`background-image:url(${settings.bgImage});background-size:cover`);
    const pt = settings.paddingTop || '40';
    const pb = settings.paddingBottom || '40';
    style.push(`padding-top:${pt}px`);
    style.push(`padding-bottom:${pb}px`);
    
    const cols = section.columns || [];
    const gridCols = cols.length > 0 
        ? cols.map(c => `${c.width || 1}fr`).join(' ')
        : '1fr';
    
    const styleAttr = style.length ? ` style="${style.join(';')}"` : '';
    const sectionAttr = editorMode ? ` data-section-id="${section.id}" class="ed-section" data-container-id="${section.id}"` : '';
    
    let html = `<section${sectionAttr}${styleAttr}>
            <div class="drag-handle"><span></span><span></span><span></span></div>
            <div class="container" style="max-width:1200px;margin:0 auto;padding:0 20px">
                <div class="section-grid" style="display:grid;grid-template-columns:${gridCols};gap:24px">
                    ${cols.map((col, ci) => {
                        const colAttr = editorMode ? ` data-col-id="${col.id}" data-col-index="${ci}" class="ed-column" data-container-id="${col.id}"` : '';
                        return `<div${colAttr}>
                            ${(col.blocks || []).map(b => renderBlockContent(b, true)).join('')}
                        </div>`;
                    }).join('')}
                </div>
            </div>
        </section>`;
    
    return html;
}
