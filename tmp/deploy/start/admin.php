<?php
header('Cache-Control: no-cache, no-store, must-revalidate');
header('Pragma: no-cache');
header('Expires: 0');

// ===== Аутентификация =====
session_start();
require_once __DIR__ . '/data/auth.php';

$loggedIn = !empty($_SESSION['admin_logged_in']) && $_SESSION['admin_logged_in'] === true;

// Logout
if (isset($_GET['logout'])) {
    session_destroy();
    header('Location: ' . strtok($_SERVER['REQUEST_URI'], '?'));
    exit;
}

// Login
if (!$loggedIn && $_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['password'])) {
    if (hash('sha256', $_POST['password']) === $admin_password_hash) {
        $_SESSION['admin_logged_in'] = true;
        session_regenerate_id(true);
        header('Location: ' . strtok($_SERVER['REQUEST_URI'], '?'));
        exit;
    }
    $loginError = 'Неверный пароль';
}

// Показываем форму входа, если не авторизован
if (!$loggedIn):
?><!DOCTYPE html><html lang="ru">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Вход — Админ-панель Теннисной школы «Эйс»</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif;background:#0F172A;color:#F1F5F9;min-height:100vh;display:flex;align-items:center;justify-content:center}
.login-box{background:#1E293B;border-radius:16px;padding:40px;width:360px;max-width:90vw;border:1px solid #334155;box-shadow:0 8px 32px rgba(0,0,0,0.5)}
.login-box h1{font-size:18px;font-weight:600;margin-bottom:8px;display:flex;align-items:center;gap:10px}
.login-box p{font-size:13px;color:#64748B;margin-bottom:20px}
.login-box label{display:block;font-size:12px;color:#94A3B8;margin-bottom:4px}
.login-box input[type=password]{width:100%;padding:10px 14px;border-radius:8px;border:1px solid #334155;background:#0F172A;color:#F1F5F9;font-size:14px;outline:none;transition:border-color 0.2s}
.login-box input[type=password]:focus{border-color:#82B343;box-shadow:0 0 0 2px rgba(130,179,67,0.15)}
.login-box button{width:100%;margin-top:16px;padding:10px;border-radius:8px;border:none;background:linear-gradient(135deg,#82B343,#6A9635);color:#fff;font-size:14px;font-weight:500;cursor:pointer;transition:all 0.2s}
.login-box button:hover{box-shadow:0 0 16px rgba(130,179,67,0.3)}
.error{color:#EF4444;font-size:13px;margin-top:8px;text-align:center}
.login-box .hint{font-size:11px;color:#475569;margin-top:12px;text-align:center}
</style></head>
<body><div class="login-box">
<h1><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#82B343" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg> Админ-панель</h1>
<p>Введите пароль для доступа к управлению сайтом</p>
<form method="post">
<label>Пароль</label>
<input type="password" name="password" placeholder="••••••••" autofocus>
<?php if (!empty($loginError)): ?>
<div class="error"><?= htmlspecialchars($loginError) ?></div>
<?php endif; ?>
<button type="submit">Войти</button>
</form>
<div class="hint">Пароль можно изменить в data/auth.php</div>
</div></body></html>
<?php exit; endif; ?>

<!DOCTYPE html><html lang="ru">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>CMS — Стартовая страница Теннисной школы «Эйс»</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="admin.css">
<style>
.section-list-icon{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:6px;background:var(--green-light);color:var(--green);font-size:12px;margin-right:8px;flex-shrink:0}
.cat-arrow{color:var(--text3);font-size:12px;transition:transform 0.2s;display:inline-flex;align-items:center}
</style>
<script src="js/lucide.min.js">
</script>
</head>
<body>

<div class="app">
  <aside class="sidebar">
    <div class="sidebar-header">
      <div class="sidebar-logo">
        <div class="sidebar-logo-icon"><i data-lucide="target" style="width:22px;height:22px"></i></div>
        <div>
          <div class="sidebar-logo-text">Теннисная школа «Эйс»</div>
          <div class="sidebar-logo-sub">Стартовая страница школы</div>
        </div>
      </div>
    </div>
    <nav class="sidebar-nav">
      <button class="nav-item active" onclick="document.getElementById('sections-list').scrollIntoView({behavior:'smooth'})">
        <span class="nav-icon"><i data-lucide="file-text" style="width:18px;height:18px"></i></span> Секции
      </button>
      <button class="nav-item" onclick="openCategories()">
        <span class="nav-icon"><i data-lucide="tag" style="width:18px;height:18px"></i></span> Категории
      </button>
      <button class="nav-item" onclick="openConfig()">
        <span class="nav-icon"><i data-lucide="settings" style="width:18px;height:18px"></i></span> Настройки сайта
      </button>
      <a class="nav-item" href="editor.html" target="_blank">
        <span class="nav-icon"><i data-lucide="pen" style="width:18px;height:18px"></i></span> Редактор
      </a>
      <a class="nav-item" href="output/index.html" target="_blank">
        <span class="nav-icon"><i data-lucide="globe" style="width:18px;height:18px"></i></span> Сайт
      </a>
    </nav>
    <div class="status-bar">
      <span class="status-badge online"><span class="status-dot"></span> Система активна</span>
      <span id="sectionsCount"><i data-lucide="layers" style="width:10px;height:10px"></i> 0 секций</span>
      <a href="?logout=1" style="color:var(--text3);font-size:10px;text-decoration:none;display:inline-flex;align-items:center;gap:3px" title="Выйти"><i data-lucide="log-out" style="width:10px;height:10px"></i></a>
    </div>
  </aside>

  <main class="main">
    <div class="top-bar">
      <h1>Секции <small id="totalCount">страницы</small></h1>
      <div class="top-actions">
        <button class="btn btn-success" onclick="rebuild()"><i data-lucide="refresh-cw" style="width:16px;height:16px"></i> Собрать сайт</button>
        <button class="btn btn-primary" onclick="openConfig()"><i data-lucide="settings" style="width:16px;height:16px"></i> Настройки</button>
        <a class="btn" href="editor.html" target="_blank" style="background:linear-gradient(135deg,#7C3AED,#A855F7);color:#fff;border-color:transparent"><i data-lucide="pen" style="width:16px;height:16px"></i> Редактор</a>
        <a class="btn" href="output/index.html" target="_blank"><i data-lucide="globe" style="width:16px;height:16px"></i> Сайт</a>
      </div>
    </div>

    <div id="sections-list">
      <div style="text-align:center;padding:60px 20px;color:var(--text3)">
        <div style="font-size:28px;margin-bottom:12px;color:var(--brand)"><i data-lucide="loader" style="width:32px;height:32px" class="spin"></i></div>
        Загрузка секций...
      </div>
    </div>

    <div id="toast" class="toast"></div>
  </main>
</div>

<!-- Modal: Категории -->
<div id="catModal" class="modal-overlay modal" onclick="if(event.target===this)closeCategories()">
  <div class="modal-content" onclick="event.stopPropagation()">
    <h3><i data-lucide="tag" style="width:18px;height:18px"></i> Категории</h3>
    <div id="catList" style="margin-bottom:12px"></div>
    <div>
      <button class="btn btn-sm btn-success" onclick="addCategory()"><i data-lucide="plus" style="width:14px;height:14px"></i> Добавить</button>
    </div>
    <div class="modal-actions">
      <button class="btn" onclick="closeCategories()">Закрыть</button>
    </div>
  </div>
</div>

<!-- Modal: Настройки сайта -->
<div id="configModal" class="modal-overlay modal" onclick="if(event.target===this)closeConfig()">
  <div class="modal-content" onclick="event.stopPropagation()" style="width:700px;max-width:95vw">
    <h3><i data-lucide="settings" style="width:18px;height:18px"></i> Настройки сайта</h3>

    <div style="margin-bottom:16px">
      <div class="config-tabs" style="display:flex;gap:4px;border-bottom:2px solid var(--border);margin-bottom:16px">
        <button class="config-tab active" data-tab="header" onclick="switchConfigTab('header')" style="padding:8px 16px;border:none;background:none;color:var(--text2);font-size:13px;font-weight:500;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all 0.2s">Шапка</button>
        <button class="config-tab" data-tab="footer" onclick="switchConfigTab('footer')" style="padding:8px 16px;border:none;background:none;color:var(--text2);font-size:13px;font-weight:500;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all 0.2s">Футер</button>
        <button class="config-tab" data-tab="contacts" onclick="switchConfigTab('contacts')" style="padding:8px 16px;border:none;background:none;color:var(--text2);font-size:13px;font-weight:500;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all 0.2s">Контакты</button>
        <button class="config-tab" data-tab="booking" onclick="switchConfigTab('booking')" style="padding:8px 16px;border:none;background:none;color:var(--text2);font-size:13px;font-weight:500;cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-2px;transition:all 0.2s">Бронирование</button>
      </div>

      <!-- Header -->
      <div class="config-panel" id="panel-header">
        <div class="config-field">
          <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Название школы</label>
          <input type="text" id="cfg-schoolName" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px">
        </div>
        <div class="config-field" style="margin-top:12px">
          <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Подзаголовок</label>
          <input type="text" id="cfg-subtitle" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px">
        </div>
        <div class="config-field" style="margin-top:12px">
          <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">SVG логотипа (вставьте код SVG)</label>
          <textarea id="cfg-logo" class="cfg-input" rows="5" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px;font-family:monospace;resize:vertical"></textarea>
          <div style="margin-top:8px;padding:8px 12px;background:var(--bg);border-radius:8px;border:1px solid var(--border)" id="logoPreview"></div>
        </div>
      </div>

      <!-- Footer -->
      <div class="config-panel" id="panel-footer" style="display:none">
        <div class="config-field">
          <label style="display:flex;align-items:center;gap:8px;font-size:13px;color:var(--text2);cursor:pointer">
            <input type="checkbox" id="cfg-footer-enabled"> Показывать футер
          </label>
        </div>
        <div class="config-field" style="margin-top:12px">
          <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">HTML футера</label>
          <textarea id="cfg-footer-html" class="cfg-input" rows="3" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px;font-family:monospace;resize:vertical"></textarea>
        </div>
      </div>

      <!-- Contacts -->
      <div class="config-panel" id="panel-contacts" style="display:none">
        <div class="config-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Telegram (админ)</label>
            <input type="text" id="cfg-contact-telegram" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Макс (админ)</label>
            <input type="text" id="cfg-contact-max" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Telegram (новости)</label>
            <input type="text" id="cfg-contact-tgnews" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Макс (новости)</label>
            <input type="text" id="cfg-contact-maxnews" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field" style="grid-column:1/-1">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Телефон</label>
            <input type="text" id="cfg-contact-phone" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
        </div>
      </div>

      <!-- Booking -->
      <div class="config-panel" id="panel-booking" style="display:none">
        <div class="config-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">iOS App Store</label>
            <input type="text" id="cfg-book-ios" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Android Google Play</label>
            <input type="text" id="cfg-book-android" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">RuStore</label>
            <input type="text" id="cfg-book-rustore" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
          <div class="config-field">
            <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Веб-версия</label>
            <input type="text" id="cfg-book-web" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px">
          </div>
        </div>
      </div>
    </div>

    <div class="modal-actions">
      <button class="btn" onclick="closeConfig()">Отмена</button>
      <button class="btn btn-primary" onclick="saveConfig()"><i data-lucide="save" style="width:16px;height:16px"></i> Сохранить настройки</button>
    </div>
  </div>
</div>

<!-- Modal: Удаление -->
<div id="delModal" class="del-modal-overlay" onclick="if(event.target===this)closeDeleteModal()">
  <div class="del-modal-content" onclick="event.stopPropagation()">
    <h3><i data-lucide="trash-2" style="width:18px;height:18px"></i> Удаление секции</h3>
    <p>
      Точно уверены, что хотите удалить секцию<br>
      <strong class="del-title-text" id="delTitle"></strong>?<br><br>
      Это действие <strong style="color:var(--red)">нельзя отменить</strong>.
    </p>
    <div style="display:flex;gap:10px;justify-content:flex-end">
      <button class="btn" onclick="closeDeleteModal()">Отмена</button>
      <button class="btn btn-danger" onclick="confirmDelete()"><i data-lucide="trash-2" style="width:16px;height:16px"></i> Удалить</button>
    </div>
  </div>
</div>

<!-- Icon Picker Modal -->
<div id="iconModal" class="modal-overlay modal" style="z-index:3000" onclick="if(event.target===this)closeIconPicker()">
  <div class="modal-content" onclick="event.stopPropagation()" style="width:500px;max-width:92vw">
    <h3><i data-lucide="palette" style="width:18px;height:18px"></i> Выберите иконку</h3>
    <input type="text" id="iconSearch" class="icon-search" placeholder="Поиск иконок..." oninput="filterIcons()" autofocus>
    <div id="iconGrid" class="icon-picker-grid"></div>
    <div id="iconCount" class="icon-picker-count"></div>
    <div class="modal-actions">
      <button class="btn" onclick="closeIconPicker()">Отмена</button>
    </div>
  </div>
</div>

<!-- Modal: Редактирование секции (иконка + описание) -->
<div id="editModal" class="modal-overlay modal" onclick="if(event.target===this)closeEditModal()">
  <div class="modal-content" onclick="event.stopPropagation()">
    <h3><i data-lucide="pen" style="width:18px;height:18px"></i> Редактировать секцию</h3>
    <div id="editForm">
      <div class="config-field">
        <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Название</label>
        <input type="text" id="edit-title" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px">
      </div>
      <div class="config-field" style="margin-top:12px">
        <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Иконка (lucide icon name)</label>
        <div style="display:flex;gap:8px;align-items:center">
          <input type="text" id="edit-icon" class="cfg-input" style="flex:1;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px">
          <button class="btn btn-xs" onclick="openIconPicker()" type="button" style="padding:8px 12px;background:var(--green-light);color:var(--green);border:1px solid var(--green);white-space:nowrap;flex-shrink:0;display:inline-flex;align-items:center;gap:6px"><span id="edit-icon-current"><i data-lucide="file-text" style="width:16px;height:16px"></i></span> <i data-lucide="palette" style="width:14px;height:14px"></i></button>
          
        </div>
      </div>
      <div class="config-field" style="margin-top:12px">
        <label style="display:block;font-size:12px;color:var(--text3);margin-bottom:4px">Краткое описание (мелкий текст под названием в меню)</label>
        <input type="text" id="edit-desc" class="cfg-input" style="width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:14px" placeholder="Например: Пошаговая инструкция">
      </div>
    </div>
    <div class="modal-actions">
      <button class="btn" onclick="closeEditModal()">Отмена</button>
      <button class="btn btn-primary" onclick="saveEdit()"><i data-lucide="save" style="width:16px;height:16px"></i> Сохранить</button>
    </div>
  </div>
</div>

<script>
let catNames = {};
let catColors = {};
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
  el._timer = setTimeout(() => el.classList.remove('show'), 2500);
}

function clearIndicators() {
  document.querySelectorAll('.drop-indicator').forEach(el => el.remove());
}

function getDropPosition(e, card) {
  const rect = card.getBoundingClientRect();
  const y = e.clientY - rect.top;
  return y < rect.height / 2 ? 'before' : 'after';
}

async function load() {
  const [sectionsR, catsR] = await Promise.all([
    fetch('api/sections.php'),
    fetch('api/categories.php')
  ]);
  sections = await sectionsR.json();
  const categories = await catsR.json();

  catNames = {};
  catColors = {};
  catOrder = [];
  categories.forEach(c => {
    catNames[c.id] = c.name;
    catColors[c.id] = c.color || 'green';
    catOrder.push(c.id);
  });

  document.getElementById('sectionsCount').textContent = sections.length + ' секций';
  document.getElementById('totalCount').textContent = sections.length + ' секций';
  render();
}

function catSections(cat) {
  return sections.filter(s => (s.category || 'main') === cat)
    .sort((a, b) => (a.order || 0) - (b.order || 0));
}

function escapeHtml(text) {
  const d = document.createElement('div');
  d.textContent = text;
  return d.innerHTML;
}





// Цветовые пресеты для категорий
const CAT_COLORS = [
  {id:'gray',label:'Серый',bg:'#F1F5F9',fg:'#64748B'},
  {id:'blue',label:'Синий',bg:'#DBEAFE',fg:'#3B82F6'},
  {id:'cyan',label:'Голубой',bg:'#CFFAFE',fg:'#06B6D4'},
  {id:'green',label:'Зелёный',bg:'#E8F3D6',fg:'#82B343'},
  {id:'lime',label:'Светло-салатовый',bg:'#ECFCCB',fg:'#65A30D'}
];

function render() {
  const list = document.getElementById('sections-list');
  let html = '';

  catOrder.forEach(cat => {
    const items = catSections(cat);
    html += `<div class="cat-section" data-cat-color="${catColors[cat] || 'green'}">
      <div class="cat-header" onclick="toggleCat(this)">
        <div class="cat-header-left">
          <span style="color:var(--text3);font-size:12px;transition:transform 0.2s" class="cat-arrow"><i data-lucide="chevron-right" style="width:12px;height:12px"></i></span>
          <h2>${escapeHtml(catNames[cat]||cat)}</h2>
          <span class="cat-count">${items.length}</span>
        </div>
        <div class="cat-header-right">
          <button class="btn btn-xs btn-success" onclick="event.stopPropagation();addSection('${cat}')"><i data-lucide="plus" style="width:14px;height:14px"></i> Добавить</button>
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
        const desc = s.menuDesc || '';
        const catOpts = catOrder.map(cid =>
          `<option value="${cid}" ${(s.category||'main') === cid ? 'selected' : ''}>${escapeHtml(catNames[cid]||cid)}</option>`
        ).join('');

        html += `<div class="section-card" draggable="true" data-id="${s.id}">
          <span class="section-drag-handle">⠿</span>
          <span class="section-list-icon"><i data-lucide="${icon}" style="width:14px;height:14px"></i></span>
          <div class="section-info">
            <div class="section-title-text">${escapeHtml(title)}</div>
            ${desc ? '<div style="font-size:11px;color:var(--text3);margin-top:2px">' + escapeHtml(desc) + '</div>' : ''}
            <div class="section-meta-inline">
              <span class="section-meta"><i data-lucide="code" style="width:10px;height:10px"></i> ${len} B</span>
              <select class="cat-select" onchange="changeCategory('${s.id}', this.value)">
                ${catOpts}
              </select>
            </div>
          </div>
          <div class="section-actions">
            <button class="btn btn-xs" onclick="openEditModal('${s.id}')" title="Редактировать"><i data-lucide="pen" style="width:12px;height:12px"></i></button>
            <button class="btn btn-xs" onclick="openDeleteModal('${s.id}')" style="color:var(--red)" title="Удалить"><i data-lucide="trash-2" style="width:12px;height:12px"></i></button>
          </div>
        </div>`;
      });
    }
    html += `</div>`;
  });

  list.innerHTML = html;
  try { lucide.createIcons(); } catch(e) {}
}

function toggleCat(header) {
  const zone = header.nextElementSibling;
  const arrow = header.querySelector('.cat-arrow i') || header.querySelector('.cat-arrow svg') || header.querySelector('.cat-arrow');
  if (zone.style.display === 'none') {
    zone.style.display = '';
    if (arrow) { arrow.style.transform = ''; }
  } else {
    zone.style.display = 'none';
    if (arrow) { arrow.style.transform = 'rotate(90deg)'; }
  }
}

function onZoneDragOver(e) {

  const cards = [...zone.querySelectorAll('.section-card:not(.dragging)')];
  if (cards.length === 0) {
    clearIndicators();
    const div = document.createElement('div');
    div.className = 'drop-indicator';
    zone.insertBefore(div, zone.querySelector('.placeholder'));
    dropTarget = { cat: zone.dataset.cat, index: 0 };
  } else if (!dropTarget) {
    clearIndicators();
    const div = document.createElement('div');
    div.className = 'drop-indicator';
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
  const targetCat = dropTarget.cat;
  const targetIndex = dropTarget.index;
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
      const r1 = await fetch('api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id: srcId, category: targetCat}) });
      const d1 = await r1.json();
      if (!d1.ok) throw new Error('Category save failed');
    }
    const cats = new Set([oldCategory, targetCat]);
    for (const cat of cats) {
      const items = sections.filter(s => (s.category || 'main') === cat).sort((a, b) => (a.order || 0) - (b.order || 0));
      for (const s of items) {
        const r = await fetch('api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id: s.id, order: s.order}) });
        const d = await r.json();
        if (!d.ok) throw new Error('Order save failed');
      }
    }
    toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Порядок сохранён'); try { lucide.createIcons(); } catch(e){}
  } catch(err) {
    srcSection.category = oldCategory;
    srcSection.order = oldOrder;
    sections = sections.map(s => s.id === srcId ? srcSection : s);
    render();
    toast('[ERR] Ошибка: ' + err.message, 'error');
  }
}

async function changeCategory(id, newCat) {
  const s = sections.find(x => x.id === id);
  if (!s) return;
  const oldCat = s.category || 'main';
  s.category = newCat;
  render();
  toast('<i data-lucide="loader" style="width:14px;height:14px" class="spin"></i> Сохраняю...'); try { lucide.createIcons(); } catch(e){}
  try {
    const r = await fetch('api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, category: newCat}) });
    const data = await r.json();
    if (!data.ok) throw new Error('API error');
    toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Категория изменена'); try { lucide.createIcons(); } catch(e){}
  } catch(e) {
    s.category = oldCat;
    render();
    toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка при смене категории', 'error'); try { lucide.createIcons(); } catch(e){}
  }
}

async function addSection(cat) {
  const id = 'sec-' + Date.now();
  const title = prompt('Название новой секции в «' + (catNames[cat]||cat) + '»:');
  if (!title) return;
  try {
    const r = await fetch('api/sections.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({
      id, title, category: cat,
      html: '<h2 class="section-title">' + title + '</h2><p>Наполнение...</p>',
      css: '', icon: 'file-text', menuDesc: '',
      order: sections.filter(s => (s.category||'main') === cat).length
    })});
    const data = await r.json();
    if (data.ok) { toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Секция создана'); try { lucide.createIcons(); } catch(e){} await load(); window.open('/editor.html?section=' + id, '_blank'); }
    else { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка создания', 'error'); try { lucide.createIcons(); } catch(e){} }
  } catch(e) { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка соединения', 'error'); try { lucide.createIcons(); } catch(e){} }
}

// ─── Edit section modal ───
function openEditModal(id) {
  const s = sections.find(x => x.id === id);
  if (!s) return;
  editTargetId = id;
  document.getElementById('edit-title').value = s.title || '';
  document.getElementById('edit-icon').value = s.icon || 'file-text';
  document.getElementById('edit-desc').value = s.menuDesc || '';
  document.getElementById('edit-icon').dispatchEvent(new Event('input'));
  document.getElementById('editModal').classList.add('active');
}

function closeEditModal() {
  document.getElementById('editModal').classList.remove('active');
  editTargetId = null;
}

// Icon preview
document.addEventListener('input', function(e) {
  if (e.target && e.target.id === 'edit-icon') {
    const preview = document.getElementById('edit-icon-current');
    const val = e.target.value;
    preview.innerHTML = val ? '<i data-lucide="' + escapeHtml(val) + '" style="width:18px;height:18px"></i>' : '<i data-lucide="file-text" style="width:18px;height:18px"></i>';
    try { lucide.createIcons(); } catch(ex) {}
  }
});

async function saveEdit() {
  if (!editTargetId) return;
  const id = editTargetId;
  const title = document.getElementById('edit-title').value.trim();
  const icon = document.getElementById('edit-icon').value.trim() || 'file-text';
  const menuDesc = document.getElementById('edit-desc').value.trim();
  try {
    const r = await fetch('api/sections.php', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, title, icon, menuDesc}) });
    const data = await r.json();
    if (data.ok) { toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Секция обновлена'); try { lucide.createIcons(); } catch(e){} closeEditModal(); await load(); }
    else { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка', 'error'); try { lucide.createIcons(); } catch(e){} }
  } catch(e) { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка соединения', 'error'); try { lucide.createIcons(); } catch(e){} }
}

// ─── Delete ───
function openDeleteModal(id) {
  const s = sections.find(x => x.id === id);
  if (!s) return;
  deleteTargetId = id;
  document.getElementById('delTitle').textContent = '"' + (s.title || s.id) + '"';
  document.getElementById('delModal').classList.add('active');
}

function closeDeleteModal() {
  document.getElementById('delModal').classList.remove('active');
  deleteTargetId = null;
}

async function confirmDelete() {
  if (!deleteTargetId) return;
  const id = deleteTargetId;
  closeDeleteModal();
  try {
    const r = await fetch('/api/sections.php?id=' + id, { method: 'DELETE' });
    const data = await r.json();
    if (data.ok) { toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Секция удалена'); try { lucide.createIcons(); } catch(e){} await load(); }
    else { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка при удалении', 'error'); try { lucide.createIcons(); } catch(e){} }
  } catch(e) { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка соединения', 'error'); try { lucide.createIcons(); } catch(e){} }
}

// ─── Build ───
async function rebuild() {
  const btn = document.querySelector('.btn-success');
  btn.innerHTML = '<i data-lucide="loader" style="width:16px;height:16px" class="spin"></i> Собираю...'; try { lucide.createIcons(); } catch(e){}
  btn.classList.add('loading');
  try {
    const r = await fetch('api/build.php');
    const data = await r.json();
    btn.innerHTML = '[OK] ' + (data.size ? `Готово (${Math.round(data.size/1024)} KB)` : 'Готово!');
    toast('[OK] Сайт собран: ~' + Math.round((data.size||0)/1024) + ' KB');
    setTimeout(() => { btn.innerHTML = '<i data-lucide="refresh-cw" style="width:16px;height:16px"></i> Собрать сайт'; btn.classList.remove('loading'); try { lucide.createIcons(); } catch(e){} }, 2500);
  } catch(e) {
    btn.innerHTML = '[ERR] Ошибка';
    toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка сборки', 'error'); try { lucide.createIcons(); } catch(e){}
    setTimeout(() => { btn.innerHTML = '<i data-lucide="refresh-cw" style="width:16px;height:16px"></i> Собрать сайт'; btn.classList.remove('loading'); try { lucide.createIcons(); } catch(e){} }, 2500);
  }
}

// ─── Categories ───
async function openCategories() {
  document.getElementById('catModal').classList.add('active');
  await renderCategories();
}
function closeCategories() { document.getElementById('catModal').classList.remove('active'); }

async function renderCategories() {
  const r = await fetch('api/categories.php');
  const cats = await r.json();
  const list = document.getElementById('catList');
  list.innerHTML = cats.map(c => {
    const curColor = c.color || "green";
    const dots = CAT_COLORS.map(cl => {
      const active = cl.id === curColor;
      return `<span class="cat-color-dot${active ? " active" : ""}" data-color="${cl.id}" style="background:${cl.bg};color:${cl.fg}" onclick="event.stopPropagation();selectCatColor('${c.id}','${cl.id}')" title="${cl.label}">${active ? "✓" : ""}</span>`;
    }).join("");
    return `<div class="cat-block" draggable="true" data-id="${c.id}"
        ondragstart="catDragStart(event,'${c.id}')"
        ondragend="catDragEnd(event)"
        ondragover="catDragOver(event)"
        ondragleave="catDragLeave(event)"
        ondrop="catDrop(event)">
      <span class="cat-drag-handle" title="Перетащите для сортировки">⠿</span>
      <input type="text" value="${escapeHtml(c.name)}" onchange="updateCategory('${c.id}', this.value)" />
      <div class="cat-colors">${dots}</div>
      <button class="btn btn-sm" onclick="deleteCategory('${c.id}')" style="color:var(--red);border-color:var(--red);background:var(--red-light);flex-shrink:0" title="Удалить категорию"><i data-lucide="trash-2" style="width:16px;height:16px"></i></button>
    </div>`;
  }).join('');
  try { lucide.createIcons(); } catch(e){}
}

// ─── Category Drag & Drop ───
let catDragId = null;

function catDragStart(e, id) {
  catDragId = id;
  e.dataTransfer.effectAllowed = 'move';
  e.dataTransfer.setData('text/plain', id);
  setTimeout(() => {
    const el = e.target.closest('.cat-block');
    if (el) el.classList.add('dragging');
  }, 0);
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
  const div = document.createElement('div');
  div.className = 'cat-drop-indicator';
  if (y < rect.height / 2) {
    block.parentNode.insertBefore(div, block);
  } else {
    block.parentNode.insertBefore(div, block.nextSibling);
  }
}

function catDragLeave(e) {
  const block = e.target.closest('.cat-block');
  if (block && !block.contains(e.relatedTarget)) block.classList.remove('drag-over');
}

function clearCatIndicators() {
  document.querySelectorAll('.cat-drop-indicator').forEach(el => el.remove());
}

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
  // Insert at saved position (beforeEl may be detached but we use parent)
  if (beforeEl && beforeEl.parentNode === parent) {
    parent.insertBefore(srcBlock, beforeEl);
  } else {
    parent.appendChild(srcBlock);
  }
  // Save new order
  const blocks = [...parent.querySelectorAll('.cat-block')];
  const cats = blocks.map((b, i) => ({
    id: b.dataset.id,
    name: b.querySelector('input').value,
    order: i
  }));
  try {
    const r = await fetch('api/categories.php', {
      method: 'PUT',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(cats)
    });
    const d = await r.json();
    if (d.ok) { toast('[OK] Порядок категорий сохранён'); load(); }
    else { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка', 'error'); try { lucide.createIcons(); } catch(e){} }
  } catch(e) { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка соединения', 'error'); try { lucide.createIcons(); } catch(e){} }
}

async function updateCategory(id, name) {
  await fetch('api/categories.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, name}) });
  load();
}

async function deleteCategory(id) {
  if (!confirm('Удалить категорию? Секции останутся, но потеряют категорию.')) return;
  await fetch('/api/categories.php?id=' + id, {method: 'DELETE'});
  await renderCategories();
  load();
}

async function addCategory() {
  const id = 'cat-' + Date.now();
  const name = prompt('Название новой категории:');
  if (!name) return;
  await fetch('api/categories.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({id, name}) });
  await renderCategories();
  load();
}

// ─── Config modal ───
async function openConfig() {
  document.getElementById('configModal').classList.add('active');
  try {
    const r = await fetch('api/config.php');
    configData = await r.json();
    // Header
    document.getElementById('cfg-schoolName').value = configData.header?.schoolName || '';
    document.getElementById('cfg-subtitle').value = configData.header?.subtitle || '';
    document.getElementById('cfg-logo').value = configData.header?.logo || '';
    updateLogoPreview();
    // Footer
    document.getElementById('cfg-footer-enabled').checked = configData.footer?.enabled !== false;
    document.getElementById('cfg-footer-html').value = configData.footer?.html || '';
    // Contacts
    const ct = configData.contacts || {};
    document.getElementById('cfg-contact-telegram').value = ct.telegramUrl || '';
    document.getElementById('cfg-contact-max').value = ct.maxUrl || '';
    document.getElementById('cfg-contact-tgnews').value = ct.telegramNewsUrl || '';
    document.getElementById('cfg-contact-maxnews').value = ct.maxNewsUrl || '';
    document.getElementById('cfg-contact-phone').value = ct.phone || '';
    // Booking
    const bk = configData.booking || {};
    document.getElementById('cfg-book-ios').value = bk.ios || '';
    document.getElementById('cfg-book-android').value = bk.android || '';
    document.getElementById('cfg-book-rustore').value = bk.rustore || '';
    document.getElementById('cfg-book-web').value = bk.web || '';
  } catch(e) { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка загрузки конфига', 'error'); try { lucide.createIcons(); } catch(e){} }
}

function closeConfig() { document.getElementById('configModal').classList.remove('active'); }

function switchConfigTab(tab) {
  document.querySelectorAll('.config-tab').forEach(t => {
    t.style.color = t.dataset.tab === tab ? 'var(--purple2)' : 'var(--text2)';
    t.style.borderBottomColor = t.dataset.tab === tab ? 'var(--purple)' : 'transparent';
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
    header: {
      logo: document.getElementById('cfg-logo').value,
      schoolName: document.getElementById('cfg-schoolName').value,
      subtitle: document.getElementById('cfg-subtitle').value
    },
    footer: {
      enabled: document.getElementById('cfg-footer-enabled').checked,
      html: document.getElementById('cfg-footer-html').value
    },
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
    const r = await fetch('api/config.php', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(config) });
    const data = await r.json();
    if (data.ok) { toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Настройки сохранены! Не забудьте пересобрать сайт.'); try { lucide.createIcons(); } catch(e){} closeConfig(); }
    else { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка сохранения', 'error'); try { lucide.createIcons(); } catch(e){} }
  } catch(e) { toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка соединения', 'error'); try { lucide.createIcons(); } catch(e){} }
}

// ─── Icon Picker ───
const ALL_ICONS = ['// Основные  file-text','info','alert-circle','alert-triangle','alert-octagon','check','check-circle','check-square','x','x-circle','x-square','help-circle','question-mark','plus','minus','slash','asterisk','// Стрелки  arrow-right','arrow-left','arrow-up','arrow-down','chevron-right','chevron-left','chevron-up','chevron-down','chevrons-right','chevrons-left','chevrons-up','chevrons-down','move-right','move-left','move-up','move-down','arrow-up-right','arrow-up-left','arrow-down-right','arrow-down-left','corner-up-right','corner-up-left','corner-down-right','corner-down-left','// Навигация  home','menu','search','plus-circle','minus-circle','external-link','link','unlink','route','map','map-pin','navigation','navigation-2','compass','crosshair','locate','locate-fixed','signpost','signpost-big','waypoints','// Редактирование  edit','edit-2','edit-3','pen','pen-line','pen-tool','pencil','pencil-line','pencil-ruler','highlighter','brush','eraser','scissors','clipboard','clipboard-list','clipboard-check','clipboard-copy','clipboard-paste','clipboard-x','copy','save','trash','trash-2','delete','undo','redo','undo-2','redo-2','// Текст  type','bold','italic','underline','strikethrough','code','code-2','pilcrow','quote','text','text-cursor','text-quote','align-left','align-center','align-right','align-justify','indent','indent-decrease','list','list-ordered','list-checks','// Медиа  image','images','video','camera','camera-off','film','music','music-2','music-3','mic','mic-off','volume','volume-1','volume-2','volume-x','headphones','radio','tv','monitor','tablet','smartphone','smartwatch','laptop','speaker','columns','// Коммуникации  phone','phone-call','phone-forwarded','phone-incoming','phone-outgoing','phone-off','mail','mail-plus','mail-check','mail-x','message-square','message-circle','send','share','share-2','bell','bell-off','bell-plus','bell-ring','// Пользователи  user','users','user-plus','user-minus','user-check','user-x','user-cog','user-circle','fingerprint','id-card','badge','badge-check','badge-info','badge-alert','badge-x','badge-plus','badge-minus','// Активности  activity','zap','zap-off','award','trophy','crown','medal','star','star-off','sparkles','heart','heart-off','thumbs-up','thumbs-down','flame','trending-up','trending-down','flag','flag-off','ticket','target','calendar','calendar-plus','calendar-check','calendar-x','calendar-days','// Финансы  dollar-sign','euro','pound','yen','bitcoin','shopping-bag','shopping-cart','credit-card','wallet','banknote','landmark','store','receipt','receipt-text','piggy-bank','percent','gift','// Настройки  settings','settings-2','cog','sliders','sliders-vertical','toggle-left','toggle-right','switch-camera','wrench','hammer','tool','database','server','hard-drive','cloud','cloud-off','download','upload','download-cloud','upload-cloud','// Сеть  wifi','wifi-off','bluetooth','bluetooth-connected','bluetooth-off','signal','signal-high','signal-medium','signal-low','signal-zero','cast','printer','battery','battery-charging','battery-full','battery-medium','battery-low','power','power-off','plug','plug-zap','lightbulb','lightbulb-off','// UI  grid','grid-3x3','layout','layout-grid','layout-list','sidebar','sidebar-close','sidebar-open','panel-left','panel-right','panel-top','panel-bottom','maximize','minimize','maximize-2','minimize-2','fullscreen','expand','collapse','square','circle','triangle','hexagon','octagon','diamond','// Время  clock','clock-1','clock-2','clock-3','clock-4','clock-5','clock-6','clock-7','clock-8','clock-9','clock-10','clock-11','clock-12','timer','timer-off','alarm-clock','hourglass','watch','stopwatch','// Погода  sun','sunrise','sunset','moon','cloud-sun','cloud-moon','cloud-lightning','cloud-rain','cloud-snow','cloud-drizzle','cloud-fog','droplets','droplet','snowflake','wind','thermometer','umbrella','leaf','tree-pine','// Еда  coffee','cup-soda','beer','wine','glass-water','utensils','utensils-crossed','chef-hat','cake-slice','pizza','apple','orange','cooking-pot','// Путешествия  plane','plane-takeoff','plane-landing','car','car-front','bus','train','ship','bike','truck','rocket','luggage','backpack','suitcase','tent','mountain','// Игры  gamepad','gamepad-2','puzzle','dice','dices','clapperboard','theater','mask','palette','paintbrush','paint-bucket','wand','wand-2','party-popper','confetti','balloon','// Разное  building','building-2','castle','church','door-open','drill','egg','feather','fence','flashlight','flower','gem','ghost','glass','glasses','grip','grip-horizontal','grip-vertical','guitar','hand','hand-metal','hard-hat','inbox','infinity','key','key-round','languages','layers','layers-3','library','life-buoy','log-in','log-out','magnet','mailbox','megaphone','memory-stick','microscope','milestone','more-horizontal','more-vertical','mouse','mouse-pointer','mouse-pointer-click','move','network','newspaper','notebook','notepad-text','nut','package','package-2','package-check','package-open','package-plus','package-x','pickaxe','pill','pin','pin-off','pipette','play','podcast','pointer','popcorn','projector','qr-code','radar','radio-receiver','rat','recycle','refresh-ccw','refresh-cw','refrigerator','regex','remove-format','repeat','repeat-1','reply','rewind','ribbon','rocking-chair','roller-coaster','rotate-3d','rotate-ccw','rotate-cw','router','rows','rss','ruler','satellite','satellite-dish','save-all','scale','scan','scan-barcode','scan-eye','scan-face','scan-line','scan-search','scan-text','school','screen-share','screen-share-off','scroll','scroll-text','search-check','search-code','search-slash','search-x','send-horizonal','send-to-back','separator-horizontal','separator-vertical','server-cog','server-crash','server-off','shapes','sheet','shell','shield','shield-alert','shield-ban','shield-check','shield-ellipsis','shield-half','shield-minus','shield-off','shield-plus','shield-question','shield-x','ship-wheel','shirt','shovel','shower-head','shrink','shrub','shuffle','sigma','siren','skip-back','skip-forward','skull','slack','slice','smile','smile-plus','snail','sofa','soup','space','spade','sparkle','spell-check','spline','split','sponge','spoon','sprout','square-activity','square-check','square-chevron-down','square-chevron-left','square-chevron-right','square-chevron-up','square-code','square-dashed','square-divide','square-dot','square-function','square-kanban','square-library','square-menu','square-minus','square-pen','square-percent','square-pi','square-play','square-plus','square-power','square-radical','square-scissors','square-sigma','square-slash','square-split-horizontal','square-split-vertical','square-stack','square-terminal','square-user','square-x','squircle','stamp','stars','step-back','step-forward','stethoscope','sticker','sticky-note','stop-circle','stretch-horizontal','stretch-vertical','subscript','subtitles','sum','sun-dim','sun-medium','sun-moon','sun-snow','superscript','swiss-franc','sword','swords','syringe','table','table-2','table-columns','table-properties','table-rows','tablet-smartphone','tablets','tag','tags','tally-1','tally-2','tally-3','tally-4','tally-5','tangent','tent-tree','terminal','terminal-square','test-tube','test-tube-2','test-tubes','text-cursor-input','text-search','text-select','text-size','text-spellcheck','thermometer-snowflake','thermometer-sun','ticket-check','ticket-minus','ticket-percent','ticket-plus','ticket-slash','ticket-x','tickets','timer-reset','tornado','torus','touchpad','touchpad-off','tower-control','toy-brick','tractor','traffic-cone','train-track','tram','tree-deciduous','trees','trello','triangle-alert','triangle-right','turtle','tv-2','twitch','type','umbrella-off','undo-dot','unfold-horizontal','unfold-vertical','ungroup','university','unlink-2','unlock','unplug','usb','user-round','user-round-check','user-round-cog','user-round-minus','user-round-pen','user-round-plus','user-round-search','user-round-x','user-search','users-round','utility-pole','vacuum-cleaner','variable','vault','vegan','vegetable','ventilator','verify','vibrate','vibrate-off','video-off','videotape','view','voicemail','volleyball','vote','wallet-cards','wallet-minimal','wallpaper','warehouse','washing-machine','waves','webcam','webhook','weight','wheat','wheat-off','whole-word','wifi-high','wifi-low','wifi-zero','wine-off','workflow','worm','wrap-text','youtube','zoom-in','zoom-out'];

function openIconPicker() {
  document.getElementById('iconModal').classList.add('active');
  renderIcons(ALL_ICONS);
  document.getElementById('iconSearch').value = '';
  document.getElementById('iconSearch').focus();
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
  try { lucide.createIcons(); } catch(e) {}
}

function filterIcons() {
  const q = document.getElementById('iconSearch').value.toLowerCase();
  const filtered = ALL_ICONS.filter(name => name.includes(q));
  renderIcons(filtered);
}

function selectIcon(name) {
  document.getElementById('edit-icon').value = name;
  const preview = document.getElementById('edit-icon-current');
  preview.innerHTML = '<i data-lucide="' + name + '" style="width:18px;height:18px"></i>';
  try { lucide.createIcons(); } catch(e) {}
  closeIconPicker();
}

load();


async function selectCatColor(id, color) {
  // Get current categories, update color, save all
  const r = await fetch('api/categories.php');
  let cats = await r.json();
  cats = cats.map(c => {
    if (c.id === id) c.color = color;
    return c;
  });
  await fetch('api/categories.php', {
    method: 'PUT',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(cats)
  });
  await renderCategories();
  load();
  toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Цвет категории изменён'); try { lucide.createIcons(); } catch(e){}
}

</script>
</body>
</html>