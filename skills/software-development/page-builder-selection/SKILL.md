---
name: page-builder-selection
description: |
  Evaluate, install, and integrate visual page builders for Бизнес-Машина.
  Covers: GrapesJS with CSS Grid toolbox vs WordPress+Gutenberg (итоговое решение),
  PocketBase CMS integration, Docker WordPress deployment with WP-CLI,
  Фёдор's site quality checklist, and business model (подписка→отдать клиенту).
  NOT about static-site generators (see static-multipage-site-builder).
tags: [page-builder, grapesjs, css-grid, visual-editor, caddy, tool-evaluation, wordpress, gutenberg, pocketbase, docker]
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

### Результаты (24.06.2026 — история выбора)

| Инструмент | Балл | Вердикт | Статус (26.06.2026) | Статус (01.07.2026) |
|---|---|---|---|---|
| **WordPress+Gutenberg** | — | **ВЫБРАН** 🏆 | ✅ Активен, порт 8095 | ✅ Основной сайт школы |
| **GrapesJS** | **88/100** | Выбран на момент теста | ❌ Удалён | ✅ **Вернулся** для «минимальной админки без WP», порт 8093 |
| **PocketBase** | — | для CMS-бэкенда | ❌ Удалён | ❌ Удалён |
| TipTap | 68/100 | ❌ Rich-text редактор, не page builder | — | — |
| Editor.js | ~55/100 | ❌ Нет nested blocks, нет сетки | — | — |
| Payload CMS | ~60/100 | ❌ Нет drag-and-drop, тяжёлая | — | — |
| BlockNote | ~50/100 | ❌ Только React, слабая экосистема | — | — |

> ⚠️ **Исторический контекст:** 24.06.2026 GrapesJS был выбран (88/100), а PocketBase размещён как CMS-бэкенд. 25.06.2026 после теста WP+Gutenberg и кастомных блоков оба решения признаны устаревшими и удалены с сервера. **01.07.2026** GrapesJS вернулся в активную разработку для сценария «минимальная админка без WordPress» — лёгкий page builder без CMS-бэкенда, с сохранением в localStorage и экспортом HTML.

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
| `grapesjs-plugin-toolbox.min.js` | `node_modules/grapesjs-plugin-toolbox/dist/grapesjs-plugin-toolbox.min.js` | `/var/www/grapesjs-demo/` |
| `grapesjs-plugin-toolbox.min.css` | `node_modules/grapesjs-plugin-toolbox/dist/grapesjs-plugin-toolbox.min.css` | `/var/www/grapesjs-demo/` |

⚠️ **Железное правило: после scp исправить права.** Caddy не-root — не читает файлы 600. Всегда:
```bash
ssh root@HOST "chmod 644 /var/www/grapesjs-demo/* && chown caddy:caddy /var/www/grapesjs-demo/*"
```

Деплой и проверка порта — см. `static-content-serving`.

### Структура index.html для демо

**Полный рабочий файл (17 блоков + 6 секторов Style Manager + toolbox):** `references/complete-grapesjs-demo.html`

Базовый шаблон (CDN-only, без плагинов): `references/working-cdn-demo-template.md`

Ключевая структура:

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

## Что должен видеть пользователь в редакторе

Фёдор (разработчик) выявил критическую проблему **после** того как демка была развёрнута:

> *«Не вижу настроек для создания сеток. Нету настройки Grid в настройках блока — она жёстко прописана, а в редакторе её нет. Хочется пресеты сеток как блоки. У карточек — пресеты на 2 колонки в ширину, на 2 ряда в высоту. Не вижу настроек у блоков — нажимаю и никаких стилей.»*

**Корень**: GrapesJS по умолчанию не показывает свойства CSS Grid в Style Manager, пока не добавить их явно через `buildProps`. Без плагина toolbox и полной конфигурации Style Manager пользователь видит пустую панель свойств.

### Обязательный минимум Style Manager для визуального редактора

Без этих секторов пользователь не может настраивать блоки — редактор «немой»:

```js
styleManager: {
  sectors: [
    {
      name: '📐 CSS Grid',
      open: true,
      buildProps: [
        'display',                       // grid/flex/block выбор
        'grid-template-columns',         // сама сетка
        'grid-template-rows',
        'grid-column-gap', 'grid-row-gap', // gap
        'grid-column', 'grid-row',       // span для дочерних блоков
        'grid-column-start', 'grid-column-end',
        'grid-row-start', 'grid-row-end',
        'grid-auto-flow', 'grid-auto-columns', 'grid-auto-rows',
        'align-items', 'justify-items',
        'align-content', 'justify-content'
      ],
      properties: [
        { property: 'display', type: 'select', defaults: 'block',
          options: [
            { value: 'block', name: 'Блочный' },
            { value: 'flex', name: 'Flexbox' },
            { value: 'grid', name: 'CSS Grid' },
            { value: 'inline-block', name: 'Inline-block' }
          ]
        },
        { property: 'grid-template-columns', type: 'input', label: 'Ширина колонок', placeholder: '1fr 1fr 1fr' },
        { property: 'grid-template-rows', type: 'input', label: 'Высота строк', placeholder: 'auto auto' },
        { property: 'gap', type: 'integer', label: 'Отступ', defaults: 0, min: 0, max: 100, units: ['px'] },
        { property: 'grid-column', type: 'input', label: 'Колонки (span)', placeholder: 'span 2' },
        { property: 'grid-row', type: 'input', label: 'Строки (span)', placeholder: 'span 2' },
      ]
    },
    {
      name: '📏 Размеры', open: true,
      buildProps: ['width', 'min-width', 'max-width', 'height', 'min-height', 'max-height',
                   'padding-top', 'padding-right', 'padding-bottom', 'padding-left',
                   'margin-top', 'margin-right', 'margin-bottom', 'margin-left']
    },
    {
      name: '🎨 Оформление', open: true,
      buildProps: ['background-color', 'background-image', 'background-size', 'background-position',
                   'background-repeat', 'border-radius', 'box-shadow', 'border-color', 'border-style', 'border-width']
    },
    {
      name: '🔤 Текст', open: false,
      buildProps: ['font-family', 'font-size', 'font-weight', 'font-style',
                   'color', 'text-align', 'line-height', 'letter-spacing', 'text-shadow', 'text-decoration']
    },
    {
      name: '🖼 Flexbox', open: false,
      buildProps: ['display', 'flex-direction', 'flex-wrap', 'justify-content', 'align-items',
                   'gap', 'flex', 'order']
    },
    {
      name: '🌀 Позиционирование', open: false,
      buildProps: ['position', 'top', 'right', 'bottom', 'left', 'z-index', 'overflow']
    }
  ]
}
```

### Пресеты блоков (что нужно добавить в BlockManager)

**Grid сетки** — готовые блоки с `display:grid`:
- 2 / 3 / 4 колонки (1fr)
- Асимметричные (2:1, 1:2:1)
- Сайдбар + контент (280px 1fr)

**Bento Grid** — каскадные блоки с span-ами:
- Hero + 3 блока (центральный 2×2 + 4 малых)
- Блок 2×1 (широкий, `grid-column: span 2`)
- Блок 1×2 (высокий, `grid-row: span 2`)
- Блок 2×2 (большой, оба span)
- Каскад 3×3 (полноценная bento секция)

**Карточки** — с разными span-конфигурациями:
- Одиночная / 2 в ряд / 3 в ряд / 4 в ряд
- Карточка 2×1 (на 2 колонки, с иконкой слева и текстом)
- Карточка 1×2 (на 2 ряда, вертикальная)

Все пресеты регистрируются через `editor.BlockManager.add()` сразу после `grapesjs.init()`.

### Полный рабочий код

См. `references/complete-grapesjs-demo.html` — файл, развёрнутый на http://91.132.57.16:8092/ с toolbox + полным Style Manager + пресетами блоков + автосохранением.

## Питфоллы

### 🚨 `editor.on('load')` не срабатывает, если зарегистрирован после `init()`

**Критическое открытие (25.06.2026)**: `grapesjs.init()` уже триггерит событие `load` до того, как выполняется следующий JS-код. Если зарегистрировать хендлер после `init()`, он никогда не вызовется.

```js
// ❌ НЕ РАБОТАЕТ — load уже произошло
var editor = grapesjs.init({...});
editor.on('load', function() {
  editor.setComponents('...'); // никогда не выполнится
});

// ✅ РАБОТАЕТ — всё синхронно после init()
var editor = grapesjs.init({...});
// регистрируем блоки...
// тут же проверяем localStorage и загружаем контент
var saved = localStorage.getItem('gjs');
if (saved) {
  editor.loadProjectData(JSON.parse(saved));
} else {
  editor.setComponents('<h1>Demo</h1>');
  localStorage.setItem('gjs', JSON.stringify(editor.getProjectData()));
}
```

