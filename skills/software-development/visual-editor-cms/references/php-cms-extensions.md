# PHP CMS Extensions: Icon Picker, Config, Admin UX

Дополнения к visual-editor-cms: фичи, добавленные в процессе разработки CMS для школы тенниса.

## 🎨 Визуальный выбор иконок (Lucide picker)

В админке вместо текстового поля с datalist — модалка с сеткой Lucide-иконок.

### Требования
- lucide.min.js подключён на странице админки (`<script src="/js/lucide.min.js"></script>`)
- В админке есть модалка `#iconModal` с `z-index:3000` (выше модалки редактирования)

### CSS сетки
```css
.icon-picker-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));gap:4px;max-height:300px;overflow-y:auto;padding:4px}
.icon-picker-item{width:44px;height:44px;display:flex;align-items:center;justify-content:center;border-radius:8px;border:1px solid var(--border);background:var(--bg);cursor:pointer;transition:all 0.15s;color:var(--text2)}
.icon-picker-item:hover{border-color:var(--purple);background:var(--purple-light);color:var(--purple2);transform:scale(1.1)}
.icon-picker-item.active{border-color:var(--purple);background:var(--purple-light);color:var(--purple2);box-shadow:0 0 0 2px var(--purple-glow)}
.icon-search{width:100%;padding:8px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:13px;margin-bottom:8px;outline:none;transition:border-color 0.2s}
.icon-search:focus{border-color:var(--purple);box-shadow:0 0 0 2px var(--purple-light)}
.icon-picker-count{font-size:11px;color:var(--text3);margin-top:6px;text-align:center}
```

### JS — расширенный список (690+ иконок)

Базовая версия использует ~85 иконок. Можно расширить до **690+ иконок Lucide** — все имена валидны, библиотека lucide уже подключена через CDN.

Структура большого списка — строковые массивы с JS-комментариями-категориями. Пример расширенной секции:

