# Миграция Group → gbm-template/card

## Когда нужно

На странице есть карточки как `core/group` с `className: 'card'`, а нужны как кастомный блок `gbm-template/card`.

## Структура карточки до/после

### Было (Group card):
```
<!-- wp:group {"className":"card","style":{"layout":{"columnSpan":X,"rowSpan":Y}}} -->
<div class="wp-block-group card"><!-- wp:heading -->
<h2>...</h2>
<!-- /wp:heading -->
...
<!-- /wp:paragraph --></div>
<!-- /wp:group -->
```

### Стало (BM Card):
```
<!-- wp:gbm-template/card {"style":{"layout":{"columnSpan":X,"rowSpan":Y}}} -->
<!-- wp:heading -->
<h2>...</h2>
<!-- /wp:heading -->
...
<!-- /wp:paragraph -->
<!-- /wp:gbm-template/card -->
```

**Изменения:** `className:"card",` удалён из JSON, `<div class="wp-block-group card">` и `</div>` удалены, `wp:group` → `gbm-template/card`.

### Важно: имя блока
Блок зарегистрирован в block.json как `bm/card`, но в сериализованном контенте используется `gbm-template/card`. Оба имени работают — WordPress маппит старое имя на новое. При миграции используем `gbm-template/card`.

## ⚠️ Важное ограничение: textarea + input НЕ ТРИГГЕРИТ GUTENBERG

**textarea.value + dispatchEvent(new Event('input')) не регистрирует изменения в редакторе.** Save остаётся disabled, Undo disabled, визуальный редактор показывает старые блоки.

### ❌ НЕ РАБОТАЕТ:
```js
const ta = document.querySelectorAll('textarea')[1];
ta.value = transformed;
ta.dispatchEvent(new Event('input', { bubbles: true }));
// → Save disabled, изменения не видны
```

### ✅ РАБОТАЕТ — через wp.data:
```js
// 1. Получить текущие блоки как сериализованный HTML
const serialized = wp.blocks.serialize(wp.data.select('core/block-editor').getBlocks());

// 2. Трансформировать текст
function transformAll(content) {
  let result = [];
  let pos = 0;
  while (true) {
    let s = content.indexOf('<!-- wp:group {"className":"card"', pos);
    if (s === -1) { result.push(content.slice(pos)); break; }
    result.push(content.slice(pos, s));
    let ce = content.indexOf('-->', s);
    if (ce === -1) { result.push(content.slice(s)); break; }
    let raw = content.slice(s + '<!-- wp:group '.length, ce).trim();
    let na;
    try { let a = JSON.parse(raw); delete a.className; na = JSON.stringify(a); }
    catch(e) { na = raw; }
    let dt = '<div class="wp-block-group card">';
    let ds = content.indexOf(dt, ce);
    if (ds === -1) { result.push(content.slice(s)); break; }
    let is = ds + dt.length;
    let cm = '</div>\n<!-- /wp:group -->';
    let cp = content.indexOf(cm, is);
    if (cp === -1) { result.push(content.slice(s)); break; }
    result.push('<!-- wp:gbm-template/card ' + na + ' -->\n' + content.slice(is, cp) + '\n<!-- /wp:gbm-template/card -->');
    pos = cp + cm.length;
  }
  result.push(content.slice(pos));
  return result.join('');
}

const transformed = transformAll(serialized);

// 3. Передать через Gutenberg store (вот это работает!)
wp.data.dispatch('core/editor').editPost({ content: transformed });

// 4. Проверить — Save должен стать активным, Undo доступен
// 5. Нажать Save в UI
```

### Почему textarea не работает
Gutenberg использует своё internal store (`core/block-editor`), а не DOM-события. Изменение textarea.value не синхронизируется с блок-сториджем. `wp.blocks.serialize()` + `editPost({content})` — единственный путь.

## Полный Python-скрипт для замены (офлайн)

Используется когда нужно обработать содержимое Code Editor локально (22+ блоков сразу).

```python
import json

def convert_cards(text):
    result = []
    i = 0
    while True:
        start = text.find('<!-- wp:group {"className":"card"', i)
        if start == -1:
            break
        result.append(text[i:start])
        opening_end = text.find('-->', start)
        if opening_end == -1:
            result.append(text[start:])
            break
        attrs_raw = text[start + len('<!-- wp:group '):opening_end].strip()
        try:
            attrs = json.loads(attrs_raw)
            if 'className' in attrs:
                del attrs['className']
            new_attrs = json.dumps(attrs, ensure_ascii=False)
        except:
            new_attrs = attrs_raw
        opening_div = '<div class="wp-block-group card">'
        inner_start = text.find(opening_div, opening_end)
        if inner_start == -1:
            result.append(text[start:])
            break
        inner_start += len(opening_div)
        close_marker = '</div>\n<!-- /wp:group -->'
        close_pos = text.find(close_marker, inner_start)
        if close_pos == -1:
            result.append(text[start:])
            break
        inner_content = text[inner_start:close_pos]
        replacement = f'<!-- wp:gbm-template/card {new_attrs} -->\n{inner_content}\n<!-- /wp:gbm-template/card -->'
        result.append(replacement)
        i = close_pos + len(close_marker)
    result.append(text[i:])
    return ''.join(result)
```

После скрипта — **не вставлять в textarea и не надеяться на input event**. Использовать `wp.data`:
1. Переключиться в Visual Editor
2. В консоли: `wp.data.dispatch('core/editor').editPost({ content: transformedContent })`
3. Убедиться что Save активен
4. Нажать Save

## Проверка

```js
// В консоли браузера (Visual Editor)
const blocks = wp.data.select('core/block-editor').getBlocks();
const all = blocks.flatMap(function walk(b) {
  return [b].concat(b.innerBlocks.flatMap(walk));
});
const groupCards = all.filter(b => b.name === 'core/group' && b.attributes.className === 'card');
console.log('Group cards осталось:', groupCards.length);
console.log('Все блоки валидны:', all.every(b => b.isValid));
```
