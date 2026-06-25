# Загрузка существующего сайта в GrapesJS для визуального редактирования

**Дата:** 25.06.2026
**Пример:** Сайт «ЛенЯгода» (клубника оптом) загружен в демо GrapesJS на порту 8092

## Задача

Пользователь (Фёдор) хочет открыть существующий сайт в GrapesJS редакторе, чтобы редактировать его визуально — менять текст, блоки, сетку, карточки — прямо на канвасе.

## Техника

### 1. Извлечь CSS из оригинального сайта

```bash
# Скачать полный HTML
curl -s http://ORIGINAL-SITE/ > site.html
```

Извлечь CSS из `<style>` тегов в `<head>`:

```python
import re
with open('site.html') as f:
    html = f.read()

# Все <style> блоки
css_blocks = re.findall(r'<style>(.*?)</style>', html, re.DOTALL)
all_css = '\n'.join(css_blocks)
```

### 2. Извлечь HTML body (без скриптов)

```python
body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.DOTALL)
if body_match:
    body_html = body_match.group(1)
    # Убрать скрипты и onclick обработчики
    body_html = re.sub(r'<script[^>]*>.*?</script>', '', body_html, flags=re.DOTALL)
    body_html = re.sub(r'\bon\w+\s*=\s*"[^"]*"', '', body_html)
```

### 3. Вставить в GrapesJS через canvas.styles + setComponents

```js
// CSS через data:text/css — добавляется на канвас
const CSS = `...`; // извлечённый CSS

// body HTML
const BODY = `...`; // извлечённый body

editor = grapesjs.init({
  container: '#gjs',
  // ...
  canvas: {
    styles: [
      'https://fonts.googleapis.com/...', // шрифты (если нужны)
      'data:text/css,' + encodeURIComponent(CSS),  // CSS сайта
    ],
  },
});

editor.on('load', () => {
  editor.setComponents(BODY);  // загружаем содержимое
  // Открываем панель блоков
  setTimeout(() => {
    const btn = editor.Panels.getButton('views', 'open-blocks');
    if (btn) btn.set('active', true);
  }, 200);
});
```

### 4. Добавить кастомные блоки для редактирования

После загрузки сайта пользователь может его редактировать. Но GrapesJS не знает про CSS-классы оригинального сайта как «блоки» — они будут просто HTML элементами. Чтобы добавить новые блоки в стиле сайта, нужно зарегистрировать их через BlockManager с уже готовой CSS-разметкой.

```js
editor.BlockManager.add('usp-card', {
  label: 'USP Карточка',
  category: 'Сайт клубники',
  content: '<div class="usp-card"><div class="usp-card__num">01</div><svg...><h3>Заголовок</h3><p>Текст</p></div>',
});
```

### 5. Экспорт

После редактирования:
```js
// Экспорт HTML с оригинальным CSS + новым CSS
const html = editor.getHtml();
const css = editor.getCss();  // только новые/изменённые стили
const fullPage = `<!DOCTYPE html>...<style>${ORIGINAL_CSS}${css}</style>${html}...</html>`;
```

## Важные моменты

- **CSS классов**: GrapesJS не «понимает» CSS-классы сайта как структуру — это просто стилизованный HTML. Пользователь может менять текст, но не может добавить новую секцию «Преимущества» простым перетаскиванием — для этого нужен кастомный BlockManager с готовыми кусками разметки.
- **Шрифты**: Если сайт использует Google Fonts (или другие внешние шрифты), их нужно добавить и в `canvas.styles`, и в экспорт HTML.
- **Изображения**: Внешние ссылки (Unsplash, CDN) работают нормально. Локальные изображения нужно либо копировать, либо использовать внешние CDN.
- **Скрипты**: Любые JS-скрипты (слайдеры, анимации, формы) — удаляются из body. GrapesJS не исполняет JS на канвасе. После экспорта HTML скрипты нужно добавить обратно вручную или через кастомный блок.