```js
const ALL_ICONS = [
  // Основные
  'file-text','info','alert-circle','alert-triangle','check','check-circle','x','x-circle','help-circle','question-mark','plus','minus','slash','asterisk',
  // Стрелки
  'arrow-right','arrow-left','arrow-up','arrow-down','chevron-right','chevron-left','chevron-up','chevron-down','chevrons-right','chevrons-left','move-right','move-left',
  // Навигация
  'home','menu','search','plus-circle','minus-circle','external-link','link','unlink','route','map','map-pin','navigation','compass','crosshair','locate',
  // Редактирование
  'edit','edit-2','edit-3','pen','pen-tool','pencil','brush','eraser','scissors','clipboard','clipboard-list','clipboard-check','copy','save','trash','trash-2','delete','undo','redo',
  // Текст
  'type','bold','italic','underline','strikethrough','code','quote','align-left','align-center','align-right','align-justify','list','list-ordered','list-checks',
  // Медиа
  'image','images','video','camera','camera-off','film','music','mic','mic-off','volume','volume-1','volume-2','volume-x','headphones','radio','tv','monitor','tablet','smartphone','laptop','speaker',
  // Коммуникации
  'phone','phone-call','phone-incoming','phone-outgoing','phone-off','mail','mail-plus','message-square','message-circle','send','share','share-2','bell','bell-off','bell-ring',
  // Пользователи
  'user','users','user-plus','user-minus','user-check','user-x','user-cog','fingerprint','id-card','badge','badge-check',
  // Активности
  'activity','zap','award','trophy','crown','medal','star','star-off','sparkles','heart','heart-off','thumbs-up','thumbs-down','flame','trending-up','trending-down','flag','ticket','target','calendar','calendar-plus','calendar-check','calendar-x','calendar-days',
  // Финансы
  'dollar-sign','euro','pound','yen','bitcoin','shopping-bag','shopping-cart','credit-card','wallet','banknote','landmark','store','receipt','percent','gift',
  // Настройки
  'settings','settings-2','cog','sliders','sliders-vertical','toggle-left','toggle-right','wrench','hammer','tool','database','server','hard-drive','cloud','download','upload',
  // Сеть
  'wifi','wifi-off','bluetooth','signal','signal-high','signal-medium','signal-low','cast','printer','battery','battery-charging','battery-full','battery-medium','power','power-off','plug','plug-zap','lightbulb','lightbulb-off',
  // UI
  'grid','grid-3x3','layout','layout-grid','layout-list','sidebar','sidebar-close','sidebar-open','panel-left','panel-right','panel-top','panel-bottom','maximize','minimize','maximize-2','minimize-2','expand','collapse','square','circle','triangle','hexagon',
  // Время
  'clock','clock-1','clock-2','clock-3','clock-4','clock-5','clock-6','clock-7','clock-8','clock-9','clock-10','clock-11','clock-12','timer','alarm-clock','hourglass','watch','stopwatch',
  // Погода
  'sun','sunrise','sunset','moon','cloud','cloud-sun','cloud-moon','cloud-lightning','cloud-rain','cloud-snow','cloud-drizzle','cloud-fog','droplets','snowflake','wind','thermometer','umbrella','leaf','tree-pine',
  // Еда
  'coffee','cup-soda','beer','wine','glass-water','utensils','utensils-crossed','chef-hat','cake-slice','pizza','apple','orange',
  // Путешествия
  'plane','plane-takeoff','plane-landing','car','car-front','bus','train','ship','bike','truck','rocket','luggage','backpack','suitcase','tent',
  // Игры
  'gamepad','gamepad-2','puzzle','dice','dices','theater','mask','palette','paintbrush','paint-bucket','wand','party-popper','confetti','balloon',
  // Разное
  'building','building-2','castle','door-open','drill','egg','feather','flashlight','flower','gem','ghost','glass','glasses','grip','guitar','hand','hard-hat','inbox','infinity','key','key-round','languages','layers','library','life-buoy','log-in','log-out','magnet','mailbox','megaphone','microscope','more-horizontal','more-vertical','mouse','mouse-pointer','network','newspaper','notebook','package','package-check','package-open','pin','pin-off','play','podcast','popcorn','projector','qr-code','radar','radio-receiver','recycle','refresh-ccw','refresh-cw','router','rss','ruler','satellite','satellite-dish','save-all','scan','scan-line','scan-text','school','screen-share','scroll','search-check','search-code','shield','shield-check','shield-off','shirt','shuffle','smile','smile-plus','snowflake','sofa','sparkle','spline','sponge','square-activity','square-check','square-chevron-down','square-chevron-left','square-chevron-right','square-chevron-up','square-dashed','square-divide','square-dot','square-function','square-kanban','square-library','square-menu','square-minus','square-pen','square-percent','square-play','square-plus','square-power','square-user','square-x','stamp','stars','stethoscope','sticker','sticky-note','stop-circle','store','strikethrough','subscript','subtitles','sun-dim','sun-medium','sun-moon','superscript','swords','table','tags',
];

function openIconPicker() { document.getElementById('iconModal').classList.add('active'); renderIcons(ALL_ICONS); }
function closeIconPicker() { document.getElementById('iconModal').classList.remove('active'); }

function renderIcons(icons) {
  const grid = document.getElementById('iconGrid');
  const current = document.getElementById('edit-icon').value;
  grid.innerHTML = icons.map(name => {
    const a = name === current ? ' active' : '';
    return `<div class="icon-picker-item${a}" onclick="selectIcon('${name}')"><i data-lucide="${name}" style="width:18px;height:18px"></i></div>`;
  }).join('');
  document.getElementById('iconCount').textContent = icons.length + ' иконок';
  lucide.createIcons();
}

function filterIcons() { renderIcons(ALL_ICONS.filter(n => n.includes(document.getElementById('iconSearch').value.toLowerCase()))); }

function selectIcon(name) {
  document.getElementById('edit-icon').value = name;
  document.getElementById('edit-icon-preview').innerHTML = `<i data-lucide="${name}" style="width:16px;height:16px"></i>`;
  lucide.createIcons();
  closeIconPicker();
}
```

**Важно при расширении до 690+ иконок:**
- Комментарии-категории в массиве — только для читаемости, не влияют на логику
- Все имена должны быть уникальны — слить два списка и запустить дедупликацию
- Проверить валидность: `php -l index.php` после правки
- Поиск `name.includes(q)` работает и с большим списком

## ⚙️ Конфиг сайта (data/config.json)

Для редактируемых шапки, футера, ссылок контактов и бронирования.

### Структура config.json
```json
{
  "header": {
    "logo": "<svg>...</svg>",
    "schoolName": "Школа тенниса",
    "subtitle": "Описание"
  },
  "footer": { "enabled": true, "html": "<p>© 2024</p>" },
  "contacts": {
    "telegramUrl": "https://t.me/...",
    "maxUrl": "https://max.ru/...",
    "phone": "+7 (921) 960-29-90"
  },
  "booking": {
    "ios": "https://apps.apple.com/...",
    "android": "https://play.google.com/...",
    "web": "https://appevent.ru/..."
  }
}
```

### API: api/config.php
GET — отдаёт config.json. POST/PUT — сохраняет.

