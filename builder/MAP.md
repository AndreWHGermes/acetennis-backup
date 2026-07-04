# AI Page Builder — Карта проекта

## Обзор

Визуальный конструктор страниц на PHP 8.2 + vanilla JS + SortableJS + JSON.
Замена GrapesJS. Три точки входа: `/` (публичная страница), `/admin` (админка),
`/editor?page=X` (редактор). Данные — JSON-файлы в `data/pages/`.

## Структура файлов

```
builder/                         # корень проекта (Docker: builder, порт 8094)
│
├── index.php                    # РОУТЕР — точка входа
│   ├── /api/*    → api/pages.php
│   ├── /editor   → editor/index.php
│   ├── /admin    → admin/index.php
│   └── /         → рендер страницы (public)
│
├── config.php                   # КОНФИГ — define(), BLOCKS, пути
│
├── lib/                         # PHP модули
│   ├── helpers.php              # хелперы: transliterate, is_logged_in,
│   │                            #   json_response, load_page, save_page, list_pages
│   ├── render.php               # рендер: render_blocks(), render_section_grid()
│   └── blocks/                  # рендер каждого типа блока
│       ├── heading.php          # render_heading_block()
│       ├── text.php             # render_text_block()
│       ├── image.php            # render_image_block()
│       ├── button.php           # render_button_block()
│       ├── divider.php          # render_divider_block()
│       ├── spacer.php           # render_spacer_block()
│       ├── cards.php            # render_cards_block()
│       ├── grid.php             # render_grid_block()
│       └── accordion.php        # render_accordion_block()
│
├── admin/
│   └── index.php                # АДМИНКА — логин + список страниц
│
├── editor/
│   └── index.php                # РЕДАКТОР — HTML-шаблон (canvas + панели)
│                                #   подключает JS модули в правильном порядке
│
├── api/
│   └── pages.php                # API — CRUD для страниц (GET/POST)
│
├── css/
│   ├── editor.css               # стили админки и редактора
│   └── site.css                 # стили публичной части
│
├── js/
│   ├── sortable.min.js          # SortableJS (внешняя библиотека)
│   ├── preview.js               # публичный скрипт (smooth scroll)
│   │
│   ├── editor.js                # (СТАРЫЙ — будет удалён)
│   ├── editor-head.js           # (СТАРЫЙ — экспериментальный, не используется)
│   │
│   └── editor/                  # JS модули редактора
│       ├── init.js              # глобальные переменные, DOMContentLoaded
│       ├── sortable.js          # Sortable инициализация + drag/drop
│       ├── selection.js         # выделение блоков/section/column
│       ├── properties.js        # панель свойств + field helpers
│       ├── history.js           # undo/redo, savePage, markDirty
│       ├── navigator.js         # дерево навигации, floating navigator
│       ├── utils.js             # findBlockById, findBlockDeep, createBlock,
│       │                        #   getContainerChildren, escHtml, filterWidgets
│       └── blocks/              # JS рендер каждого типа блока
│           ├── heading.js
│           ├── text.js
│           ├── image.js
│           ├── button.js
│           ├── divider.js
│           ├── spacer.js
│           ├── section.js
│           ├── cards.js
│           ├── grid.js
│           └── accordion.js
│
└── data/
    └── pages/                   # JSON-файлы страниц
        └── index.json
```

## Архитектура данных

### Страница (page JSON)
```json
{
  "id": "page-slug",
  "title": "Page Title",
  "slug": "page-slug",
  "seo": {
    "title": "SEO Title",
    "description": "SEO Description"
  },
  "blocks": [ ... ]
}
```

### Блок (block)
```json
{
  "type": "heading",
  "id": "heading_1234567890_abcd",
  "content": "Text content",
  "settings": {
    "key": "value"
  }
}
```

### Типы блоков и их поля

