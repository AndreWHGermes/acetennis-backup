# GrapesJS Accordion Component (v0.23.2)

## Overview

Hierarchical accordion component for GrapesJS open-source (v0.23.2). Three key techniques:

1. **Custom trait type `button-action`** — a button in the Properties panel (traits) that runs a command when clicked
2. **Component hierarchy** — wrapper (`.accordion`) → section (`.accordion-item`) → header (`.accordion-header`) + body (`.accordion-body`)
3. **Trait-to-content synchronization** — `init()` + `change:*` events to sync trait values with component content

## Custom trait: `button-action`

In GrapesJS v0.23.2, `type: 'button'` in traits **does not work** — it was added in v30+. Use a custom trait type instead:

```javascript
var trm = ed.Traits;

trm.addType('button-action', {
  createInput: function() {
    var btn = document.createElement('button');
    btn.className = 'gjs-btn-prim gjs-field-btn';
    btn.style.cssText = 'background:#7C3AED;color:#fff;border:none;border-radius:6px;padding:8px 16px;cursor:pointer;font-size:13px;font-weight:500;width:100%;margin-top:4px';
    return btn;
  },
  onRender: function() {
    var self = this;
    var el = self.inputEl;
    if (!el) return;
    el.textContent = self.trait.get('label') || 'Button';
    el.onclick = function(e) {
      e.stopPropagation();
      var target = self.target || ed.getSelected();
      var cmd = self.trait.get('command');
      if (target && cmd) ed.runCommand(cmd, { target: target });
    };
  }
});
```

Then use in component defaults:
```javascript
traits: [
  { type: 'button-action', label: '➕ Добавить пункт', command: 'add-accordion-section' }
]
```

## Component tree

```
gjs-accordion (обёртка .accordion)
  └─ gjs-accordion-section (.accordion-item)
       ├─ div.accordion-header (onclick toggleAccordion)
       │    ├─ textnode (заголовок)
       │    └─ span.accordion-arrow → i data-lucide="chevron-down"
       └─ div.accordion-body (droppable — перетаскиваются любые блоки)
```

## Implementation

### 1. Section component (gjs-accordion-section)

```javascript
dc.addType('gjs-accordion-section', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('accordion-item')) {
      return { type: 'gjs-accordion-section' };
    }
  },
  model: {
    defaults: {
      name: 'Пункт',
      draggable: true,
      droppable: true,
      traits: [
        { type: 'text', label: 'Заголовок', name: 'acc-title', changeProp: 1 }
      ],
      components: [
        {
          tagName: 'div',
          classes: ['accordion-header'],
          attributes: { onclick: 'toggleAccordion(this)' },
          components: [
            { type: 'textnode', content: 'Заголовок' },
            { tagName: 'span', classes: ['accordion-arrow'],
              components: '<i data-lucide="chevron-down"></i>' }
          ]
        },
        {
          tagName: 'div',
          classes: ['accordion-body'],
          components: '<p>Текст пункта</p>'
        }
      ]
    },
    init: function() {
      var self = this;
      self.on('change:acc-title', function() {
        var h = self.components().at(0);
        if (h) {
          var t = h.components().at(0);
          if (t && typeof t.set === 'function') t.set('content', self.get('acc-title'));
        }
      });
    }
  }
});
```

### 2. Wrapper component (gjs-accordion)

```javascript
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
      traits: [
        { type: 'button-action', label: '➕ Добавить пункт', command: 'add-accordion-section' }
      ],
      components: [
        { type: 'gjs-accordion-section' },
        { type: 'gjs-accordion-section' }
      ]
    }
  }
});
```

### 3. Command

```javascript
editor.Commands.add('add-accordion-section', {
  run: function(editor, sender, opts) {
    var target = opts && opts.target ? opts.target : editor.getSelected();
    if (target) target.append({ type: 'gjs-accordion-section' });
  }
});
```

### 4. Block

```javascript
{id:'accordion', label:'Аккордеон', content: {type: 'gjs-accordion'}, category:'Сетка'}
```

