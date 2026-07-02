# Critical Pitfalls — CMS with GrapesJS + PHP + Docker

From the 2026-07-01 session. These are the actual error states and their exact resolutions.

## 1. PHP built-in server single-threaded hang

### Symptom
Админка показывает «Загрузка...» и не загружает разделы. curl к API возвращает 200 с данными.
Браузер через Selenium/Browserbase загружается нормально, но реальный пользователь висит.

### Root cause
`php -S` (built-in server) однопоточный. Браузер при загрузке отправляет:
1. GET /index.html — сервер отдаёт
2. JS выполняет fetch('/api/sections.php') — сервер занят отдачей index.html?
   Нет, сервер уже свободен. Но на медленных соединениях (CDN шрифты, lucide иконки)
   браузер может загружать ресурсы параллельно, и PHP сервер блокируется на
   первом необработанном запросе.

### Fix
```bash
# Остановить php -S контейнер
docker rm -f cms-php

# Запустить Apache
docker run -d \
  --name cms-php \
  -p 8093:80 \
  -v /var/www/cms-admin:/var/www/html \
  php:8.2-apache
```

## 2. Base64 файл не декодирован на хосте

### Symptom
PHP API возвращает `[]` хотя sections.json (85KB) валидный.
PHP скрипты содержат `PD9wa` вместо `<?php` в начале.

### Root cause
```bash
# Этот код КОПИРУЕТ base64-строку, НЕ декодирует:
setsid ssh ... 'cat > /var/www/target/file.php' < /tmp/file.b64
# Файл на хосте — это base64, не декодированный контент
```

### Fix — проверка и исправление
```bash
# Проверка
head -c 5 /var/www/target/file.php
# Если PD9wa — это base64, декодируем:
base64 -d /var/www/target/file.php > /tmp/decoded.php
# Если <?php — всё ок

# Способ 1: декодировать на хосте
# Шаг 1 — скопировать base64 на хост
setsid ssh ... 'cat > /tmp/file.b64' < /tmp/local-file.b64
# Шаг 2 — декодировать
setsid ssh ... 'base64 -d /tmp/file.b64 > /var/www/target/file.php'

# Способ 2 (предпочтительный) — декодировать перед отправкой
base64 -d /tmp/local-file.b64 | setsid ssh ... 'cat > /var/www/target/file.php'
```

## 3. Относительный путь PHP в Docker

### Symptom
`file_get_contents(__DIR__ . '/../data/sections.json')` возвращает false.
Файл существует, но PHP его не видит.

### Root cause
Внутри Docker-контейнера `__DIR__` может резолвиться неожиданно (в `/` вместо `/var/www/html/api/`),
особенно на Alpine-based образах.

### Fix
```php
// ВСЕГДА использовать абсолютные пути внутри Docker/PHP
$dataFile = '/var/www/html/data/sections.json';
```

## 4. GrapesJS iframe без стилей

### Symptom
Блоки в редакторе отображаются без CSS — section-block, card, step-list выглядят как голый HTML.

### Root cause
GrapesJS рендерит контент в iframe, который не наследует CSS родительской страницы.
Без `canvas.styles` конфигурации — iframe пустой.

### Fix
```js
editor = grapesjs.init({
  canvas: {
    styles: ['../data/site.css']  // ← путь относительно URL редактора
  }
});
```

Проверка в консоли браузера:
```js
var iframe = document.querySelector('#gjs iframe');
var doc = iframe.contentDocument;
console.log('CSS loaded:', doc.querySelectorAll('link[rel=stylesheet]').length);
console.log('Has section-block:', !!doc.querySelector('.section-block'));
```

## 5. Docker volume монтируется пустым

### Symptom
Контейнер запущен, но файлов внутри нет (пустая папка /var/www/html).

### Root cause
Если контейнер создан ДО того, как файлы помещены в монтируемую хостовую папку,
Docker «запоминает» пустую директорию и не видит новые файлы.

### Fix
Всегда наполнять файлами ДО запуска, или пересоздавать контейнер:
```bash
docker rm -f cms-php
# наполнить /var/www/cms-admin/
docker run -d ... php:8.2-apache
```

## 6. Разделы не отображаются в меню после сборки

Проверить:
- sections.json содержит все разделы с корректными полями (id, title, html)
- build.php читает sections.json по правильному пути
- output/index.html создаётся с правильными правами (www-data)

