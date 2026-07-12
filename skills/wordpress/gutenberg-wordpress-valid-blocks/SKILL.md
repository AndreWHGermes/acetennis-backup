---
name: gutenberg-wordpress-valid-blocks
description: Как создавать валидные блоки Gutenberg в WordPress, чтобы редактор не показывал «Нажмите для восстановления блока». Cover → Group(grid) → Card → Accordion и проверка валидности.
---

# Создание валидных блоков Gutenberg

## Главное правило

**Блоки ВСЕГДА должны создаваться/редактироваться через редактор (Gutenberg UI или wp.data API).**  
Ручное редактирование HTML в БД (wp-cli, MySQL) ломает валидность, даже если фронт работает.

## Проверенные структуры (0 invalid)

### 1. Cover → Group(grid) → Card → контент

```
Cover (core/cover, цвет фона, dimRatio)
  └─ Heading 2 (core/heading)
  └─ Group (core/group, layout.type=grid, columnCount=3)
       ├─ BM Card (gbm-template/card)
       │    └─ Paragraph / Heading / List / Quote / Image — любой контент
       ├─ BM Card (gbm-template/card)
       │    └─ ...
       └─ BM Card (gbm-template/card)
            └─ ...
```

**Ключевые моменты:**
- **core/grid НЕ СУЩЕСТВУЕТ** в WordPress. Сетка делается через `core/group` с атрибутом `layout: { type: 'grid', columnCount: 3 }`
- Cover: `dimRatio` в атрибутах должен совпадать с классом `has-background-dim-N` в HTML
- Для цветного фона Cover (без изображения): `backgroundType: 'color'`, `customOverlayColor: '#...'`

### 2. Accordion (core/accordion)

```
Group (core/group)
  └─ Heading 2 (core/heading) — «Часто задаваемые вопросы»
  └─ Accordion (core/accordion)
       ├─ Accordion Item (core/accordion-item)
       │    ├─ Accordion Heading (core/accordion-heading)
       │    │    └─ Атрибут: title (НЕ content!) — строка заголовка
       │    └─ Accordion Panel (core/accordion-panel)
       │         └─ Любой контент (Paragraph, List и т.д.)
       └─ Accordion Item...
```

**Ключевые моменты аккордеона:**
- Заголовок задаётся через атрибут **`title`** (тип `rich-text`), а НЕ `content`
- `core/accordion-heading` не имеет атрибута `content`
- Аккордеон — динамический блок (render_callback), но редактор всё равно проверяет HTML
- `core/accordion` со `supports.interactivity: true` требует `data-wp-interactive` в save()

## Проверка валидности через консоль браузера

После добавления/редактирования блоков — проверить в консоли:

```js
// Все блоки и их статус
(function() {
  const blocks = wp.data.select('core/block-editor').getBlocks();
  const all = blocks.flatMap(b => {
    const walk = (blk, d=0) => [{name: blk.name, valid: blk.isValid, d}]
      .concat(...blk.innerBlocks.map(ib => walk(ib, d+1)));
    return walk(b);
  });
  const invalid = all.filter(x => !x.valid);
  console.log('Total:', all.length, '| Invalid:', invalid.length);
  if (invalid.length) console.table(invalid);
  return invalid.length === 0 ? '✅ Все валидны' : '❌ Есть невалидные';
})();
```

## Создание блоков через wp.data API (правильный способ)

Если нужно программно создать блоки — используй `wp.blocks.createBlock()` и `wp.data.dispatch('core/block-editor')`:

```js
const { createBlock } = wp.blocks;
const { dispatch } = wp.data;
const editor = dispatch('core/block-editor');

// Cover
const cover = createBlock('core/cover', {
  customOverlayColor: '#2196f3',
  dimRatio: 50,
  backgroundType: 'color',
  minHeight: 300
}, [
  createBlock('core/heading', { content: 'Заголовок', level: 2 }),
  createBlock('core/group', { layout: { type: 'grid', columnCount: 3 } }, [
    createBlock('gbm-template/card', {}, [
      createBlock('core/paragraph', { content: 'Текст в карточке' })
    ])
  ])
]);

editor.insertBlock(cover);
```

**Подробнее:** в `gutenberg-page-creation` → `references/wp-data-block-creation.md` — полное руководство по созданию блоков через wp.data API.

### Accordion heading — правильные атрибуты:

