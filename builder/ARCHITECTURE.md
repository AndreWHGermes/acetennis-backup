# AI Page Builder — Архитектура системы

## Версия: 0.1 (черновик)

---

## 1. Общая архитектура приложения

### 1.1 Слои

```
┌──────────────────────────────────────┐
│           UI Layer (Vanilla JS)       │
│  Editor SPA (editor.html)             │
│  Admin (admin.html)                   │
│  Public (index.html)                  │
├──────────────────────────────────────┤
│         API Layer (PHP)               │
│  HTTP Router → Controllers            │
├──────────────────────────────────────┤
│        Domain Layer (PHP)             │
│  DocumentModel, Commands, Engines     │
├──────────────────────────────────────┤
│      Infrastructure Layer (PHP)       │
│  FileStorage, Session, Cache          │
└──────────────────────────────────────┘
```

### 1.2 Файловая структура проекта

```
/var/www/html/
├── index.html                 # публичный рендер (статический шаблон)
├── admin.html                 # админ-панель (список страниц)
├── editor.html                # визуальный редактор (SPA)
├── api.php                    # единая точка входа API
│
├── src/
│   ├── Core/
│   │   ├── Document.php       # Document Model — ядро документа
│   │   ├── Node.php           # элемент дерева (UUID, тип, дети)
│   │   ├── CommandBus.php     # шина команд (все изменения через неё)
│   │   ├── Command.php        # интерфейс команды
│   │   └── History.php        # undo/redo на командах
│   │
│   ├── Engines/
│   │   ├── RenderEngine.php   # рендер дерева → JSON/PHP-массив
│   │   ├── HtmlEngine.php     # генерация финального HTML
│   │   ├── CssEngine.php      # генерация CSS из модели
│   │   ├── JsEngine.php       # генерация JS (минимальный)
│   │   ├── BuildEngine.php    # сборка проекта (inline/minify/hash)
│   │   ├── ExportEngine.php   # экспорт статики → /dist/
│   │   ├── AssetEngine.php    # управление медиа/изображениями
│   │   ├── ProjectEngine.php  # управление проектом (списки, мета)
│   │   └── ComponentEngine.php# переиспользуемые компоненты
│   │
│   ├── DnD/
│   │   ├── DragEngine.php     # модель правил перетаскивания
│   │   └── DropRules.php      # правила: куда что можно вставить
│   │
│   ├── Presets/
│   │   └── PresetEngine.php   # работа с пресетами блоков
│   │
│   └── Storage/
│       ├── FileStorage.php    # чтение/запись JSON-файлов
│       └── ImageStorage.php   # работа с изображениями
│
├── api/
│   ├── PageController.php     # CRUD страниц
│   ├── BlockController.php    # операции с блоками (add/remove/move/update)
│   ├── BuildController.php    # запуск сборки
│   ├── ComponentController.php# CRUD компонентов
│   ├── PresetController.php   # CRUD пресетов
│   └── AssetController.php    # загрузка/удаление файлов
│
├── assets/
│   ├── editor/
│   │   ├── core/
│   │   │   ├── DocumentModel.js    # клон модели на клиенте
│   │   │   ├── CommandBus.js       # команды на клиенте
│   │   │   ├── History.js          # undo/redo на клиенте
│   │   │   └── DragDrop.js         # система DnD (SortableJS обёртка)
│   │   ├── engines/
│   │   │   ├── Renderer.js         # рендер дерева → DOM
│   │   │   ├── PropertyEngine.js   # панель свойств
│   │   │   ├── SelectorEngine.js   # выделение элементов
│   │   │   └── AdaptiveEngine.js   # responsive preview
│   │   ├── ui/
│   │   │   ├── Toolbar.js          # верхняя панель
│   │   │   ├── Navigator.js        # дерево страницы
│   │   │   ├── BlockPanel.js       # палитра блоков
│   │   │   ├── PropertyPanel.js    # панель свойств
│   │   │   └── ContextMenu.js      # контекстное меню
│   │   └── utils/
│   │       ├── IdGenerator.js      # генерация UUID
│   │       └── EventBus.js         # события редактора
│   │
│   └── style.css                    # стили редактора
│
├── projects/
│   ├── current/                     # текущий проект
│   │   ├── meta.json               # метаданные проекта
│   │   ├── pages/
│   │   │   ├── index.json          # страница index
│   │   │   └── about.json          # страница about
│   │   ├── components/
│   │   │   ├── header.json         # компонент Header
│   │   │   └── footer.json         # компонент Footer
│   │   ├── presets/
│   │   │   └── cards.json          # пресеты карточек
│   │   ├── assets/                  # загруженные изображения
│   │   └── build/                   # результат сборки (gitignored)
│   │       └── dist/
│   │
│   └── projects.json               # список всех проектов
│
└── config/
    └── app.php                     # конфигурация
```

