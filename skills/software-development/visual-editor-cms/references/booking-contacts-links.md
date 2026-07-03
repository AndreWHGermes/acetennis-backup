# Booking & Contacts Links Protocol

Протокол проверки и починки ссылок на бронирование/контакты во всех секциях CMS.

## Архитектура

Сайт имеет overlay-панели для бронирования и контактов, открываемые JS-функциями встроенными в build.php:

```js
// Определены в build.php — встроены в output/index.html
window.openBookingPanel = function(){ openFullscreen('fs-booking-panel'); return false };
window.openContactsPanel = function(){ openFullscreen('fs-contacts'); return false };
```

Секции:
- **fs-booking-panel** — содержит кнопки iOS/Android/RuStore/Web-версии
- **fs-contacts** — содержит Telegram, Max, телефон, адрес

## Три вида проблемных ссылок

Ссылки на систему бронирования или администратора могут быть в одном из трёх состояний:

| Состояние | Пример | Проблема |
|-----------|--------|----------|
| **Без href** | `<a class="booking-link">системе бронирования</a>` | Ничего не делает, не кликабельно |
| **Только href="#"** | `<a href="#" class="booking-link">системе бронирования</a>` | Скроллит страницу вверх (якорь) |
| **С onclick** | `<a class="booking-link" href="#" onclick="openBookingPanel(); return false;">...</a>` | ✅ Работает |

## Проверка всех ссылок

### 1. Найти все потенциально проблемные ссылки

PHP-скрипт для поиска ссылок без onclick:

```php
$data = json_decode(file_get_contents('sections.json'), true);
foreach ($data as $s) {
    $html = $s['html'] ?? '';
    preg_match_all('/<a\s+class="booking-link"[^>]*>([^<]+)<\/a>/i', $html, $m);
    foreach ($m[0] as $i => $link) {
        if (strpos($link, 'onclick') === false) {
            echo ($s['title'] ?? $s['id']) . ": \"{$m[1][$i]}\" — нет onclick\n";
        }
    }
}
```

### 2. Фикс: заменить голые ссылки на корректный onclick

В PHP-скрипте через str_replace для каждого вида текста ссылки:

```php
// Ссылка на бронирование — без href
str_replace(
  '<a class="booking-link">системе бронирования</a>',
  '<a class="booking-link" href="#" onclick="openBookingPanel(); return false;">системе бронирования</a>',
  $html
);
// Ссылка на бронирование — с href="#" (тоже не работает без onclick)
str_replace(
  '<a href="#" class="booking-link">системе бронирования</a>',
  '<a class="booking-link" href="#" onclick="openBookingPanel(); return false;">системе бронирования</a>',
  $html
);
// Ссылка на бронирование со склонением «систему»
str_replace(
  '<a href="#" class="booking-link">систему бронирования</a>',
  '<a class="booking-link" href="#" onclick="openBookingPanel(); return false;">систему бронирования</a>',
  $html
);
// Ссылка на администратора — без href
str_replace(
  '<a class="booking-link">обратитесь к администратору</a>',
  '<a class="booking-link" href="#" onclick="openContactsPanel(); return false;">обратитесь к администратору</a>',
  $html
);
// Ссылка на администратора — с href="#
str_replace(
  '<a href="#" class="booking-link">напишите администратору</a>',
  '<a class="booking-link" href="#" onclick="openContactsPanel(); return false;">напишите администратору</a>',
  $html
);
// Ссылка на администратора в секции Акции
str_replace(
  '<a class="booking-link" href="#" onclick="openContactsPanel(); return false;">свяжитесь с администратором</a>',
  'свяжитесь с администратором',
  $html  // эта уже правильная, не трогать
);
```

**Важно:** PHP `str_replace` ищет точное совпадение — кавычки, пробелы и порядок атрибутов должны совпадать 1:1. Если разметка в sections.json сгенерирована GrapesJS, порядок атрибутов может отличаться (например, `class="booking-link" href="#"` vs `href="#" class="booking-link"`). Делайте по одному паттерну на каждый уникальный вариант.

### 3. Сохранение через json_decode/json_encode

Любые изменения HTML внутри JSON-файлов — ТОЛЬКО через json_decode → модификация → json_encode. Прямая str_replace на сыром JSON ломает экранирование кавычек.

```php
$data = json_decode(file_get_contents('sections.json'), true);
foreach ($data as &$s) {
    $s['html'] = str_replace(/* ... */);
}
file_put_contents('sections.json', json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

### 4. Пересборка сайта

После фикса — пересобрать через build.php:

```bash
curl -s http://HOST:PORT/start/api/build.php
# Verify:
curl -s http://HOST:PORT/start/ | grep -oP 'openBookingPanel|openContactsPanel' | sort | uniq -c
# Должно быть не меньше, чем ожидаемых ссылок
```

### 5. Проверить в браузере

```js
// Функция существует?
typeof openBookingPanel // → "function"
typeof openContactsPanel // → "function"
// Элемент существует?
document.getElementById('fs-booking-panel') // → div.fullscreen-overlay
document.getElementById('fs-contacts') // → div.fullscreen-overlay
// Вызов работает?
openBookingPanel();
document.getElementById('fs-booking-panel').className // → "fullscreen-overlay open"
```

## Секции, которые должны иметь ссылки

| Секция | Тип ссылки | 
|--------|-----------|
| Первое занятие (fs-first) | booking panel + contacts |
| Уровни игры (fs-levels) | booking panel |
| Оплата (fs-payment) | booking panel (×2) |
| Абонементы (fs-abonement) | booking panel + contacts |
| Акции (fs-promo) | contacts |
| Подарочные сертификаты (fs-certificates) | booking panel (×3) |
| ЧаВо (fs-faq) | booking panel |

## Проверка после деплоя

```bash
curl -s http://HOST:PORT/start/ | grep -oP 'booking-link[^<]*</a>'
# Каждая ссылка должна содержать onclick="openBookingPanel()" или onclick="openContactsPanel()"
# Не должно быть href="#" без onclick или <a class="booking-link"> без href
```
