# PHP→JS escaping, config system, icon picker, modal migration

## PHP→JS escaping pitfalls

### `\"` в PHP одинарных кавычках → literal backslash в JS

**Симптом:** JavaScript в собранном HTML содержит `\"` вместо `"`. Браузер: SyntaxError.

**Причина:** В PHP одинарных строках `\"` НЕ escape (экранируются только `\\` и `\'`). Выводится literal `\"`.

**Фикс — одинарные `'...'` в JS, когда код в PHP строке:**
```php
// ✅ PHP двойные кавычки + JS одинарные — без конфликта
$js = "window.openFullscreen=function(e){document.body.style.top='-'+_sp+'px';}";

// ✅ PHP одинарные кавычки + JS двойные — тоже работает
$js = 'window.fn=function(e){document.body.style.top="-"+_sp+"px";}';
```

### Minified JS — `;` между function expressions

**Симптом:** `SyntaxError: Unexpected identifier 'window'`:
```javascript
window.a=function(){}}window.b=function(){}  // SyntaxError
```

**Фикс:** `;` после каждого function expression:
```javascript
window.a=function(){}};window.b=function(){};  // ✅
```

**Причина:** ASI не срабатывает между `}` и следующим выражением на одной строке.

### Unicode `\uXXXX` в PHP строках — проверка hex

Проверять hex-дампом — должны быть байты `5c 75` (один `\` + `u`), не `5c 5c 75`:
```bash
python3 -c "print(repr(open('build.php','rb').read()))" | grep 'u2715'
```

## Global site config (config.json)

Для редактируемых элементов вне секций (шапка, футер):

```json
{
  "header": {
    "logo": "<svg>...</svg>",
    "schoolName": "Школа тенниса",
    "subtitle": "Описание"
  },
  "footer": {
    "enabled": true,
    "html": "<p>© Школа</p>"
  }
}
```

**API:** `api/config.php` (GET/POST).
```php
$dataFile = __DIR__ . '/../data/config.json';
function loadConfig() { return json_decode(file_get_contents($dataFile), true) ?: $default; }
function saveConfig($config) { file_put_contents($dataFile, json_encode($config, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)); }
```

**Build:** build.php читает config, str_replace с плейсхолдерами:
```php
$output = str_replace('MHEADER:HEADER_PLACEHOLDER', $headerHtml, $output);
```

**Шаблон:** `MHEADER:HEADER_PLACEHOLDER`, `MFOOTER:FOOTER_PLACEHOLDER`.

## Visual icon picker (Lucide)

1. Подключить локальный `lucide.min.js` (не CDN — висит бесконечно)
2. Модалка с сеткой иконок `<div class="icon-picker-grid">`
3. Поиск/фильтр по имени
4. Клик → selectIcon → обновить поле + превью
5. **z-index модалки > других модалок** (3000+)

```js
const ALL_ICONS = ['file-text','info','calendar','target','users','award','clock','shield','book-open','phone','mail','map-pin','zap','star','heart','credit-card','smartphone','globe','image','video','headphones','alert-triangle','check-circle','help-circle','arrow-right','arrow-left','external-link','search','plus','edit-3','trash-2','settings','list','check-square','bell','trophy','flag','thumbs-up','crown','medal','map','navigation','grid','sun','moon','camera','lock','unlock'];

function renderIcons(icons) {
  const grid = document.getElementById('iconGrid');
  grid.innerHTML = icons.map(name =>
    '<div class="icon-picker-item" onclick="selectIcon(\''+name+'\')">'
    + '<i data-lucide="'+name+'" style="width:18px;height:18px"></i></div>'
  ).join('');
  lucide.createIcons(); // обязательно!
}

function filterIcons() {
  const q = document.getElementById('iconSearch').value.toLowerCase();
  renderIcons(ALL_ICONS.filter(name => name.includes(q)));
}

function selectIcon(name) {
  document.getElementById('edit-icon').value = name;
  closeIconPicker();
}
```

CSS:
```css
.icon-picker-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));gap:4px;max-height:300px;overflow-y:auto}
.icon-picker-item{width:44px;height:44px;display:flex;align-items:center;justify-content:center;border-radius:8px;border:1px solid var(--border);cursor:pointer;transition:all 0.15s}
.icon-picker-item:hover{border-color:var(--accent);transform:scale(1.1)}
.icon-search{width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);margin-bottom:8px}
```

## Modal → Section migration

Убираем модальные окна (bottom sheets), контент в обычные разделы:

```js
// Было (модалка):
window.openBookingPanel=function(){openBooking();return false}
// Стало (секция):  
window.openBookingPanel=function(){openFullscreen('fs-booking-panel');return false}
```

Что удалить:
- CSS модалок из head.html (весь `.modal-overlay`, `.modal-panel`, `.modal-panel-handle` и т.д.)
- PHP код генерации модалок из build.php (весь блок contactsHtml/bookingHtml)
- JS функции openContacts/closeContactsPanel/openBooking/closeBookingPanel
