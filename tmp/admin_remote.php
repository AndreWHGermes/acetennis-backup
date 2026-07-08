<?php
header('Cache-Control: no-cache, no-store, must-revalidate');
header('Pragma: no-cache');
header('Expires: 0');
?><!DOCTYPE html><html lang="ru">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>CMS — Школа тенниса «Эйс»</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="./admin.css">
<script src="./js/lucide.min.js"></script>
<style>.accordion-body{height:auto!important}.accordion-item{border:1px solid var(--border2);border-radius:var(--radius-xs);margin:4px 0}.accordion-header{pointer-events:none}</style></head>
<body>

<div class="app">
  <aside class="sidebar">
    <div class="sidebar-header">
      <div class="sidebar-logo">
        <div class="sidebar-logo-icon">
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 127.43 36.71" style="height:28px;width:auto;display:block;enable-background:new 0 0 127.43 36.71;"><style type="text/css">.st0{fill:#CBD5E1;}.st1{fill:#A3E635;}</style><g><path class="st0" d="M97.71,8.59c-1.41,0-2.89,1.02-3.3,2.28l-7.78,23.55c-0.42,1.26,0.39,2.29,1.79,2.29h29.72l2.29-6.92h-18.3c-0.98,0-1.54-0.71-1.25-1.59l0.69-2.08h18.44l2.29-6.92h-18.44l0.69-2.08c0.29-0.88,1.32-1.59,2.3-1.59h18.3l2.29-6.92H97.71z"/><path class="st0" d="M63.03,8.59c-1.41,0-2.89,1.02-3.3,2.28l-7.78,23.55c-0.42,1.26,0.39,2.29,1.79,2.29h29.72l2.29-6.92h-18.3c-0.98,0-1.54-0.71-1.25-1.59l3.66-11.08c0.29-0.88,1.32-1.59,2.3-1.59h18.3l2.29-6.92H63.03z"/><path class="st0" d="M44.53,9.87l-8.86,26.83h10.59c1.4,0,2.86-1.01,3.28-2.27L60.91,0L44.53,9.87z"/><polygon class="st1" points="0,36.71 33.22,36.71 35.51,29.78 27.08,29.78 37.6,23.44 41.47,11.71"/></g></svg>
        </div>
        <div>
          <div class="sidebar-logo-text">CMS<br>Управление контентом</div>
          <div class="sidebar-logo-sub">Школа тенниса «Эйс»</div>
        </div>
      </div>
    </div>
    <nav class="sidebar-nav">
      <button class="nav-item active" onclick="document.getElementById('sections-list').scrollIntoView({behavior:'smooth'})">
        <span class="nav-icon"><i data-lucide="layout" style="width:14px;height:14px"></i></span> Секции
      </button>
      <button class="nav-item" onclick="openCategories()">
        <span class="nav-icon"><i data-lucide="tag" style="width:14px;height:14px"></i></span> Категории
      </button>
      <button class="nav-item" onclick="openConfig()">
        <span class="nav-icon"><i data-lucide="settings" style="width:12px;height:12px"></i></span> Настройки
      </button>
      <a class="nav-item" href="./editor.html" target="_blank">
        <span class="nav-icon"><i data-lucide="edit-3" style="width:14px;height:14px"></i>️</span> Редактор
      </a>
      <a class="nav-item" href="./" target="_blank">
        <span class="nav-icon"><i data-lucide="globe" style="width:16px;height:16px"></i></span> Сайт
      </a>
    </nav>
    <div class="status-bar">
      <span class="status-badge online"><span class="status-dot"></span> Работает</span>
      <span id="sectionsCount">0 секций</span>
    </div>
  </aside>

  <main class="main">
    <div class="top-bar">
      <h1>Секции <small id="totalCount">управление</small></h1>
      <div class="top-actions">
        <button class="btn btn-success" onclick="rebuild()"><i data-lucide="refresh-cw" style="width:14px;height:14px"></i> Собрать сайт</button>
        <button class="btn btn-primary" onclick="openConfig()"><i data-lucide="settings" style="width:12px;height:12px"></i> Настройки</button>
        <a class="btn" href="./editor.html" target="_blank" style="background:linear-gradient(135deg,#293753,#3A4F6E);color:#fff;border-color:transparent"><i data-lucide="edit-3" style="width:14px;height:14px"></i>️ Редактор</a>
        <a class="btn" href="./" target="_blank"><i data-lucide="globe" style="width:14px;height:14px"></i> Сайт</a>
      </div>
    </div>

    <div id="sections-list">
      <div style="text-align:center;padding:60px 20px;color:var(--text3)">
        <div style="font-size:32px;margin-bottom:12px">⏳</div>
        Загрузка секций...
      </div>
    </div>

    <div id="toast" class="toast"></div>
  </main>
</div>

<!-- Modal: Категории -->
<div id="catModal" class="modal-overlay modal" onclick="if(event.target===this)closeCategories()">
  <div class="modal-content" onclick="event.stopPropagation()">
    <h3><i data-lucide="tag" style="width:16px;height:16px"></i> Категории</h3>
    <div id="catList"></div>
    <div style="margin-top:8px">
      <button class="btn btn-sm btn-success" onclick="addCategory()">+ Добавить</button>
    </div>
    <div class="modal-actions">
      <button class="btn" onclick="closeCategories()">Закрыть</button>
    </div>
  </div>
</div>