---

## 2. Document Model (внутренняя модель документа)

### 2.1 DOM-дерево

Редактор работает ТОЛЬКО с собственной моделью документа. Никогда напрямую с HTML.

```
Document
└── Page
    ├── settings (сео, мета)
    └── nodes[] (дерево)
         └── Node
              ├── uuid: string
              ├── type: string (section | container | grid | heading | text | ...)
              ├── parent: string|null (uuid родителя)
              ├── children: string[] (uuid детей)
              ├── props: Props
              │   ├── content: mixed
              │   ├── style: StyleSet
              │   ├── size: Spacing
              │   ├── typography: Typography
              │   ├── background: Background
              │   ├── border: Border
              │   ├── shadow: Shadow
              │   ├── animation: Animation
              │   ├── responsive: Responsive
              │   ├── link: LinkAction
              │   └── custom: string[]
              ├── htmlId: string   (пользовательский id)
              ├── preset: string|null
              └── meta: { locked, hidden, label }
```

### 2.2 Градация узлов

| Тип | Может содержать детей | Примеры |
|---|---|---|
| **Контейнер** | ✅ да | Section, Container, Grid, Card, Columns |
| **Встроенный** | ❌ нет | Heading, Text, Button, Image, Icon, Divider, Spacer |
| **Мульти-элемент** | ✅ да (строгая схема) | Accordion (items[]), Gallery (images[]), Slider (slides[]) |

### 2.3 Структурные элементы

```
Page
└── Section (секция — полная ширина)
    └── Container (контейнер — ширина с max-width)
        ├── Grid (CSS Grid — от 1 до 12 колонок)
        │   ├── Heading
        │   ├── Card
        │   │   └── Container (вложенный)
        │   │       └── Columns
        │   │           ├── Text
        │   │           └── Button
        │   └── ...
        ├── Columns (Flex — от 1 до 6)
        ├── Card
        └── Heading / Text / Image / ... (листовые)
```

### 2.4 Props — единая структура настроек

```json
{
  "content": "Текст заголовка",
  "style": {
    "color": "#333333",
    "fontSize": "32px",
    "fontWeight": "700",
    "textAlign": "center",
    "lineHeight": "1.2"
  },
  "size": {
    "width": "auto",
    "maxWidth": "",
    "minHeight": ""
  },
  "spacing": {
    "paddingTop": "0",
    "paddingRight": "0",
    "paddingBottom": "0",
    "paddingLeft": "0",
    "marginTop": "0",
    "marginRight": "auto",
    "marginBottom": "0",
    "marginLeft": "auto"
  },
  "typography": {
    "fontFamily": "",
    "fontSize": "",
    "fontWeight": "",
    "textTransform": "",
    "letterSpacing": "",
    "lineHeight": ""
  },
  "background": {
    "type": "none",
    "color": "",
    "image": "",
    "position": "center center",
    "size": "cover",
    "repeat": "no-repeat"
  },
  "border": {
    "style": "none",
    "width": "1px",
    "color": "#e0e0e0",
    "radius": "4px"
  },
  "shadow": {
    "type": "none",
    "x": "0",
    "y": "2px",
    "blur": "8px",
    "spread": "0",
    "color": "rgba(0,0,0,0.1)"
  },
  "animation": {
    "type": "none",
    "duration": "0.3s",
    "delay": "0s",
    "easing": "ease"
  },
  "responsive": {
    "hideDesktop": false,
    "hideTablet": false,
    "hideMobile": false,
    "overrideTablet": {},
    "overrideMobile": {}
  },
  "link": {
    "type": "none",
    "url": "",
    "target": "_self",
    "action": ""
  },
  "custom": {
    "cssClass": "",
    "htmlId": "",
    "attributes": {}
  }
}
```