### 🚨 Автосохранение — не использовать `editor.on('update')`

Событие `update` не срабатывает на изменения компонентов и стилей. Работающий набор событий:

```js
editor.on('component:update component:add component:remove styleManager:change', function() {
  localStorage.setItem('project', JSON.stringify(editor.getProjectData()));
});
```

### 🚨 Порядок загрузки контента (checklist)

При первой загрузке страницы правильный порядок:

1. `grapesjs.init(...)` — инициализация
2. `editor.BlockManager.add(...)` — регистрация всех блоков
3. Проверить `localStorage.getItem('gjs')`
   - Есть данные → `editor.loadProjectData(JSON.parse(data))`
   - Нет данных → `editor.setComponents(demoHtml)` → сохранить в localStorage
4. `editor.on('component:* ...', saveFn)` — регистрация автосохранения
5. `setTimeout(openBlocks, 500)` — открыть панель блоков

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

### `grapesjs-plugin-toolbox` — CDN НЕ работает, локальные файлы ДА

Плагин `grapesjs-plugin-toolbox` при подключении через CDN (`https://unpkg.com/grapesjs-plugin-toolbox`) вызывает ошибку — контент в iframe не отображается.

**Проверенное рабочее решение (25.06.2026)**: копировать dist-файлы на хост и подключать локально:

```bash
# На хосте
/var/www/grapesjs-demo/
├── index.html
├── grapesjs-plugin-toolbox.min.js     # ← скопировать из node_modules/
└── grapesjs-plugin-toolbox.min.css    # ← скопировать из node_modules/
```

```html
<link rel="stylesheet" href="grapesjs-plugin-toolbox.min.css">
<script src="grapesjs-plugin-toolbox.min.js"></script>
```

Сам GrapesJS при этом можно (и нужно) подключать через CDN (`https://unpkg.com/grapesjs`) — он работает стабильно.

**Что даёт toolbox:**
- Визуальный редактор CSS Grid на основе sdras/cssgridgenerator
- Drag-and-drop расстановка дочерних блоков по ячейкам сетки
- Редактирование колонок/строк в fr/px/%/em/rem/minmax с валидацией
- Панель палитры (извлечение цветов из изображений)
- Breadcrumbs (навигация по вложенности)
- Canvas resizer
- Settings-секция в Style Manager (traitsInSm)

### Блоки регистрировать сразу после `init()` (не в `editor.on('load')`)

Блоки через `editor.BlockManager.add()` регистрируются сразу после `grapesjs.init()` — это работает и не требует `load` event. Контент через `editor.setComponents()` тоже вызывается сразу после init, но с проверкой localStorage (см. чеклист выше).

### Верификация после деплоя

**Недостаточно**: проверить curl 200 на хостинге.
**Обязательно**: открыть URL через **browser_navigate из внешней среды** и проверить, что:
- iframe редактора содержит HTML-элементы (видно в snapshot внутри iframe)
- панель инструментов отображается
- блоки можно открыть (клик на ▣)

Curl показывает только что HTML отдан — он не покажет что iframe пуст. Только browser-проверка выявит проблему.

### 🚨 Альтернативный деплой: Python http.server (когда Caddy занят)

Если Caddy не может стартовать (порт 80/443 занят другим процессом, systemd упал), GrapesJS можно развернуть через Python http.server на любом свободном порту:

```bash
# На хосте (через SSH)
cd /var/www/grapesjs
python3 -m http.server 8093 &

# Проверка
curl -s -o /dev/null -w "%{http_code}" http://localhost:8093/
# → 200
```

**Особенности:**
- Работает сразу, без конфигурации (Caddyfile не нужен)
- Один процесс на один порт (single-threaded)
- Не переживёт reboot — для постоянной работы нужен systemd-сервис или screen/tmux
- Идеален для временной демки/предпросмотра
- Файлы копировать на хост через SSH base64 (см. `ssh-from-container`)

**Когда выбирать http.server вместо Caddy:**
- Caddy не стартует (port already in use)
- Нужна временная ссылка за 1 минуту
- Не нужно HTTPS/автоматических сертификатов

### 🗑️ Cleanup: удаление GrapesJS демо

Если решение не пошло в production:

```bash
# На хосте
rm -rf /var/www/grapesjs-demo

# Убрать блок из Caddyfile если был
# caddy fmt --overwrite && caddy reload
```

GrapesJS demo удалён 25.06.2026 — заменён на WordPress+Gutenberg.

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