<!-- Modal: Настройки -->
<div id="configModal" class="modal-overlay modal" onclick="if(event.target===this)closeConfig()">
  <div class="modal-content" onclick="event.stopPropagation()" style="width:700px;max-width:95vw">
    <h3><i data-lucide="settings" style="width:12px;height:12px"></i> Настройки сайта</h3>
    <div style="margin-bottom:16px">
      <div class="config-tabs" style="display:flex;gap:4px;border-bottom:2px solid var(--border);margin-bottom:16px">
        <button class="config-tab active" data-tab="header" onclick="switchConfigTab('header')" style="padding:8px 16px;border:none;background:none;color:var(--text2);font-size:13px;font-weight:500;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all 0.2s">Шапка</button>
        <button class="config-tab" data-tab="footer" onclick="switchConfigTab('footer')">Футер</button>
        <button class="config-tab" data-tab="contacts" onclick="switchConfigTab('contacts')">Контакты</button>
        <button class="config-tab" data-tab="booking" onclick="switchConfigTab('booking')">Бронирование</button>
      </div>
      <div class="config-panel" id="panel-header">
        <div class="config-field">
          <label>Название школы</label>
          <input type="text" id="cfg-schoolName" class="cfg-input">
        </div>
        <div class="config-field" style="margin-top:12px">
          <label>Подзаголовок</label>
          <input type="text" id="cfg-subtitle" class="cfg-input">
        </div>
        <div class="config-field" style="margin-top:12px">
          <label>SVG логотипа</label>
          <textarea id="cfg-logo" class="cfg-input" rows="5" style="font-family:monospace;resize:vertical"></textarea>
          <div style="margin-top:8px;padding:8px 12px;background:var(--bg);border-radius:8px;border:1px solid var(--border)" id="logoPreview"></div>
        </div>
      </div>
      <div class="config-panel" id="panel-footer" style="display:none">
        <div class="config-field">
          <label style="display:flex;align-items:center;gap:8px;font-size:13px;color:var(--text2);cursor:pointer">
            <input type="checkbox" id="cfg-footer-enabled"> Показывать футер
          </label>
        </div>
        <div class="config-field" style="margin-top:12px">
          <label>HTML футера</label>
          <textarea id="cfg-footer-html" class="cfg-input" rows="3" style="font-family:monospace;resize:vertical"></textarea>
        </div>
      </div>
      <div class="config-panel" id="panel-contacts" style="display:none">
        <div class="config-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
          <div class="config-field">
            <label>Telegram (админ)</label>
            <input type="text" id="cfg-contact-telegram" class="cfg-input">
          </div>
          <div class="config-field">
            <label>Макс (админ)</label>
            <input type="text" id="cfg-contact-max" class="cfg-input">
          </div>
          <div class="config-field">
            <label>Telegram (новости)</label>
            <input type="text" id="cfg-contact-tgnews" class="cfg-input">
          </div>
          <div class="config-field">
            <label>Макс (новости)</label>
            <input type="text" id="cfg-contact-maxnews" class="cfg-input">
          </div>
          <div class="config-field" style="grid-column:1/-1">
            <label>Телефон</label>
            <input type="text" id="cfg-contact-phone" class="cfg-input">
          </div>
        </div>
      </div>
      <div class="config-panel" id="panel-booking" style="display:none">
        <div class="config-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
          <div class="config-field">
            <label>iOS App Store</label>
            <input type="text" id="cfg-book-ios" class="cfg-input">
          </div>
          <div class="config-field">
            <label>Android Google Play</label>
            <input type="text" id="cfg-book-android" class="cfg-input">
          </div>
          <div class="config-field">
            <label>RuStore</label>
            <input type="text" id="cfg-book-rustore" class="cfg-input">
          </div>
          <div class="config-field">
            <label>Веб-версия</label>
            <input type="text" id="cfg-book-web" class="cfg-input">
          </div>
        </div>
      </div>
    </div>
    <div class="modal-actions">
      <button class="btn" onclick="closeConfig()">Отмена</button>
      <button class="btn btn-primary" onclick="saveConfig()"><i data-lucide="save" style="width:14px;height:14px"></i> Сохранить</button>
    </div>
  </div>
</div>

<!-- Modal: Удаление -->
<div id="delModal" class="del-modal-overlay" onclick="if(event.target===this)closeDeleteModal()">
  <div class="del-modal-content" onclick="event.stopPropagation()">
    <h3>Удаление секции</h3>
    <p>Точно уверены, что хотите удалить секцию <strong class="del-title-text" id="delTitle"></strong>?<br><br>Это действие <strong style="color:var(--red)">нельзя отменить</strong>.</p>
    <div style="display:flex;gap:10px;justify-content:flex-end">
      <button class="btn" onclick="closeDeleteModal()">Отмена</button>
      <button class="btn btn-danger" onclick="confirmDelete()"><i data-lucide="trash-2" style="width:14px;height:14px"></i> Удалить</button>
    </div>
  </div>
</div>

<!-- Modal: Выбор иконки -->
<div id="iconModal" class="modal-overlay modal" style="z-index:3000" onclick="if(event.target===this)closeIconPicker()">
  <div class="modal-content" onclick="event.stopPropagation()" style="width:500px;max-width:92vw">
    <h3>Выберите иконку</h3>
    <input type="text" id="iconSearch" class="cfg-input" style="margin-bottom:8px" placeholder="Поиск..." oninput="filterIcons()" autofocus>
    <div id="iconGrid" class="icon-picker-grid"></div>
    <div id="iconCount" class="icon-picker-count" style="font-size:11px;color:var(--text3);margin-top:6px;text-align:center"></div>
    <div class="modal-actions">
      <button class="btn" onclick="closeIconPicker()">Отмена</button>
    </div>
  </div>