---

## 3. Система движков

### 3.1 Document Engine

**Ответственность:** Создание, чтение, обновление, валидация документа.

```php
class DocumentEngine {
    public function create(): Document;
    public function load(string $slug): Document;
    public function save(Document $doc): void;
    public function validate(Document $doc): ValidationResult;
    public function delete(string $slug): void;
}
```

**Поток:** API → CommandBus → DocumentEngine → FileStorage

### 3.2 Command Bus + History Engine

ВСЕ изменения документа проходят через Command Bus.

```php
interface Command {
    public function execute(Document &$doc): void;
    public function rollback(Document &$doc): void;
    public function getType(): string;
}

class InsertBlockCommand implements Command {
    // uuid, parentId, position, blockData
}

class DeleteBlockCommand implements Command {
    // uuid
}

class UpdatePropsCommand implements Command {
    // uuid, props
}

class MoveBlockCommand implements Command {
    // uuid, newParentId, newPosition
}
```

**История изменений:**
```
History
├── commands: Command[]  (сделанные действия)
├── cursor: number       (текущая позиция — undo/redo)
├── maxStack: 100        (максимум шагов)
├── push(Command): void
├── undo(): Command|null
└── redo(): Command|null
```

### 3.3 Render Engine

**Ответственность:** Рендер DOM-дерева документа.

```
Document (JSON tree)
    ↓
RenderEngine
    ↓
2 формата:
  ├── EditorRender → DOM + data-атрибуты + handles (для редактора)
  └── PreviewRender → чистый HTML + CSS (для превью)
```

### 3.4 CSS Engine

**Ответственность:** Генерация чистого CSS из модели, минификация, адаптивность.

```
CSS Engine
├── GlobalStyles (глобальные: body, a, h1-h6, типографика)
├── NodeStyles (стили каждого элемента)
│   └── CSS-селектор: .block-{uuid} { ... }
├── ResponsiveOverrides (медиа-запросы)
│   ├── @media (max-width: 1024px)  // tablet
│   └── @media (max-width: 640px)   // mobile
├── Optimizer
│   ├── deduplicate (удаление дублей)
│   ├── minify (сжатие)
│   └── unused (помечение неиспользуемых)
└── Output: styles.css / styles.min.css
```

**Принцип:** Генерация CSS происходит на сервере (BuildEngine) и на клиенте (превью).

### 3.5 HTML Engine

**Ответственность:** Генерация чистого семантического HTML.

```
HTML Engine
├── walkTree(Document) → HTML string
├── semantic mapping:
│   ├── heading → <h1-h6>
│   ├── section → <section>
│   ├── container → <div class="container">
│   ├── grid → <div class="grid grid-{cols}">
│   ├── card → <article>
│   ├── accordion → <details>/<summary>
│   ├── button → <a> или <button>
│   └── text → <p> или <div>
├── StripEditorData (удаление data-атрибутов редактора)
└── Output: index.html (чистый)
```

### 3.6 JavaScript Engine

**Ответственность:** Генерация минимального JS для работы страницы.

```js
// Только если на странице есть:
// - слайдеры → tiny slider
// - аккордеон → accordion polyfill
// - анимации → intersection observer
// - формы → валидация
```

Каждый вид интерактива — это подключаемый модуль.

### 3.7 Build Engine

**Ответственность:** Полная сборка проекта в статику.

```
BuildEngine
├── BuildContext { project, pages, mode: full | incremental }
├── steps:
│   1. Generate HTML (все страницы)
│   2. Generate CSS (общий + per-page критический)
│   3. Generate JS (только нужное)
│   4. Optimize images (resize, webp, lazy-load)
│   5. Minify HTML/CSS/JS
│   6. Hash assets (cache-busting: style.a1b2c3.css)
│   7. Generate sitemap.xml
│   8. Generate robots.txt
│   9. Copy to /dist/
└── Output: /projects/{name}/build/dist/
```

