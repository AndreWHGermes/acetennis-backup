# Icon Picker (lucide) — JS код для вставки в admin.php

Вставляется перед последним `load();` в конце `<script>`.

## ALL_ICONS — список доступных иконок

```javascript
const ALL_ICONS = ['file-text','info','calendar','target','dollar-sign','users','award',
  'clock','shield','book-open','phone','mail','map-pin','chevron-down','zap','star','heart',
  'shopping-bag','credit-card','smartphone','globe','image','video','headphones',
  'alert-triangle','check-circle','help-circle','arrow-right','arrow-left','arrow-up',
  'arrow-down','external-link','home','menu','search','plus','minus','x','check','edit-3',
  'trash-2','settings','copy','save','refresh-cw','list','check-square','message-square',
  'message-circle','send','share-2','bell','user','users','user-plus','activity','trophy',
  'flag','thumbs-up','crown','medal','trending-up','map','navigation','compass','grid',
  'columns','layout','sidebar','maximize-2','minimize-2','sun','moon','eye','eye-off',
  'lock','unlock','camera','monitor','tablet','wifi','bluetooth','circle','square',
  'triangle','bar-chart-3','pie-chart'];
```

## Функции

```javascript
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
    return '<div class="icon-picker-item' + active + '" data-icon="' + name
      + '" onclick="selectIcon(\'' + name + '\')" title="' + name + '">'
      + '<i data-lucide="' + name + '" style="width:18px;height:18px"></i></div>';
  }).join('');
  document.getElementById('iconCount').textContent = icons.length + ' иконок';
  try { lucide.createIcons(); } catch(e) {}
}

function filterIcons() {
  const q = document.getElementById('iconSearch').value.toLowerCase();
  renderIcons(ALL_ICONS.filter(name => name.includes(q)));
}

function selectIcon(name) {
  document.getElementById('edit-icon').value = name;
  const preview = document.getElementById('edit-icon-preview');
  preview.innerHTML = '<i data-lucide="' + escapeHtml(name)
    + '" style="width:16px;height:16px"></i>';
  try { lucide.createIcons(); } catch(e) {}
  closeIconPicker();
}
```

## CSS (уже есть в оригинальном admin.css из бэкапа)

Оригинальный admin.css (из `/root/backups/cms-acetennis-20260702_000646.tar.gz`) уже содержит:

```css
.icon-picker-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));gap:4px;max-height:300px;overflow-y:auto;padding:4px}
.icon-picker-item{width:44px;height:44px;display:flex;align-items:center;justify-content:center;border-radius:8px;border:1px solid var(--border);background:var(--bg);cursor:pointer;transition:all 0.15s;color:var(--text2);font-size:18px}
.icon-picker-item:hover{border-color:var(--green);background:var(--green-light);color:var(--green);transform:scale(1.1)}
.icon-picker-item.active{border-color:var(--green);background:var(--green-light);color:var(--green);box-shadow:0 0 0 2px var(--green-glow)}
.icon-search{width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px;margin-bottom:8px;outline:none;transition:border-color 0.2s}
.icon-search:focus{border-color:var(--green);box-shadow:0 0 0 2px var(--green-light)}
.icon-picker-count{font-size:11px;color:var(--text3);margin-top:6px;text-align:center}
```

Если CSS отсутствует — добавить в admin.css.
