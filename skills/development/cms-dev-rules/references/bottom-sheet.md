# Bottom-Sheet для модальных разделов сайта

## Архитектура (v2 — через `openMode`)

Каждая секция имеет поле `openMode` (`fullscreen` или `bottom-sheet`). Build.php читает это поле и генерирует соответствующий HTML. Больше никакого хардкода.

## Поле `openMode` в данных секции

```json
{
  "id": "fs-contacts",
  "title": "Контакты",
  "openMode": "bottom-sheet"
}
```

Добавляется через PUT API: `{"id": "fs-contacts", "openMode": "bottom-sheet"}`

## Build.php — генерация

```php
$openMode = $s["openMode"] ?? "fullscreen";
if ($openMode === "bottom-sheet") {
    $blocksHtml .= '<div class="bottom-sheet-overlay" id="' . $sid . '">';
    $blocksHtml .= '<div class="bottom-sheet-handle"></div>';
    $blocksHtml .= '<div class="bottom-sheet-bar">';
    $blocksHtml .= '<span class="bottom-sheet-bar-title">' . $title . '</span>';
    $blocksHtml .= '<span class="bottom-sheet-close" onclick="closeBottomSheet(\'' . $sid . '\')"><i data-lucide="x"></i></span>';
    $blocksHtml .= '</div>';
    $blocksHtml .= '<div class="bottom-sheet-content">' . $html . '</div>';
    $blocksHtml .= '</div>';
} else {
    // fullscreen overlay
}
```

## Меню

```php
$openFn = ($openMode === "bottom-sheet") ? "openBottomSheet" : "openFullscreen";
$menuHtml .= '<li onclick="' . $openFn . "('" . $s["id"] . "')\">";
```

## JS — универсальная openSection()

Build.php генерирует `_sectionModes` — массив `{id, mode}` для всех секций, и функцию `openSection()`:

```js
window._sectionModes = [
  {"id":"fs-first","mode":"fullscreen"},
  {"id":"fs-contacts","mode":"bottom-sheet"},
  ...
];

window.openSection = function(id) {
  var m = window._sectionModes || [];
  var f = m.find(function(x) { return x.id === id; });
  if (f && f.mode === 'bottom-sheet') { openBottomSheet(id); }
  else { openFullscreen(id); }
};
```

## Anchor-ссылки

Глобальный обработчик кликов перехватывает `<a href="#section-id">` и открывает секцию с правильным режимом:

```js
document.addEventListener('click', function(e) {
  var a = e.target.closest('a[href^="#"]');
  if (!a) return;
  var id = a.getAttribute('href').substring(1);
  if (window._sectionModes && window._sectionModes.some(function(s) { return s.id === id; })) {
    e.preventDefault();
    window.openSection(id);
  }
});
```

## CSS

```css
.bottom-sheet-backdrop{position:fixed;inset:0;z-index:2500;background:rgba(0,0,0,.5);opacity:0;pointer-events:none;transition:opacity .35s ease;backdrop-filter:blur(4px)}
.bottom-sheet-backdrop.open{opacity:1;pointer-events:auto}
.bottom-sheet-overlay{position:fixed;bottom:0;left:0;right:0;z-index:2501;background:var(--bg);border-radius:16px 16px 0 0;box-shadow:0 -4px 32px rgba(0,0,0,.15);transform:translateY(100%);transition:transform .4s cubic-bezier(.32,.72,0,1);max-height:85vh}
.bottom-sheet-overlay.open{transform:translateY(0)}
.bottom-sheet-handle{width:36px;height:4px;border-radius:2px;background:var(--border2);margin:8px auto 0}
.bottom-sheet-bar{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-bottom:1px solid var(--border)}
.bottom-sheet-bar-title{font-size:15px;font-weight:600;color:var(--brand)}
.bottom-sheet-close{width:32px;height:32px;display:flex;align-items:center;justify-content:center;border-radius:50%;cursor:pointer;color:var(--text3);transition:all .2s}
.bottom-sheet-close:hover{background:var(--surface2);color:var(--text)}
.bottom-sheet-content{overflow-y:auto;padding:20px}
```

## Админка — настройка

В модалке редактирования секции (admin.php) добавлен селект:

```html
<select id="edit-openMode" class="cfg-input">
  <option value="fullscreen">Горизонтально (fullscreen)</option>
  <option value="bottom-sheet">Снизу (bottom-sheet)</option>
</select>
```

Значение загружается: `document.getElementById('edit-openMode').value = s.openMode || 'fullscreen';`
Сохраняется через PUT: `{id, title, icon, menuDesc, openMode}`

