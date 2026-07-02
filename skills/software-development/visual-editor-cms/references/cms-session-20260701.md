# CMS Session Notes — 2026-07-01

Новые грабли и паттерны, обнаруженные в сессии с админкой теннисной школы.

## CSS content: unicode escapes (`\u2713` не работает)

**CSS `content: '\u2713'` — НЕ РАБОТАЕТ.** Это JS-формат (`\u2713` = ✕ в JS).
Для CSS нужен `\2713` (без `u`) или реальный символ.

```css
/* ❌ НЕ РАБОТАЕТ */
.check-list li::before { content: '\u2713'; }

/* ✅ РАБОТАЕТ */
.check-list li::before { content: '\2713'; }
.check-list li::before { content: '✓'; }  /* лучше */
```

**Правило:** В CSS всегда используйте реальные символы (✓, ✕, →, ←) — они читаемы,
переносимы, не зависят от кодировок.

## JS: `Unexpected identifier 'window'` после сборки

**Симптом:** После сборки при клике на пункт меню — `SyntaxError: Unexpected identifier 'window'`
и `openFullscreen is not defined`.

**Причина:** В минифицированном JS (всё в одну строку) после `function(){...}}` нет `;`.
Node.js/browser не вставляют ASI между `}` и `window` на одной строке.

```js
// ❌ ЛОМАЕТСЯ
window.a=function(){}}window.b=function(){}};

// ✅ РАБОТАЕТ — ; между выражениями
window.a=function(){}};window.b=function(){}};
```

**Фикс:** При конкатенации JS-строк в PHP всегда добавлять `;` после `}}` каждой функции.

## Category DnD: порядок не сохраняется

**Симптом:** Категории перетаскиваются визуально, но порядок не сохраняется.
Ошибок в консоли нет.

**Причина:** `catDragEnd()` обнуляет `catDragId = null`, а `catDrop()` проверяет
`if (!catDragId) return;` — завершается до сохранения.

**Фикс:** Сохранить ID в локальную переменную ДО вызова catDragEnd():
```js
async function catDrop(e) {
  e.preventDefault();
  const id = catDragId;   // ДО очистки
  catDragEnd(e);
  if (!id) return;
  const block = document.querySelector('.cat-block[data-id="' + id + '"]');
  // ... reorder
}
```

## Hover на некликабельных карточках

**Правило:** Не добавлять hover-эффекты (translateY, box-shadow) на `.card`, которые
не являются ссылками/кнопками. Hover — сигнал кликабельности; на статическом контенте
он отвлекает и вводит в заблуждение.

## File permissions при деплое через docker exec

**Симптом:** `Permission denied` при записи config.json через PHP.

**Причина:** `docker exec cat >` выполняет перенаправление от root.
PHP/Apache работает от `www-data`.

**Фикс:** После каждого деплоя — чинить владельца:
```bash
docker exec cms-php chown -R www-data:www-data /var/www/html/data/
docker exec cms-php chmod 664 /var/www/html/data/*.json
```

## Config system (data/config.json)

Для редактируемых элементов сайта (шапка, футер, ссылки) — отдельный файл:

```json
{
  "header": {"schoolName": "...", "subtitle": "...", "logo": "<svg>..."},
  "footer": {"enabled": true, "html": "..."},
  "contacts": {"telegramUrl": "...", "phone": "..."},
  "booking": {"ios": "...", "android": "...", "web": "..."}
}
```

**API:** `GET/POST /api/config.php` — грузит/сохраняет весь конфиг.

**Build:** PHP читает config.json и подставляет через str_replace плейсхолдеров
(MHEADER, MFOOTER) в шаблоне head.html.

## Icon picker с Lucide

Для выбора иконок в админке:
1. Подключить `lucide.min.js` на страницу
2. Создать модалку с сеткой `<i data-lucide="icon-name"></i>`
3. Поиск/фильтр, клик — выбор
4. `lucide.createIcons()` для рендера иконок после вставки в DOM

**Важно:** lucide не подключён в админке по умолчанию — нужно явно добавить
`<script src="/js/lucide.min.js"></script>` в `<head>`, иначе `typeof lucide === 'undefined'`.