</div>

<!-- Modal: Редактирование секции -->
<div id="editModal" class="modal-overlay modal" onclick="if(event.target===this)closeEditModal()">
  <div class="modal-content" onclick="event.stopPropagation()">
    <h3>Редактировать секцию</h3>
    <div id="editForm">
      <div class="config-field">
        <label>Название</label>
        <input type="text" id="edit-title" class="cfg-input">
      </div>
      <div class="config-field" style="margin-top:12px">
        <label>Иконка (lucide)</label>
        <div style="display:flex;gap:8px;align-items:center">
          <input type="text" id="edit-icon" class="cfg-input" style="flex:1" placeholder="home, calendar, users...">
          <button class="btn btn-xs" onclick="openIconPicker()" type="button" style="padding:6px 10px;background:var(--green-light);color:var(--green);border:1px solid var(--green);white-space:nowrap;flex-shrink:0">Выбрать</button>
          <span id="edit-icon-preview" style="width:36px;height:36px;border-radius:8px;background:var(--bg2);color:var(--text2);display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0">❓</span>
        </div>
        <div style="font-size:11px;color:var(--text3);margin-top:4px">Оставьте пустым — будет ❓</div>
      </div>
      <div class="config-field" style="margin-top:12px">
        <label>Краткое описание</label>
        <input type="text" id="edit-desc" class="cfg-input" placeholder="Пошаговая инструкция">
      </div>
      <div class="config-field" style="margin-top:12px">
        <label>Режим открытия</label>
        <select id="edit-openMode" class="cfg-input" style="width:100%;padding:8px 12px">
          <option value="fullscreen">Горизонтально (fullscreen)</option>
          <option value="bottom-sheet">Снизу (bottom-sheet)</option>
        </select>
        <div style="font-size:11px;color:var(--text3);margin-top:4px">Горизонтально — секция выезжает справа. Снизу — выезжает как панель снизу.</div>
      </div>
    </div>
    <div class="modal-actions">
      <button class="btn" onclick="closeEditModal()">Отмена</button>
      <button class="btn btn-primary" onclick="saveEdit()"><i data-lucide="save" style="width:14px;height:14px"></i> Сохранить</button>
    </div>
  </div>
</div>