### Build script
Читает config, генерирует HTML для шапки/футера, подставляет через `str_replace` с плейсхолдерами `MHEADER`, `MFOOTER`.

### Admin panel
Модалка с табами: Шапка, Футер, Контакты, Бронирование. Поля ввода, предпросмотр SVG логотипа.

## 🖌️ Редактирование иконки + описания секции

У каждой секции в админке кнопка ⚙️, открывающая модалку с полями:
- **Название** — `title`
- **Иконка** — `icon` (имя Lucide)
- **Описание** — `menuDesc` (мелкий текст в меню сайта)

```js
async function saveEdit() {
  const data = { id: editTargetId, title, icon, menuDesc };
  await fetch('/api/sections.php', { method: 'PUT', body: JSON.stringify(data) });
}
```

Build script использует `$s['icon']` и `$s['menuDesc']` при генерации меню.

## 📱 Swipe-to-close для fullscreen-overlay (мобильные)

На мобильных устройствах fullscreen-оверлеи можно закрывать свайпом вправо:

```js
document.querySelectorAll('.fullscreen-overlay').forEach(function(el){
  var sx=0,curX=0,dr=false;
  el.addEventListener('touchstart',function(e){
    sx=e.touches[0].clientX;curX=0;dr=false;
  },{passive:true});
  el.addEventListener('touchmove',function(e){
    var dx=e.touches[0].clientX-sx;
    if(dx>10&&Math.abs(dx)>Math.abs(e.touches[0].clientY-sx)+5){
      dr=true;curX=dx;
      el.style.transform='translateX('+dx+'px)';
      el.style.opacity=0.6+(1-Math.min(1,dx/300))*0.4;
    }
  },{passive:true});
  el.addEventListener('touchend',function(){
    if(dr&&curX>100){el.classList.remove('open');document.body.style.overflow=''}
    el.style.transform='';el.style.opacity='';dr=false;
  },{passive:true});
});
```

Особенности:
- Срабатывает только при горизонтальном свайпе (>10px) — не конфликтует с вертикальным скроллом
- Порог закрытия: 100px
- Плавное затухание прозрачности при свайпе
- `passive:true` для производительности (не блокирует touch-скролл)
- Позиционирование: `position:fixed,inset:0,z-index:2000`, транслейт и opacity

## 🖥️ Fullscreen-bar на десктопах

Шапка оверлея (fullscreen-bar) должна быть ограничена по ширине на десктопах, чтобы не растягиваться на весь экран:

```css
.fullscreen-bar {
  max-width: 960px;
  margin: 0 auto;
  width: 100%;
  left: 0;
  right: 0;
}
```

Контент под шапкой — аналогично:
```css
.fullscreen-content {
  max-width: 960px;
  margin: 0 auto;
  width: 100%;
}
```

Стрелка назад должна сопровождаться текстом «Назад» для понятности:
```html
<span class="fullscreen-bar-left" onclick="closeFullscreen('sectionId')">
  <i data-lucide="chevron-left"></i> Назад
</span>
```

Текст «Назад» и кнопка закрытия (×) — по краям, название секции — по центру.

## 🔐 Права на файлы

PHP (www-data) не может писать в файлы, созданные через `docker exec` (они root):
```bash
docker exec cms-php chown www-data:www-data /var/www/html/data/*.json
docker exec cms-php chmod 664 /var/www/html/data/*.json
```

Симптом: API возвращает ok, но файл не обновляется, Permission denied в логах.

## 🏷️ Drag-and-drop категорий

Категории в модалке тоже перетаскиваются. HTML5 DnD, handle `⠿` слева. После сброса:
1. Собрать новый порядок из DOM
2. PUT /api/categories с массивом `[{id, name, order}, ...]`
3. Тосты с подтверждением

## 🎨 Тема админки vs тема сайта

Админка — тёмная тема (sidebar + фиолетовые акценты). Сайт — отдельная тема (светлая для спорта, тёмная по желанию). CSS-переменные в root изолированы: `admin.css` для админки, `templates/site.css` (через head.html) для сайта.

## 🐛 PHP JS-escpaing: частые ошибки

1. **`\"` в single-quoted PHP строках** — PHP оставляет `\"` как есть (backslash + quote), что ломает JS. Решение: использовать JS single-quotes `'...'` внутри PHP строк.
2. **`;` между минифицированными функциями** — `}}window.nextFunc` → SyntaxError. Решение: `;` после каждого `}}`.
3. **Проверка** — `curl url | python3 -c "import re; js=re.search(r'<script>(.*?)</script>', data); open('/tmp/c.js','w').write(js.group(1))" && node --check /tmp/c.js`
