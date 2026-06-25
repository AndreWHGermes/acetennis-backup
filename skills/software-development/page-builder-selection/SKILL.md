---
name: page-builder-selection
description: |
  Evaluate and set up visual page builders for Бизнес-Машина.
  Covers: evaluation criteria against business model (подписка→отдать клиенту),
  Фёдор's CSS Grid + Gutenberg-block requirements, comparative analysis of
  open-source tools (GrapesJS, TipTap, Editor.js, BlockNote, Payload CMS),
  and GrapesJS deployment on Caddy with grapesjs-plugin-toolbox.
  NOT about static-site generators or multi-page builders (see static-multipage-site-builder).
tags: [page-builder, grapesjs, css-grid, visual-editor, caddy, tool-evaluation]
---
# Page Builder Selection — выбор и установка визуального редактора

## Когда применять

- Пользователь(и) просят «визуальный редактор как Gutenberg, но без WordPress»
- Нужно сравнить open-source page builders для Бизнес-Машины
- Требуется установка GrapesJS с плагином CSS Grid
- Обсуждается бизнес-модель: подписка → отдельный сервер → отдать клиенту

## Ключевые требования (от Фёдора)

1. **Редактируемая CSS Grid сетка** — не просто flexbox-колонки, а полноценный `grid-template-columns/rows` с `fr`, `px`, `%`, `minmax()`, `auto-fill`, `gap`
2. **Вложенные блоки** — внутрь ячеек сетки можно добавлять: текст, картинки, кнопки, карточки, слайдеры
3. **Все блоки Gutenberg** — заголовки, параграфы, изображения, кнопки, цитаты, списки, таблицы, разделители, видео/embed
4. **Слайдер/карусель** — с автопрокруткой, стрелками, настройками
5. **Карточка (card)** — блок с изображением, заголовком, текстом, кнопкой
6. **Drag-and-drop** — перетаскивание блоков из панели на канвас
7. **Open-source, self-hosted** — можно поставить на свой сервер

## Бизнес-модель (от Андрея)

Три сценария:

| Сценарий | Что происходит | Критично для выбора |
|---|---|---|
| **Подписка** | Сайт на нашем сервере, Hermes автоматизация | Интеграция с Caddy, Hermes |
| **Запасной сервер** | Отдельный VPS с ручным доступом | Нет зависимостей от БД, лёгкий перенос |
| **Отказ клиента** | Отдаём клиенту ZIP с сайтом + админкой | HTML-экспорт, работает без сервера, любой хостинг |

## Сравнительный анализ (RLM-подход)

### Критерии оценки (1-10)

1. Соответствие требованиям Фёдора (сетка, колонки, слайдер, карточки)
2. Соответствие бизнес-модели (подписка → отдать клиенту)
3. Простота интеграции с Бизнес-Машиной
4. Self-hosted
5. Автономность клиента после отказа от подписки
6. Гибкость/расширяемость
7. Производительность и вес
8. Сообщество и поддержка
9. Лицензия
10. Риски

### Результаты (24.06.2026)

| Инструмент | Балл | Вердикт |
|---|---|---|
| **GrapesJS** | **88/100** 🏆 | **ВЫБРАН** |
| TipTap | 68/100 | ❌ Rich-text редактор, не page builder |
| Editor.js | ~55/100 | ❌ Нет nested blocks, нет сетки |
| Payload CMS | ~60/100 | ❌ Нет drag-and-drop, тяжёлая |
| BlockNote | ~50/100 | ❌ Только React, слабая экосистема |

### Почему GrapesJS

- **Единственный** с готовым WYSIWYG drag-and-drop page builder из коробки
- **CSS Grid** — через плагин `grapesjs-plugin-toolbox` (визуальный редактор grid-template-columns/rows, fr/px/%, auto-fill, gap)
- **Слайдер** — через `grapesjs-carousel-component` на Swiper/Embla
- **Экспорт** — чистый HTML + CSS + JSON, без БД
- **Клиент уходит** — забирает ZIP, открывает на любом хостинге (GitHub Pages, Netlify, любой)
- **Лицензия** — BSD-3 (максимально свободная, можно форкнуть)
- **10 лет** стабильности, 26K ⭐ на GitHub

