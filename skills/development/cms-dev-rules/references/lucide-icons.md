# Lucide Icon Patterns в CMS проекте

## Статические иконки (HTML)

```html
<i data-lucide="file-text" style="width:16px;height:16px"></i>
```

После загрузки страницы lucide.createIcons() заменяет `<i data-lucide="">` на `<svg>`.

## Динамические иконки (JS — innerHTML)

Когда вставляешь иконки через JS (после fetch, render, rebuild):

```javascript
element.innerHTML = '<i data-lucide="refresh-cw" style="width:14px;height:14px"></i> Собрать сайт';
try { lucide.createIcons(); } catch(e) {}
```

**НИКОГДА** не используй `textContent` для вставки lucide — теги отобразятся как текст.

## Превью иконки в реальном времени (edit modal)

```javascript
document.addEventListener('input', function(e) {
  if (e.target && e.target.id === 'edit-icon') {
    const preview = document.getElementById('edit-icon-preview');
    const val = e.target.value.trim();
    preview.innerHTML = val
      ? `<i data-lucide="${escapeHtml(val)}" style="width:16px;height:16px"></i>`
      : '❓';
    try { lucide.createIcons(); } catch(ex) {}
  }
});
```

## Полный код иконок для админки

Используется в модалке выбора иконок (iconModal):

### ALL_ICONS — список всех доступных иконок

```javascript
const ALL_ICONS = [
  'file-text','info','calendar','target','dollar-sign','users','award','clock',
  'shield','book-open','phone','mail','map-pin','chevron-down','zap','star',
  'heart','shopping-bag','credit-card','smartphone','globe','image','video',
  'headphones','alert-triangle','check-circle','help-circle','arrow-right',
  'arrow-left','arrow-up','arrow-down','external-link','home','menu','search',
  'plus','minus','x','check','edit-3','trash-2','settings','copy','save',
  'refresh-cw','list','check-square','message-square','message-circle','send',
  'share-2','bell','user','users','user-plus','activity','trophy','flag',
  'thumbs-up','crown','medal','trending-up','map','navigation','compass',
  'grid','columns','layout','sidebar','maximize-2','minimize-2','sun','moon',
  'eye','eye-off','lock','unlock','camera','monitor','tablet','wifi',
  'bluetooth','circle','square','triangle','bar-chart-3','pie-chart'
];
```

### Функции модалки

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
  preview.innerHTML = '<i data-lucide="' + escapeHtml(name) + '" style="width:16px;height:16px"></i>';
  try { lucide.createIcons(); } catch(e) {}
  closeIconPicker();
}
```

## Карта иконок для секций (проверено пользователем)

| Секция | Иконка | Смысл |
|--------|--------|-------|
| Первое занятие | `calendar` | Запись |
| Групповые занятия | `users` | Группа людей |
| Уровни игры | `trending-up` | Прогресс/роста |
| Перенос занятий | `calendar` | Календарь |
| Персональные занятия | `user-check` | Индивидуально |
| Оплата | `credit-card` | Платежи |
| Абонементы | `shopping-bag` | Покупки |
| Акции | `gift` | Подарок |
| Сертификаты | `award` | Награда |
| Важно знать | `shield` | Безопасность |
| FAQ | `help-circle` | Вопросы |
| Бронирование | `smartphone` | Приложение |
| Контакты | `phone` | Телефон |

## ⚠️ Lucide: проблема версий

На сервере может оказаться **lucide v1.23.0** (старый, ~5KB) — в нём почти нет иконок, `lucide.createIcons()` тихо ничего не делает.

**Проверка версии на сервере:**
```bash
curl -s http://localhost:8093/start/js/lucide.min.js | head -3
# Должно быть: lucide v0.130.0 - ISC
```

**Если v1.23 (старый):** скачать v0.130.0 с jsdelivr (v0.130.0 — последняя UMD-версия, где все иконки в одном файле):
```bash
curl -sL "https://cdn.jsdelivr.net/npm/lucide@0.130.0/dist/umd/lucide.min.js" -o lucide_0130.min.js
```

**Проверка наличия конкретной иконки:**
```bash
cat lucide.min.js | grep -c '"users"'   # >0 = есть
cat lucide.min.js | grep -c '"trending-up"'  # >0 = есть
```

## ⚠️ API-разрыв: v0.130.0 vs v1.23.0

При обновлении lucide с v1.23 на v0.130.0 меняется вызов `createIcons()`:

### Старая версия (v1.23)
```javascript
lucide.createIcons();  // работало
```

### Новая версия (v0.130.0+)
```javascript
// Требует явной передачи icons + nameAttr
lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"});
```

Параметр `nameAttr` указывает, какой атрибут искать (`data-lucide` — стандартный). Без него lucide ищет `icon-name` и ничего не находит.

**Где исправлять:**
1. **admin.php** — все вызовы `lucide.createIcons()` (8 мест: модалки, prevew, rebuild, render)
2. **api/build.php** — 2 вызова в PHP-строке (строка 98 и 100), которые генерируют output/index.html

### PHP-экранирование в build.php

`api/build.php` собирает output/index.html через конкатенацию PHP-строк в двойных кавычках. Правильный код:

```php
// В PHP-файле: \" выводится как " в JavaScript
. "lucide.createIcons({icons:lucide.icons,nameAttr:\"data-lucide\"});";
```

Это выведет в HTML:
```javascript
lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"});
```

**ВАЖНО:** Никогда не используй `sed` для правки build.php через SSH — многоуровневое экранирование (bash → SSH → docker exec → sh → sed) превращает `\"` в `\\\"`. Используй только `execute_code` с `subprocess` (читай файл → редактируй в Python → пиши обратно).