**Инкрементальная сборка:**
- Изменение компонента → пересборка только страниц с этим компонентом
- Изменение глобального стиля → пересборка всех страниц
- Добавление изображения → без пересборки
- Изменение блока на странице → пересборка только этой страницы

### 3.8 Component Engine

```php
class ComponentEngine {
    public function list(): Component[];
    public function get(string $uuid): Component;   // загружает оригинал
    public function save(Component $c): void;
    public function render(string $uuid): Node;     // отдаёт копию для вставки
    public function updateAll(string $uuid): void;  // обновляет все вхождения
}
```

**Компонент** — это обычный Node, помеченный флагом `isComponent: true`.
В документе компонент хранится как ссылка:

```json
{
  "uuid": "c_123",
  "type": "component",
  "componentUuid": "header_01",
  "props": {
    "override": { "content": "Кастомный текст для этой страницы" }
  }
}
```

### 3.9 Preset Engine

Пресет — это предустановленный набор props для блока определённого типа.

```json
{
  "uuid": "preset_card_product",
  "type": "card",
  "label": "Карточка товара",
  "props": {
    "spacing": { "padding": "16" },
    "background": { "color": "#ffffff", "type": "color" },
    "border": { "style": "solid", "radius": "8px" },
    "shadow": { "type": "soft" }
  }
}
```

После применения пресета блок замораживает все значения (отвязывается от пресета).

---

## 4. Drag & Drop Engine

### 4.1 Правила (DropRules)

Ни один элемент сам не решает, можно ли его вставить. Решения принимает DropRules:

```php
interface DropRule {
    public function canDrop(
        Node $dragged,
        Node $target,         // под кого/во что дропаем
        string $position     // before | after | inside | replace
    ): bool;
}
```

**Система правил:**

```
Правила для Section:
  └── Может содержать: Container, Grid, Card, Columns, Heading, Text...
  └── Может быть вставлен: Только в Page

Правила для Container:
  └── Может содержать: Grid, Card, Columns, Heading, Text, Image...
  └── Может быть вставлен: Section, Container

Правила для Grid:
  └── Может содержать: Card, Heading, Text, Image, Button...
  └── Ячейки управляются автоматически

Правила для Column: (внутри Columns)
  └── Может содержать: Card, Heading, Text, Image, Button...
  └── Создаётся автоматически при добавлении Columns

Правила для Card:
  └── Может содержать: Container, Grid, Columns, Heading, Text, Image, Button...
  └── Может быть вложена: В Grid, Columns, другую Card

Правила для листовых (Heading, Text, etc.):
  └── НЕ могут содержать детей
  └── Могут быть вставлены: В любой контейнер
```

### 4.2 Алгоритм Drop

```
1. Пользователь начинает тащить блок
   └→ DragEngine фиксирует перетаскиваемый Node и его контейнер

2. При наведении на контейнер:
   └→ DropEngine вычисляет позицию (insert/inside/before/after)
   └→ Делится на зоны:
        верхние 20% высоты → before
        средние 60% → inside
        нижние 20% → after

3. Проверка правил:
   └→ DropRules.canDrop(dragged, target, position)

4. Визуальная обратная связь:
   └→ if canDrop → синяя линия/подсветка
   └→ if !canDrop → красный индикатор

5. Drop:
   └→ DragEngine.applyDrop(dragged, target, position)
   └→ Генерация MoveBlockCommand / InsertBlockCommand
   └→ CommandBus.execute()
   └→ История записывается
   └→ RenderEngine.rebuild()

6. Если блок из палитры:
   └→ createDefaultBlock(type) → ready Node
   └→ InsertBlockCommand
```

### 4.3 Клиентская реализация

