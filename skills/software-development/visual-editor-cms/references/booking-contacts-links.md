# Booking & Contacts Links Protocol

Протокол проверки и починки ссылок на бронирование/контакты во всех секциях CMS.

## Архитектура

Сайт имеет overlay-панели для бронирования и контактов:

```js
// Определены в build.php — встроены в output/index.html
window.openBookingPanel = function(){ openFullscreen('fs-booking-panel'); return false };
window.openContactsPanel = function(){ openFullscreen('fs-contacts'); return false };
```

Секции:
- **fs-booking-panel** — содержит кнопки iOS/Android/RuStore/Web-версии
- **fs-contacts** — содержит Telegram, Max, телефон, адрес

## Проверка всех ссылок

### 1. Найти все `href="#"` с `booking-link` классом

```php
$data = json_decode(file_get_contents('sections.json'), true);
foreach ($data as $s) {
    preg_match_all('/<a\s+[^>]*href="#"[^>]*>([^<]+)<\/a>/i', $s['html'] ?? '', $m);
    if (!empty($m[0])) {
        echo ($s['title'] ?? $s['id']) . "\n";
        foreach ($m[0] as $link) echo "  $link\n";
    }
}
```

### 2. Фикс: заменить `href="#"` на корректный onclick

```php
// Ссылка на бронирование
str_replace(
  '<a href="#" class="booking-link">системе бронирования</a>',
  '<a href="javascript:void(0)" onclick="openBookingPanel()" class="booking-link">системе бронирования</a>',
  $html
);
// Ссылка на администратора
str_replace(
  '<a href="#" class="booking-link">обратитесь к администратору</a>',
  '<a href="javascript:void(0)" onclick="openContactsPanel()" class="booking-link">обратитесь к администратору</a>',
  $html
);
```

### 3. Проверить в браузере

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

### 4. Секции, которые (всегда) должны иметь ссылки на бронирование

| Секция | Тип ссылки | 
|--------|-----------|
| Первое занятие (fs-first) | booking panel + contacts |
| Уровни игры (fs-levels) | booking panel |
| Оплата (fs-payment) | booking panel (×2) |
| Абонементы (fs-abonement) | booking panel + contacts |
| Акции (fs-promo) | contacts |
| Подарочные сертификаты (fs-certificates) | booking panel (×3) |
| ЧаВо (fs-faq) | booking panel |

### 5. После фикса — пересобрать сайт

```bash
curl -s http://localhost:8093/api/build.php
# Verify: grep "openBookingPanel" output/index.html | wc -l
```