## 7. JS-функции не перенесены в сборку (openFullscreen is not defined)

### Symptom
```
index.html:913 Uncaught ReferenceError: openFullscreen is not defined
    at HTMLLIElement.onclick (index.html:913:54)
```
Функции `openFullscreen`, `closeFullscreen`, `openBookingPanel`, `openContactsPanel`, `openImageViewer` не определены, хотя упоминаются в `onclick` атрибутах секций.

### Root cause
Исходный `site.zip` содержит скрипты с этими функциями в конце `<body>` или в отдельном файле. При извлечении секций из `index.html` (распарсили только `<div class="fullscreen-overlay" id="fs-...">`) — функции остались не извлечены. Сборщик генерирует только HTML секций + lucide — без JS-функций оригинального шаблона.

### ВАЖНО: НЕ ДОБАВЛЯТЬ JS В КОНТЕНТ СЕКЦИЙ

**Пользователь явно потребовал: «контент должен сохраниться на сто процентов».**
JS-функции НЕ должны попадать в `html` поле секций (`sections.json`). Даже дописывание в конец существующей секции — это изменение контента.

**Правильные способы добавления JS:**

### Fix — через build_site() (Python CMS, recommended)

JS-функции размещаются в переменной `scripts` внутри функции `build_site()` в `cms_server.py`:

```python
def build_site():
    # ... menu, blocks ...

    scripts = '''<script src="https://unpkg.com/lucide@latest"></script>
<script>
window.openFullscreen=function(e){var t=document.getElementById(e);if(t){t.classList.add("open")}}
window.closeFullscreen=function(e){var t=document.getElementById(e);if(t){t.classList.remove("open")}}
window.openBookingPanel=function(){openFullscreen("fs-booking-panel")}
window.openContactsPanel=function(){openFullscreen("fs-contacts");return false}
window.openImageViewer=function(s,t){...}
window.toggleAccordion=function(e){...}
setTimeout(function(){try{if(typeof tippy!=='undefined')tippy('[data-tippy-content]',{theme:'light'})}catch(e){}},100);
lucide.createIcons();
</script>'''

    output = head_template.replace('MCLASS:SECTION_MENU', menu_html)
    output = output.replace('MSECTIONS:SECTION_BLOCKS', blocks_html)
    output = output.replace('MSCRIPTS:SCRIPTS_PLACEHOLDER', scripts)
    (OUTPUT_DIR / 'index.html').write_text(output, 'utf-8')
```

### Fix — через template/footer.html (PHP CMS)

Создать `template/footer.html` с тегом `<script>`, содержащим все функции из оригинального site.zip:

```php
// build.php — в конце файла:
$footer = file_get_contents(__DIR__ . '/../template/footer.html');
$output = $head . $menu . $blocks . $footer;
file_put_contents('/var/www/html/output/index.html', $output);
```

### Fix — API-only (SSH недоступен, компромиссный вариант)

Если нет доступа к PHP-файлам и нет Python-сборщика — единственный вариант без изменения контента: создать **новую** секцию `fs-booking-panel` (не из оригинала), куда поместить `<script>`. Недостатки:
- Новая секция появляется в меню (если build.php не фильтрует категории)
- `<div class="fullscreen-overlay">` оборачивает скрипты в служебную разметку

**Альтернатива:** объяснить пользователю, что API-only режим не позволяет добавить JS без изменения контента.

### Чеклист функций для переноса
- [ ] `openFullscreen(id)` / `closeFullscreen(id)` — открыть/закрыть fullscreen overlay
- [ ] `openBookingPanel()` / `openContactsPanel()` — открыть панели
- [ ] `openImageViewer(src, title)` — просмотр изображения
- [ ] `toggleAccordion(header)` — аккордеон
- [ ] Любые другие функции из site.zip (preloader, resize handlers и т.д.)
- [ ] Инициализация tippy.js (если есть data-tippy-content)
- [ ] `lucide.createIcons()` — инициализация иконок

## 8. SVG-иконки 404 (images/telegram-icon.svg, images/max-icon.svg)

### Symptom
```
telegram-icon.svg:1 Failed to load resource: the server responded with a status of 404 (Not Found)
max-icon.svg:1 Failed to load resource: the server responded with a status of 404 (Not Found)
```