```js
class DragDropEngine {
    // Обёртка над SortableJS
    // Все группы сортировки унифицированы
    // SortableJS используется ТОЛЬКО для drag-визуализации
    // Решения о дропе принимает серверная модель правил

    constructor(editor) {
        this.sortable = null;
        this.rules = new Map();  // type → allowed types
        this.activeDrag = null;
    }

    init() {
        // Один Sortable на всё body редактора
        // forceFallback: true (избегаем глюков native drag)
        // handle: '.grip-handle'
    }

    canDrop(draggedType, targetType, position) {
        // копия серверных правил для мгновенной обратной связи
    }
}
```

---

## 5. CSS Engine — детально

### 5.1 Глобальные стили

```css
/* Генерируются один раз на проект */
:root {
    --color-primary: #1d3454;
    --color-secondary: #ff6b35;
    --font-heading: 'Inter', sans-serif;
    --font-body: 'Inter', sans-serif;
    --container-width: 1170px;
}

body {
    font-family: var(--font-body);
    color: #333;
    /* ... */
}

.container {
    max-width: var(--container-width);
    margin: 0 auto;
    padding: 0 20px;
}
```

### 5.2 Стили элементов

```css
/* Селектор по uuid-классу (используется редактором и в финале) */
.block-a1b2c3d4 {
    color: #333333;
    font-size: 32px;
    font-weight: 700;
    text-align: center;
    padding: 20px;
}
```

### 5.3 Responsive

```css
/* Планшет */
@media (max-width: 1024px) {
    .block-a1b2c3d4 { font-size: 24px; }
}

/* Мобильные */
@media (max-width: 640px) {
    .block-a1b2c3d4 { font-size: 18px; }
}
```

---

## 6. API — точки доступа

### 6.1 API Router

Все запросы через `api.php`:

```
GET    /api/page/list              → список страниц
GET    /api/page/get/{slug}        → JSON страницы
POST   /api/page/save              → сохранить страницу
POST   /api/page/create            → создать новую
DELETE /api/page/delete/{slug}     → удалить

POST   /api/block/insert           → вставить блок
POST   /api/block/delete           → удалить блок
POST   /api/block/move             → переместить
POST   /api/block/update           → обновить свойства
POST   /api/block/copy             → дублировать

POST   /api/component/save         → сохранить как компонент
GET    /api/component/list         → список компонентов
POST   /api/component/update-all   → обновить все вхождения

POST   /api/build                  → запустить сборку
GET    /api/build/status           → статус сборки

POST   /api/asset/upload           → загрузить изображение
DELETE /api/asset/delete           → удалить изображение

GET    /api/history/{slug}         → история изменений страницы
POST   /api/history/undo           → отмена
POST   /api/history/redo           → повтор
```

### 6.2 Формат ответа

```json
{
    "success": true,
    "data": { ... },
    "error": null,
    "meta": {
        "version": "0.1",
        "timestamp": 1234567890
    }
}
```

---

## 7. Формат проекта (файловая структура на диске)

```
projects/
├── projects.json        # список всех проектов
└── {projectName}/
    ├── meta.json        # название, описание, дата создания
    ├── config.json      # глобальные настройки (цвета, шрифты, container width)
    ├── pages/
    │   ├── index.json
    │   ├── about.json
    │   └── ...
    ├── components/
    │   ├── header.json
    │   ├── footer.json
    │   └── ...
    ├── presets/
    │   ├── card-product.json
    │   ├── card-team.json
    │   └── ...
    ├── history/
    │   └── {slug}.log    # история изменений страницы
    ├── assets/
    │   ├── images/
    │   └── files/
    └── build/
        └── dist/
            ├── index.html
            ├── about.html
            ├── style.a1b2c3.css
            ├── script.d4e5f6.js
            ├── sitemap.xml
            └── robots.txt
```

### 7.1 Формат страницы (.json)