### Почему НЕ TipTap

TipTap — это rich-text редактор (как Google Docs), а не page builder. Чтобы сделать из него то же что GrapesJS даёт из коробки:
- Сетку/колонки писать с нуля (ProseMirror нода, 2-5 дней)
- Слайдер писать с нуля (3-5 дней)
- Card блок писать с нуля (2 дня)
- Drag-and-drop блоков писать с нуля (5-7 дней)
- WYSIWYG канвас писать с нуля (недели)
**Итого: 2-3 месяца против 2 дней у GrapesJS.**

## Развёртывание демо

См. `static-content-serving` для общей процедуры деплоя статики на Caddy. Ниже — специфика для GrapesJS.

### Установка пакетов на сервере Hermes

```bash
mkdir -p /opt/data/grapesjs-demo
cd /opt/data/grapesjs-demo
npm init -y
npm install grapesjs grapesjs-plugin-toolbox
```

### Файлы для копирования на хост

GrapesJS — клиентская библиотека. Редактор работает как статический HTML. Нужно скопировать на хост:

| Файл | Откуда (в контейнере) | Куда (на хосте) |
|------|----------------------|-----------------|
| `index.html` | `/opt/data/grapesjs-demo/index.html` | `/var/www/grapesjs-demo/` |
| `grapes.min.js` | `node_modules/grapesjs/dist/grapes.min.js` | `/var/www/grapesjs-demo/js/` |
| `grapes.min.css` | `node_modules/grapesjs/dist/css/grapes.min.css` | `/var/www/grapesjs-demo/css/` |
| `grapesjs-plugin-toolbox.min.js` | `node_modules/grapesjs-plugin-toolbox/dist/grapesjs-plugin-toolbox.min.js` | `/var/www/grapesjs-demo/js/` |
| `grapesjs-plugin-toolbox.min.css` | `node_modules/grapesjs-plugin-toolbox/dist/grapesjs-plugin-toolbox.min.css` | `/var/www/grapesjs-demo/css/` |

⚠️ **Железное правило: после scp исправить права.** Caddy не-root — не читает файлы 600. Всегда:
```bash
ssh root@HOST "chmod -R 644 /var/www/grapesjs-demo/* && chmod 755 /var/www/grapesjs-demo /var/www/grapesjs-demo/js /var/www/grapesjs-demo/css"
```

Деплой и проверка порта — см. `static-content-serving`.

## Структура index.html для демо

Базовый HTML (см. `references/demo-setup-guide.md` для полного файла):

```html
<!-- GrapesJS через CDN или локальные файлы -->
<link rel="stylesheet" href="css/grapes.min.css">
<script src="js/grapes.min.js"></script>
<script src="js/grapesjs-plugin-toolbox.min.js"></script>

<!-- Панель управления: Сохранить, Загрузить, Экспорт HTML, Экспорт JSON -->
<!-- Автосохранение каждые 30 сек + Ctrl+S -->

<script>
const editor = grapesjs.init({
  container: '#gjs',
  plugins: ['gjs-preset-webpage', 'grapesjs-plugin-toolbox'],
  storageManager: false, // не используем встроенное хранилище
  // ...
});

// Сохранение в localStorage
function saveProject() {
  localStorage.setItem('grapesjs-project-data',
    JSON.stringify(editor.getProjectData()));
}

// Экспорт HTML
function exportHTML() {
  const html = editor.getHtml();
  const css = editor.getCss();
  // создать Blob → скачать site.html
}
</script>
```

## Питфоллы

### Деплой

- **Права на файлы**: После scp на хост index.html имеет права 600 (rw-------). Caddy запущен не от root — не может прочитать. Обязательно `chmod 644`
- **Порт занят**: Caddyfile может уже содержать другой проект на том же порту. Всегда проверять `grep -c ':<PORT>' /etc/caddy/Caddyfile` + `ss -tlnp | grep ':<PORT>'`
- **Caddy fmt + reload**: После добавления блока обязательно `caddy fmt --overwrite && caddy reload` (не systemctl restart)

### GrapesJS работает через CDN, НЕ через локальные файлы