### Root cause
HTML секции контактов содержит `<img src="images/telegram-icon.svg">`, но:
1. Директория `images/` не существует в `output/`
2. Файлы иконок есть только в `site.zip`, не были скопированы на сервер
3. Сборщик (build.php) не копирует ассеты

### Fix — inline SVG через API

```python
import json, urllib.request

resp = urllib.request.urlopen("http://server:8093/api/sections.php")
sections = json.loads(resp.read())
old_html = next(s['html'] for s in sections if s['id'] == 'fs-contacts')

new_html = old_html.replace(
    '<img src="images/telegram-icon.svg" alt="" style="width: 18px; height: 18px; display: inline-block;">',
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" style="width:18px;height:18px;display:inline-block"><path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.127.087.525.084.525l-1.244 5.87c-.103.46-.389.564-.78.356l-2.164-1.6-1.043 1.002c-.117.112-.211.207-.427.207l.15-2.148 3.916-3.54c.167-.15-.036-.231-.26-.176l-4.846 3.06-2.088-.66c-.448-.136-.456-.447.099-.662l8.157-3.165c.19-.07.372-.093.556-.096z"/></svg>'
).replace(
    '<img src="images/max-icon.svg" ...>',  # match actual attribute
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" style="width:18px;height:18px;display:inline-block"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><text x="12" y="16" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">M</text></svg>'
).replace(
    # same for the second pair in "Подпишитесь на новости школы"
)

data = json.dumps({"id": "fs-contacts", "html": new_html}).encode()
req = urllib.request.Request("...", data=data, method='PUT', headers={'Content-Type': 'application/json'})
urllib.request.urlopen(req)
```

### Telegram icon SVG (inline)
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" style="width:18px;height:18px;display:inline-block"><path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.127.087.525.084.525l-1.244 5.87c-.103.46-.389.564-.78.356l-2.164-1.6-1.043 1.002c-.117.112-.211.207-.427.207l.15-2.148 3.916-3.54c.167-.15-.036-.231-.26-.176l-4.846 3.06-2.088-.66c-.448-.136-.456-.447.099-.662l8.157-3.165c.19-.07.372-.093.556-.096z"/></svg>
```

### Max icon SVG (inline)
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" style="width:18px;height:18px;display:inline-block"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><text x="12" y="16" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">M</text></svg>
```

## 9. PHP json_encode slash escaping → `</script>` corruption

### Symptom
```
index.html:1816 Uncaught SyntaxError: Unexpected token '<'
index.html:1818 Uncaught ReferenceError: lucide is not defined
```
Первый `<script>` тег с функциями «съедает» весь остальной HTML как JS-код, включая `<script src="lucide">`.

### Root cause
PHP `json_encode()` без флага `JSON_UNESCAPED_SLASHES` экранирует `/` как `\/`:
```php
$str = "</script>";
echo json_encode($str);  // "<\/script>"
```
При обратном декодировании `json_decode("<\\/script>")` в PHP 8.x — должно вернуть `</script>`, но в реальности на некоторых версиях PHP `\/` НЕ декодируется обратно. Полученная строка `<\/script>` попадает в HTML, и браузер не распознаёт её как закрывающий тег.

### Detection
```bash
# Проверить, экранированы ли слэши в sections.json
python3 -c "
import json
with open('/var/www/data/sections.json') as f:
    raw = f.read()
print('Has <\\\\/script>:', '<\\\\/script>' in raw)
print('Has </script>:', '</script>' in raw)
"
```

### Fix — на уровне PHP (есть SSH)
```php
// В sections.php — добавить флаг
file_put_contents($file, json_encode($data, JSON_UNESCAPED_SLASHES));
```

### Fix — на уровне сборщика (рекомендуется)

JS-функции должны размещаться в сборщике, **не** в секциях. В Python CMS — в `build_site()`:

```python
scripts = '''<script>
window.openFullscreen=function(e){...}
window.closeFullscreen=function(e){...}
</script>'''
output = output.replace('MSCRIPTS:SCRIPTS_PLACEHOLDER', scripts)
```

В PHP CMS — в `template/footer.html`. В этом случае `<script>` не проходит через JSON-сериализацию, и проблема с экранированием `/` не возникает.

### Fix — на уровне секций (только API, компромисс)
**Ключевое правило: избегать `</script>` в JSON-передаваемом HTML.**

