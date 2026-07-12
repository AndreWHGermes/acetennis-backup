# Accordion block attributes (core/accordion)

## core/accordion-heading attributes

Inspected via `wp.blocks.getBlockType('core/accordion-heading').attributes`:

```json
{
  "openByDefault": {"type": "boolean", "default": false},
  "title":        {"type": "rich-text", "source": "rich-text",
                   "selector": ".wp-block-accordion-heading__toggle-title",
                   "role": "content"},
  "level":        {"type": "number"},
  "iconPosition": {"type": "string", "enum": ["left", "right"], "default": "right"},
  "showIcon":     {"type": "boolean", "default": true},
  "lock":         {"type": "object"},
  "metadata":     {"type": "object"},
  "className":    {"type": "string"},
  "style":        {"type": "object"},
  "backgroundColor": {"type": "string"},
  "textColor":    {"type": "string"},
  "gradient":     {"type": "string"},
  "fontSize":     {"type": "string"},
  "fontFamily":   {"type": "string"},
  "borderColor":  {"type": "string"},
  "anchor":       {"type": "string"}
}
```

**Ключевой момент:** атрибут `title` (тип `rich-text`) — НЕ `content`.  
`content` не существует на этом блоке.

При создании через `createBlock`:
```js
// ✅ Правильно
createBlock('core/accordion-heading', { title: 'Вопрос?' })

// ❌ Неправильно — не сохранится
createBlock('core/accordion-heading', { content: 'Вопрос?' })
```

## core/accordion-panel attributes

```json
{
  "lock":     {"type": "object"},
  "metadata": {"type": "object"},
  "className": {"type": "string"},
  "style":    {"type": "object"},
  "backgroundColor": {"type": "string"},
  "textColor": {"type": "string"},
  "gradient": {"type": "string"},
  "fontSize": {"type": "string"},
  "fontFamily": {"type": "string"},
  "borderColor": {"type": "string"},
  "anchor":   {"type": "string"}
}
```

Панель — контейнерный блок без собственного контента. Внутрь кладутся Paragraph, List и т.д.

## core/accordion-item attributes

Никаких значимых — только `lock`, `metadata`, `className`, `style` и прочие общие. Контейнер для heading + panel.

## core/accordion attributes

```json
{
  "lock":     {"type": "object"},
  "metadata": {"type": "object"},
  "className": {"type": "string"},
  "style":    {"type": "object"},
  "backgroundColor": {"type": "string"},
  "textColor": {"type": "string"},
  "gradient": {"type": "string"},
  "fontSize": {"type": "string"},
  "fontFamily": {"type": "string"},
  "borderColor": {"type": "string"},
  "anchor":   {"type": "string"}
}
```

Аккордеон — динамический блок (`render_callback`), НО редактор всё равно проверяет сохранённый HTML. `supports.interactivity` добавляет `data-wp-interactive="core/accordion"` через `useBlockProps.save()`.

## Структура аккордеона в редакторе

```
core/accordion
  ├─ core/accordion-item
  │    ├─ core/accordion-heading (title: string)
  │    └─ core/accordion-panel
  │         └─ core/paragraph (content: string)
  ├─ core/accordion-item...
```