## Интеграция с CMS-бэкендом (PocketBase)

GrapesJS как визуальный редактор + PocketBase как API-бэкенд = минимальная CMS.

### Архитектура

```
┌─────────────────────────────────────────────────────┐
│              PocketBase (порт 8094)                  │
│  ┌─────────────────┐  ┌──────────────────────────┐  │
│  │  pb_public/     │  │  REST API                │  │
│  │  index.html     │  │  /api/collections/pages/ │  │
│  │  (GrapesJS UI)  │  │  CRUD страниц            │  │
│  └─────────────────┘  └──────────────────────────┘  │
│                        ┌──────────────────────────┐  │
│                        │  SQLite (pb_data/)       │  │
│                        │  pages: title, slug,     │  │
│                        │  html, content, template  │  │
│                        └──────────────────────────┘  │
└────────────┬─────────────────────┬───────────────────┘
             │                     │
    ┌────────▼────────┐    ┌──────▼───────┐
    │  Человек через   │    │  Hermes через │
    │  GrapesJS UI    │    │  REST API     │
    │  :8094/         │    │  curl / fetch │
    └─────────────────┘    └──────────────┘
```

### Настройка (однократно)

```bash
# 1. Скачать PocketBase на хост
wget https://github.com/pocketbase/pocketbase/releases/download/v0.22.21/pocketbase_0.22.21_linux_amd64.zip
unzip pocketbase_*.zip && chmod +x pocketbase

# 2. Создать структуру
mkdir -p pb_data pb_public

# 3. Запустить на свободном порту
nohup ./pocketbase serve --http=0.0.0.0:8094 --dir=./pb_data > pb.log 2>&1 &

# 4. Создать админа
curl -X POST http://127.0.0.1:8094/api/admins \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@demo.local","password":"demodemo123","passwordConfirm":"demodemo123"}'

# 5. Создать коллекцию pages (rules = '' = public access для демо)
curl -X POST http://127.0.0.1:8094/api/collections \
  -H "Authorization: Bearer $(curl -s -X POST http://127.0.0.1:8094/api/admins/auth-with-password \
    -H 'Content-Type: application/json' \
    -d '{"identity":"admin@demo.local","password":"demodemo123"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["token"])')" \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "pages", "type": "base",
    "listRule": "", "viewRule": "", "createRule": "",
    "updateRule": "", "deleteRule": "",
    "schema": [
      {"name":"title","type":"text","required":true},
      {"name":"slug","type":"text","required":true,"unique":true},
      {"name":"content","type":"text"},
      {"name":"html","type":"text"},
      {"name":"template","type":"text"}
    ]
  }'

# 6. GrapesJS HTML → pb_public/index.html
scp index.html root@HOST:/root/pb_public/index.html
```

### API для работы со страницами

```bash
# Hermes: создать страницу
curl -X POST http://HOST:PORT/api/collections/pages/records \
  -H 'Content-Type: application/json' \
  -d '{"title":"Мой сайт","slug":"moy-sait","html":"<h1>Привет</h1>","template":"default"}'

# Hermes: получить все
curl http://HOST:PORT/api/collections/pages/records?sort=-created

# Hermes: обновить
curl -X PATCH http://HOST:PORT/api/collections/pages/records/{id} \
  -H 'Content-Type: application/json' \
  -d '{"html":"<h1>Новый HTML</h1>"}'

# Hermes: удалить
curl -X DELETE http://HOST:PORT/api/collections/pages/records/{id}
```

### HTML-шаблон GrapesJS для PocketBase

Ключевые элементы (в одном HTML в `pb_public/`):

1. GrapesJS редактор с полным Style Manager и пресетами блоков
2. Поле названия страницы (input, не prompt — для автоматизации)
3. Кнопки: Сохранить (PATCH), Новая (POST), Экспорт HTML, Удалить
4. Выпадающий список страниц (GET /api/collections/pages/records)
5. Автосохранение через component:* и styleManager:change события
6. Same-origin: API = window.location.origin (без CORS, т.к. HTML лежит в pb_public/)

### Почему PocketBase

| Критерий | PocketBase | Strapi |
|----------|-----------|--------|
| Установка | **1 мин** (скачать бинарник) | 10 мин (npm, БД) |
| Вес | **20 MB** | 500+ MB |
| Зависимости | **0** (один Go бинарник) | Node.js + PostgreSQL |
| REST API | ✅ из коробки | ✅ из коробки |
| GrapesJS | прикручивается на фронт (pb_public/) | community-плагин (старый) |
| Гермес API | curl → REST | curl → REST |
| Админка | встроенная (/_/) | встроенная |