Вместо:
```html
<script>function openFullscreen(e){...}</script>
```
Использовать:
```html
<script>
// Присваивание через window.* — не содержит literal </script>
window.openFullscreen = function(e){ var t=document.getElementById(e); t&&t.classList.add("open"); }
window.closeFullscreen = function(e){ ... }
</script>
```

И размещать такой скрипт **в новой служебной секции** (не модифицируя существующие):

```python
new_section = {
    "id": "fs-booking-panel",
    "title": "Система бронирования",
    "category": "main",
    "html": "<script>...</script>"
}
```

### Почему НЕЛЬЗЯ размещать скрипты в существующих секциях (например, fs-first)
- Нарушает требование «контент 100% без изменений»
- При повторном восстановлении из site.zip скрипты будут потеряны
- Длина контента меняется, что нарушает проверку целостности

### Почему создание отдельной секции (fs-booking-panel) — лучше
- Оригинальные секции не трогаются
- Секцию можно скрыть из меню (если build.php поддерживает category=hidden)
- Скрипты загружаются в контексте страницы, что корректно

## 10. Scroll lock: body не фиксируется при открытии модалки

### Symptom
При открытии fullscreen-overlay страница под ним продолжает скроллиться.

### Root cause
Простой `overflow: hidden` на body не работает в iOS Safari (блокирует скроллбар, но touch-скролл продолжается). Нужен `position: fixed` + `top: -scrollY`.

### Fix
```javascript
var _scrollPos = 0;
window.openFullscreen = function(id) {
  var el = document.getElementById(id);
  if (!el) return;
  _scrollPos = window.scrollY;
  document.body.style.overflow = 'hidden';
  document.body.style.position = 'fixed';
  document.body.style.top = '-' + _scrollPos + 'px';
  document.body.style.width = '100%';
  el.classList.add('open');
};
window.closeFullscreen = function(id) {
  var el = document.getElementById(id);
  if (!el) return;
  el.classList.remove('open');
  document.body.style.overflow = '';
  document.body.style.position = '';
  document.body.style.top = '';
  document.body.style.width = '';
  window.scrollTo(0, _scrollPos);
};
```

### Проверка в консоли
```javascript
// После открытия модалки
document.body.style.overflow  // должно быть "hidden"
document.body.style.position  // должно быть "fixed"

// После закрытия
document.body.style.overflow  // должно быть ""
document.body.style.position  // должно быть ""
```

## 11. Tippy.js tooltips не работают

### Symptom
Элементы с `data-tippy-content` есть, но при наведении ничего не показывается. В консоли тишина.

### Root cause
Tippy.js не подключён. Исходный site.zip использовал его, но при переносе секций библиотека не была включена.

### Fix — CDN + инициализация
```html
<script src="https://unpkg.com/@popperjs/core@2"></script>
<script src="https://unpkg.com/tippy.js@6"></script>
<script>
setTimeout(function() {
  try {
    if (typeof tippy !== 'undefined') {
      tippy('[data-tippy-content]', {
        theme: 'light', animation: 'shift-away',
        duration: [200, 150], maxWidth: 280, arrow: true
      });
    }
  } catch(e) {}
}, 100);
</script>
```

### Проверка
```javascript
// tippy загружен?
typeof tippy !== 'undefined'

// Сколько элементов инициализировано?
var count = 0;
document.querySelectorAll('[data-tippy-content]').forEach(function(el) {
  if (el._tippy) count++;
});
count + '/' + document.querySelectorAll('[data-tippy-content]').length + ' tooltips'
```

## 12. Меню плоское — нет категорий

### Симптом
build.php генерирует все пункты меню подряд. Пользователь хочет группировку как в оригинале.

### Fix — JS на клиенте (когда build.php недоступен)
```javascript
var ITEM_CAT = { "fs-first":"main", "fs-levels":"main", ... };
var CATS = { "main":"Основное", "promo":"Акции и предложения", "info":"Полезная информация" };

function groupMenu() {
  var ul = document.querySelector('.section-menu');
  if (!ul) return;
  var items = ul.querySelectorAll('li');
  var groups = {};
  items.forEach(function(li) {
    var m = li.getAttribute('onclick') || '';
    var id = (m.match(/'([^']+)'/)||[])[1];
    var cat = ITEM_CAT[id] || 'main';
    if (!groups[cat]) groups[cat] = [];
    groups[cat].push(li);
  });
  ul.innerHTML = '';
  ['main','promo','info'].forEach(function(cat) {
    if (groups[cat] && groups[cat].length) {
      var h = document.createElement('div');
      h.className = 'menu-category';
      h.textContent = CATS[cat] || cat;
      ul.appendChild(h);
      groups[cat].forEach(function(li) { ul.appendChild(li); });
    }
  });
}
setTimeout(groupMenu, 50);
```