## Swipe-down to close (mobile)

```js
// Добавить в JS build.php после closeBottomSheet()
document.querySelectorAll('.bottom-sheet-overlay').forEach(function(el) {
  var sy = 0, dy = 0, sw = false;
  el.addEventListener('touchstart', function(e) {
    sy = e.touches[0].clientY; dy = 0; sw = false;
  }, {passive: true});
  el.addEventListener('touchmove', function(e) {
    dy = e.touches[0].clientY - sy;
    if (dy > 0 && el.scrollTop <= 0) {
      sw = true;
      el.style.transform = 'translateY(' + dy + 'px)';
      el.style.transition = 'none';
      var b = D('bottomSheetBackdrop');
      if (b) b.style.opacity = 0.6 + (1 - Math.min(1, dy / 300)) * 0.4;
    }
  }, {passive: true});
  el.addEventListener('touchend', function() {
    if (sw && dy > 80) { closeBottomSheet(el.id); }
    el.style.transition = ''; el.style.transform = '';
    var b = D('bottomSheetBackdrop');
    if (b) b.style.opacity = ''; sw = false;
  }, {passive: true});
});
```

- Только свайп **вниз** (`dy > 0`)
- Только когда контент проскроллен до верха (`scrollTop <= 0`) — не мешает скроллу
- Порог закрытия: **80px**
- Визуальная обратная связь: панель двигается пальцем, backdrop бледнеет

## 🚨 Bottom-sheet НЕ закрывает fullscreen (и наоборот)

**Пользовательское предпочтение (Фёдор):** при открытии bottom-sheet изнутри fullscreen-секции, fullscreen должен оставаться открытым под ним.

Это означает:
- `openBottomSheet()` НЕ вызывает `closeAllFullscreen()`
- `openFullscreen()` вызывает `closeBottomSheet()` (fullscreen занимает весь экран)
- `closeBottomSheet()` проверяет `if(!document.querySelector('.fullscreen-overlay.open'))` перед сбросом `overflow`
- `closeFullscreen()` проверяет `if(!document.querySelector('.bottom-sheet-overlay.open'))` перед сбросом `overflow`

```js
window.openBottomSheet = function(e) {
  // НЕ вызываем closeAllFullscreen() — fullscreen остаётся под bottom-sheet
  var t = D(e);
  var b = D('bottomSheetBackdrop');
  if (t && b) { b.classList.add('open'); t.classList.add('open'); }
};

window.openFullscreen = function(e) {
  closeBottomSheet(); // bottom-sheet под fullscreen не нужен
  var t = D(e);
  if (t) { /* ... open logic ... */ }
};

window.closeBottomSheet = function(e) {
  // ... close logic ...
  var b = D('bottomSheetBackdrop');
  if (b) b.classList.remove('open');
  // Не убирать overflow если fullscreen ещё открыт
  if (!document.querySelector('.fullscreen-overlay.open')) {
    document.body.style.overflow = '';
  }
};

window.closeFullscreen = function(e) {
  var t = D(e);
  if (t) { t.classList.remove('open');
    // Не убирать overflow если bottom-sheet ещё открыт
    if (!document.querySelector('.bottom-sheet-overlay.open')) {
      document.body.style.overflow = '';
      document.body.style.position = '';
      document.body.style.top = '';
      document.body.style.width = '';
    }
  }
};
```

z-index: bottom-sheet (2500/2501) должен быть ВЫШЕ fullscreen (2000), чтобы bottom-sheet отображался поверх.

## closeBottomSheet() без аргументов

При вызове через backdrop (`onclick="closeBottomSheet()"`) — закрыть любой открытый bottom-sheet. С учётом overflow guard:

```js
window.closeBottomSheet = function(e) {
  if (e) {
    var t = D(e);
    if (t) t.classList.remove('open');
  } else {
    document.querySelectorAll('.bottom-sheet-overlay.open').forEach(function(el) {
      el.classList.remove('open');
    });
  }
  var b = D('bottomSheetBackdrop');
  if (b) b.classList.remove('open');
  if (!document.querySelector('.fullscreen-overlay.open')) {
    document.body.style.overflow = '';
  }
};
```

## 🚨 Brace balance in PHP-concatenated JS

Лишняя `}` в JS-строке PHP ломает весь JavaScript на странице. Диагностика:

```python
js.count('{'), js.count('}')  # должны быть равны
```

## Проверка

```javascript
openSection('fs-booking-panel');  // откроется bottom-sheet
openSection('fs-first');          // откроется fullscreen
document.querySelectorAll('.bottom-sheet-overlay').length  // сколько bottom-sheet
```
