# GrapesJS Accordion Plugins — Research Results

## Source: GitHub API search (2026-07-02)
Query: `grapesjs accordion` sorted by stars

## Findings

### 1. grapesjs-accordion (⭐16)
- GitHub: https://github.com/Anubhavjain786/grapesjs-accordion
- NPM: https://www.npmjs.com/package/grapesjs-accordion
- CDN: https://unpkg.com/grapesjs-accordion
- Plugin name: `grapesjs-accordion`
- Requires GrapesJS v0.13.8+

### 2. grapesjs-accordion-builder (⭐0)
- GitHub: https://github.com/Buddyx07/grapesjs-accordion-builder
- Focus on dynamic section management via traits

### 3. GrapesJS Studio SDK Accordion (ПЛАТНЫЙ)
- Документация: https://app.grapesjs.com/docs-sdk/plugins/components/accordion
- Пакет: `@grapesjs/studio-sdk-plugins` / `accordionComponent.init()`
- Требует licenseKey

## Итоговое решение: кастомный компонент (реализовано 2026-07-02)

**Почему не плагины:** оба бесплатных плагина используют свои CSS-классы (`.accordionBtn`, `.panel`), несовместимые с существующей вёрсткой (`.accordion-item`, `.accordion-header`, `.accordion-body`).

### Архитектура (v2 — иерархическая, с кастомными isComponent для header/body)

```
gjs-accordion (.accordion)
  └─ gjs-accordion-section (.accordion-item)
       ├─ gjs-accordion-header (.accordion-header) ← double-click editable via textnode
       │    ├─ text/span (старые секции) или textnode (новые секции)
       │    │    └─ textnode с заголовком
       │    └─ span.accordion-arrow > i data-lucide="chevron-down"
       └─ gjs-accordion-body (.accordion-body) ← droppable (любые блоки)
            └─ (контент: таблицы, текст, карточки — что угодно)
```

**Ключевое изменение v2:** `.accordion-header` и `.accordion-body` — это кастомные типы компонентов (`gjs-accordion-header`, `gjs-accordion-body`), а не обычные div. Это нужно для `isComponent` — при загрузке старого HTML GrapesJS распознаёт их по классам и создаёт правильную иерархию компонентов, а не плоские div'ы.

### Структура HTML (при экспорте)

```html
<div class="accordion">
  <div class="accordion-item">
    <div class="accordion-header" onclick="toggleAccordion(this)">
      Заголовок
      <span class="accordion-arrow"><i data-lucide="chevron-down"></i></span>
    </div>
    <div class="accordion-body">
      <p>Содержимое</p>
    </div>
  </div>
</div>
```

### Где живёт код

Всё в `editor.html`:

1. **registerComponentTypes(editor)** — добавляет типы:
   - `gjs-accordion` — обёртка
   - `gjs-accordion-section` — пункт (содержит кастомные header + body)
   - `gjs-accordion-header` — заголовок (isComponent по `.accordion-header`)
   - `gjs-accordion-body` — тело (isComponent по `.accordion-body`, droppable)
2. **Кастомный trait `button-action`** — кнопка в панели свойств (см. ниже)
3. **editor.Commands.add('add-accordion-section', ...)** — команда для кнопки
4. **blockManager blocks** — блок `{type:'gjs-accordion'}` в категории `Сетка`
5. **canvasCss** — `.accordion-body{height:auto!important}`
6. **Кнопка "➕ Пункт" в шапке редактора** — когда Traits Manager не виден

### Ключевые детали

#### Кастомный trait `button-action` (из grapesjs-accordion-builder)