<style>
.config-tab{padding:8px 16px;border:none;background:none;color:var(--text2);font-size:13px;font-weight:500;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all 0.2s}
.config-tab:hover{color:var(--green)}
.config-field label{display:block;font-size:12px;color:var(--text3);margin-bottom:4px}
.cfg-input{width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px;transition:border-color 0.2s}
.cfg-input:focus{border-color:var(--green);outline:none;box-shadow:0 0 0 2px var(--green-light)}
.cat-colors{display:flex;gap:6px;align-items:center;flex-shrink:0;padding:0 4px}
.cat-color-swatch{width:22px;height:22px;border-radius:50%;cursor:pointer;border:2px solid transparent;transition:all 0.15s;flex-shrink:0}
.cat-color-swatch:hover{transform:scale(1.3);border-color:var(--green)}
.cat-color-swatch.active{border-color:#fff;box-shadow:0 0 0 2px rgba(0,0,0,0.3),0 0 0 4px #fff}
.btn-del-cat{width:28px;height:28px;border-radius:6px;border:1px solid var(--red);background:var(--red-light);color:var(--red);font-size:18px;font-weight:700;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0;transition:all 0.2s;line-height:1}
.btn-del-cat:hover{background:var(--red);color:#fff;transform:scale(1.15);box-shadow:0 0 12px rgba(239,68,68,0.4)}
.cat-block{display:flex;align-items:center;gap:10px;padding:10px 14px;background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius-xs);margin-bottom:6px;transition:var(--transition)}
.cat-block:hover{border-color:var(--green);background:var(--surface-hover)}
.cat-block input{flex:1;border:1px solid var(--border);background:var(--surface);color:var(--text);padding:6px 10px;border-radius:6px;font-size:13px;transition:var(--transition)}
.cat-block input:focus{border-color:var(--green);outline:none;box-shadow:0 0 0 2px var(--green-light)}
.cat-block.dragging{opacity:0.3}
.cat-block.drag-over{border-color:var(--green);background:var(--green-light)}
.cat-drag-handle{cursor:grab;color:var(--text3);font-size:14px;padding:4px;flex-shrink:0}
.cat-drag-handle:active{cursor:grabbing}
.cat-drop-indicator{height:2px;background:linear-gradient(90deg,var(--green),var(--green2));border-radius:1px;margin:-5px 0 -4px;position:relative;z-index:5;pointer-events:none}
</style>

<script>
let catNames = {};
let catOrder = [];
let sections = [];
let dragId = null;
let dropTarget = null;
let deleteTargetId = null;
let editTargetId = null;
let configData = null;

function toast(msg, type) {
  const el = document.getElementById('toast');
  el.innerHTML = msg;
  el.className = 'toast show ' + (type || 'success');
  clearTimeout(el._timer);
  el._timer = setTimeout(() => el.classList.remove('show'), 3000);
}

function clearIndicators() { document.querySelectorAll('.drop-indicator').forEach(el => el.remove()); }

function getDropPosition(e, card) {
  const rect = card.getBoundingClientRect();
  return (e.clientY - rect.top) < rect.height / 2 ? 'before' : 'after';
}

async function load() {
  const [sectionsR, catsR] = await Promise.all([
    fetch('./api/sections.php'),
    fetch('./api/categories.php')
  ]);
  sections = await sectionsR.json();
  const categories = await catsR.json();
  catNames = {};
  catOrder = [];
  categories.forEach(c => { catNames[c.id] = c.name; catOrder.push(c.id); });
  document.getElementById('sectionsCount').textContent = sections.length + ' секций';
  document.getElementById('totalCount').textContent = sections.length + ' секций';
  render();
}

function catSections(cat) {
  return sections.filter(s => (s.category || 'main') === cat)
    .sort((a, b) => (a.order || 0) - (b.order || 0));
}

function escapeHtml(t) {
  const d = document.createElement('div');
  d.textContent = t;
  return d.innerHTML;
}

const CAT_COLORS = ['#94A3B8','#3B82F6','#0EA5E9','#82B343','#A3E635'];

function getColorVar(hex) {
  const m = { '#94A3B8':'gray','#3B82F6':'blue','#0EA5E9':'cyan','#82B343':'green','#A3E635':'lime' };
  return m[hex] || 'green';
}

function render() {
  const list = document.getElementById('sections-list');
  let html = '';
  
  catOrder.forEach(cat => {
    const items = catSections(cat);
    const catColor = sections.find(s => (s.category||'main') === cat && s._catColor) ? null : null;
    html += `<div class="cat-section">
      <div class="cat-header" onclick="toggleCat(this)">
        <div class="cat-header-left">
          <span style="color:var(--text3);font-size:12px;transition:transform 0.2s" class="cat-arrow">▶</span>
          <h2>${escapeHtml(catNames[cat]||cat)}</h2>
          <span class="cat-count">${items.length}</span>
        </div>
        <div class="cat-header-right">
          <button class="btn btn-xs btn-success" onclick="event.stopPropagation();addSection('${cat}')">+ Добавить</button>
        </div>
      </div>
      <div class="cat-zone" data-cat="${cat}" ondragover="onZoneDragOver(event)" ondragleave="onZoneDragLeave(event)" ondrop="onDrop(event)">`;

    if (items.length === 0) {
      html += `<div class="placeholder" data-placeholder="${cat}">Перетащите сюда секцию</div>`;
    } else {
      items.forEach(s => {
        const title = s.title || s.id;
        const len = (s.html || '').length;
        const icon = s.icon || 'file-text';
        const iconDisplay = (!icon || icon === 'file-text') ? '❓' : `<i data-lucide="${escapeHtml(icon)}" style="width:14px;height:14px"></i>`;
        const desc = s.menuDesc || '';
        const catOpts = catOrder.map(cid =>
          `<option value="${cid}"${cid === (s.category||'main')?' selected':''}>${escapeHtml(catNames[cid]||cid)}</option>`
        ).join('');
        html += `<div class="section-card" draggable="true" data-id="${s.id}"
          ondragstart="onDragStart(event, '${s.id}')" ondragend="onDragEnd(event)"
          ondragover="onCardDragOver(event)" ondragleave="onCardDragLeave(event)">
          <span class="section-drag-handle">⠿</span>
          <div class="section-info">
            <div class="section-title-text" onclick="openEditModal('${s.id}')" style="cursor:pointer">
              <span style="display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:6px;background:var(--bg2);color:var(--text2);font-size:13px;margin-right:8px">${iconDisplay}</span>
              ${escapeHtml(title)}
              ${desc ? `<br><span style="font-size:11px;color:var(--text3);font-weight:400;margin-left:32px">${escapeHtml(desc)}</span>` : ''}
            </div>
            <div class="section-meta-inline">
              <span class="section-meta">ID: ${s.id} · ${len} симв.</span>
              <select class="cat-select" onchange="changeCategory('${s.id}', this.value)" onclick="event.stopPropagation()">${catOpts}</select>
            </div>
          </div>
          <div class="section-actions">
            <button class="btn btn-xs btn-icon" onclick="openEditModal('${s.id}')" title="Настройки" style="color:var(--green2)"><i data-lucide="settings" style="width:12px;height:12px"></i></button>
            <a class="btn btn-xs btn-icon" href="./editor.html?section=${s.id}" target="_blank" title="Редактировать"><i data-lucide="edit-3" style="width:12px;height:12px"></i></a>
            <button class="btn btn-xs btn-icon" onclick="openDeleteModal('${s.id}')" title="Удалить" style="color:var(--red)"><i data-lucide="trash-2" style="width:12px;height:12px"></i></button>
          </div>
        </div>`;
      });
    }
    html += `</div></div>`;
  });

  list.innerHTML = html;
  try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e) {}
}

function toggleCat(header) {
  const arrow = header.querySelector('.cat-arrow');
  const zone = header.nextElementSibling;
  if (!zone) return;
  if (zone.style.display === 'none') {
    zone.style.display = '';
    if (arrow) arrow.style.transform = 'rotate(0deg)';
  } else {
    zone.style.display = 'none';
    if (arrow) arrow.style.transform = 'rotate(90deg)';
  }
}

// Drag & Drop
function onDragStart(e, id) {
  dragId = id;
  dropTarget = null;
  e.dataTransfer.effectAllowed = 'move';
  e.dataTransfer.setData('text/plain', id);
  setTimeout(() => { const el = e.target.closest('.section-card'); if (el) el.classList.add('dragging'); }, 0);
}

function onDragEnd(e) {
  document.querySelectorAll('.dragging').forEach(el => el.classList.remove('dragging'));
  clearIndicators();
  document.querySelectorAll('.drag-over-zone').forEach(el => el.classList.remove('drag-over-zone'));
  dragId = null; dropTarget = null;
}