```json
{
    "schema": "0.1",
    "id": "index",
    "title": "Главная",
    "slug": "index",
    "seo": {
        "title": "AI Page Builder",
        "description": "Built with Card, Columns and drag-and-drop"
    },
    "nodes": [
        {
            "uuid": "s_001",
            "type": "section",
            "parent": null,
            "children": ["c_001"],
            "props": {
                "background": { "color": "#1d3454" },
                "spacing": { "paddingTop": "80", "paddingBottom": "80" }
            },
            "meta": { "label": "Hero Section" }
        },
        {
            "uuid": "c_001",
            "type": "container",
            "parent": "s_001",
            "children": ["h_001", "t_001"],
            "props": {
                "responsive": { "maxWidth": "1170px" }
            }
        },
        {
            "uuid": "h_001",
            "type": "heading",
            "parent": "c_001",
            "children": [],
            "props": {
                "content": "Заголовок",
                "style": { "fontSize": "48px", "color": "#ffffff", "textAlign": "center" }
            },
            "htmlId": "hero-title"
        }
    ]
}
```

---

## 8. UX Архитектура

### 8.1 Layout редактора

```
┌──────────────────────────────────────────────────┐
│ Toolbar: [Pages ▼] [Undo] [Redo] [💾 Save] [👁 Preview] [■ Build] [⚙ Settings] [View: 🖥📱📲] │
├────────────────┬───────────────────┬──────────────┤
│                │                   │              │
│  Block Panel   │   Canvas          │ Properties   │
│  (палитра)     │   (рабочая зона)  │ Panel        │
│                │                   │              │
│  ┌──────────┐  │   ┌───────────┐   │ ┌──────────┐ │
│  │ H Heading│  │   │ Section   │   │ │ Content  │ │
│  │ T Text   │  │   │ ┌───────┐ │   │ │ ──────── │ │
│  │ 🖼 Image │  │   │ │Container│   │ │ Style    │ │
│  │ 🔘 Button│  │   │ │┌─────┐│ │   │ │ Size     │ │
│  │ ▣ Section│  │   │ ││Hero ││ │   │ │ Spacing  │ │
│  │ ⊞ Grid   │  │   │ │└─────┘│ │   │ │ Typo     │ │
│  │ ▢ Card   │  │   │ └───────┘ │   │ │ Background│ │
│  │ ⊞ Columns│  │   └───────────┘   │ │ Border   │ │
│  │ ≡ Accord.│  │                   │ │ Shadow   │ │
│  │ — Divider│  │                   │ │ Animation│ │
│  │ ⬚ Spacer │  │                   │ │ ...      │ │
│  └──────────┘  │                   │ └──────────┘ │
│                │                   │              │
├────────────────┴───────────────────┴──────────────┤
│ Status Bar: [Page: index] [Blocks: 12] [Project: my-site] │
└──────────────────────────────────────────────────────────────┘

Плавающий Navigator (по кнопке ≡ Nav):
┌─────────────────────────┐
│ Navigator               │
│ ├── Section: Hero       │
│ │   └── Container       │
│ │       ├── Heading     │
│ │       └── Text        │
│ ├── Section: Features   │
│ │   ├── Grid (3 col)    │
│ │   │   ├── Card        │
│ │   │   ├── Card        │
│ │   │   └── Card        │
│ └── ...                │
└─────────────────────────┘
```

### 8.2 Базовые элементы

| Элемент | Тип | Тег | Контент | Пресеты |
|---|---|---|---|---|
| Section | контейнер | `<section>` | children | hero, features, cta |
| Container | контейнер | `<div class="container">` | children | широкий, узкий |
| Grid | контейнер | `<div class="grid">` | children | 2col, 3col, 4col |
| Card | контейнер | `<article>` | children | товар, услуга, отзыв |
| Columns | контейнер | `<div class="flex">` | children | 2col, 3col, 4col |
| Heading | лист | `<h1>`-`<h6>` | текст | — |
| Text | лист | `<p>` | HTML | — |
| Button | лист | `<a>/<button>` | текст | solid, outline, ghost |
| Image | лист | `<img>` | src | — |
| Icon | лист | `<i>/<svg>` | icon name | — |
| Video | лист | `<div>` (embed) | url | — |
| Divider | лист | `<hr>` | — | — |
| Spacer | лист | `<div>` | — | — |
| Accordion | мульти | `<details>` | items[] | FAQ |
| Gallery | мульти | `<div>` | images[] | сетка 2×2, masonry |
| Slider | мульти | `<div>` | slides[] | — |
| Form | мульти | `<form>` | fields[] | contact, subscribe |