```javascript
// В registerComponentTypes():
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

Затем в traits gjs-accordion:
```javascript
traits: [
  { type: 'button-action', label: '➕ Добавить пункт', command: 'add-accordion-section' }
]
```

**⚠️ Ограничение:** Кнопка появляется в панели Traits (вкладка справа), но Traits Manager может быть скрыт/незаметен для пользователя. В этом случае — кнопка в шапке редактора (см. ниже).

#### Кнопка "➕ Пункт" в шапке редактора (когда traits не видны)

Фёдор не видит/не хочет искать скрытые панели. Решение — добавить кнопку прямо в интерфейс:

**HTML (в .header-right):**
```html
<button class="btn btn-accordion" onclick="addAccordionSection()" style="background:#10B981;color:#fff">➕ Пункт</button>
```

**CSS:**
```css
.btn-accordion{background:#10B981;color:#fff}
.btn-accordion:hover{background:#059669;transform:translateY(-1px);box-shadow:0 0 12px rgba(16,185,129,0.3)}
```

**JS:**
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

Кнопка всегда видна в верхней панели, но реагирует только когда выделен аккордеон или его пункт. Если ничего не выделено — показывает тост-предупреждение.

**Пользовательское предпочтение (Фёдор):** Traits Manager (вкладка Traits) не используется. Кнопки должны быть ВИДИМЫМИ и КОНТЕКСТНЫМИ — появляться в верхней панели редактора или прямо в canvas, а не в скрытых панелях свойств.

#### gjs-accordion — обёртка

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

#### gjs-accordion-section — пункт (содержит заголовок + тело)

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
        { type: 'gjs-accordion-header' },  // ← кастомный тип, не div
        { type: 'gjs-accordion-body' }     // ← кастомный тип, не div
      ]
    },
    init: function() {
      var self = this;
      // Иерархический поиск textnode для синхронизации traits → заголовок
      self.on('change:acc-title', function() {
        var header = self.components().filter(function(c) {
          return c.get('type') === 'gjs-accordion-header' ||
                 (c.getEl && c.getEl().classList && c.getEl().classList.contains('accordion-header'));
        })[0];
        if (header) {
          var first = header.components().at(0);
          if (first) {
            if (first.get('type') === 'textnode') {
              first.set('content', self.get('acc-title'));
            } else if (first.components) {
              var tn = first.components().at(0);
              if (tn && typeof tn.set === 'function') tn.set('content', self.get('acc-title'));
            }
          }
        }
      });
    }
  }
});
```

#### Типы для accordion-header и accordion-body (ОБЯЗАТЕЛЬНЫ для isComponent)

Header и body ДОЛЖНЫ быть кастомными типами для корректного распознавания из старого HTML. Без них при загрузке существующих аккордеонов GrapesJS создаёт плоские div'ы, а не правильную иерархию, и traits заголовка не работают.

```javascript
// Заголовок аккордеона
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

// Тело аккордеона
dc.addType('gjs-accordion-body', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('accordion-body')) {
      return { type: 'gjs-accordion-body' };
    }
  },
  model: {
    defaults: {
      name: 'Содержимое',
      draggable: true,
      droppable: true,
      components: '<p>Текст содержимого</p>'
    }
  }
});
```

#### init() синхронизация заголовка (для старых и новых секций)

У `gjs-accordion-section` init() должен иерархически искать textnode для синхронизации traits → заголовок:

```javascript
init: function() {
  var self = this;
  self.on('change:acc-title', function() {
    // Найти header-компонент (может быть кастомный тип или обычный div)
    var header = self.components().filter(function(c) {
      return c.get('type') === 'gjs-accordion-header' || 
             (c.getEl && c.getEl().classList.contains('accordion-header'));
    })[0];
    if (header) {
      var first = header.components().at(0);
      if (first) {
        if (first.get('type') === 'textnode') {
          first.set('content', self.get('acc-title'));
        } else if (first.get('type') === 'text' && first.components) {
          // Старые секции: заголовок обёрнут в span (text-компонент)
          var tn = first.components().at(0);
          if (tn && typeof tn.set === 'function') tn.set('content', self.get('acc-title'));
        }
      }
    }
  });
}
```

Такой подход работает и для старых секций (header → span → textnode), и для новых (header → textnode напрямую).

#### Команда

```javascript
editor.Commands.add('add-accordion-section', {
  run: function(editor, sender, opts) {
    var target = opts && opts.target ? opts.target : editor.getSelected();
    if (target) target.append({ type: 'gjs-accordion-section' });
  }
});
```

#### Блоки

В `blockManager.blocks`:
```javascript
{id:'accordion', label:'Аккордеон', content: { type: 'gjs-accordion' }, category: 'Сетка'}
// Под-блоки НЕ нужны — пользователь добавляет пункты через кнопку "➕ Пункт"
```

#### Canvas CSS

```javascript
editor = grapesjs.init({
  ...
  canvasCss: '.accordion-body{height:auto!important}',
  ...
});
```

#### Старые секции с аккордеонами

При загрузке в редактор, GrapesJS распознаёт `.accordion` → `gjs-accordion`, `.accordion-item` → `gjs-accordion-section`, `.accordion-header` → `gjs-accordion-header`, `.accordion-body` → `gjs-accordion-body` через `isComponent`. Traits заголовка работают для старых секций через иерархический поиск textnode в init() (header → text/span → textnode). Иерархия корректно отображается в панели слоёв.

### Поток пользователя

1. Открыть редактор → выбрать секцию
2. Перетащить блок «Аккордеон» в canvas (категория «Сетка»)
3. По умолчанию — 2 пункта
4. Выделить обёртку → нажать зелёную кнопку «➕ Пункт» в шапке (или кнопку в Traits, если панель видна)
5. Выделить пункт → в Traits справа поле «Заголовок» — редактировать
6. Двойной клик по заголовку — редактирование прямо в canvas
7. В тело аккордеона перетаскивать любые блоки (текст, таблицы, карточки)

### ⚠️ Известные проблемы и их решения

| Проблема | Причина | Решение |
|----------|---------|---------|
| `type:'button'` в traits не работает | V0.23.2 не поддерживает | Кастомный trait `button-action` или кнопка в шапке |
| Traits Manager не виден | Настройки редактора | Добавить кнопку в шапку редактора |
| Кнопка не добавляет секцию | Команда передаёт opts | Убедиться, что run принимает `opts` |
| Заголовок не обновляется из traits | Нет синхронизации | `self.on('change:acc-title', fn)` в init() |

### Эволюция реализации

| Этап | Подход | Статус |
|------|--------|--------|
| 1 | Статический HTML аккордеона | Работает, но нередактируемый |
| 2 | `gjs-accordion` + `gjs-accordion-item` с button trait | ❌ button trait не работает в v0.23.2 |
| 3 | Panels.addButton('views') | ✅ Работает, но кнопка в скрытой панели |
| 4 | Кастомный trait `button-action` + кнопка в шапке | ✅ Базовое решение |
| 5 (current) | V2: header+body как кастомные типы для isComponent + сложный init для синхронизации заголовка | ✅ Работает со старыми данными, traits + dblclick редактирование |

### 🚨 Traits Manager в v0.23.2 может не отображаться даже с `showTraits: true`

**Симптом:** После добавления `showTraits: true` в конфиг grapesjs.init(), Traits Manager (вкладка справа) не появляется. В DOM нет элементов с классами `.gjs-traits-c`, `.gjs-trt-trait` или похожими. Поле «Заголовок» и кнопка «button-action» не видны пользователю.

**Причина:** Open-source GrapesJS v0.23.2 не гарантирует отображение Traits Manager. Он может быть:
- Не включён в сборку
- Скрыт из-за отсутствия правильного контейнера
- Доступен только как часть Studio SDK (платной)

**Фикс — кнопка в шапке редактора и inline-редактирование:**

```javascript
// НЕ ПОЛАГАЙСЯ на Traits Manager
// Вместо этого:
// 1. Добавь кнопку в .header-right редактора (видна всегда)
// 2. Используй двойной клик (inline editing) для редактирования заголовка и контента
// 3. Не добавляй traits к компонентам — они всё равно не отобразятся
```

**Диагностика:**
```javascript
// Проверить, есть ли Traits Manager в DOM
document.querySelector('.gjs-traits-c, .gjs-trt-trait, [class*=trait]')
// → null если Traits Manager не отображается

// Проверить конфиг
editor.getConfig().showTraits  // → true/false
```

### 🚨 `gjs-accordion-body` как кастомный тип блокирует выделение содержимого

**Симптом:** Клик по содержимому аккордеона (таблице, тексту) выделяет тело целиком, а не дочерний элемент. Двойной клик не открывает редактирование. Пунктирная рамка вокруг всего тела.

**Причина:** Кастомный тип `gjs-accordion-body` с `isComponent` перехватывает все клики. GrapesJS считает этот элемент «особым» и не пропускает клики к содержимому.

**Фикс — удалить `dc.addType('gjs-accordion-body', ...)`:**

```javascript
// В defaults gjs-accordion-section используйте обычный div:
components: [
  { type: 'gjs-accordion-header' },
  { tagName: 'div', classes: ['accordion-body'], components: '<p>Текст содержимого</p>' }
  // ^^^ не кастомный тип
]
```

Это не ломает загрузку старых секций — `.accordion-body` остаётся обычным div, и GrapesJS не перехватывает клики к содержимому.

### 🚨 `pointer-events: none` на `.accordion-header` ломает выделение в редакторе

**Симптом:** Добавление `pointer-events:none` в canvasCss для `.accordion-header` (чтобы предотвратить схлопывание аккордеона при клике) делает заголовок НЕВЫДЕЛЯЕМЫМ в редакторе. Пользователь не может кликнуть по заголовку — GrapesJS не перехватывает событие.

**Причина:** Хотя GrapesJS использует свой механизм выделения (не нативные DOM-клики), `pointer-events: none` на элементе мешает редактору определить, на какой элемент кликнул пользователь.

**Фикс — НЕ использовать pointer-events:none:**
```css
/* ❌ НЕ ДЕЛАТЬ — ломает выделение */
.accordion-header { pointer-events: none; }

/* ✅ ПРАВИЛЬНО — только раскрыть тело */
.accordion-body { height: auto !important; }
```

Оставь `pointer-events` в покое. Клик по заголовку может схлопнуть содержимое через `toggleAccordion()`, но canvasCss `.accordion-body{height:auto!important}` должен предотвратить визуальное схлопывание (даже если JS меняет стиль, CSS переопределит).

**Предпочтение пользователя (Фёдор):** Заголовок и содержимое должны редактироваться двойным кликом. Никаких скрытых панелей, никаких pointer-events хаков.

### Ограничения

- Только заголовок редактируется через trait (если Traits Manager виден). Тело — перетаскиванием блоков
- Нет кнопки удаления пункта (можно Delete клавишей или через контекстное меню)
- Для старых секций traits заголовка работают через иерархический поиск textnode в init(), но могут быть медленнее

### Упрощённая архитектура (без traits, 2026-07-02)

Фёдор не видит/не хочет использовать Traits Manager. **Итоговое решение — минимальная версия без traits и без кастомного типа для body:**

**ВАЖНО:** `gjs-accordion-body` НЕЛЬЗЯ регистрировать как кастомный тип — он блокирует клики по содержимому. Используйте обычный `{ tagName: 'div', classes: ['accordion-body'], ... }`.

```javascript
// Упрощённый аккордеон — только isComponent + defaults без traits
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
      components: [
        { type: 'gjs-accordion-header' },
        { tagName: 'div', classes: ['accordion-body'], components: '<p>Текст содержимого</p>' }
        // ^^^ обычный div — кастомный тип body блокирует выделение содержимого!
      ]
    }
  }
});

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
        { tagName: 'span', classes: ['accordion-arrow'],
          components: '<i data-lucide="chevron-down"></i>' }
      ]
    }
  }
});

dc.addType('gjs-accordion-body', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('accordion-body')) {
      return { type: 'gjs-accordion-body' };
    }
  },
  model: {
    defaults: {
      name: 'Содержимое',
      draggable: true,
      droppable: true,
      components: '<p>Текст содержимого</p>'
    }
  }
});
```

**Плюсы:**
- Проще (нет traits, нет init с change:acc-title)
- Всё редактируется двойным кликом (textnode в заголовке, любой текст в теле)
- Меньше кода, меньше потенциальных багов
- Кнопка «➕ Пункт» в шапке редактора (зелёная, видна всегда)

**Минусы:**
- Только двойной клик для редактирования заголовка (без поля в панели свойств)
- Нет визуальной обратной связи «заголовок редактируется»

**Как добавить пункт:**
Кнопка в шапке редактора + функция addAccordionSection() (см. выше). Traits Manager не используется.
