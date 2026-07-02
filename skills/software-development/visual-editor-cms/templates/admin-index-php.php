<?php
// ============================================================
// CMS Admin — single-file PHP admin panel
// Drop-in: copy to your PHP server root as index.php
// Replace API paths (api/sections.php, api/categories.php, api/build.php)
// with your actual API endpoints.
// ============================================================
header('Cache-Control: no-cache, no-store, must-revalidate');
header('Pragma: no-cache');
header('Expires: 0');
?><!DOCTYPE html><html lang="ru">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>CMS Admin</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f5f7fa;color:#1a202c;padding:20px;max-width:1000px;margin:0 auto}
h1{font-size:22px;color:#293753;margin-bottom:20px;display:flex;align-items:center;gap:10px}
h1 small{font-size:14px;font-weight:400;color:#94a3b8}
.card{background:#fff;border-radius:12px;padding:16px 20px;margin-bottom:4px;border:1px solid #e2e8f0;display:flex;align-items:center;justify-content:space-between;gap:12px;transition:all .1s;cursor:grab;position:relative}
.card:hover{border-color:#82b343;box-shadow:0 2px 8px rgba(130,179,67,0.1)}
.card.dragging{opacity:.3}
.cat-zone{min-height:60px;padding:4px;border-radius:8px;transition:background .15s;position:relative}
.cat-zone.drag-over-zone{background:#f0f7e8;outline:2px dashed #82b343}
.cat-header{display:flex;align-items:center;justify-content:space-between;margin:24px 0 12px;padding-bottom:8px;border-bottom:2px solid #e2e8f0}
.cat-header h2{font-size:16px;color:#4d6589;margin:0}
.card-info{flex:1;min-width:0}
.card-title{font-weight:600;font-size:15px}
.card-desc{font-size:12px;color:#64748b;margin-top:2px}
.cat-select{font-size:11px;padding:3px 6px;border-radius:4px;border:1px solid #e2e8f0;background:#e8f3d6;color:#6a9635;margin-top:4px;cursor:pointer}
.btn{padding:8px 16px;border-radius:8px;border:1px solid #e2e8f0;background:#fff;cursor:pointer;font-size:13px;transition:all .2s;text-decoration:none;color:#1a202c;display:inline-flex;align-items:center;gap:6px}
.btn:hover{border-color:#82b343;background:#e8f3d6}
.btn-primary{background:#293753;color:#fff;border-color:#293753}
.btn-success{background:#82b343;color:#fff;border-color:#82b343}
.btn-sm{padding:5px 10px;font-size:12px}
.btn-edit{background:#4d6589;color:#fff;border-color:#4d6589}
.btn-del{background:#fee2e2;color:#dc2626;border-color:#fecaca}
.btn-group{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.header-actions{display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap}
.loading{opacity:.6;pointer-events:none}
.modal{display:none;position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,.4);z-index:1000;align-items:center;justify-content:center}
.modal.active{display:flex}
.modal-content{background:#fff;border-radius:12px;padding:24px;width:500px;max-width:90vw;max-height:80vh;overflow-y:auto;box-shadow:0 20px 60px rgba(0,0,0,.2)}
.cat-block{display:flex;align-items:center;justify-content:space-between;padding:8px 12px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;margin-bottom:6px}
.cat-block input{flex:1;border:1px solid #e2e8f0;padding:4px 8px;border-radius:4px;font-size:13px;margin-right:8px}
.placeholder{text-align:center;padding:20px;color:#94a3b8;font-size:13px}
.toast{position:fixed;bottom:20px;right:20px;padding:10px 18px;border-radius:8px;color:#fff;font-size:13px;z-index:9999;transition:all .3s;opacity:0;transform:translateY(20px)}
.toast.show{opacity:1;transform:translateY(0)}
.toast.success{background:#82b343}
.toast.error{background:#ef4444}
.drop-indicator{height:3px;background:#82b343;border-radius:2px;margin:-2px 0 -1px;position:relative;z-index:5;pointer-events:none;box-shadow:0 0 6px rgba(130,179,67,.5)}
.del-modal-overlay{display:none;position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,.4);z-index:2000;align-items:center;justify-content:center}
.del-modal-overlay.active{display:flex}
.del-modal{background:#fff;border-radius:16px;padding:28px;max-width:420px;width:90%;box-shadow:0 20px 60px rgba(0,0,0,.2)}
.del-modal h3{font-size:17px;color:#1a202c;margin-bottom:8px}
.del-modal p{font-size:14px;color:#64748b;margin-bottom:20px;line-height:1.5}
.del-title{font-weight:600;color:#dc2626}
.del-actions{display:flex;gap:10px;justify-content:flex-end}
</style>
</head>
<body>

<div class="header-actions">
  <button class="btn btn-success" onclick="rebuild()">♻️ Пересобрать сайт</button>
  <button class="btn btn-primary" onclick="openCategories()">⚙️ Категории</button>
  <a class="btn btn-edit" href="/editor.html" target="_blank">✏️ GrapesJS редактор</a>
  <a class="btn" href="/output/index.html" target="_blank">🌐 Открыть сайт</a>
  <a class="btn" href="/api/sections.php" target="_blank">📄 API</a>
</div>

<div id="sections-list">Загрузка...</div>
<div id="toast" class="toast"></div>

<!-- Modal categories -->
<div id="catModal" class="modal">
  <div class="modal-content">
    <h3>⚙️ Категории</h3>
    <div id="catList"></div>
    <div style="margin-top:10px">
      <button class="btn btn-sm btn-success" onclick="addCategory()">+ Добавить категорию</button>
    </div>
    <div class="modal-actions">
      <button class="btn" onclick="closeCategories()">Закрыть</button>
    </div>
  </div>
</div>

<!-- Delete confirmation modal -->
<div id="delModal" class="del-modal-overlay">
  <div class="del-modal">
    <h3>🗑️ Удаление секции</h3>
    <p>Точно уверены, что хотите удалить секцию <span id="delTitle" class="del-title"></span>?<br>Это действие <strong>нельзя отменить</strong>.</p>
    <div class="del-actions">
      <button class="btn" onclick="closeDeleteModal()">Отмена</button>
      <button class="btn" style="background:#dc2626;color:#fff;border-color:#dc2626" onclick="confirmDelete()">🗑️ Удалить</button>
    </div>
  </div>
</div>

<script>
let catNames = {}, catOrder = [], sections = [];
let dragId = null, dropTarget = null, deleteTargetId = null;

function toast(msg, type) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.className = 'toast show ' + (type || 'success');
  clearTimeout(el._timer);
  el._timer = setTimeout(() => el.classList.remove('show'), 2500);
}

function catSections(cat) {
  return sections.filter(s => (s.category || 'main') === cat)
    .sort((a, b) => (a.order || 0) - (b.order || 0));
}

async function load() {
  const [sectionsR, catsR] = await Promise.all([
    fetch('/api/sections.php'),
    fetch('/api/categories.php')
  ]);
  sections = await sectionsR.json();
  const categories = await catsR.json();
  catNames = {}; catOrder = [];
  categories.forEach(c => { catNames[c.id] = c.name; catOrder.push(c.id); });
  render();
}

function render() {
  const list = document.getElementById('sections-list');
  let html = '';
  catOrder.forEach(cat => {
    const items = catSections(cat);
    html += `<div class="cat-header">
      <h2>${catNames[cat]||cat} <span style="font-weight:400;font-size:12px;color:#94a3b8">(${items.length})</span></h2>
      <button class="btn btn-sm" style="background:#e8f3d6;color:#6a9635;border-color:#c8e0a8" onclick="addSection('${cat}')">+ Добавить</button>
    </div><div class="cat-zone" data-cat="${cat}" ondragover="onZoneDragOver(event)" ondragleave="onZoneDragLeave(event)" ondrop="onDrop(event)">`;
    if (items.length === 0) {
      html += `<div class="placeholder">Перетащите сюда секцию</div>`;
    } else {
      items.forEach(s => {
        const opts = catOrder.map(cid => `<option value="${cid}"${cid===(s.category||'main')?' selected':''}>${catNames[cid]||cid}</option>`).join('');
        html += `<div class="card" draggable="true" data-id="${s.id}"
          ondragstart="onDragStart(event,'${s.id}')" ondragend="onDragEnd(event)"
          ondragover="onCardDragOver(event)" ondragleave="onCardDragLeave(event)">
          <div class="card-info">
            <div class="card-title">${s.title||s.id}</div>
            <div class="card-desc">ID: ${s.id} · ${(s.html||'').length} симв</div>
            <select class="cat-select" onchange="changeCategory('${s.id}',this.value)" onclick="event.stopPropagation()">${opts}</select>
          </div>
          <div class="btn-group">
            <a class="btn btn-sm btn-edit" href="/editor.html?section=${s.id}" target="_blank">✏️</a>
            <button class="btn btn-sm btn-del" onclick="openDeleteModal('${s.id}')">🗑️</button>
          </div>
        </div>`;
      });
    }
    html += `</div>`;
  });
  list.innerHTML = html;
}

// DnD
function onDragStart(e, id) { dragId = id; dropTarget = null; e.dataTransfer.effectAllowed = 'move'; }
function onDragEnd(e) {
  document.querySelectorAll('.dragging,.drag-over-zone,.drop-indicator').forEach(el => el.remove());
  dragId = null; dropTarget = null;
}
function onCardDragOver(e) {
  e.preventDefault(); const card = e.target.closest('.card');
  if (!card || card.dataset.id === dragId) return;
  const zone = card.closest('.cat-zone');
  if (zone) zone.classList.add('drag-over-zone');
  const cards = [...zone.querySelectorAll('.card:not(.dragging)')];
  const idx = cards.indexOf(card);
  const pos = (e.clientY - card.getBoundingClientRect().top) < card.offsetHeight/2 ? 'before' : 'after';
  dropTarget = { cat: zone.dataset.cat, index: pos === 'before' ? idx : idx + 1 };
  clearIndicators();
  const div = document.createElement('div'); div.className = 'drop-indicator';
  card.parentNode.insertBefore(div, pos === 'before' ? card : card.nextSibling);
}
function onCardDragLeave(e) {}
function onZoneDragOver(e) {
  e.preventDefault(); const zone = e.target.closest('.cat-zone');
  if (!zone) return; zone.classList.add('drag-over-zone');
  const cards = [...zone.querySelectorAll('.card:not(.dragging)')];
  if (cards.length === 0) {
    clearIndicators(); const div = document.createElement('div'); div.className = 'drop-indicator';
    zone.insertBefore(div, zone.querySelector('.placeholder')); dropTarget = { cat: zone.dataset.cat, index: 0 };
  } else if (!dropTarget) {
    clearIndicators(); const div = document.createElement('div'); div.className = 'drop-indicator';
    zone.appendChild(div); dropTarget = { cat: zone.dataset.cat, index: cards.length };
  }
}
function onZoneDragLeave(e) {
  const zone = e.target.closest('.cat-zone');
  if (zone && !zone.contains(e.relatedTarget)) zone.classList.remove('drag-over-zone');
}
function clearIndicators() { document.querySelectorAll('.drop-indicator').forEach(el => el.remove()); }
async function onDrop(e) {
  e.preventDefault(); clearIndicators();
  document.querySelectorAll('.drag-over-zone').forEach(el => el.classList.remove('drag-over-zone'));
  const srcId = dragId || e.dataTransfer.getData('text/plain');
  if (!srcId || !dropTarget) return;
  const srcSection = sections.find(s => s.id === srcId);
  if (!srcSection) return;
  const targetCat = dropTarget.cat, targetIndex = dropTarget.index;
  dropTarget = null;
  const oldCategory = srcSection.category || 'main', oldOrder = srcSection.order;
  const others = sections.filter(s => s.id !== srcId);
  const inTarget = others.filter(s => (s.category||'main')===targetCat).sort((a,b)=>(a.order||0)-(b.order||0));
  srcSection.category = targetCat; inTarget.splice(targetIndex, 0, srcSection);
  [...others.filter(s=>(s.category||'main')!==targetCat), ...inTarget].forEach((s,i)=>{s.order=i;});
  sections = [...sections.map(s=>s.id===srcId?srcSection:s)]; render();
  try {
    if (oldCategory !== targetCat) {
      const r1 = await fetch('/api/sections.php', {method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:srcId,category:targetCat})});
      if (!(await r1.json()).ok) throw Error();
    }
    for (const cat of new Set([oldCategory, targetCat])) {
      for (const s of sections.filter(s=>(s.category||'main')===cat).sort((a,b)=>(a.order||0)-(b.order||0))) {
        const r = await fetch('/api/sections.php', {method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:s.id,order:s.order})});
        if (!(await r.json()).ok) throw Error('save failed '+s.id);
      }
    }
    toast('✅ Порядок сохранён');
  } catch(err) {
    srcSection.category=oldCategory; srcSection.order=oldOrder; load();
    toast('❌ Ошибка: '+err.message, 'error');
  }
}

async function changeCategory(id, newCat) {
  const s = sections.find(x => x.id === id); if (!s) return;
  const oldCat = s.category||'main'; s.category = newCat; render();
  try {
    const r = await fetch('/api/sections.php', {method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,category:newCat})});
    if (!(await r.json()).ok) throw Error();
  } catch(e) { s.category=oldCat; render(); toast('❌ Ошибка','error'); }
}

async function addSection(cat) {
  const id='sec-'+Date.now(), title=prompt('Название в «'+(catNames[cat]||cat)+'»:'); if(!title) return;
  try {
    const r = await fetch('/api/sections.php', {method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id,title,category:cat,html:'<h2>'+title+'</h2><p>Наполнение...</p>',css:'',order:sections.filter(s=>(s.category||'main')===cat).length})});
    if ((await r.json()).ok) { toast('✅ Создана'); await load(); window.open('/editor.html?section='+id,'_blank'); }
  } catch(e) { toast('❌ Ошибка','error'); }
}

// Delete with confirmation
function openDeleteModal(id) {
  const s = sections.find(x => x.id === id); if (!s) return;
  deleteTargetId = id; document.getElementById('delTitle').textContent = '"'+(s.title||s.id)+'"';
  document.getElementById('delModal').classList.add('active');
}
function closeDeleteModal() { document.getElementById('delModal').classList.remove('active'); deleteTargetId = null; }
async function confirmDelete() {
  if (!deleteTargetId) return; const id = deleteTargetId; closeDeleteModal();
  try {
    const r = await fetch('/api/sections.php?id='+id, {method:'DELETE'});
    if ((await r.json()).ok) { toast('✅ Удалена'); await load(); }
    else toast('❌ Ошибка','error');
  } catch(e) { toast('❌ Ошибка соединения','error'); }
}

// Build
async function rebuild() {
  const btn = document.querySelector('.btn-success'); btn.textContent='⏳...'; btn.classList.add('loading');
  try {
    const r = await fetch('/api/build.php'), d = await r.json();
    btn.textContent = d.size ? `✅ ${Math.round(d.size/1024)} KB` : '✅ Готово';
    setTimeout(()=>{btn.textContent='♻️ Пересобрать сайт';btn.classList.remove('loading');},2000);
  } catch(e) { btn.textContent='❌'; setTimeout(()=>{btn.textContent='♻️ Пересобрать сайт';btn.classList.remove('loading');},2000); }
}

// Categories
async function openCategories() { document.getElementById('catModal').classList.add('active'); await renderCategories(); }
function closeCategories() { document.getElementById('catModal').classList.remove('active'); }
async function renderCategories() {
  const cats = await (await fetch('/api/categories.php')).json();
  document.getElementById('catList').innerHTML = cats.map(c =>
    `<div class="cat-block"><input type="text" value="${c.name}" onchange="updateCategory('${c.id}',this.value)"/>
    <button class="btn btn-sm" style="color:#ef4444;border-color:#fecaca" onclick="deleteCategory('${c.id}')">✕</button></div>`
  ).join('');
}
async function updateCategory(id, name) { await fetch('/api/categories.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,name})}); load(); }
async function deleteCategory(id) { if(!confirm('Удалить категорию? Секции останутся.')) return; await fetch('/api/categories.php?id='+id,{method:'DELETE'}); await renderCategories(); load(); }
async function addCategory() { const id='cat-'+Date.now(), name=prompt('Название:'); if(!name) return; await fetch('/api/categories.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,name})}); await renderCategories(); load(); }

load();
</script>
</body>
</html>