**Критическое открытие (25.06.2026)**: Подключение GrapesJS через локальные файлы (`js/grapes.min.js` из `node_modules/`) может вызывать проблемы с загрузкой контента в iframe редактора — страница отдаёт 200, но iframe пуст.

**Проверенное рабочее решение**: подключение через CDN (`unpkg.com/grapesjs`). CDN-версия гарантированно загружает iframe-контент.

```html
<!-- РАБОТАЕТ -->
<link rel="stylesheet" href="https://unpkg.com/grapesjs/dist/css/grapes.min.css">
<script src="https://unpkg.com/grapesjs"></script>

<!-- НЕ РАБОТАЕТ (пустой iframe) -->
<link rel="stylesheet" href="css/grapes.min.css">
<script src="js/grapes.min.js"></script>
```

Для production можно собрать webpack/vite бандл с плагинами — для демо/быстрой проверки всегда использовать CDN.

### `fromElement: true` обязателен

Без `fromElement: true` контент, установленный через `editor.setComponents()`, может не отображаться в iframe редактора. Всегда включать:

```js
const editor = grapesjs.init({
  container: '#gjs',
  fromElement: true,  // обязательно!
  // ...
});
```

### `grapesjs-plugin-toolbox` через CDN ломает редактор

Плагин `grapesjs-plugin-toolbox` при подключении через CDN (`https://unpkg.com/grapesjs-plugin-toolbox`) вызывает ошибку — редактор инициализируется, но контент в iframe не отображается (пустой белый холст).

**Решение**: не подключать toolbox через CDN. Если нужен CSS Grid:
1. Использовать `styleManager` с кастомной секцией `CSS Grid` (текстовые поля для `grid-template-columns`, `gap` и др.)
2. Написать кастомные блоки-шаблоны с inline `display:grid` стилями (см. блоки в `editor.BlockManager.add()`)

```js
// CSS Grid через Style Manager (без плагина) — работает
styleManager: {
  sectors: [{
    name: 'CSS Grid', open: true,
    buildProps: ['display', 'grid-template-columns', 'grid-template-rows', 'gap']
  }]
}
```

Производительность плагина toolbox на хосте проверить не удалось — может работать при правильной сборке (webpack/vite), а не через CDN.

### Блоки регистрировать в `editor.on('load')` или сразу после `init()`

Блоки через `editor.BlockManager.add()` можно регистрировать сразу после `grapesjs.init()` — не обязательно ждать `load` event. Но контент через `editor.setComponents()` надо вызывать именно в `editor.on('load')`.

### Верификация после деплоя

**Недостаточно**: проверить curl 200 на хостинге.
**Обязательно**: открыть URL через **browser_navigate из внешней среды** и проверить, что:
- iframe редактора содержит HTML-элементы (видно в snapshot внутри iframe)
- панель инструментов отображается
- блоки можно открыть (клик на ▣)

Curl показывает только что HTML отдан — он не покажет что iframe пуст. Только browser-проверка выявит проблему.

### Оценки времени

Андрей категорически против завышенных оценок. GrapesJS — клиентская библиотека:
- Установка пакетов: 2-3 минуты (`npm install grapesjs`)
- Создание базовой демки: 5-10 минут (один HTML-файл)
- Развёртывание на Caddy: 5-10 минут (scp + caddy fmt + reload)
- Добавление кастомных блоков: 15-30 минут
- Интеграция плагина toolbox: может потребовать отладки (см. питфолл выше)

Не писать «1-3 дня» или «3-5 дней» — это некорректно. Полный цикл от npm install до рабочей демки на сервере — 15-30 минут.

### mейнтейнер grapesjs-plugin-toolbox

~42 ⭐ на GitHub, может потребоваться адаптация под новую версию GrapesJS. Код плагина — ~500 строк, его можно форкнуть и поправить.

## Связанные навыки

- `landing-page-design` — дизайн-пайплайн для сайтов (Scout → Designer → Chief)
- `static-multipage-site-builder` — статические многостраничные сайты из Markdown
- `web-dashboard-development` — дашборды (другая технология, но тот же Caddy-деплой)
- `image-sourcing` — подбор изображений для сайтов
