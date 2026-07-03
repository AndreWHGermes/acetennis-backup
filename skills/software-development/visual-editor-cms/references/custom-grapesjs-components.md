# Кастомные компоненты GrapesJS — аккордеон и иерархические структуры

## Когда нужно

- Пользователь хочет сложный компонент (аккордеон, табы, вложенные блоки) в GrapesJS редакторе
- Компонент состоит из нескольких вложенных элементов с разными ролями (обёртка → секция → заголовок + тело)
- Каждый уровень должен распознаваться при загрузке из сохранённого HTML

## Принцип: иерархия через `dc.addType()`

Каждый элемент — отдельный тип с `isComponent`, распознающим по CSS-классу:

```
gjs-accordion          (.accordion)          — обёртка
  └─ gjs-accordion-section   (.accordion-item)    — пункт
       ├─ gjs-accordion-header  (.accordion-header) — заголовок
       └─ gjs-accordion-body    (.accordion-body)  — содержимое
```

## Шаблон регистрации

```javascript
var dc = ed.DomComponents;

dc.addType('gjs-accordion', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('accordion')) {
      return { type: 'gjs-accordion' };
    }
  },
  model: {
    defaults: {
      name: 'Аккордеон',
      draggable: true,
      droppable: true,
      components: [
        { type: 'gjs-accordion-section' },
        { type: 'gjs-accordion-section' }
      ]
    }
  }
});
```

## isComponent — распознавание по классу

Единственный надёжный способ для версии 0.23.2:

```javascript
isComponent: function(el) {
  if (el && el.classList && el.classList.contains('accordion-item')) {
    return { type: 'gjs-accordion-section' };
  }
}
```

**Не использовать** проверки по `el.tagName` для стандартных HTML-элементов (`<ul>`, `<ol>`, `<li>`) — это ломает рендеринг.

## Дочерние компоненты в defaults

```javascript
defaults: {
  components: [
    { type: 'gjs-accordion-header' },  // дочерние кастомные типы
    { type: 'gjs-accordion-body' }
  ]
}
```

## Заголовок с редактированием двойным кликом

Использовать `{ type: 'textnode', content: 'Заголовок' }`:

```javascript
dc.addType('gjs-accordion-header', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('accordion-header')) {
      return { type: 'gjs-accordion-header' };
    }
  },
  model: {
    defaults: {
      name: 'Заголовок',
      draggable: true,
      droppable: false,
      attributes: { onclick: 'toggleAccordion(this)' },
      components: [
        { type: 'textnode', content: 'Заголовок' },
        { tagName: 'span', classes: ['accordion-arrow'], components: '<i data-lucide="chevron-down"></i>' }
      ]
    }
  }
});
```

## Тело аккордеона — НЕЛЬЗЯ делать кастомным типом

**Критическое открытие:** Если сделать `.accordion-body` кастомным типом компонента через `dc.addType()` с `isComponent`, GrapesJS **перехватывает все клики внутри тела**. Пользователь не может выделить таблицу, ячейку или текст внутри аккордеона — выделяется само тело.

**Симптом:** Клик по содержимому аккордеона (таблице, тексту) выделяет `.accordion-body` вместо дочернего элемента. Пунктирная рамка вокруг тела, а не вокруг содержимого. Двойной клик не открывает редактирование текста.

**Причина:** Кастомный тип с `isComponent` заставляет GrapesJS считать `.accordion-body` «особым» элементом, который нужно выделять целиком. Даже с `selectable: false` клик не проходит к дочерним элементам.

**Фикс — НЕ регистрировать `gjs-accordion-body` как кастомный тип:**

```javascript
// ❌ НЕ ДЕЛАТЬ — блокирует выделение содержимого
dc.addType('gjs-accordion-body', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('accordion-body')) {
      return { type: 'gjs-accordion-body' };
    }
  },
  model: { ... }
});

// ✅ ПРАВИЛЬНО — в defaults gjs-accordion-section используем обычный div
defaults: {
  components: [
    { type: 'gjs-accordion-header' },
    { tagName: 'div', classes: ['accordion-body'], components: '<p>Текст содержимого</p>' }
  ]
}
```

