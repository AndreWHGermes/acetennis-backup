# wp.data Block Creation — надёжный способ создания валидных блоков

## Контекст

При создании контента через PHP (`wp_insert_post` + HTML-комментарии) блоки могут
оказаться невалидными в редакторе, даже если HTML идеально совпадает с `save()`.
Gutenberg-парсер в JS строже серверного `parse_blocks()`.

Единственный способ гарантировать валидность — создавать блоки через JS API редактора.

## Post 92 — проверенная эталонная страница

- URL: http://91.132.57.16:8095/%d1%82%d0%b5%d1%81%d1%82%d0%be%d0%b2%d0%b0%d1%8f-%d1%81%d1%82%d1%80%d0%b0%d0%bd%d0%b8%d1%86%d0%b0-%d0%b0%d0%ba%d0%ba%d0%be%d1%80%d0%b4%d0%b5%d0%be%d0%bd-%d0%b8-%d0%ba%d0%b0%d1%80%d1%82%d0%be/
- ID: 92
- Результат: 25 блоков, 0 invalid после сохранения + публикации + перезагрузки

## Структура

```
Cover (solid #2196f3, dimRatio=50, minHeight=400px)
├── Heading 2: "Тестовый раздел с карточками"
└── Group (layout.type='grid', columnCount=3)
    ├── BM Card (gbm-template/card)
    │   └── Paragraph: "Карточка 1: простой текст для проверки валидности."
    ├── BM Card (gbm-template/card)
    │   ├── Heading 4: "Карточка 2"
    │   └── List: Пункт A, Пункт B, Пункт C
    └── BM Card (gbm-template/card)
        └── Quote: "Цитата внутри карточки 3." — Источник

Group (constrained)
├── Heading 2: "Часто задаваемые вопросы"
└── Accordion
    ├── Accordion Item
    │   ├── Accordion Heading {title: "Сколько длится тренировка?", level: 3}
    │   └── Accordion Panel → Paragraph (ответ)
    └── Accordion Item
        ├── Accordion Heading {title: "Нужна ли специальная экипировка?", level: 3}
        └── Accordion Panel → Paragraph (ответ)
```

## Рецепт: создание через wp.data

```javascript
// 1. Открыть новую страницу в редакторе
// 2. Выполнить в консоли браузера:

const { createBlock } = wp.blocks;
const { dispatch, select } = wp.data;
const blockEditor = dispatch('core/block-editor');

// Удалить дефолтный параграф
select('core/block-editor').getBlocks()
  .filter(b => b.name === 'core/paragraph')
  .forEach(b => blockEditor.removeBlock(b.clientId));

// Создать блоки
const card = createBlock('gbm-template/card', { variant: 'default' }, [
  createBlock('core/paragraph', { content: 'Текст' })
]);

const grid = createBlock('core/group', {
  layout: { type: 'grid', columnCount: 3 }
}, [card1, card2, card3]);

const cover = createBlock('core/cover', {
  customOverlayColor: '#2196f3',
  dimRatio: 50,
  backgroundType: 'color',
  isDark: true,
  minHeight: 400,
  tagName: 'div'
}, [heading, grid]);

blockEditor.insertBlock(cover);
```

## Проверка валидности

```javascript
// В консоли редактора:
const blocks = wp.data.select('core/block-editor').getBlocks();
const all = blocks.flatMap(function walk(b, d) {
  return [{name: b.name, valid: b.isValid}].concat(
    ...b.innerBlocks.map(ib => walk(ib, d+1))
  );
});
const invalid = all.filter(x => !x.valid);
console.log('Total:', all.length, 'Invalid:', invalid.length);
if (invalid.length) console.table(invalid);
```

## Важные нюансы

1. `core/grid` не существует — используй `core/group` с `layout.type='grid'`
2. `core/accordion-heading` — атрибут `title` (не `content`)
3. `data-wp-interactive` добавляется `save()` автоматически при `supports.interactivity: true`
4. После первого save не используй `replaceBlock()` — изменения могут потеряться. Используй `updateBlockAttributes()`.
