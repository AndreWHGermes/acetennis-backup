# Class-based modal delegation (open-fs-{id})

Режим открытия модальных окон через CSS-класс вместо onclick. Предложено Фёдором, реализовано 2026-07-08.

## Проблема

GrapesJS редактор вырезает inline onclick-атрибуты из HTML при сохранении. Ссылки вида `<a class="booking-link" href="#" onclick="openBookingPanel(); return false;">` после прохода через редактор теряют onclick и перестают работать.

## Решение: класс `open-{id}`

Вместо onclick — класс вида `open-fs-booking-panel`. Делегированный JS-обработчик перехватывает клик по любой ссылке с таким классом и открывает соответствующую секцию.

### HTML

```html
<!-- Было (ломается в редакторе): -->
<a class="booking-link" href="#" onclick="openBookingPanel(); return false;">системе бронирования</a>

<!-- Стало (работает в редакторе): -->
<a class="open-fs-booking-panel" href="#">системе бронирования</a>
```

### JS-обработчик (build.php)

```javascript
// Единый обработчик для всех open-{id} ссылок
document.addEventListener('click', function(e) {
  var a = e.target.closest('a');
  if (!a) return;
  var c = a.className || '';
  if (typeof c === 'string' && c.match(/\bopen-fs-[\w-]+/)) {
    var m = c.match(/\bopen-(fs-[\w-]+)/);
    if (m && window._sectionModes && window._sectionModes.some(function(s) { return s.id === m[1]; })) {
      e.preventDefault();
      openSection(m[1]);
    }
  }
});
```

### PHP-строка для build.php (без ошибок экранирования)

```php
. "document.addEventListener('click',function(e){"
. "var a=e.target.closest('a');if(!a)return;"
. "var c=a.className||'';"
. "if(typeof c==='string'&&c.match(/\\\\bopen-fs-[\\\\w-]+/)){"
. "var m=c.match(/\\\\bopen-(fs-[\\\\w-]+)/);"
. "if(m&&window._sectionModes&&window._sectionModes.some(function(s){return s.id===m[1]})){"
. "e.preventDefault();openSection(m[1])}});"
```

### Замена старых onclick-функций

Из build.php нужно удалить:

```php
. "window.openBookingPanel=function(){openSection('fs-booking-panel');return false};"
. "window.openContactsPanel=function(){openSection('fs-contacts');return false};"
```

### Миграция данных (sections.json)

Все старые onclick-ссылки заменяются через PHP. **Важно: атрибуты могут быть в разном порядке** — нужно заменять несколько вариантов:

```php
// ===== openBookingPanel → open-fs-booking-panel =====

// Вариант 1: class="booking-link" href="#" onclick="..."
$html = str_replace(
    'class="booking-link" href="#" onclick="openBookingPanel(); return false;"',
    'class="open-fs-booking-panel" href="#"',
    $html
);

// Вариант 2: href="#" onclick="..." class="booking-link"
$html = str_replace(
    'href="#" onclick="openBookingPanel(); return false;" class="booking-link"',
    'class="open-fs-booking-panel" href="#"',
    $html
);

// Вариант 3: голый onclick без класса (если booking-link уже был заменён ранее)
$html = str_replace(
    ' onclick="openBookingPanel(); return false;"',
    '',
    $html
);


// ===== openContactsPanel → open-fs-contacts =====

// Вариант 1
$html = str_replace(
    'class="booking-link" href="#" onclick="openContactsPanel(); return false;"',
    'class="open-fs-contacts" href="#"',
    $html
);

// Вариант 2
$html = str_replace(
    'href="#" onclick="openContactsPanel(); return false;" class="booking-link"',
    'class="open-fs-contacts" href="#"',
    $html
);

// Вариант 3: голый onclick
$html = str_replace(
    ' onclick="openContactsPanel(); return false;"',
    '',
    $html
);
```

**Проверка после миграции:** ни одна секция не должна содержать `booking-link`, `openBookingPanel` или `openContactsPanel`.

```bash
# Проверка через grep на сервере
docker exec cms-php grep -c 'booking-link\|openBookingPanel\|openContactsPanel' /var/www/html/start/data/sections.json
# Должно быть 0
```

**Выполнение миграции через SSH (PHP на сервере):**

```php
<?php
$data = json_decode(file_get_contents('/var/www/html/start/data/sections.json'), true);
foreach ($data as &$s) {
    $html = $s['html'] ?? '';
    
    // Все замены booking → open-fs-*
    $patterns = [
        'class="booking-link" href="#" onclick="openBookingPanel(); return false;"' => 'class="open-fs-booking-panel" href="#"',
        'href="#" onclick="openBookingPanel(); return false;" class="booking-link"' => 'class="open-fs-booking-panel" href="#"',
        ' onclick="openBookingPanel(); return false;"' => '',
        'class="booking-link" href="#" onclick="openContactsPanel(); return false;"' => 'class="open-fs-contacts" href="#"',
        'href="#" onclick="openContactsPanel(); return false;" class="booking-link"' => 'class="open-fs-contacts" href="#"',
        ' onclick="openContactsPanel(); return false;"' => '',
        // Also handle links with id attributes
        'id="itk4g" href="#" class="booking-link"' => 'id="itk4g" href="#" class="open-fs-booking-panel"',
        'id="i8wci" href="#" class="booking-link"' => 'id="i8wci" href="#" class="open-fs-contacts"',
    ];
    
    foreach ($patterns as $old => $new) {
        $html = str_replace($old, $new, $html);
    }
    
    $s['html'] = $html;
}
file_put_contents('/var/www/html/start/data/sections.json', json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

## Преимущества

1. **Не вырезается редактором** — GrapesJS не трогает CSS-классы
2. **Можно задать через Traits** — пользователь добавляет класс в панели свойств
3. **Единый обработчик** — не нужно новых функций для каждой секции
4. **Совместимость** — классовый и href-обработчики (`<a href="#section-id">`) работают вместе
5. **Чистый HTML** — без inline-кода

## Связанные файлы

- `api/build.php` — JS-обработчик и удаление старых функций
- `data/sections.json` — замена onclick на open-{id}
- `editor.html` — traits для tip через component:create (без gjs-tip типа)