### Питфоллы CMS-интеграции

- **Same-origin обязателен**: HTML GrapesJS редактора должен лежать в pb_public/ PocketBase, чтобы API и фронт были на одном порту (иначе CORS)
- **prompt() не для автоматизации**: демо prompt('название') зависает в безголовом браузере. Заменить на `<input>` с кнопкой
- **nohup не переживёт reboot**: для продакшена нужен systemd-сервис
- **Права**: PocketBase сам управляет pb_public/ — не требует chmod/chown (в отличие от Caddy)


## 🏛️ WordPress + Gutenberg (итоговое решение — 25.06.2026)

После серии экспериментов (GrapesJS → GrapesJS+Toolbox → PocketBase+GrapesJS) пользователь (Фёдор) и команда пришли к выводу:

> **«WordPress с Gutenberg является практически идеальным решением.»**

### Почему WP победил

| Критерий | GrapesJS | PB+GrapesJS | WP+Gutenberg |
|----------|----------|-------------|--------------|
| Редактор | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Bento Grid | ✅ плагин | ✅ | ✅ Columns+Cover |
| REST API | ❌ | ✅ самопис | ✅ wp-json |
| Шаблоны | ❌ | ❌ | ✅ FSE |
| Блоков | 30+ | 30+ | 100+ |
| SEO | ❌ | ❌ | ✅ Yoast/RankMath |
| Формы | ❌ | ❌ | ✅ CF7 |
| Магазин | ❌ | ❌ | ✅ WooCommerce |
| Community | 26K ⭐ | 40K ⭐ | огромное |
| Цена | бесплатно | бесплатно | бесплатно |

**Ключевой аргумент Фёдора:** «WordPress с Gutenberg практически идеальное решение. Всё уже есть: шаблоны страниц как в WordPress, блоки, SEO, формы — только своя админка и нужный функционал сразу.»

### Установка WP через Docker

```yaml
services:
  wordpress:
    image: wordpress:6.7
    container_name: wp-demo
    restart: unless-stopped
    ports:
      - "8095:80"
    environment:
      WORDPRESS_DB_HOST: db
      WORDPRESS_DB_USER: wpuser
      WORDPRESS_DB_PASSWORD: wppass123
      WORDPRESS_DB_NAME: wpdemo
      WORDPRESS_CONFIG_EXTRA: |
        define('WP_DEBUG', false);
        define('WP_POST_REVISIONS', 5);
    volumes:
      - wp_data:/var/www/html
    depends_on:
      db: { condition: service_healthy }

  db:
    image: mariadb:11
    container_name: wp-db
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: rootpass123
      MYSQL_DATABASE: wpdemo
      MYSQL_USER: wpuser
      MYSQL_PASSWORD: wppass123
    volumes:
      - db_data:/var/lib/mysql
    healthcheck:
      test: ["CMD", "mariadb-admin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5
```

### Быстрая настройка через WP-CLI

```bash
# WP-CLI в контейнере
docker exec wp-demo bash -c 'curl -sO https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar && chmod +x wp-cli.phar && mv wp-cli.phar /usr/local/bin/wp'

# Установка WP
docker exec wp-demo wp core install \
  --url="http://91.132.57.16:8095" \
  --title="Мой сайт" \
  --admin_user="admin" \
  --admin_password="admin123" \
  --admin_email="admin@demo.local" \
  --locale=ru_RU --skip-email --allow-root

# ЧПУ
docker exec wp-demo wp rewrite structure "/%postname%/" --hard --allow-root

# Русский язык
docker exec wp-demo wp language core install ru_RU --allow-root
docker exec wp-demo wp site switch-language ru_RU --allow-root
```

### Кастомные Gutenberg-блоки (25-26.06.2026)

**🚨 ПРЕДПОЧТЕНИЕ ФЁДОРА:** «Сам сделай, зачем плагины.»

> **Детальная документация по разработке:** см. навык [`wordpress-gutenberg-blocks`](../wordpress-gutenberg-blocks/) — там полное описание архитектуры (block.json + render.php + wp.* globals), блоков (Card/Slider/Tooltip), Swiper.js-слайдера (заменил Splide 26.06.2026), GBlocks Block Modes, питфоллы деплоя, бэкенд-обработчики переименования, и систему gbm-* классов для режимов сетки/скролла/слайдера/скрытия/цитаты.