function onCardDragOver(e) {
  e.preventDefault();
  e.dataTransfer.dropEffect = 'move';
  const card = e.target.closest('.section-card');
  if (!card || card.dataset.id === dragId) return;
  const zone = card.closest('.cat-zone');
  if (zone) zone.classList.add('drag-over-zone');
  const pos = getDropPosition(e, card);
  const cards = [...zone.querySelectorAll('.section-card:not(.dragging)')];
  const idx = cards.indexOf(card);
  dropTarget = { cat: zone.dataset.cat, index: pos === 'before' ? idx : idx + 1 };
  clearIndicators();
  const div = document.createElement('div'); div.className = 'drop-indicator';
  if (pos === 'before') card.parentNode.insertBefore(div, card);
  else card.parentNode.insertBefore(div, card.nextSibling);
}

function onCardDragLeave(e) {}

function onZoneDragOver(e) {
  e.preventDefault();
  e.dataTransfer.dropEffect = 'move';
  const zone = e.target.closest('.cat-zone');
  if (!zone) return;
  zone.classList.add('drag-over-zone');
  const cards = [...zone.querySelectorAll('.section-card:not(.dragging)')];
  if (cards.length === 0) {
    clearIndicators();
    const div = document.createElement('div'); div.className = 'drop-indicator';
    zone.insertBefore(div, zone.querySelector('.placeholder'));
    dropTarget = { cat: zone.dataset.cat, index: 0 };
  } else if (!dropTarget) {
    clearIndicators();
    const div = document.createElement('div'); div.className = 'drop-indicator';
    zone.appendChild(div);
    dropTarget = { cat: zone.dataset.cat, index: cards.length };
  }
}

function onZoneDragLeave(e) {
  const zone = e.target.closest('.cat-zone');
  if (zone && !zone.contains(e.relatedTarget)) zone.classList.remove('drag-over-zone');
}

async function onDrop(e) {
  e.preventDefault();
  clearIndicators();
  document.querySelectorAll('.drag-over-zone').forEach(el => el.classList.remove('drag-over-zone'));
  const srcId = dragId || e.dataTransfer.getData('text/plain');
  if (!srcId || !dropTarget) return;
  const srcSection = sections.find(s => s.id === srcId);
  if (!srcSection) return;
  const targetCat = dropTarget.cat, targetIndex = dropTarget.index;
  dropTarget = null;
  const oldCategory = srcSection.category || 'main';
  const oldOrder = srcSection.order;
  const others = sections.filter(s => s.id !== srcId);
  const beforeNew = others.filter(s => (s.category || 'main') !== targetCat);
  const inTarget = others.filter(s => (s.category || 'main') === targetCat);
  srcSection.category = targetCat;
  inTarget.splice(targetIndex, 0, srcSection);
  const reindexed = [...beforeNew, ...inTarget];
  reindexed.forEach((s, i) => { s.order = i; });
  sections.length = 0;
  sections.push(...reindexed);
  render();
  try {
    if (oldCategory !== targetCat) {
      const r1 = await fetch('./api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id: srcId, category: targetCat}) });
      if (!(await r1.json()).ok) throw new Error('Category save failed');
    }
    const cats = new Set([oldCategory, targetCat]);
    for (const cat of cats) {
      const items = sections.filter(s => (s.category || 'main') === cat).sort((a, b) => (a.order || 0) - (b.order || 0));
      for (const s of items) {
        const r = await fetch('./api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id: s.id, order: s.order}) });
        if (!(await r.json()).ok) throw new Error('Order save failed');
      }
    }
    toast('✅ Порядок сохранён');
  } catch(err) {
    srcSection.category = oldCategory;
    srcSection.order = oldOrder;
    sections = sections.map(s => s.id === srcId ? srcSection : s);
    render();
    toast('❌ Ошибка: ' + err.message, 'error');
  }
}

async function changeCategory(id, newCat) {
  const s = sections.find(x => x.id === id);
  if (!s) return;
  const oldCat = s.category || 'main';
  s.category = newCat;
  render();
  try {
    const r = await fetch('./api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, category: newCat}) });
    if (!(await r.json()).ok) throw new Error('API error');
    toast('✅ Категория изменена');
  } catch(e) { s.category = oldCat; render(); toast('❌ Ошибка', 'error'); }
}

async function addSection(cat) {
  const id = 'sec-' + Date.now();
  const title = prompt('Название новой секции в «' + (catNames[cat]||cat) + '»:');
  if (!title) return;
  try {
    const r = await fetch('./api/sections.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({
      id, title, category: cat,
      html: '<h2 class="section-title">' + title + '</h2><p>Наполнение...</p>',
      css: '', icon: 'file-text', menuDesc: '',
      order: sections.filter(s => (s.category||'main') === cat).length
    })});
    const data = await r.json();
    if (data.ok) { toast('✅ Секция создана'); await load(); window.open('./editor.html?section=' + id, '_blank'); }
    else toast('❌ Ошибка создания', 'error');
  } catch(e) { toast('❌ Ошибка соединения', 'error'); }
}

// Edit
function openEditModal(id) {
  const s = sections.find(x => x.id === id);
  if (!s) return;
  editTargetId = id;
  document.getElementById('edit-title').value = s.title || '';
  const icon = s.icon || 'file-text';
  document.getElementById('edit-icon').value = icon === 'file-text' ? '' : icon;
  document.getElementById('edit-desc').value = s.menuDesc || '';
  document.getElementById('edit-openMode').value = s.openMode || 'fullscreen';
  const preview = document.getElementById('edit-icon-preview');
  preview.innerHTML = (!icon || icon === 'file-text') ? '❓' : `<i data-lucide="${escapeHtml(icon)}" style="width:16px;height:16px"></i>`;
  try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(ex) {}
  document.getElementById('editModal').classList.add('active');
}