```js
// ✅ ПРАВИЛЬНО — атрибут title
const heading = createBlock('core/accordion-heading', {
  title: 'Текст заголовка'  // НЕ content!
});

// ❌ НЕПРАВИЛЬНО — атрибута content нет
const heading = createBlock('core/accordion-heading', {
  content: 'Текст заголовка'  // не сохранится!
});
```

## Если блок уже невалиден (миграция через консоль)

1. **Не редактировать HTML в БД** — это только усугубит
2. Использовать `wp.data` API для замены невалидного блока новым

### Полный workflow замены невалидного аккордеона

```js
// 1. Найти невалидный аккордеон в дереве блоков
const blocks = wp.data.select('core/block-editor').getBlocks();
let accordion = null;
let accordionParent = null;
let accordionIndex = -1;

const walk = (blk, parent=null) => {
  if (blk.name === 'core/accordion') {
    accordion = blk;
    accordionParent = parent;
    accordionIndex = parent ? parent.innerBlocks.indexOf(blk) : -1;
    return true;
  }
  return blk.innerBlocks.some(ib => walk(ib, blk));
};
blocks.some(b => walk(b));

// 2. Прочитать вопросы из старого невалидного аккордеона
const items = accordion.innerBlocks.map(item => {
  const heading = item.innerBlocks.find(b => b.name === 'core/accordion-heading');
  const panel = item.innerBlocks.find(b => b.name === 'core/accordion-panel');
  return {
    title: heading?.attributes?.title || '',
    panelBlocks: panel?.innerBlocks.map(pb => ({
      name: pb.name,
      content: pb.attributes.content || pb.attributes.values || ''
    }))
  };
});

// 3. Создать новый валидный аккордеон (title — НЕ content!)
const { createBlock } = wp.blocks;
const { dispatch } = wp.data;
const editor = dispatch('core/block-editor');

const newItems = items.map(({title, panelBlocks}) => {
  const heading = createBlock('core/accordion-heading', { title });
  const panelContent = panelBlocks.map(pb =>
    createBlock(pb.name, { content: pb.content })
  );
  const panel = createBlock('core/accordion-panel', {}, panelContent);
  return createBlock('core/accordion-item', {}, [heading, panel]);
});

const newAccordion = createBlock('core/accordion', {}, newItems);

// 4. Заменить — удалить старый, вставить новый на то же место
editor.removeBlock(accordion.clientId);
editor.insertBlock(newAccordion, accordionIndex, accordionParent.clientId);

// 5. Проверить и сохранить
// Все валидны?
wp.data.select('core/block-editor').getBlocks() ... // tree walk
// Сохранить:
wp.data.dispatch('core/editor').savePost();
```

### Альтернатива: удалить в UI и создать заново
1. Нажать на невалидный блок → три точки → «Remove Block»
2. Добавить новый через «+» или `/accordion`
3. Заполнить контент
4. Сохранить и проверить

## Hero-секции (первый экран) — 5 трендовых вариантов

Все варианты создаются через `wp.data` API. После вставки — проверить ID страницы (`getCurrentPostId()`), он может не совпадать с ожидаемым.

**Важно для всех cover-блоков:** для отступов контента от краёв — оборачивать содержимое в group с `layout.type='constrained'`:

```js
createBlock('core/cover', { align: 'full', ... }, [
  createBlock('core/group', { layout: { type: 'constrained' } }, [
    // контент
  ])
])
```

Без этого контент будет вплотную к краям на всю ширину.

### 1. Градиентный cover (минимализм)
```js
createBlock('core/cover', {
  customGradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  dimRatio: 100, minHeight: 90, minHeightUnit: 'vh', align: 'full', isDark: true
  // ⚠️ dimRatio: 100 — НЕ 0! Тема gbm-template ставит opacity:0 на has-background-dim-0,
  // поэтому при dimRatio=0 градиент будет невидим
  // ⚠️ dimRatio: 100 — НЕ 0! Тема gbm-template ставит opacity:0 на has-background-dim-0,
}, [
  createBlock('core/group', { layout: { type: 'constrained' } }, [
    createBlock('core/heading', { content: 'Заголовок', level: 1 }),
    createBlock('core/paragraph', { content: 'Подзаголовок...' }),
    createBlock('core/buttons', {}, [
      createBlock('core/button', { text: 'Начать', url: '#' })
    ])
  ])
])
```