#### Три подхода к созданию блоков (узнано из разговора с Фёдором 26.06.2026)

Когда Фёдор спросил *«А почему мы делали не напрямую через шаблон?»* — стало понятно, что есть три разных подхода. Выбор зависит от того, нужен ли визуальный редактор и InnerBlocks:

| Подход | npm/build? | InnerBlocks? | Видно в редакторе? | Когда использовать |
|--------|-----------|-------------|-------------------|-------------------|
| **① Чистый PHP** (block.json + render.php) | ❌ Нет | ❌ Нет | ⬜ Плейсхолдер | Простые блоки без внутреннего контента (дата, копирайт, заглушка) |
| **② Гибрид** (JS edit + PHP render) | ✅ Да | ✅ Да | ✅ Полностью | Блоки с InnerBlocks (Card), визуальный редактор + PHP на фронте |
| **③ Чистый JS** (JS edit + JS save) | ✅ Да | ✅ Да | ✅ Полностью | Блоки где HTML одинаков в редакторе и на фронте, без динамики |

**Золотое правило выбора:**
- Нужны InnerBlocks (карточки, слайдеры с контентом) → **② или ③** (требуют JS)
- Блок без контента, простой вывод → **①**, никакого npm не нужно
- Верстка часто меняется → **②** (render.php, изменения HTML сразу на всех блоках)

**Пример чистого PHP подхода (без npm, без webpack):**
```json
{
  "name": "bm/copyright",
  "title": "BM Copyright",
  "category": "design",
  "icon": "info",
  "render": "file:./render.php",
  "attributes": {
    "startYear": { "type": "number", "default": 2024 }
  }
}
```
```php
<?php
// index.php — регистрация
add_action('init', function() {
  register_block_type( __DIR__ . '/blocks/copyright/block.json' );
});

// render.php — рендеринг на фронте
$year = date('Y');
$start = isset($attributes['startYear']) ? $attributes['startYear'] : $year;
echo '<div class="bm-copyright">&copy; ' . $start . ($year > $start ? '–' . $year : '') . '</div>';
?>
```
В редакторе — серая заглушка с названием. На фронте — живой PHP.

**Почему наши три блока не могли быть чистыми PHP:**
- **BM Card** — InnerBlocks (внутрь кидают картинки, текст, кнопки). Без JS не работает
- **BM Slider** — нужно видеть слайды в редакторе, таскать их, менять порядок
- **BM Details** — содержимое должно быть видно при редактировании

Для этих трёх правильный подход — **② гибрид** (JS edit + render_callback).

#### Когда писать кастомные блоки вместо плагинов
- Пользователь просит «свои блоки, без готовых решений»
- Нужен полный контроль над каждым пикселем и свойством
- Блоки должны быть минимальными без лишнего CSS/JS
- **Триггер:** пользователь говорит «сам сделай», «зачем плагины», «свои блоки»

#### Архитектура плагина без сборщика
Без Node.js/webpack — используем динамические блоки (PHP render_callback) + ES5/ES6. WordPress предоставляет `wp.blocks`, `wp.element`, `wp.components` как глобальные скрипты.

Структура:
```
bm-custom-blocks/
├── bm-custom-blocks.php           # Главный файл плагина
├── blocks/
│   ├── card/block.js, style.css   # Card блок
│   ├── slider/block.js, style.css, frontend.js  # Slider
│   └── details/block.js, style.css  # Details/Tooltip
└── assets/
    └── splide/splide.min.js, splide.min.css  # Слайдер
```

#### Регистрация блоков (PHP)
```php
function bm_card_block_init() {
  wp_register_script('bm-card-editor', plugin_dir_url(__FILE__) . 'blocks/card/block.js', 
    ['wp-blocks', 'wp-element', 'wp-editor', 'wp-components', 'wp-i18n', 'wp-block-editor'], '1.0');
  wp_register_style('bm-card-style', plugin_dir_url(__FILE__) . 'blocks/card/style.css', [], '1.0');
  
  register_block_type('bm/card', [
    'editor_script' => 'bm-card-editor',
    'style' => 'bm-card-style',
    'render_callback' => 'bm_card_render',
    'attributes' => [
      'padding' => ['type' => 'number', 'default' => 24],
      'bgColor' => ['type' => 'string', 'default' => '#ffffff'],
      'radius' => ['type' => 'number', 'default' => 12],
    ]
  ]);
}
add_action('init', 'bm_card_block_init');

function bm_card_render($attributes, $content) {
  $style = "padding:{$attributes['padding']}px;background:{$attributes['bgColor']};border-radius:{$attributes['radius']}px;";
  return "<div class='bm-card' style='$style'>$content</div>";
}
```