## 13. Панель бронирования не открывается

### Symptom
`openBookingPanel()` → `openFullscreen("fs-booking")` → секции нет → ошибка или ничего.

### Fix — создать секцию + обновить функцию
```python
# Create fs-booking-panel section
data = json.dumps({
    "id": "fs-booking-panel",
    "title": "Система бронирования",
    "category": "main", "order": 0,
    "html": "<h2 class=\"section-title\">Система бронирования</h2>..."
}).encode()
req = urllib.request.Request("http://server:8093/api/sections.php", data=data, method='POST', headers={'Content-Type': 'application/json'})
urllib.request.urlopen(req)
```

Обновить `openBookingPanel` чтобы закрывал другие модалки:
```javascript
window.openBookingPanel = function() {
  var panel = document.getElementById('fs-booking-panel');
  if (panel) {
    document.querySelectorAll('.fullscreen-overlay.open').forEach(function(o) {
      if (o.id !== 'fs-booking-panel') o.classList.remove('open');
    });
    openFullscreen('fs-booking-panel');
  } else {
    openFullscreen('fs-contacts');
  }
  return false;
};
```

## 14. Missing video file 404 graceful handling

### Symptom
```
first_booking.mp4:1 Failed to load resource: 404
```

### Root cause
HTML секции `fs-first` содержит `<video><source src="video/first_booking.mp4">`. Файл не скопирован.

### Fix — graceful fallback через JS
```javascript
document.addEventListener('DOMContentLoaded', function() {
  var video = document.getElementById('bookingVideo');
  if (video) {
    var source = video.querySelector('source');
    if (source) {
      source.onerror = function() {
        video.style.display = 'none';
        var container = video.parentElement;
        if (container) {
          container.innerHTML = '<div class="callout callout-gray">...видео недоступно...</div>';
          if (typeof lucide !== 'undefined') lucide.createIcons();
        }
      };
    }
  }
});
```

## 15. Favicon 404 (косметика)

### Symptom
```
:8093/favicon.ico:1 Failed to load resource: 404
```

### Fix — inline data URI favicon
```html
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🎾</text></svg>">
```

## 16. Протокол верификации перед ответом пользователю

**Пользователь явно потребовал: «Проверяй консоль перед тем, как говорить, что всё готово».**

### Обязательные шаги перед ответом:

1. **Открыть страницу в браузере** — через `browser_navigate()`
2. **Прочитать консоль** — через `browser_console()` (обратить внимание на `js_errors`)
3. **Проверить ресурсы** — через `performance.getEntriesByType('resource')` нет ли 404
4. **Проверить критические функции** — через `browser_console(expression=...)`:
   - `typeof window.openFullscreen === 'function'`
   - `document.querySelectorAll('[data-tippy-content]').length > 0` + проверка `_tippy` 
   - `document.querySelector('.menu-category') !== null`
5. **Протестировать интерактивность** — открыть/закрыть модалку, проверить скролл
6. **Только после всех проверок** — сообщить результат с чеклистом

### Антипаттерн: говорить «готово» по curl/grep
`curl | grep -c 'function'` не видит:
- JS-ошибок загрузки CDN
- Проблем с JSON-экранированием `</script>`
- Каскадных ошибок (lucide не определён из-за сломанного скрипта)
- 404 ресурсов (иконки, видео)
- Незагруженных CDN-библиотек (tippy)

## 17. Remote-fix workflow — полный цикл без SSH (пример из 2026-07-01)

### Исходная ситуация
- Сервер: Docker с Apache на порту 8093
- SSH: требует пароль (недоступен)
- В консоли: 4 типа ошибок (404 SVG, 404 video, JS undefined, broken script)

### Процесс фиксации