### 2. Сплит-экран (текст + визуал)
Через `core/columns` (50%/50%):
```js
const left = createBlock('core/column', { width: '50' }, [
  createBlock('core/heading', { level: 1, content: 'Заголовок' }),
  createBlock('core/buttons', {}, [createBlock('core/button', { text: 'CTA' })])
]);
const right = createBlock('core/column', { width: '50' }, [
  createBlock('core/group', { style: { color: { background: '#f0f0ff' } } }, [
    createBlock('core/heading', { level: 3, content: 'Визуал' })
  ])
]);
createBlock('core/columns', { align: 'full' }, [left, right]);
```

### 3. Тёмный с акцентной кнопкой
```js
createBlock('core/cover', {
  customOverlayColor: '#0f0f1a', dimRatio: 100, minHeight: 80, minHeightUnit: 'vh',
  align: 'full', isDark: true
}, [
  createBlock('core/heading', { level: 1, content: 'Тёмная тема' }),
  createBlock('core/buttons', {}, [
    createBlock('core/button', { text: 'Акцент', backgroundColor: '#ff6b35' })
  ])
])
```

### 4. Светлый с геометрией
```js
createBlock('core/cover', {
  customOverlayColor: '#f8f9fc', dimRatio: 100, minHeight: 80, minHeightUnit: 'vh',
  align: 'full', isDark: false
}, [
  createBlock('core/heading', { level: 1, content: 'Светлый фон' })
])
```

### 5. Bento Grid (ассиметричная сетка)

Главный тренд 2025-2026.

**Правила для bento grid:**
- Каждый вариант hero на странице-демо должен быть внутри **Cover-блока** (даже bento grid) — для единообразия отображения на полную ширину
- Если несколько grid-рядов идут друг за другом — между ними нужен **`margin-top`**, иначе карточки прижаты вплотную
- Использовать `style.spacing.margin.top = '40px'` (или валидное CSS-значение) на втором/третьем ряду
- ClassName: `card` — тема gbm-template поддерживает стилизацию кард (тень, скругления, padding)

**Bento Grid под cover — валидная структура:**
```js
createBlock('core/cover', {
  customOverlayColor: '#f0f4f8', dimRatio: 100,
  isDark: false, align: 'full', minHeight: 50, minHeightUnit: 'vh'
}, [
  // Внешний контейнер — grid (columnCount:1), чтобы редактор показал "Block: Grid"
  createBlock('core/group', { layout: { type: 'grid', columnCount: 1 } }, [
    createBlock('core/heading', { content: 'Bento Grid' }),
    createBlock('core/paragraph', { content: 'Ассиметричная сетка' }),
    // Row 1: 2-col grid — большая слева + стопка справа
    createBlock('core/group', { layout: { type: 'grid', columnCount: 2 } }, [
      createBlock('core/group', { className: 'card' }, [/* big card content */]),
      createBlock('core/group', { layout: { type: 'grid', columnCount: 1 } }, [
        /* 3 small cards stacked */
      ])
    ]),
    // Row 2: 3-col grid — с отступом от верха!
    createBlock('core/group', {
      layout: { type: 'grid', columnCount: 3 },
      style: { spacing: { margin: { top: '40px' } } }  // ← ключевой отступ!
    }, [/* 3 cards A, B, C */])
  ])
])
```

**Вариант A — через columns** (если тема поддерживает):

```js
const row1 = createBlock('core/columns', {}, [
  createBlock('core/column', { width: '66.66' }, [bigCard]),
  createBlock('core/column', { width: '33.33' }, [mediumCard])
]);
const row2 = createBlock('core/group', { layout: { type: 'grid', columnCount: 4 } }, smallCards);
```

**Вариант B — через вложенные grid-группы** (работает на gbm-template, где columns могут упасть):

```js
// Row 1: 2-col grid — большая + стопка малых справа
const rightStack = createBlock('core/group', { layout: { type: 'grid', columnCount: 1 } }, [
  createBlock('core/group', { className: 'card' }, [/* ... */]),
  createBlock('core/group', { className: 'card' }, [/* ... */])
]);
const row1 = createBlock('core/group', { layout: { type: 'grid', columnCount: 2 } }, [bigCard, rightStack]);

// Row 2: 3-col grid
const row2 = createBlock('core/group', { layout: { type: 'grid', columnCount: 3 } }, smallCards.slice(0,3));
```

**Работает в теме gbm-template:** `core/group` с `layout.type='grid'` (5 grid-групп на post 60).