## Canvas CSS for editing

In editor config, style the accordion to look like the real site:

```javascript
canvasCss: '.accordion-body{height:auto!important}'
  + '.accordion{border-radius:12px;overflow:hidden}'
  + '.accordion-item{background:var(--surface);border:1px solid var(--border);border-top:none}'
  + '.accordion-item:first-child{border-top:1px solid var(--border);border-radius:12px 12px 0 0}'
  + '.accordion-item:last-child{border-radius:0 0 12px 12px}'
  + '.accordion-header{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;font-weight:500;font-size:15px;cursor:pointer}'
  + '.accordion-header:hover{background:var(--surface2)}'
  + '.accordion-arrow{color:var(--text3)}'
  + '.accordion-body{padding:0 16px 14px}',
```

**Важно:** padding на `.accordion-body`, не на `> div`. Новые пункты содержат `<p>Текст</p>` напрямую, без div-обёртки.

## Sync traits with content

The `change:acc-title` event in `init()` updates the header's text node when the trait value changes. Vice versa: editing the header text via double-click updates the trait when the component is re-selected (GrapesJS handles this automatically via `changeProp: 1`).

## Admin CSS (always open)

In admin.php/HTML, add:

```css
.accordion-body{height:auto!important}
.accordion-header{pointer-events:none}  /* prevent collapse clicks */
.accordion-item{border:1px solid var(--border2);border-radius:6px;margin:4px 0}
```

This keeps all accordion content visible and prevents accidental collapse in the admin panel.

## Frontend CSS (output site)

### 🚨 CSS для аккордеона на живом сайте — НЕ в site.css, а в templates/head.html

**Симптом:** Отступы `.accordion-body` и стили аккордеона добавлены в `output/site.css`, но на пользовательском сайте (через `index.php`) они не применяются. `output/site.css` сгенерирован build.php, но CSS изменений там нет.

**Причина:** build.php собирает итоговый `output/index.html` из `templates/head.html`. CSS внутри `head.html` используется как шаблон, в который вставляются placeholder'ы. Если изменения CSS внесены в `site.css` (который грузится через `<link>` в head.html), они применяются. Если же CSS надо встроить прямо в шаблон — его нужно менять в `templates/head.html`, а не в `site.css`.

**Фикс — CSS аккордеона должен быть в `templates/head.html`:**

```css
/* В templates/head.html — встроить в <style> или добавить через <link> */
/* Стили аккордеона для сайта */
.accordion{border-radius:12px;overflow:hidden;border:1px solid var(--border)}
.accordion-item{border-bottom:1px solid var(--border)}
.accordion-item:last-child{border-bottom:none}
.accordion-header{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;font-weight:500;font-size:15px;cursor:pointer;user-select:none;-webkit-tap-highlight-color:transparent;transition:background 0.2s}
.accordion-header:hover{background:var(--surface2)}
.accordion-arrow{color:var(--text3);transition:transform 0.3s cubic-bezier(0.4,0,0.2,1)}
.accordion-body{max-height:0;overflow:hidden;transition:max-height 0.35s cubic-bezier(0.4,0,0.2,1);padding:0 16px}
.accordion-body.open{max-height:2000px;padding:0 16px 14px}
```

**Правило:** Если CSS влияет на отображение сгенерированного сайта — вносить изменения в `templates/head.html`, затем пересобрать через `curl build.php`. `site.css` — только для стилей, которые уже были в head.html через `<link>`.

**Проверка:** После правки `templates/head.html`:
```bash
curl -s http://HOST:PORT/start/api/build.php
# Проверить, что CSS попал в output:
grep 'accordion-body' /var/www/html/start/output/index.html
```

### Single-open accordion (один открытый пункт)

JS-функция `toggleAccordion` в build.php (встроена в output/index.html):