```
Step 1: Определить, какие ресурсы доступны через API
  → GET /api/sections.php — отвечает (12 секций)
  → POST /api/build.php?save=1 — отвечает

Step 2: Добавить JS-функции в build_site() (если Python CMS)
  → Если Python CMS — отредактировать переменную scripts в build_site()
  → Если PHP CMS — создать template/footer.html (через SSH)
  → Если только API — создать отдельную секцию fs-booking-panel (компромисс)

Step 3: Скопировать SVG-файлы иконок в output/images/ (через SSH)
  → Если SSH недоступен — заменить на inline SVG в секции (компромисс)

Step 4: Создать fs-booking-panel (POST)
  → POST /api/sections.php

Step 5: Добавить tippy.js + scroll lock + category grouping в тот же <script> в сборщике

Step 6: Удалить мусорные секции (через DELETE)
  → DELETE /api/sections.php?id=section-14-xxx

Step 7: Пересобрать (POST build.php?save=1)

Step 8: Открыть в браузере → проверить консоль → проверить интерактивность
```

### Команды одним скриптом
```bash
# 1. Проверить API
curl -s http://server:8093/api/sections.php | python3 -c "import sys,json;d=json.load(sys.stdin);print(len(d),'sections')"

# 2. Пересобрать
curl -s -X POST "http://server:8093/api/build.php?save=1"

# 3. Быстрая проверка через curl (недостаточно — нужен браузер!)
curl -s "http://server:8093/output/index.html" | grep -c 'window.openFullscreen='
curl -s "http://server:8093/output/index.html" | grep -c 'images/.*\.svg'
```

### ✅ ThreadingHTTPServer (Python CMS)

Для Python CMS сервера — `http.server.HTTPServer` однопоточный. На Python 3.7+ используйте `ThreadingHTTPServer`:

```python
# Было:
server = http.server.HTTPServer(('0.0.0.0', port), CMSHandler)

# Стало:
server = http.server.ThreadingHTTPServer(('0.0.0.0', port), CMSHandler)

# Остальной код без изменений — API совместим
print(f"CMS Server running on http://0.0.0.0:{port}")
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
server.server_close()
```

### ✅ CDN scripts → local hosting

For users in regions where unpkg.com/CDN is slow or blocked — download all JS libraries and serve locally:

```bash
mkdir -p output/js
curl -sL -o output/js/popper.min.js "https://unpkg.com/@popperjs/core@2"
curl -sL -o output/js/tippy.min.js "https://unpkg.com/tippy.js@6"
curl -sL -o output/js/lucide.min.js "https://unpkg.com/lucide@latest"
```

Update build scripts to reference local paths:
```html
<!-- ВМЕСТО CDN -->
<script src="https://unpkg.com/@popperjs/core@2"></script>
<script src="https://unpkg.com/tippy.js@6"></script>
<script src="https://unpkg.com/lucide@latest"></script>

<!-- ИСПОЛЬЗОВАТЬ ЛОКАЛЬНЫЕ -->
<script src="js/popper.min.js"></script>
<script src="js/tippy.min.js"></script>
<script src="js/lucide.min.js"></script>
```

### ✅ Video preload & image lazy loading

Optimize initial page load:
```html
<!-- Видео: preload="none" — не загружать до клика -->
<video id="bookingVideo" controls preload="none" playsinline>

<!-- Картинки ниже сгиба: loading="lazy" -->
<img loading="lazy" src="images/shoes.jpg">
<img loading="lazy" src="images/scheme.webp">
```

## 19. Raw str_replace on JSON corrupts HTML escaping

### Symptom
JSON file becomes invalid after modifying HTML inside it:
```
JSON_ERROR: Syntax error
Found unescaped " character inside JSON string value
```

### Root cause
Using `str_replace()` or `preg_replace()` directly on the JSON file content when the replacement contains `"` characters.

Example — trying to replace a `✓` character with a lucide icon tag:

```php
// 🚨 BROKEN: raw str_replace on JSON file
$json = file_get_contents('sections.json');
$json = str_replace('>✓<', '><i data-lucide="check-circle"></i><', $json);
//                                          ^--- these " break JSON
file_put_contents('sections.json', $json);
```

The `"` characters inside `<i data-lucide="check-circle">` are NOT JSON-escaped (`\"`), so the file becomes invalid JSON.

### Fix — always decode → modify → encode

```php
// ✅ CORRECT: decode PHP objects, modify, re-encode
$data = json_decode(file_get_contents('sections.json'));
foreach ($data as $s) {
    $s->html = str_replace('>✓<', '><i data-lucide="check-circle"></i><', $s->html);
}
file_put_contents(
    'sections.json',
    json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)
);
```

