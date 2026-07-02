# GrapesJS Tooltip Component — полная реализация

## Проблема

На сайте есть тултипы (подсказки со знаком `?`):
```html
<span class="tip" data-tippy-content="Текст подсказки">?</span>
```

GrapesJS видит это как обычный `<span>` с текстом "?". Пользователь не может:
- Увидеть тултипы в редакторе (непонятно, что это)
- Отредактировать текст подсказки
- Добавить новый тултип

## Решение: кастомный GrapesJS компонент

### 1. Автоопределение существующих тултипов

При загрузке секции в редактор, все `.tip` элементы и `span[data-tippy-content]` автоматически распознаются как кастомный компонент:

```js
editor.DomComponents.addType('tip-component', {
  isComponent: function(el) {
    if (el && el.classList && el.classList.contains('tip')) {
      return {type: 'tip-component'};
    }
    if (el && el.tagName === 'SPAN' && el.getAttribute && el.getAttribute('data-tippy-content')) {
      return {type: 'tip-component'};
    }
    return false;
  },
  model: {
    defaults: {
      name: 'Подсказка',
      draggable: true,
      traits: [
        {
          type: 'text',
          name: 'data-tippy-content',
          label: 'Текст подсказки',
          placeholder: 'Введите текст подсказки...',
        }
      ],
    }
  },
  view: {
    events: {
      dblclick: function() {
        // Двойной клик открывает Traits панель
        try { editor.runCommand('core:component-trait'); } catch(e) {}
      }
    }
  }
});
```

### 2. Блок для палитры

```js
editor = grapesjs.init({
  // ... другие настройки ...
  blockManager: {
    blocks: [
      // ... другие блоки ...
      {id: 'tip-block', label: '❓ Подсказка',
       content: '<span class="tip" style="display:inline-block;background:#4d6589;color:#fff;border-radius:50%;width:22px;height:22px;text-align:center;line-height:22px;font-size:13px;font-weight:600;cursor:help" data-tippy-content="Текст подсказки">?</span>',
       category: 'Секции'},
    ]
  },
});
```

### 3. Автооткрытие Traits при выборе

```js
editor.on('component:selected', function(component) {
  if (component && component.get('type') === 'tip-component') {
    setTimeout(function() {
      try { editor.runCommand('core:component-trait'); } catch(e) {}
    }, 100);
  }
});
```

### 4. Полный пример editor.html (интеграция)

```html
<script src="https://unpkg.com/grapesjs"></script>
<script>
let editor;

async function loadSection(id) {
  if (editor) { editor.destroy(); editor = null; }
  
  const html = await fetchSectionHtml(id);
  
  editor = grapesjs.init({
    container: '#gjs',
    height: 'calc(100vh - 48px)',
    storageManager: false,
    fromElement: false,
    canvas: {
      styles: ['/output/site.css']  // ← site.css для отображения стилей сайта
    },
    blockManager: {
      blocks: [
        // ... стандартные блоки ...
        {id: 'tip-block', label: '❓ Подсказка',
         content: '<span class="tip" style="display:inline-block;background:#4d6589;color:#fff;border-radius:50%;width:22px;height:22px;text-align:center;line-height:22px;font-size:13px;font-weight:600;cursor:help" data-tippy-content="Текст подсказки">?</span>',
         category: 'Секции'},
      ]
    },
    // ...
  });

  // ⚠️ ВАЖНО: регистрировать кастомные типы ДО загрузки контента
  editor.DomComponents.addType('tip-component', {
    isComponent: function(el) {
      if (el && el.classList && el.classList.contains('tip')) return {type: 'tip-component'};
      if (el && el.tagName === 'SPAN' && el.getAttribute && el.getAttribute('data-tippy-content')) return {type: 'tip-component'};
      return false;
    },
    model: {
      defaults: {
        name: 'Подсказка',
        draggable: true,
        traits: [{ type: 'text', name: 'data-tippy-content', label: 'Текст подсказки', placeholder: 'Введите текст подсказки...' }]
      }
    }
  });

  // Авто-открытие Traits панели при выборе тултипа
  editor.on('component:selected', function(c) {
    if (c && c.get('type') === 'tip-component') {
      setTimeout(() => { try { editor.runCommand('core:component-trait'); } catch(e) {} }, 100);
    }
  });

  // Загружаем контент — существующие тултипы будут распознаны isComponent
  editor.setComponents('<div class="section-block" style="padding:20px">' + html + '</div>');
}
</script>
```

## Как это работает

1. **Пользователь открывает секцию** → `editor.setComponents()` загружает HTML
2. **GrapesJS обходит DOM** — для каждого элемента вызывает `isComponent` всех зарегистрированных типов
3. **Для `.tip` элементов** → `isComponent` возвращает `{type: 'tip-component'}` → GrapesJS создаёт экземпляр кастомного компонента
4. **Пользователь кликает на `?`** → в правой панели появляется поле "Текст подсказки"
5. **Пользователь редактирует текст** → GrapesJS обновляет `data-tippy-content` в HTML
6. **При сохранении** → `editor.getHtml()` возвращает `<span class="tip" data-tippy-content="Новый текст">?</span>`

## Pitfalls

### 🚨 Traits работают только для атрибутов HTML, не для свойств JS

`traits: [{name: 'data-tippy-content'}]` меняет HTML-атрибут. Это правильно для tippy.js, который читает `data-tippy-content`. Не пытайтесь использовать traits для JS-свойств.

### 🚨 Traits не поддерживают многострочный текст

Атрибут `data-tippy-content` — однострочный в HTML. Для длинных подсказок используйте `\n` или короткие формулировки.

### 🚨 Traits панель может не открыться автоматически

Если у пользователя нет правой боковой панели (Traits/Properties не включена), команда `core:component-trait` не сработает. Убедитесь, что Traits Manager включён в конфиге:

```js
editor = grapesjs.init({
  // ... 
  // По умолчанию Traits Manager включён, 
  // но если отключили — добавьте:
  // showOffsets: 1,
  // traitManager: { ... }
});
```

### 🚨 После сохранения и загрузки — тултипы корректно отображаются

При повторной загрузке той же секции, сохранённый HTML уже содержит правильный `data-tippy-content`. `isComponent` снова распознает элементы и подставит текст в Traits.

### 🚨 Не забывайте обновлять блок меню

Если site.css меняется — перегенерируйте страницу сборки, чтобы стили в iframe редактора соответствовали актуальному дизайну.