function closeEditModal() { document.getElementById('editModal').classList.remove('active'); editTargetId = null; }

document.addEventListener('input', function(e) {
  if (e.target && e.target.id === 'edit-icon') {
    const preview = document.getElementById('edit-icon-preview');
    const val = e.target.value.trim();
    preview.innerHTML = val ? `<i data-lucide="${escapeHtml(val)}" style="width:16px;height:16px"></i>` : '❓';
    try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(ex) {}
  }
});

async function saveEdit() {
  if (!editTargetId) return;
  const id = editTargetId;
  const title = document.getElementById('edit-title').value.trim();
  const iconRaw = document.getElementById('edit-icon').value.trim();
  const icon = iconRaw || 'file-text';
  const menuDesc = document.getElementById('edit-desc').value.trim();
  const openMode = document.getElementById('edit-openMode').value;
  try {
    const r = await fetch('./api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, title, icon, menuDesc, openMode}) });
    if ((await r.json()).ok) { toast('✅ Секция обновлена'); closeEditModal(); await load(); await rebuild(); }
    else toast('❌ Ошибка', 'error');
  } catch(e) { toast('❌ Ошибка соединения', 'error'); }
}

// Delete
function openDeleteModal(id) {
  const s = sections.find(x => x.id === id);
  if (!s) return;
  deleteTargetId = id;
  document.getElementById('delTitle').textContent = s.title || s.id;
  document.getElementById('delModal').classList.add('active');
}

function closeDeleteModal() { document.getElementById('delModal').classList.remove('active'); deleteTargetId = null; }

async function confirmDelete() {
  if (!deleteTargetId) return;
  const id = deleteTargetId;
  closeDeleteModal();
  try {
    const r = await fetch('./api/sections.php?id=' + id, { method: 'DELETE' });
    if ((await r.json()).ok) { toast('✅ Секция удалена'); await load(); await rebuild(); }
    else toast('❌ Ошибка', 'error');
  } catch(e) { toast('❌ Ошибка соединения', 'error'); }
}

// Build
async function rebuild() {
  const btn = document.querySelector('.btn-success');
  btn.innerHTML = '<i data-lucide="clock" style="width:14px;height:14px"></i> Собираю...'; try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e){};
  btn.classList.add('loading');
  try {
    const r = await fetch('./api/build.php');
    const data = await r.json();
    const sizeKB = Math.round((data.size||0)/1024);
    toast('✅ Сайт собран: ' + sizeKB + ' KB');
    btn.textContent = '✅ ' + sizeKB + ' KB';
    setTimeout(() => { btn.innerHTML = '<i data-lucide="refresh-cw" style="width:14px;height:14px"></i> Собрать сайт'; try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e){}; btn.classList.remove('loading'); }, 2500);
  } catch(e) { btn.textContent = '❌ Ошибка'; setTimeout(() => { btn.innerHTML = '<i data-lucide="refresh-cw" style="width:14px;height:14px"></i> Собрать сайт'; try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e){}; btn.classList.remove('loading'); }, 2500); }
}

// Categories
async function openCategories() { document.getElementById('catModal').classList.add('active'); await renderCategories(); }
function closeCategories() { document.getElementById('catModal').classList.remove('active'); }

async function renderCategories() {
  const r = await fetch('./api/categories.php');
  const cats = await r.json();
  const list = document.getElementById('catList');
  list.innerHTML = cats.map(c =>
    `<div class="cat-block" draggable="true" data-id="${c.id}"
        ondragstart="catDragStart(event,'${c.id}')" ondragend="catDragEnd(event)"
        ondragover="catDragOver(event)" ondragleave="catDragLeave(event)" ondrop="catDrop(event)">
      <span class="cat-drag-handle">⠿</span>
      <input type="text" value="${escapeHtml(c.name)}" onchange="updateCategory('${c.id}', this.value)" />
      <span class="cat-colors">${CAT_COLORS.map(h => `<span class="cat-color-swatch${c.color===h?' active':''}" style="background:${h}" onclick="updateCategoryColor('${c.id}','${h}',event)"></span>`).join('')}</span>
      <button class="btn-del-cat" onclick="deleteCategory('${c.id}')" title="Удалить категорию">×</button>
    </div>`
  ).join('');
}

let catDragId = null;

function catDragStart(e, id) {
  catDragId = id;
  e.dataTransfer.effectAllowed = 'move';
  e.dataTransfer.setData('text/plain', id);
  setTimeout(() => { const el = e.target.closest('.cat-block'); if (el) el.classList.add('dragging'); }, 0);
}

function catDragEnd(e) {
  document.querySelectorAll('.cat-block.dragging').forEach(el => el.classList.remove('dragging'));
  document.querySelectorAll('.cat-block.drag-over').forEach(el => el.classList.remove('drag-over'));
  document.querySelectorAll('.cat-drop-indicator').forEach(el => el.remove());
  catDragId = null;
}

function catDragOver(e) {
  e.preventDefault();
  e.dataTransfer.dropEffect = 'move';
  const block = e.target.closest('.cat-block');
  if (!block || block.dataset.id === catDragId) return;
  block.classList.add('drag-over');
  clearCatIndicators();
  const rect = block.getBoundingClientRect();
  const y = e.clientY - rect.top;
  const div = document.createElement('div'); div.className = 'cat-drop-indicator';
  block.parentNode.insertBefore(div, y < rect.height/2 ? block : block.nextSibling);
}