| Тип | label | fields |
|------|-------|--------|
| heading | Heading | content, level, align, color, size |
| text | Text | content, align |
| image | Image | src, alt, width, caption |
| button | Button | text, url, style, align |
| divider | Divider | style, color, width |
| spacer | Spacer | height |
| section | Section | bgColor, bgImage, paddingTop, paddingBottom + columns[] |
| cards | Cards | columns, items[] |
| grid | Grid | columns, gap, items[] |
| accordion | Accordion | items[] |

### Section (контейнер)
Section имеет `columns[]`, каждая колонка:
```json
{
  "id": "c_12345",
  "width": 6,
  "blocks": [ ... ]
}
```

## Роутинг (index.php)

| URL | Контроллер | Описание |
|-----|-----------|----------|
| `/` | index.php (public) | Главная страница |
| `/?page=slug` | index.php (public) | Страница по slug |
| `/admin` | admin/index.php | Админ-панель |
| `/admin?action=login` | admin/index.php | Логин (POST) |
| `/admin?action=logout` | admin/index.php | Выход |
| `/admin?action=create` | admin/index.php | Создать страницу (POST) |
| `/editor?page=slug` | editor/index.php | Редактор |
| `/api/pages?action=list` | api/pages.php | API: список страниц |
| `/api/pages?action=get&slug=X` | api/pages.php | API: получить страницу |
| `/api/pages?action=save&slug=X` | api/pages.php | API: сохранить (POST JSON) |
| `/api/pages?action=create` | api/pages.php | API: создать страницу |
| `/api/pages?action=delete&slug=X` | api/pages.php | API: удалить страницу |

## Правила редактирования (для агента)

### При добавлении нового типа блока:
1. **config.php** — добавить в define('BLOCKS', ...) определение
2. **lib/blocks/имя.php** — создать PHP-функцию `render_имя_block($block, $editor)`
3. **lib/render.php** — добавить case в render_block()
4. **js/editor/blocks/имя.js** — создать JS-функцию `render_имя_block(settings, content, id, editorMode)`
5. **js/editor/utils.js** — добавить case в createBlock()
6. **js/editor/properties.js** — добавить case в showBlockProperties()
7. **editor/index.php** — проверить, что блок зарегистрирован в BLOCKS_DEFS

### При изменении структуры данных блока:
1. Обновить config.php (BLOCKS definition)
2. Обновить php/lib/blocks/имя.php (рендер)
3. Обновить js/editor/blocks/имя.js (JS рендер)
4. Обновить js/editor/properties.js (поля в панели свойств)
5. Обновить js/editor/utils.js (createBlock — поля по умолчанию)

### При изменении API:
1. api/pages.php — эндпоинт
2. editor/index.php — если меняется URL API
3. js/editor/history.js — вызов fetch

### При изменении CSS/Layout:
1. css/editor.css — стили редактора
2. css/site.css — стили публичной части
3. editor/index.php — HTML-шаблон

### При изменении роутинга:
1. index.php — маршруты
2. MAP.md — обновить таблицу роутинга

## Порядок загрузки JS в редакторе

В editor/index.php скрипты грузятся в порядке:
1. `sortable.min.js` — библиотека
2. inline `<script>` — PAGE_DATA, BLOCKS_DEFS, API_SAVE, CURRENT_SLUG
3. `editor/utils.js` — findBlockById, createBlock, escHtml
4. `editor/blocks/*.js` — рендеры блоков
5. `editor/init.js` — глобальные переменные, DOMContentLoaded
6. `editor/sortable.js` — Sortable + drag/drop
7. `editor/selection.js` — выделение, контекстное меню
8. `editor/properties.js` — панель свойств
9. `editor/history.js` — save, undo/redo, keyboard
10. `editor/navigator.js` — дерево навигации

## Зависимости

- PHP 8.2+ (совместимость с любым хостингом)
- JSON extension (PHP built-in)
- SortableJS (внешняя, уже включена в проект)
- Нет БД — всё в JSON-файлах
- Нет composer/npm зависимостей