### Grid vs Group в редакторе — важное различие

**Внешний контейнер Bento Grid должен быть Grid, не Group.** Тип блока в редакторе ("Block: Grid" или "Block: Group") зависит от `layout.type`:

| `layout.type` | Показывает в редакторе | Когда использовать |
|---|---|---|
| `"constrained"` | **Block: Group** | Обычные секции, текст, вертикальный поток |
| `"grid"` | **Block: Grid** | Сетки, bento grid, карточные раскладки |
| `"flex"` | **Block: Group** | Горизонтальные ряды |

**Неправильно — `constrained`, внешний показан как Group:**
```js
createBlock('core/group', { layout: { type: 'constrained' } }, [/* heading, grids */])
// → В редакторе: "Block: Group" — плохо для сетки
```

**Правильно — `grid` с columnCount=1, внешний показан как Grid:**
```js
createBlock('core/group', { layout: { type: 'grid', columnCount: 1 } }, [/* heading, grids */])
// → В редакторе: "Block: Grid" — правильно для сетки
```

**Предпочтение Фёдора:** Всегда использовать Grid для секций с сетчатой структурой (включая внешний контейнер bento).

## Ошибки, которые ломают валидность

| Ошибка | Последствие | Решение |
|--------|-------------|---------|
| Ручное изменение post_content через wp-cli/MySQL | Блоки становятся invalid | Создавать через редактор |
| Несовпадение dimRatio атрибута и класса `has-background-dim-N` | Cover invalid | Синхронизировать атрибут и класс |
| Accordion heading с `content` вместо `title` | Заголовок не сохраняется | Использовать `title` |
| Отсутствие `data-wp-interactive` у interactive-блоков | Блок invalid | Должен быть в save() через useBlockProps |
| `dimRatio: 0` для градиентного Cover в теме gbm-template | Градиент невидим (`opacity: 0` на фоновом спане) | Использовать `dimRatio: 100` вместо 0 |
| Создание блока на новой странице и путаница с post ID | Переход по неверному URL (post=93 вместо post=99) | После `editPost({title})` проверить `select('core/editor').getCurrentPostId()` |
| Cover без `align: 'full'` на теме gbm-template | Не на всю ширину экрана | Всегда ставить `align: 'full'` на hero cover |
| `core/columns` без `align: 'full'` | Колонки сужаются до контейнера темы | Добавлять `align: 'full'` на columns для полной ширины |
| Просмотр фронта залогиненным admin | Админ-панель искажает отображение блоков | Проверять в режиме инкогнито или выйдя из админки |

## Docker-инфраструктура

WordPress на сервере 91.132.57.16 работает в Docker-контейнерах. Подробнее — в `references/docker-container-access.md`.

Ключевые моменты:
- Контейнер `wp-demo` (wordpress:6.7) с wp-cli предустановлен
- Контейнер `wp-db` (mariadb:11) — MySQL
- Credentials в environment variables (`docker exec wp-demo env | grep WORDPRESS`)
- Пароль админа сбрасывается через `docker exec wp-demo wp user update admin --user_pass='...' --allow-root`
- SSH — парольный, через `SSH_ASKPASS` + `setsid` в background-режиме
- Для работы с post content — экспорт через `docker exec` + `docker cp`
- Чтение контента: `docker exec wp-demo wp post get ID --format=json --allow-root | ...`
- Обновление: `docker exec -i wp-demo wp post update ID --post_content=- --allow-root < file.html`

## Технические особенности темы gbm-template

## Технические особенности темы gbm-template

Тема `gbm-template` (Бизнес-Машина CMS) имеет собственный CSS в `gutenberg-styles.css`, но НЕ включает полный `wp-block-library/style.css`. Это значит:

- **Cover-блоки работают**, но их CSS (position, flexbox) берётся из темы
- `has-background-dim-N` классы контролируют opacity overlay — при `dimRatio: 0` градиент становится невидим
- `alignfull` работает, но контент внутри может быть ограничен контейнером темы
- **Columns** поддерживаются (flex, row direction)
- **Group с grid layout** работает через тему
- **Accordion** — есть полные стили в теме

### CSS-файлы темы
- `gutenberg-styles.css` — основные стили блоков
- `blocks/hero.css` — hero-секции
- `blocks/faq.css` — FAQ/accordion
- `blocks/media-text.css` — Media & Text
- `content-components.css` — общие компоненты