```python
import subprocess

# Читаем
result = subprocess.run(['ssh', ... , 'docker exec cms-php cat build.php'],
    capture_output=True, text=True)
content = result.stdout

# Правим в Python (никаких sed)
content = content.replace('lucide.createIcons()',
    'lucide.createIcons({icons:lucide.icons,nameAttr:"data-lucide"})')

# Пишем обратно
proc = subprocess.run(['ssh', ... , 'docker exec -i cms-php sh -c "cat > build.php"'],
    input=content, ...)
```

### После обновления lucide — не забыть output/js/

При пересборке сайта `build.php` не копирует lucide.min.js в output. После обновления lucide в `start/js/` надо вручную скопировать в `output/js/`:

```bash
docker exec cms-php cp /var/www/html/start/js/lucide.min.js /var/www/html/start/output/js/lucide.min.js
```

Без этого output/index.html будет ссылаться на старую версию.

## Расширенный список ALL_ICONS (265 иконок)

```javascript
const ALL_ICONS = ['file-text','info','calendar','target','dollar-sign','users',
'award','clock','shield','book-open','phone','mail','map-pin','chevron-down','zap',
'star','heart','shopping-bag','credit-card','smartphone','globe','image','video',
'headphones','alert-triangle','check-circle','help-circle','arrow-right','arrow-left',
'arrow-up','arrow-down','external-link','home','menu','search','plus','minus','x',
'check','edit-3','trash-2','settings','copy','save','refresh-cw','list','check-square',
'message-square','message-circle','send','share-2','bell','user','user-plus',
'user-minus','user-check','user-x','activity','trophy','flag','thumbs-up','crown',
'medal','trending-up','map','navigation','compass','grid','columns','layout','sidebar',
'maximize-2','minimize-2','sun','moon','eye','eye-off','lock','unlock','camera',
'monitor','tablet','wifi','bluetooth','circle','square','triangle','bar-chart-3',
'pie-chart','tag','tags','folder','folder-open','clipboard','edit-2','edit','pencil',
'pen-tool','eraser','brush','palette','paint-bucket','layers','archive','download',
'upload','refresh-ccw','rotate-cw','rotate-ccw','undo','redo','repeat','repeat-1',
'shuffle','play','pause','stop','skip-back','skip-forward','volume','volume-1',
'volume-2','volume-x','mic','mic-off','music','music-2','film','radio','tv','watch',
'battery','battery-charging','battery-full','battery-low','battery-medium','cpu',
'hard-drive','database','server','terminal','code','github','twitter','facebook',
'instagram','linkedin','at-sign','mail-check','mail-plus','mail-minus','mail-x',
'mail-open','phone-call','phone-forwarded','phone-incoming','phone-missed',
'phone-off','phone-outgoing','log-in','log-out','printer','scissors','link','link-2',
'unlink','paperclip','anchor','umbrella','coffee','gift','package','truck',
'shopping-cart','bookmark','book','bookmark-plus','bookmark-minus','alert-circle',
'alert-octagon','x-circle','x-square','plus-circle','plus-square','minus-circle',
'minus-square','slash','percent','asterisk','hash','bold','italic','underline',
'strikethrough','type','lock','unlock','shield-alert','shield-check','shield-off',
'thumbs-down','smile','frown','meh','laugh','accessibility','airplay','feather',
'flower-2','leaf','tree-pine','tree-deciduous','cherry','grape','apple','banana',
'citrus','egg','wheat','carrot','sandwich','pizza','wine','beer','cup-soda',
'thermometer','droplet','droplets','wind','cloud','cloud-rain','cloud-snow',
'cloud-lightning','cloud-sun','navigation-2','map-pin-off','crosshair','bar-chart-2',
'bar-chart-horizontal','line-chart','activity','user-cog','bell-off','bell-ring',
'bell-plus','bell-minus','file','file-plus','file-minus','file-check','file-x',
'file-search','file-edit','file-image','file-video','file-audio','file-code',
'folder-plus','folder-minus','folder-check','folder-x'
]; // 265 icons
```