**Ключевые моменты:**
- `register_block_type()` с `render_callback` — динамический блок (контент рендерится PHP)
- Атрибуты в PHP должны совпадать с JS (те же имена и default-ы)
- InnerBlocks.Content в save() → `$content` в PHP render_callback
- `plugin_dir_url(__FILE__)` — правильный путь к JS/CSS

#### Block editor JS (без JSX, без webpack)
Используем `wp.element.createElement` вместо JSX:
```js
(function(wp) {
  var el = wp.element.createElement;
  var registerBlockType = wp.blocks.registerBlockType;
  var InnerBlocks = wp.blockEditor.InnerBlocks;

  registerBlockType('bm/card', {
    title: 'BM Card',
    icon: 'align-center',
    category: 'design',
    attributes: { ... },
    edit: function(props) {
      return [
        el(InspectorControls, null, el(PanelBody, {...})),
        el('div', {}, el(InnerBlocks, { renderAppender: function() { return el(InnerBlocks.ButtonBlockAppender); } })),
      ];
    },
    save: function() { return el(InnerBlocks.Content); },
  });
})(window.wp);
```

**Правила:**
- `edit()` возвращает массив: `[InspectorControls, el(...content)]`
- `save()` возвращает `el(InnerBlocks.Content)` — контент рендерится PHP
- Категория `'design'` — блоки в разделе «ДИЗАЙН»
- Иконки: Dashicons (`'align-center'`, `'slides'`, `'info'`)

#### 🎠 Slider: Splide.js интеграция
Splide.js (13KB gzip, touch-friendly, responsive) — для кастомного слайдера:
1. PHP регистрирует Splide CSS + JS + frontend.js
2. editor.js — InspectorControls с perView Desktop/Tablet/Mobile
3. PHP render_callback — data-атрибуты с настройками
4. frontend.js — инициализация Splide на `DOMContentLoaded`

```bash
curl -sL -o assets/splide/css/splide.min.css https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.3/dist/css/splide.min.css
curl -sL -o assets/splide/js/splide.min.js https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.3/dist/js/splide.min.js
```

#### 📋 Details/Tooltip блок
На `<details>/<summary>` с двумя режимами:
1. **Details** — раскрывающаяся панель (аккордеон)
2. **Tooltip** — всплывающая подсказка при клике
```php
function bm_details_render($attributes, $content) {
  $open = $attributes['open'] ? 'open' : '';
  $tooltip = $attributes['tooltip'] ? 'bm-tooltip' : '';
  return "<details class='bm-details $tooltip' $open><summary>{$attributes['title']}</summary><div class='bm-details-content'>$content</div></details>";
}
```
### 🚨 Деплой плагина на WP в Docker: права доступа

```bash
# tar сохраняет uid/gid из архива (обычно 10000) — WordPress (www-data) не может читать!
tar czf - . | ssh root@HOST "docker exec -i wp-demo bash -c 'cd /var/www/html/wp-content/plugins && mkdir -p bm-custom-blocks && cd bm-custom-blocks && tar xzf -'"

# 🚨 КРИТИЧЕСКОЕ: исправить права, иначе WordPress НЕ ВИДИТ плагин
docker exec wp-demo chmod -R 755 /var/www/html/wp-content/plugins/bm-custom-blocks
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/plugins/bm-custom-blocks

docker exec wp-demo wp plugin activate bm-custom-blocks --allow-root
```

**Причина:** tar через `docker exec -i` копирует файлы с uid/gid 10000 из архива. WordPress (www-data) не может читать файлы 600 владельца 10000. После деплоя всегда chmod 755 + chown www-data.

**Проверка в браузере:**
```js
// В консоли браузера — должны быть скрипты плагина
document.querySelectorAll('script[src*="bm-custom"]').length  // → 5
```

#### Готовые плагины (альтернатива)
Если пользователь не против готовых решений, для быстрой демки:
```bash
docker exec wp-demo wp plugin install generateblocks getwid gutena-accordion --activate --allow-root
```
GenerateBlocks: Container, Grid, Headline, Buttons, Image
Getwid: Content Slider, Image Slider, Post Slider, Section, Accordion, Tabs
Gutena: Accordion

### REST API для Hermes