function catDragLeave(e) {
  const block = e.target.closest('.cat-block');
  if (block && !block.contains(e.relatedTarget)) block.classList.remove('drag-over');
}

function clearCatIndicators() { document.querySelectorAll('.cat-drop-indicator').forEach(el => el.remove()); }

async function catDrop(e) {
  e.preventDefault();
  const id = catDragId;
  const indicator = document.querySelector('.cat-drop-indicator');
  const beforeEl = indicator ? indicator.nextSibling : null;
  catDragEnd(e);
  if (!id || !indicator) return;
  const srcBlock = document.querySelector(`.cat-block[data-id="${id}"]`);
  if (!srcBlock) return;
  const parent = srcBlock.parentNode;
  if (beforeEl && beforeEl.parentNode === parent) parent.insertBefore(srcBlock, beforeEl);
  else parent.appendChild(srcBlock);
  const blocks = [...parent.querySelectorAll('.cat-block')];
  const cats = blocks.map((b, i) => ({ id: b.dataset.id, name: b.querySelector('input').value, order: i }));
  try {
    const r = await fetch('./api/categories.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(cats) });
    if ((await r.json()).ok) { toast('✅ Порядок категорий сохранён'); load(); }
    else toast('❌ Ошибка', 'error');
  } catch(e) { toast('❌ Ошибка соединения', 'error'); }
}

async function updateCategory(id, name) {
  await fetch('./api/categories.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, name}) });
  load();
}

async function updateCategoryColor(id, color, e) {
  e.stopPropagation();
  await fetch('./api/categories.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, color}) });
  document.querySelectorAll('.cat-color-swatch').forEach(el => el.classList.remove('active'));
  e.target.classList.add('active');
  load();
}

async function deleteCategory(id) {
  if (!confirm('Удалить категорию «' + (catNames[id]||id) + '»?')) return;
  await fetch('./api/categories.php?id=' + id, {method: 'DELETE'});
  await renderCategories();
  load();
}

async function addCategory() {
  const id = 'cat-' + Date.now();
  const name = prompt('Название новой категории:');
  if (!name) return;
  await fetch('./api/categories.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, name}) });
  await renderCategories();
  load();
}

// Config
async function openConfig() {
  document.getElementById('configModal').classList.add('active');
  try {
    const r = await fetch('./api/config.php');
    configData = await r.json();
    document.getElementById('cfg-schoolName').value = configData.header?.schoolName || '';
    document.getElementById('cfg-subtitle').value = configData.header?.subtitle || '';
    document.getElementById('cfg-logo').value = configData.header?.logo || '';
    updateLogoPreview();
    document.getElementById('cfg-footer-enabled').checked = configData.footer?.enabled !== false;
    document.getElementById('cfg-footer-html').value = configData.footer?.html || '';
    const ct = configData.contacts || {};
    document.getElementById('cfg-contact-telegram').value = ct.telegramUrl || '';
    document.getElementById('cfg-contact-max').value = ct.maxUrl || '';
    document.getElementById('cfg-contact-tgnews').value = ct.telegramNewsUrl || '';
    document.getElementById('cfg-contact-maxnews').value = ct.maxNewsUrl || '';
    document.getElementById('cfg-contact-phone').value = ct.phone || '';
    const bk = configData.booking || {};
    document.getElementById('cfg-book-ios').value = bk.ios || '';
    document.getElementById('cfg-book-android').value = bk.android || '';
    document.getElementById('cfg-book-rustore').value = bk.rustore || '';
    document.getElementById('cfg-book-web').value = bk.web || '';
  } catch(e) { toast('❌ Ошибка загрузки конфига', 'error'); }
}

function closeConfig() { document.getElementById('configModal').classList.remove('active'); }

function switchConfigTab(tab) {
  document.querySelectorAll('.config-tab').forEach(t => {
    t.style.color = t.dataset.tab === tab ? 'var(--green)' : 'var(--text2)';
    t.style.borderBottomColor = t.dataset.tab === tab ? 'var(--green)' : 'transparent';
  });
  document.querySelectorAll('.config-panel').forEach(p => {
    p.style.display = p.id === 'panel-' + tab ? '' : 'none';
  });
}

document.getElementById('cfg-logo').addEventListener('input', updateLogoPreview);
function updateLogoPreview() {
  const val = document.getElementById('cfg-logo').value;
  document.getElementById('logoPreview').innerHTML = val || '<span style="color:var(--text3);font-size:13px">Вставьте SVG логотипа для предпросмотра</span>';
}

async function saveConfig() {
  const config = {
    header: { logo: document.getElementById('cfg-logo').value, schoolName: document.getElementById('cfg-schoolName').value, subtitle: document.getElementById('cfg-subtitle').value },
    footer: { enabled: document.getElementById('cfg-footer-enabled').checked, html: document.getElementById('cfg-footer-html').value },
    contacts: {
      title: 'Связаться с нами',
      responseTime: 'Отвечаем ежедневно с <strong>10:00</strong> до <strong>21:00</strong>, обычно в течение часа.',
      description: 'Выберите удобный способ связи:',
      telegramUrl: document.getElementById('cfg-contact-telegram').value,
      maxUrl: document.getElementById('cfg-contact-max').value,
      phone: document.getElementById('cfg-contact-phone').value,
      newsTitle: 'Подпишитесь на новости школы',
      newsDesc: 'Новости школы и важные уведомления:',
      telegramNewsUrl: document.getElementById('cfg-contact-tgnews').value,
      maxNewsUrl: document.getElementById('cfg-contact-maxnews').value,
      urgentNote: 'Если вопрос срочный — позвоните: <strong><a href="tel:' + document.getElementById('cfg-contact-phone').value + '" style="color:inherit;">' + document.getElementById('cfg-contact-phone').value + '</a></strong>'
    },
    booking: {
      title: 'Система бронирования',
      description: 'Выберите удобный способ доступа к системе бронирования школы тенниса «Эйс»:',
      ios: document.getElementById('cfg-book-ios').value,
      android: document.getElementById('cfg-book-android').value,
      rustore: document.getElementById('cfg-book-rustore').value,
      web: document.getElementById('cfg-book-web').value,
      note: 'После установки приложения или перехода в веб-версию зарегистрируйтесь или войдите в свой аккаунт, чтобы записаться на тренировку, приобрести абонемент или сертификат.'
    }
  };
  try {
    const r = await fetch('./api/config.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(config) });
    if ((await r.json()).ok) { toast('✅ Настройки сохранены!'); closeConfig(); }
    else toast('❌ Ошибка сохранения', 'error');
  } catch(e) { toast('❌ Ошибка соединения', 'error'); }
}

// ─── Icon Picker ───
const ALL_ICONS = ['file-text','info','calendar','target','dollar-sign','users','award','clock','shield','book-open','phone','mail','map-pin','chevron-down','zap','star','heart','shopping-bag','credit-card','smartphone','globe','image','video','headphones','alert-triangle','check-circle','help-circle','arrow-right','arrow-left','arrow-up','arrow-down','external-link','home','menu','search','plus','minus','x','check','edit-3','trash-2','settings','copy','save','refresh-cw','list','check-square','message-square','message-circle','send','share-2','bell','user','user-plus','user-minus','user-check','user-x','activity','trophy','flag','thumbs-up','crown','medal','trending-up','map','navigation','compass','grid','columns','layout','sidebar','maximize-2','minimize-2','sun','moon','eye','eye-off','lock','unlock','camera','monitor','tablet','wifi','bluetooth','circle','square','triangle','bar-chart-3','pie-chart','tag','tags','folder','folder-open','clipboard','edit-2','edit','pencil','pen-tool','eraser','brush','palette','paint-bucket','layers','archive','download','upload','refresh-ccw','rotate-cw','rotate-ccw','undo','redo','repeat','repeat-1','shuffle','play','pause','stop','skip-back','skip-forward','volume','volume-1','volume-2','volume-x','mic','mic-off','music','music-2','film','radio','tv','watch','battery','battery-charging','battery-full','battery-low','battery-medium','cpu','hard-drive','database','server','terminal','code','github','twitter','facebook','instagram','linkedin','at-sign','mail-check','mail-plus','mail-minus','mail-x','mail-open','phone-call','phone-forwarded','phone-incoming','phone-missed','phone-off','phone-outgoing','log-in','log-out','printer','scissors','link','link-2','unlink','paperclip','anchor','umbrella','coffee','gift','package','truck','shopping-cart','bookmark','book','bookmark-plus','bookmark-minus','alert-circle','alert-octagon','x-circle','x-square','plus-circle','plus-square','minus-circle','minus-square','slash','percent','asterisk','hash','bold','italic','underline','strikethrough','type','shield-alert','shield-check','shield-off','thumbs-down','smile','frown','meh','laugh','accessibility','airplay','feather','flower-2','leaf','tree-pine','tree-deciduous','cherry','grape','apple','banana','citrus','egg','wheat','carrot','sandwich','pizza','wine','beer','cup-soda','thermometer','droplet','droplets','wind','cloud','cloud-rain','cloud-snow','cloud-lightning','cloud-sun','cloud-moon','sunrise','sunset','navigation-2','map-pin-off','crosshair','bar-chart-2','bar-chart-horizontal','line-chart','area-chart','trending-down','user-cog','bell-off','bell-ring','bell-plus','bell-minus','mail-question','mail-search','file','file-plus','file-minus','file-check','file-x','file-search','file-edit','file-image','file-video','file-audio','file-code','folder-plus','folder-minus','folder-check','folder-x'];

function openIconPicker() {
  document.getElementById('iconModal').classList.add('active');
  renderIcons(ALL_ICONS);
  document.getElementById('iconSearch').value = '';
  setTimeout(() => document.getElementById('iconSearch').focus(), 100);
}

function closeIconPicker() {
  document.getElementById('iconModal').classList.remove('active');
}

function renderIcons(icons) {
  const grid = document.getElementById('iconGrid');
  const current = document.getElementById('edit-icon').value;
  grid.innerHTML = icons.map(name => {
    const active = name === current ? ' active' : '';
    return '<div class="icon-picker-item' + active + '" data-icon="' + name + '" onclick="selectIcon(\'' + name + '\')" title="' + name + '"><i data-lucide="' + name + '" style="width:18px;height:18px"></i></div>';
  }).join('');
  document.getElementById('iconCount').textContent = icons.length + ' иконок';
  try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e) {}
}

function filterIcons() {
  const q = document.getElementById('iconSearch').value.toLowerCase();
  renderIcons(ALL_ICONS.filter(name => name.includes(q)));
}

function selectIcon(name) {
  document.getElementById('edit-icon').value = name;
  const preview = document.getElementById('edit-icon-preview');
  preview.innerHTML = '<i data-lucide="' + escapeHtml(name) + '" style="width:16px;height:16px"></i>';
  try { lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"}); } catch(e) {}
  closeIconPicker();
}

load();
</script>
</body>
</html>