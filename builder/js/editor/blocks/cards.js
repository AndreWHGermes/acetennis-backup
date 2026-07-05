/**
 * Render: Cards grid container
 * Сетка внутри которой обычные блоки (каждый ребёнок = ячейка)
 */
function renderCardsBlock(block, editorMode) {
    const settings = block.settings || {};
    let children = block.children || [];
    const id = block.id;
    const cols = parseInt(settings.columns) || 2;
    const gap = settings.gap || '24';
    
    // Миграция со старого формата items[] → children[]
    if (children.length === 0 && settings.items && settings.items.length > 0) {
        settings.items.forEach(item => {
            if (item.title) {
                children.push({ type: 'heading', id: 'h_' + Date.now(), content: item.title, settings: { level: 'h3', align: 'center' } });
            }
            if (item.description) {
                children.push({ type: 'text', id: 't_' + Date.now(), content: '<p>' + escHtml(item.description) + '</p>', settings: { align: 'center' } });
            }
        });
    }
    
    const handleHtml = editorMode ? '<div class="drag-handle"><span></span><span></span><span></span></div>' : '';
    const prefix = editorMode ? ` data-block-id="${id}" data-type="cards" class="ed-block" data-container-id="${id}"` : '';
    
    let out = `${handleHtml}<div${prefix} style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:${gap}px">`;
    
    if (editorMode) {
        // В режиме редактора — каждый child как отдельный DOM-узел с data-атрибутами для Sortable
        children.forEach(child => {
            const cid = child.id;
            const ctype = child.type;
            out += `<div data-block-id="${cid}" data-type="${ctype}" class="ed-block" draggable="true" style="min-height:60px">`;
            out += `<div class="drag-handle"><span></span><span></span><span></span></div>`;
            out += renderBlockContent(child, true);
            out += `</div>`;
        });
    } else {
        // Публичный режим — просто контент
        children.forEach(child => {
            out += `<div style="min-height:30px">${renderBlockContent(child, false)}</div>`;
        });
    }
    
    // Если пусто — показать подсказку
    if (children.length === 0 && editorMode) {
        out += `<div style="grid-column:1/-1;padding:40px;text-align:center;color:#999;border:2px dashed #ddd;border-radius:8px">Drop blocks here</div>`;
    }
    
    return out + '</div>';
}