```bash
# Через WP-CLI (надежнее, не требует токенов)
docker exec wp-demo wp post create \
  --post_type=page \
  --post_title="Новый лендинг" \
  --post_content="<!-- wp:heading --><h2>Заголовок</h2><!-- /wp:heading -->" \
  --post_status=publish --post_name="novyj-lending" --allow-root
```

### Чек-лист качества (см. references/quality-checklist-2026.md)

Полный детальный чек-лист от Фёдора для production-grade сайта. Охватывает архитектуру, шаблоны, формы, SEO, производительность, доступность, безопасность, изображения, аналитику, магазин, CMS, экспорт, требования к качеству, Core Web Vitals.

### 🛡️ Безопасность контента (см. references/wp-content-safety.md)

**Железное правило:** Никогда не перезаписывать весь контент страницы целиком, когда нужно изменить один блок. Перед любым редактированием:
1. Сохранить резервную копию: `wp post get ID --post_content > backup.html`
2. Использовать точечное редактирование (поиск-и-замена в полном контенте)
3. Если что-то пошло не так — восстановить из WP Revisions

Полный протокол с примерами команд и восстановлением через ревизии — в `references/wp-content-safety.md`.

## 🌱 GrapesJS как минимальная админка без WordPress (01.07.2026)

После того как WordPress+Gutenberg был принят как основное решение, Фёдор вернулся к GrapesJS для отдельного сценария: **«минимальная админка, чтобы такую мини страничку редактировать»** — без CMS, без БД, без WordPress.

### Чем отличается от первой версии GrapesJS

| Аспект | Первая попытка (24-25.06) | Текущая версия (01.07) |
|--------|--------------------------|----------------------|
| Цель | Полноценный page builder для сайтов | Минимальная админка для одной страницы |
| Хранение | localStorage браузера | localStorage браузера |
| Экспорт | HTML | HTML |
| Плагины | toolbox + carousel | toolbox (только CSS Grid) |
| Развёрнут | Caddy, порт 8092 (удалён) | Python http.server, порт 8093 |
| WordPress | альтернатива | **основное решение**, GrapesJS — дополнение |

### Структура текущей демки

Файлы в `/opt/data/grapesjs-demo/` на контейнере Hermes, развёрнуты на хосте в `/var/www/grapesjs/`:

```
/var/www/grapesjs/
├── index.html                          # GrapesJS редактор (19KB)
├── grapesjs-plugin-toolbox.min.js      # Плагин CSS Grid (43KB)
└── grapesjs-plugin-toolbox.min.css     # Стили toolbox (10KB)
```

- GrapesJS подключён через CDN (`unpkg.com/grapesjs`)
- Toolbox — локальный файл (CDN не работает для этого плагина)
- Все пресеты блоков: сетки (2/3/4 колонки, асимметричные, сайдбар), bento (hero, wide, tall, big, 3x3), карточки (1/2/3/4, wide, tall), текст (h1-h3, p), медиа (кнопка, изображение, разделитель, слайдер, секция)
- Style Manager: 5 секторов (CSS Grid, Размеры, Оформление, Текст, Flexbox)
- Автосохранение в localStorage при любых изменениях
- URL: http://91.132.57.16:8093/

### Что нужно для полноценной админки

По запросу Фёдора: требуется добавить бэкенд для сохранения страниц, чтобы данные хранились не только в localStorage браузера. Варианты:
1. **PHP + JSON-файл** — выбран (01.07.2026). CRUD API + сборка статики. Архитектура: см. `references/grapesjs-php-cms-architecture.md`.
2. **PocketBase** — уже исследован, см. раздел выше. Требует перекомпоновки (same-origin).
3. **SQLite + Python** — лёгкий бэкенд, REST API для CRUD страниц.

## Связанные навыки

- `grapesjs-section-cms` — построение мини-CMS на GrapesJS с разделами, очередностью, сохранением на сервер (01.07.2026)
- `landing-page-design` — дизайн-пайплайн для сайтов (Scout → Designer → Chief)
- `static-multipage-site-builder` — статические многостраничные сайты из Markdown
- `web-dashboard-development` — дашборды
- `image-sourcing` — подбор изображений
- `design-quality-standards` — эталоны качества
- `supergroup-team-protocol` — командная работа в супергруппе
- `gutenberg-block-development` — разработка кастомных Gutenberg-блоков, GBM-режимы, Swiper-слайдеры
- `wordpress-gutenberg-blocks` — блоки block.json + render.php, wp.* глобалы, Sass-сборка