```js
window.toggleAccordion = function(e) {
  var t = e.nextElementSibling;  // accordion-body
  if (!t) return;
  var a = e.querySelector('.accordion-arrow');
  
  if (t.classList.contains('open')) {
    // Закрыть этот пункт
    t.classList.remove('open');
    t.style.height = '0';
    if (a) a.style.transform = 'rotate(0deg)';
  } else {
    // Закрыть все остальные пункты (single-open)
    var p = e.closest('.accordion');
    if (p) {
      p.querySelectorAll('.accordion-body.open').forEach(function(o) {
        o.classList.remove('open');
        o.style.height = '0';
        var ar = o.previousElementSibling;
        if (ar) {
          var aa = ar.querySelector('.accordion-arrow');
          if (aa) aa.style.transform = 'rotate(0deg)';
        }
      });
    }
    // Открыть этот пункт
    t.classList.add('open');
    t.style.height = t.scrollHeight + 'px';
    if (a) a.style.transform = 'rotate(180deg)';
  }
};
```

**Ключевые моменты:**
- **`scrollHeight`** — устанавливается динамически, чтобы высота совпадала с содержимым
- **`.accordion.open`** — CSS-класс для открытого состояния; `height` устанавливается через JS (не CSS), чтобы анимация работала с динамическим содержимым
- **Закрытие остальных** — `p.querySelectorAll('.accordion-body.open')` — закрывает все открытые пункты ДО открытия нового, реализуя single-open

### Padding: закрытое vs открытое состояние

```css
/* Закрыт — содержимое скрыто, padding только по бокам */
.accordion-body {
  max-height: 0;
  overflow: hidden;
  padding: 0 16px;           /* ← только по бокам, сверху/снизу 0 */
}

/* Открыт — padding сверху 0, снизу 14px */
.accordion-body.open {
  max-height: 2000px;
  padding: 0 16px 14px;      /* ← сверху 0, снизу 14px */
}
```

**Почему сверху 0:** заголовок уже имеет свой padding-bottom. Если у тела будет padding-top, между заголовком и содержимым образуется двойной отступ (padding-bottom заголовка + padding-top тела), что выглядит как излишнее пространство.

## Pitfalls

1. **`type: 'button'` trait not working** — not supported in v0.23.2. Use custom trait via `trm.addType` instead.
2. **`model.defaults` works in v0.23.2** for `traits`, `components`, `name`, `draggable`, `droppable`. Only fails in some Backbone versions. If it fails, move to `init()`.
3. **`attributes: { onclick: ... }` preserves inline handlers** in GrapesJS. The `onclick` attribute survives `getHtml()`/`setComponents()` in v0.23.2 (unlike other JS event approaches).
5. **Always register types BEFORE loading content** (`editor.setComponents`). Otherwise `isComponent` won't fire for existing elements.
6. **Blocks using `content: {type: '...'}`** — use object syntax (not HTML string) for component-type references. GrapesJS creates the component directly.

## 🚨 gjs-accordion-body custom type blocks content editing

**Симптом:** Клик по содержимому аккордеона (таблице, ячейке) выделяет тело целиком, а не дочерний элемент. Двойной клик не открывает редактирование. Пунктирная рамка вокруг тела.

**Причина:** Кастомный тип `gjs-accordion-body` с `isComponent` перехватывает все клики. Даже `selectable: false` не помогает — GrapesJS всё равно считает этот элемент «особым» и не пропускает клики к дочерним элементам.

**Фикс — убрать кастомный тип для `.accordion-body`:**

В `gjs-accordion-section` defaults используйте обычный div вместо кастомного типа:

```javascript
// В gjs-accordion-section defaults (ПРАВИЛЬНО):
components: [
  { type: 'gjs-accordion-header' },
  { tagName: 'div', classes: ['accordion-body'], components: '<p>Текст содержимого</p>' }
]
```

Полностью удалить `dc.addType('gjs-accordion-body', ...)` из `registerComponentTypes()`. Старые секции с `.accordion-body` всё равно загружаются как обычные div, и контент внутри них доступен для редактирования.