---

## 9. Потоки данных (ключевые сценарии)

### 9.1 Загрузка редактора

```
1. GET /editor.html → SPA загружается
2. SPA запрашивает /api/page/get/{slug} → JSON
3. DocumentModel.js строит дерево
4. Renderer.js рендерит дерево в DOM
5. DragDropEngine.init() — вешает обработчики
6. PropertyPanel показывает свойства первого выбранного блока
```

### 9.2 Редактирование текста

```
1. Пользователь кликает на текст → contenteditable
2. Пользователь печатает → UI меняется сразу (instant)
3. Через 500ms debounce → UpdatePropsCommand (только content)
4. CommandBus.execute() → DocumentModel меняется
5. History.push(command)
6. (Опционально) автосохранение на сервер
```

### 9.3 Сохранение

```
1. Пользователь жмёт "Save" (или автосохранение)
2. DocumentModel.serialize() → JSON
3. POST /api/page/save { slug, title, seo, nodes }
4. PHP → FileStorage → перезапись /projects/current/pages/{slug}.json
5. Ответ: { success: true }
6. UI: индикатор "Saved"
```

### 9.4 Сборка (Build)

```
1. Пользователь жмёт "Build" (или авто-билд при публикации)
2. POST /api/build
3. BuildEngine запускается:
   a. Читает все страницы
   b. HTML Engine → HTML для каждой
   c. CSS Engine → CSS (глобальный + per-page)
   d. JS Engine → JS (по необходимости)
   e. Minify + Hash
   f. Копирует assets
   g. Генерирует sitemap/robots
   h. Пишет в /projects/current/build/dist/
4. Ответ: { success: true, url: "/projects/current/build/dist/" }
```

---

## 10. Производительность

### 10.1 Для 300+ страниц

- Инкрементальная сборка (см. BuildEngine)
- Страницы грузятся отдельными JSON-файлами (не все сразу)
- Список страниц — лёгкий meta.json (без дерева)
- Изображения не копируются в build, если не изменились
- Кэширование CSS на уровне движка (список селекторов с хэшем)

### 10.2 В редакторе

- Virtual scrolling для Navigator (при > 50 блоков)
- Debounce автосохранения (1 сек)
- Lazy-load preview (рендер только видимой области)
- Команды не блокируют UI (все изменения мгновенные)

---

## 11. Слабая связность и тестирование

Каждый движок:
- Принимает Document на вход
- Возвращает результат
- Не имеет состояния

```php
// Пример: CssEngine можно тестировать без файлов
$engine = new CssEngine();
$css = $engine->generate($document);
// $css — строка CSS, можно сравнить с эталоном
```

```js
// На клиенте
const doc = new DocumentModel();
const cmd = new InsertBlockCommand('h_001', 'text', {...});
cmd.execute(doc);
assert(doc.getNode('h_001').children.length === 1);
cmd.rollback(doc);
assert(doc.getNode('h_001').children.length === 0);
```

---

## 12. Анализ слабых мест (Self-Review)

| Место | Риск | Решение |
|---|---|---|
| 100% клиентский SPA | Потеря данных при закрытии | Автосохранение каждые 30 сек + beforeunload |
| JSON-файлы | Конфликты при параллельных сохранениях | Lock-файл + optimistic concurrency (version в meta) |
| SortableJS | Может глючить на вложенных контейнерах | forceFallback + кастомная обёртка + fallback на native |
| История в памяти | Потеря undo/redo при перезагрузке | Хранить последние 50 команд в SessionStorage |
| CSS Engine | Рост CSS на 300+ страниц | Критический CSS (inline) + общий (external) + unused removal |
| Компоненты | Каскадное обновление | Фоновая очередь + индикатор "Need rebuild" |
| Изображения | Разрастание папки assets | De-duplicate по хэшу + auto-webp на билде |

---

> **Следующий шаг:** Дождаться утверждения или корректировок. После утверждения — поэтапная реализация: сначала Document Model + Storage, потом Command Bus + API, потом клиентский SPA, потом движки.
