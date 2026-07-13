# WP Core Padding Override: BM Card в full-width группах

## Проблема

WordPress core на >=600px добавляет:

```css
@media (min-width: 600px) {
    [data-align=full] .wp-block-group > .wp-block {
        padding-left: 0;
        padding-right: 0;
    }
}
```

Это обнуляет padding у ВСЕХ вложенных блоков внутри `[data-align=full] .wp-block-group`.
Селектор `.wp-block-group > .wp-block` хватает любые блоки — и core, и кастомные.

## Где живёт?

Файл: `wp-includes/css/dist/edit-post/classic.min.css` — **editor-only CSS**, грузится ТОЛЬКО в админке. На фронтенд не влияет.

- **Editor** (админка): padding обнулён — текст внутри BM Card прижат к краям
- **Frontend** (готовая страница): всё нормально, паддинги на месте

Всегда проверять на готовой странице (Ctrl+Shift+R, инкогнито), а не в редакторе.

## Решение для редактора (куда добавить CSS)

### Куда писать

Наиболее надёжное место — `editor.css` плагина кастомного блока, потому что:
- Грузится ТОЛЬКО в редакторе
- Идёт после `classic.min.css` (побеждает по каскаду)
- Не затрагивает фронтенд

Путь: `/wp-content/plugins/bm-blocks/blocks/gbm-card/editor.css`

### ❌ ЧТО НЕ РАБОТАЕТ — `inherit`

```css
padding-left: inherit !important;  /* ❌ даёт 0px */
padding-right: inherit !important; /* ❌ даёт 0px */
```

**Почему:** `inherit` берёт значение от родительского элемента. А родитель тоже внутри `[data-align=full] .wp-block-group`, и его padding тоже обнулён core-стилем. Поэтому `inherit` наследует 0 — не исправляет ситуацию.

### ✅ ПРАВИЛЬНЫЙ ФИКС — CSS-переменная

```css
@media (min-width: 600px) {
    [data-align="full"] .wp-block-group > .wp-block.wp-block-gbm-template-card {
        padding-left: var(--content-card-padding) !important;
        padding-right: var(--content-card-padding) !important;
    }
}
```

**Почему работает:**
- Более специфичный селектор (добавлен класс блока `.wp-block-gbm-template-card`)
- `!important` перебивает core-стиль (даже если core CSS грузится после)
- `var(--content-card-padding)` берёт значение из CSS-переменной, а НЕ наследует от родителя

### Результат

```
До:   padding: 24px 0px    (top/bottom нормально, left/right = 0)
После: padding: 24px        (все стороны одинаково)
```

## Обход кэша браузера

После сохранения `editor.css` редактор может показывать СТАРУЮ версию файла (кэш браузера). Симптом: curl показывает новый код, а в редакторе паддинги всё ещё 0.

**Причина:** `editor.css?ver=7.0.1` — версия привязана к версии WordPress, не меняется при изменении файла.

**Форс-сброс кэша в консоли браузера (на странице редактора):**

```js
// Найти ссылку на editor.css в iframe и сменить URL с кэш-бастером
const f = document.querySelector('iframe');
const doc = f.contentDocument;
const link = Array.from(doc.querySelectorAll('link[rel="stylesheet"]'))
  .find(l => l.href.includes('editor.css'));
if (link) link.href = link.href.split('?')[0] + '?cb=' + Date.now();
```

После этого проверить computed style:
```js
const card = doc.querySelector('.wp-block-gbm-template-card');
const s = doc.defaultView.getComputedStyle(card);
console.log(s.padding); // должно быть "24px" (или значение --content-card-padding)
```

## Альтернативы

1. **style.css темы** — не рекомендуется, т.к. стили темы грузятся раньше core editor-стилей
2. **Additional CSS (customizer)** — работает, но грузится и на фронт (избыточно для editor-only правила)
3. **Отключение editor-styles в functions.php** — требует доступа к файлам, слишком грубое решение
4. **Отдельный fix-gutenberg.css** — нормально, но создавать имеет смысл только если исправлений >3

## Проверка

```bash
# Файл сохранён?
curl -s 'http://site/wp-content/plugins/bm-blocks/blocks/gbm-card/editor.css' | grep 'content-card-padding'
# Должен показать строку с override

# В редакторе (через DevTools)
# См. раздел "Обход кэша браузера" выше
```
