/**
 * AI Page Builder — Editor Init
 * Глобальные переменные и точка входа (DOMContentLoaded)
 */

let pageData = JSON.parse(JSON.stringify(PAGE_DATA));
let selectedEl = null;
let selectedType = null;
let selectedId = null;
let contextTarget = null;
let history = [];
let historyIndex = -1;
let deviceMode = 'desktop';
let saveTimeout = null;
let sortableInstances = [];

// Types that can contain children
const CONTAINER_TYPES = ['section', 'columns', 'cards', 'grid', 'accordion', 'card']; // card uses children[]
const LEAF_TYPES = ['heading', 'text', 'image', 'button', 'divider', 'spacer'];

document.addEventListener('DOMContentLoaded', () => {
    renderPage();
    initSortable();
    initWidgetDrag();
    initCanvasEvents();
    initKeyboard();
    initPropertiesPanel();
    updateNavigator();
    pushHistory();
    
    document.querySelectorAll('[data-editable]').forEach(el => {
        el.contentEditable = true;
    });
    
    initFloatingNavigator();
});