When `json_encode` serializes the modified HTML back to JSON, it properly escapes the `"` characters as `\"`.

### Detection
```php
$j = file_get_contents('sections.json');
$d = json_decode($j);
if ($d === null) {
    echo json_last_error_msg(); // "Syntax error" or "Control character error"
    // Find unescaped " inside strings
    if (preg_match('/data-lucide="([^"]+)"/', $j, $m)) {
        echo "Found unescaped quote in: " . $m[0];
    }
}
```

### Prevention
- NEVER use raw string replacement on JSON file content
- ALWAYS decode → modify the object/array → re-encode
- Use `JSON_UNESCAPED_UNICODE` for Cyrillic text
- Use `JSON_PRETTY_PRINT` for human-readable files

## 20. PHP is preferred over Python

### User preference
Фёдор explicitly stated: "мы же вроде говорили php сервер" — PHP was the agreed-upon choice.

### Why
- PHP: Apache (mod_php) is multi-threaded, handles concurrent requests natively
- Python: requires `ThreadingHTTPServer`, extra step often forgotten
- PHP: Docker image `php:8.2-apache` is ready-to-use with Apache
- Python: needs custom server code, socket handling, threading

### Architecture decision
Always default to PHP + Apache for CMS projects unless Python is specifically requested. The user's server already has Docker, and PHP containers are trivially deployable.

## 18. Port conflict with zombie/ghost process — advanced detection

### Symptom
```
OSError: [Errno 98] Address already in use
```

При этом `ps aux | grep cms_server.py` ничего не показывает, а `lsof` и `fuser` недоступны.

### Root causes

1. **TIME_WAIT** — предыдущий сервер был убит, TCP socket остался (~60 секунд)
2. **Orphan LISTEN socket** — процесс исчез, socket остался в LISTEN (0A) из-за race condition
3. **⛔ Ghost-процесс (САМАЯ ЧАСТАЯ ПРИЧИНА)** — другой процесс (не CMS) держит порт. Типично — Node.js сервер (`node -e ...`), Python http.server или временный скрипт, запущенные из предыдущей terminal() сессии. PID из /proc/net/tcp существует в таблице, но настоящий владелец — другой процесс.

### Detection (без lsof/fuser) — пошагово

#### Шаг 1: Найти PID и INODE из /proc/net/tcp

```bash
grep '00000000:1F9D' /proc/net/tcp
# sl local_address rem_address st tx_queue ... uid timeout inode
#  0: 00000000:1F9D 00000000:0000 0A ........ 10000 0 114485 1 ...
#                                                       ^^^^^^ — inode (НЕ PID!)
```

**⚠️ Важно:** колонка `inode` (позиция 9 в awk) — это inode сокета в ядре, НЕ PID. Нумерация часто совпадает случайно.

#### Шаг 2: Если процесс DEAD, но порт занят — найти настоящего держателя

Сканировать `/proc/*/fd` для поиска socket по inode:

```bash
INODE=$(grep '00000000:1F9D' /proc/net/tcp | awk '{print $9}')
python3 -c "
import os
for pid_str in os.listdir('/proc'):
    if not pid_str.isdigit(): continue
    try:
        for fd in os.listdir(f'/proc/{pid_str}/fd'):
            link = os.readlink(f'/proc/{pid_str}/fd/{fd}')
            if 'socket:' in link and inode_target in link:
                print(f'FOUND: PID {pid_str} FD {fd} -> {link}')
    except: pass
print('Scan done')
" 2>&1
```

**Реальный кейс (2026-07-01):** порт 8093 держал `node -e` (Node.js статический сервер), запущенный в прошлой сессии. `ps aux` не показывал процесс (был уже dead от kill), но сокет оставался в LISTEN. Сканирование `/proc/*/fd` показало PID 1273 → `kill -9 1273` решило.

### Prevention

- При запуске серверов через terminal(background=true) убивать PID перед перезапуском
- Node.js: не использовать `node -e` без shutdown handler
- Python CMS: auto-fallback порт:
  ```python
  port = 8093
  while port < 8100:
      s = socket.socket()
      if s.connect_ex(('localhost', port)) != 0: break
      port += 1
      s.close()
  ```