В панели слоёв тело будет отображаться как `div` (не как «Содержимое»), но это приемлемая плата за возможность редактировать содержимое. Заголовок остаётся кастомным типом — его редактирование через двойной клик работает.

## Блок для перетаскивания

```javascript
blockManager: {
  blocks: [
    {id:'accordion', label:'Аккордеон', content:{type:'gjs-accordion'}, category:'Сетка'}
  ]
}
```

Передавать `content:{type:'gjs-accordion'}`, а не HTML-строку.

## canvasCss — стили внутри редактора

CSS для компонентов внутри iframe редактора:

```javascript
editor = grapesjs.init({
  canvasCss: '.accordion-body{height:auto!important}.accordion{border-radius:12px;overflow:hidden}'
    + '.accordion-item{background:var(--surface);border:1px solid var(--border);border-top:none}'
    + '.accordion-item:first-child{border-top:1px solid var(--border);border-radius:12px 12px 0 0}'
    + '.accordion-item:last-child{border-radius:0 0 12px 12px}'
    + '.accordion-header{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;font-weight:500;font-size:15px;cursor:pointer}'
    + '.accordion-header:hover{background:var(--surface2)}'
    + '.accordion-arrow{color:var(--text3)}'
    + '.accordion-body{padding:0 16px 14px}',  // ← padding прямо на body, а не на дочерний div
  // ...
});
```

### Правила отступов в теле

- **Для редактора:** `.accordion-body{padding:0 16px 14px}` — padding на сам body
- **Для живого сайта** (site.css): то же правило — `.accordion-body{padding:0 16px 14px}`
- Не использовать `.accordion-body>div{padding:...}` — не сработает для блоков без div-обёртки

## Кнопка «➕ Добавить пункт» в верхней панели

Когда Traits Manager не отображается (v0.23.2), простая кнопка в шапке редактора:

```html
<button class="btn btn-accordion" onclick="addAccordionSection()" style="background:#10B981;color:#fff">➕ Пункт</button>
```

```javascript
function addAccordionSection() {
  if (!editor) { t('Редактор не загружен', 'error'); return; }
  var sel = editor.getSelected();
  if (sel && sel.get('type') === 'gjs-accordion') {
    sel.append({ type: 'gjs-accordion-section' });
    t('✅ Пункт добавлен');
  } else if (sel && sel.get('type') === 'gjs-accordion-section') {
    var parent = sel.parent();
    if (parent) { parent.append({ type: 'gjs-accordion-section' }); t('✅ Пункт добавлен'); }
  } else {
    t('Сначала выделите аккордеон', 'error');
  }
}
```

## Traits — ограничения v0.23.2

- `type: 'button'` в traits **НЕ РАБОТАЕТ** в v0.23.2 (появился в v30+)
- Кастомный trait `trm.addType('button-action', ...)` работает, но панель Traits может не отображаться, если не включен `showTraits: true`
- Если Traits Manager всё равно не показывается — **не бороться**, использовать inline editing (двойной клик) + кнопки в верхней панели

## Диагностика в браузере

Проверить, правильно ли распознались компоненты:

```javascript
function walk(comp, depth, result) {
  if (!comp) return;
  result.push({type: comp.get('type'), name: comp.get('name'), tag: comp.get('tagName'), depth: depth, cls: (comp.getEl()||{}).className});
  if (comp.components) comp.components().forEach(function(ch){ walk(ch, depth+1, result); });
}
var result = [];
editor.getComponents().forEach(function(c) { walk(c, 0, result); });
console.table(result);
```

Проверить traits:

```javascript
editor.getSelected() ? editor.getSelected().get('traits') : 'nothing selected'
```

Проверить canvasCss:

```javascript
editor.getConfig().canvasCss
```
