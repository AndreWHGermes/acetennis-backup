/**
 * AI Page Builder — Editor Utilities
 * Вспомогательные функции: поиск блоков, создание, фильтр
 */

/* ===== ESCAPE HTML ===== */
function escHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

/* ===== FIND BLOCKS ===== */
function findBlockById(id) {
    function search(list) {
        for (const b of list) {
            if (b.id === id) return b;
            if (b.columns) {
                for (const col of b.columns) {
                    if (col.id === id) return col;
                    if (col.blocks) {
                        const found = search(col.blocks);
                        if (found) return found;
                    }
                }
            }
            if (b.children) {
                const found = search(b.children);
                if (found) return found;
            }
        }
        return null;
    }
    return search(pageData.blocks);
}

function findBlockDeep(id) {
    function search(list, path) {
        for (const block of list) {
            if (block.id === id) return { block, path: [...path, block] };
            if (block.columns) {
                for (const col of block.columns) {
                    if (col.id === id) return { block: col, path: [...path, block, col] };
                    if (col.blocks) {
                        const found = search(col.blocks, [...path, block, col]);
                        if (found) return found;
                    }
                }
            }
            if (block.children) {
                const found = search(block.children, [...path, block]);
                if (found) return found;
            }
        }
        return null;
    }
    return search(pageData.blocks, []);
}

function findSectionByColumnId(colId) {
    for (const block of pageData.blocks) {
        if (block.type === 'section' && block.columns) {
            for (const col of block.columns) {
                if (col.id === colId) return block;
            }
        }
    }
    return null;
}

function getContainerChildren(containerId) {
    if (containerId === '__page__') return pageData.blocks;
    const c = findBlockDeep(containerId);
    if (!c) return null;
    const t = c.block;
    if (t.columns && t.columns.length > 0) {
        const lastCol = t.columns[t.columns.length - 1];
        return lastCol && lastCol.blocks ? lastCol.blocks : null;
    }
    if (t.blocks) return t.blocks;
    if (Array.isArray(t.children)) return t.children;
    return null;
}

function removeBlockById(id) {
    function remove(list) {
        for (let i = 0; i < list.length; i++) {
            if (list[i].id === id) { list.splice(i, 1); return true; }
            if (list[i].columns) {
                for (const col of list[i].columns) {
                    if (col.blocks && remove(col.blocks)) return true;
                }
            }
            if (list[i].children && remove(list[i].children)) return true;
        }
        return false;
    }
    return remove(pageData.blocks);
}

/* ===== CREATE BLOCK ===== */
function createBlock(type) {
    const id = type + '_' + Date.now() + '_' + Math.random().toString(36).slice(2, 6);
    const block = { type, id, content: '', settings: {} };
    
    switch (type) {
        case 'heading':
            block.content = 'New Heading';
            block.settings = { level: 'h2', align: 'left', color: '', size: '' };
            break;
        case 'text':
            block.content = '<p>Click to edit this text.</p>';
            block.settings = { align: 'left' };
            break;
        case 'image':
            block.settings = { src: '', alt: '', width: '100%', caption: '' };
            break;
        case 'button':
            block.settings = { text: 'Button', url: '#', style: 'solid', align: 'center' };
            break;
        case 'divider':
            block.settings = { style: 'solid', color: '#ccc', width: '100' };
            break;
        case 'spacer':
            block.settings = { height: '40' };
            break;
        case 'section': {
            block.content = '';
            const colId1 = 'c_' + Date.now() + '_1';
            const colId2 = 'c_' + Date.now() + '_2';
            block.settings = { bgColor: '', bgImage: '', paddingTop: '40', paddingBottom: '40' };
            block.columns = [
                { id: colId1, width: 6, blocks: [{ type: 'heading', id: 'h_' + Date.now(), content: 'Column 1', settings: { level: 'h3', align: 'left' } }] },
                { id: colId2, width: 6, blocks: [{ type: 'text', id: 't_' + Date.now(), content: '<p>Column 2 content</p>', settings: { align: 'left' } }] }
            ];
            break;
        }
        case 'cards':
            block.settings = { columns: '3', items: [
                { image: '', title: 'Card 1', description: 'Description for card 1', button: '', button_url: '#' },
                { image: '', title: 'Card 2', description: 'Description for card 2', button: '', button_url: '#' },
                { image: '', title: 'Card 3', description: 'Description for card 3', button: '', button_url: '#' }
            ] };
            break;
        case 'accordion':
            block.settings = { items: [
                { title: 'Item 1', content: 'Content for item 1' },
                { title: 'Item 2', content: 'Content for item 2' }
            ] };
            break;
        case 'grid':
            block.settings = { columns: '3', gap: '24', items: [
                { content: '<h4>Item 1</h4><p>Content</p>', bg: '#f8f9fa' },
                { content: '<h4>Item 2</h4><p>Content</p>', bg: '#f8f9fa' },
                { content: '<h4>Item 3</h4><p>Content</p>', bg: '#f8f9fa' }
            ] };
            break;
    }
    
    return block;
}

/* ===== WIDGET FILTER ===== */
function filterWidgets(query) {
    const q = query.toLowerCase();
    document.querySelectorAll('.widget-item').forEach(item => {
        const label = item.querySelector('.widget-label').textContent.toLowerCase();
        item.style.display = label.includes(q) ? 'flex' : 'none';
    });
}
