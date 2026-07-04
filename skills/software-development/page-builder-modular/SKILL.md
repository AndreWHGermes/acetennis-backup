---
name: page-builder-modular
title: "AI Page Builder — Модульная структура"
description: "Карта проекта и инструкция по редактированию модульного конструктора на порту 8094"
---

# AI Page Builder — Модульная структура

Проект на порту 8094 (Docker контейнер `builder`). 
Визуальный конструктор страниц на PHP 8.2 + vanilla JS + SortableJS + JSON.

## Структура файлов

```
builder/
├── index.php        # роутер (требует config.php, lib/helpers.php, lib/render.php)
├── config.php       # define() константы, BLOCKS definitions
├── MAP.md           # полная карта проекта
├── lib/
│   ├── helpers.php  # transliterate, is_logged_in, CRUD страниц
│   ├── render.php   # render_blocks(), render_block() — диспетчер блоков
│   └── blocks/      # каждый тип блока отдельным файлом
│       ├── heading.php, text.php, image.php, button.php
│       ├── divider.php, spacer.php
│       ├── section.php, cards.php, grid.php, accordion.php
│       ├── card.php, columns.php     # card/columns используют children[]
├── admin/index.php
├── editor/index.php  # HTML шаблон редактора, подключает JS модули
├── api/pages.php     # CRUD API
├── css/editor.css, css/site.css
├── js/
│   ├── sortable.min.js
│   ├── preview.js
│   ├── editor.js     # СТАРЫЙ (не используется, для отката)
│   └── editor/       # новые JS модули
│       ├── utils.js     # findBlockById, createBlock, escHtml, filterWidgets
│       ├── render.js    # renderPage, renderBlockContent (диспетчер)
│       ├── init.js      # глобальные переменные + DOMContentLoaded
│       ├── sortable.js  # Sortable init + drag/drop
│       ├── selection.js # выделение блоков + контекстное меню
│       ├── properties.js # панель свойств + field helpers
│       ├── history.js   # save, undo/redo, keyboard
│       ├── navigator.js # дерево навигации
│       └── blocks/      # JS рендер каждого блока (12 файлов)
│           ├── heading.js, text.js, image.js, button.js
│           ├── divider.js, spacer.js
│           ├── section.js, cards.js, grid.js, accordion.js
│           ├── card.js, columns.js      # card/columns используют children[]
└── data/pages/  # JSON-файлы страниц
```

## Деплой на сервер

```bash
cd /opt/data/builder
tar -cf - <files...> | ssh root@91.132.57.16 "docker exec -i builder sh -c 'cd /var/www/html && tar -xvf -'"
# Фикс прав (tar сбрасывает)
ssh root@91.132.57.16 "docker exec builder sh -c 'chmod -R 644 /var/www/html/путь && find /var/www/html/путь -type d -exec chmod 755 {} +'"
```

## Правила при добавлении нового блока

1. **config.php** — define('BLOCKS', ...) добавить тип
2. **lib/blocks/имя.php** — PHP рендер функция `render_имя_block($block, $editor)`
3. **lib/render.php** — добавить case в render_block()
4. **js/editor/blocks/имя.js** — JS функция `renderИмяBlock(settings, content, id, editorMode)`
5. **js/editor/utils.js** — case в createBlock() (поля по умолчанию)
6. **js/editor/properties.js** — case в showBlockProperties() (поля свойств)
7. **editor/index.php** — добавить `<script src="/js/editor/blocks/имя.js">` в список
8. **js/editor/init.js** — добавить в CONTAINER_TYPES если блок контейнер

## Pitfalls

### Типы блоков card/columns
Эти блоки используют `children[]` вместо `blocks[]` или `columns[]`.
Их рендер — inline в render.js/render.php (диспетчер рекурсивно вызывает renderBlockContent для детей), а не через отдельный файл.
Не добавлять card/columns в config.php BLOCKS — они технические типы.

### Section: DOM элемент vs HTML строка
`renderSectionBlock()` возвращает HTML со `<section>` корнем.
`renderBlockElement()` в render.js создаёт временный `<div>`, через innerHTML парсит section-элемент и возвращает его для appendChild.
Никогда не возвращай строку HTML из renderBlockElement — appendChild требует Node.

### Drag-handle в секции
Drag-handle (`<div class="drag-handle">`) ДОЛЖЕН быть внутри `<section>` элемента,
а не снаружи. В section.js он идёт сразу после `<section>` opening tag.

### Container-атрибуты
У section блоков data-container-id совпадает с section.id.
У обычных блоков data-container-id совпадает с block.id.
Колонки (ed-column) тоже получают data-container-id.

### Деплой: права
tar pipe сбрасывает права на 600 (владелец uid 10000).
Apache в контейнере работает от www-data.
После tar всегда chmod:
```
docker exec builder chmod -R 644 /var/www/html/путь
find /var/www/html/путь -type d -exec chmod 755 {} +
```

### Кеш браузера
После деплоя новых JS-модулей браузер может показывать старый кеш.
Открывай редактор с `?nocache=1` для проверки.

### Старый editor.js
Файл `js/editor.js` (1200 строк) остаётся на сервере как backup, НЕ подключается.
Не удалять без подтверждения.

## Проверка после деплоя

```bash
curl -sL http://91.132.57.16:8094/           # public
curl -sL http://91.132.57.16:8094/admin/     # admin
curl -sL http://91.132.57.16:8094/editor/?page=index  # editor
curl -s http://91.132.57.16:8094/api/pages?action=list  # API
```
