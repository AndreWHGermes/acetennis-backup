# Уникальные классы vs ID-селекторы — практика

## Проблема

GrapesJS при изменении стиля через панель Styles создаёт CSS-правило для классов элемента (`.btn.btn-primary { width: 48% }`). Это применяется ко ВСЕМ элементам с теми же классами.

## Решение: уникальные классы (`addUniqueClass`)

Добавлять каждому элементу с ID **уникальный класс** (`u-ipm7f`), **не удаляя** оригинальные классы (`.card`, `.btn`).

```javascript
function addUniqueClass(model) {
  if (!model || !model.getId || !model.getSelectors) return;
  var type = model.get('type');
  if (type === 'textnode' || type === 'text' || type === 'gjs-accordion-header') return;
  var id = model.getId();
  if (!id) return; // ⚠️ НЕ присваиваем ID элементам без него
  var uid = 'u-' + id;
  var classes = model.getClasses() || [];
  if (classes.indexOf(uid) < 0) {
    model.addClass(uid); // addClass добавляет и DOM-класс, и селектор
  }
  // Рекурсивно: children.each() — безопаснее, чем for-цикл
  if (typeof model.components === 'function') {
    var children = model.components();
    if (children && children.length) {
      children.each(function(child) { addUniqueClass(child); });
    }
  }
}
```

## 🚨 Проблема: дублирование u-классов (addUniqueClass + component:create)

**Симптом:** На элементах накапливаются множественные `u-` классы:
```
tip u-it47n u-ibmgg u-imxik   ← 4 уникальных класса на одном элементе!
```

**Причина:** GrapesJS может пересоздавать компоненты в процессе инициализации — сначала как `default`, потом как `gjs-tip` (когда срабатывает `isComponent`). Каждый раз `component:create` срабатывает заново, и старые `u-` классы остаются, а новые добавляются.

**Дополнительная причина:** Вызов `addUniqueClass(editor.getComponents())` после `setComponents` — рекурсивный обход добавляет `u-` классы, а потом `component:create` для тех же элементов добавляет ещё раз, но уже с другим ID (если ID изменился при пересоздании).

**Фикс — использовать только component:create с hasUClass-гвардом:**

```javascript
editor.on('component:create', function(c) {
  // ⚠️ Проверяем, нет ли уже u-класса — если есть, пропускаем
  var cls = c.getClasses() || [];
  var hasUClass = false;
  for (var ci = 0; ci < cls.length; ci++) {
    if (cls[ci].indexOf('u-') === 0) { hasUClass = true; break; }
  }
  if (!c.getId() && !hasUClass) {
    c.setId('u' + Math.random().toString(36).slice(2,8));
  }
  if (!hasUClass && c.getId()) {
    c.addClass('u-' + c.getId());
  }
});

// ❌ НЕ ДОБАВЛЯТЬ:
addUniqueClass(editor.getComponents());
// component:create уже обработал все компоненты
```

## Альтернатива: полностью отказаться от уникальных классов

`avoidInlineStyle: false` может быть достаточным решением. GrapesJS в этом режиме при изменении стиля пишет его как inline `style="..."` на элемент, а не как CSS-правило для класса. Inline-стиль по определению работает только для одного элемента.

**Когда это работает:** Для простых стилей (width, background-color, padding, border) — GrapesJS записывает их как `style="width:48%"` на элемент. Другие элементы с тем же классом не затрагиваются.

**Когда не работает:** Для псевдоклассов (:hover, :focus), медиа-запросов, анимаций — они требуют CSS-правила, inline не поддерживает.

**Если `avoidInlineStyle: false` достаточно — уникальные классы не нужны.**

## 🚨 Важнейшее дополнение: `avoidInlineStyle: false` НЕ чистит старые `u-*` классы

**Симптом:** Даже после включения `avoidInlineStyle: false` элементы всё равно имеют множество классов `tip u-it47n u-ibmgg u-imxik`. При сохранении — эти классы снова попадают в sections.json.

**Почему:** `avoidInlineStyle: false` не ретроактивен. Он предотвращает создание **новых** `u-*` классов для будущих изменений стилей, но **не удаляет** `u-*` классы, уже записанные в сохранённом HTML/CSS.

**Схема миграции:**
```
1. avoidInlineStyle: true  → style change → u-классы создаются → сохранено в sections.json
2. avoidInlineStyle: false → загрузка секции → u-классы из JSON → они остаются на элементах
                             → новый style change → inline-стиль ✅ (не класс)
                             → сохранение → старые u-классы + новые inline-стили → классы остаются!
```

### Откуда берутся `u-*` классы

В GrapesJS 0.23.2, `u-*` классы создаются Style Manager'ом при изменении любого свойства, когда `avoidInlineStyle` = `true` (значение по умолчанию). Каждое изменение стиля генерирует новый уникальный класс вида `u-iko4`. Эти классы записываются:
- В `editor.getHtml()` — как атрибут `class` на элементе
- В `editor.getCss()` — как CSS-правило `.u-iko4 { ... }`

При сохранении оба поля (`html`, `css`) отправляются в `sections.json`. При повторной загрузке — классы загружаются как часть HTML и CSS, и GrapesJS их парсит как обычные классы/правила.

### Фикс — чистить `u-*` на каждой загрузке секции

В `loadSection()`:

```javascript
// 1. Чистим HTML от u-* классов (удалить все u-XXXXX)
var cleanHtml = (s.html || '').replace(/\\bu-[a-zA-Z0-9]{4,}\\s*/g, ' ')
  .replace(/class="\s*"/g, '').replace(/class="\s+/g, 'class="').replace(/\s+"/g, '"').trim();

// 2. Чистим CSS от u-* правил (включая цепочки .btn.btn-outline.u-icfj-2)
var cleanCss = (s.css || '').replace(/[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}/g, '');

// 3. На всякий случай — чистим при создании компонента
editor.on('component:create', function(c) {
  var cls = c.getClasses() || [];
  var clean = cls.filter(function(x) { return x.indexOf('u-') !== 0; });
  if (clean.length !== cls.length) c.setClasses(clean);
});

editor.setComponents(wrapper);
if (cleanCss) editor.setStyle(cleanCss);
```

### Форматы `u-*` классов, которые встречаются в sections.json

| Формат | Пример | Где встречается |
|--------|--------|----------------|
| Базовый | `u-iko4`, `u-is4u` | Классический, 5 букв/цифр |
| В class атрибуте | `class="tip u-it47n u-ibmgg u-imxik"` | Множественные на одном элементе |
| В CSS-селекторе | `.u-iureu{justify-content:center;}` | Простое правило |
| Chained селектор | `.btn.btn-outline.u-icfj-2{padding:8px 0px;}` | С суффиксом `-2` |
| Chained + длинный | `.btn.btn-outline.u-imqiw-2-2{width:100%;}` | С суффиксом `-2-2` |

### Чистка через API (когда классы уже накопились в sections.json)

Недостаточно просто обновить editor.html — старые данные уже в sections.json. Нужно очистить их через API:

```python
import json, re, requests

def clean_html(html_str):
    result = re.sub(r'\bu-[a-zA-Z0-9]{4,}\s*', ' ', html_str)
    result = re.sub(r'class="\s*"', '', result)
    result = re.sub(r'class="\s+', 'class="', result)
    result = re.sub(r'\s+"', '"', result)
    result = re.sub(r'\s{2,}', ' ', result)
    return result.strip()

def clean_css(css_str):
    return re.sub(r'[^}]*\.u-[a-zA-Z0-9-]+[^}]*\}', '', css_str)

# Прочитать все секции
r = requests.get('http://host/api/sections.php')
sections = r.json()

# Очистить каждую и сохранить
for s in sections:
    payload = {'id': s['id'],
               'html': clean_html(s.get('html', '')),
               'css': clean_css(s.get('css', ''))}
    r = requests.post('http://host/api/sections.php', json=payload)
    if r.json().get('ok'):
        print(f'✅ {s["id"]}')
```

**Вариант через curl (по одной секции):**
```bash
# Получить данные секции, очистить через python, сохранить
curl -s http://host/api/sections.php | python3 -c "
import json, sys, re

def clean_html(h):
    h = re.sub(r'\\bu-[a-zA-Z0-9]{4,}\\s*', ' ', h)
    h = re.sub(r'class=\"\\s*\"', '', h)
    h = re.sub(r'class=\"\\s+', 'class=\"', h)
    h = re.sub(r'\\s+\"', '\"', h)
    h = re.sub(r'\\s{2,}', ' ', h)
    return h.strip()

def clean_css(c):
    return re.sub(r'[^}]*\\.u-[a-zA-Z0-9-]+[^}]*\\}', '', c)

import subprocess
data = json.load(sys.stdin)
for s in data:
    payload = json.dumps({'id': s['id'],
        'html': clean_html(s.get('html', '')),
        'css': clean_css(s.get('css', ''))})
    r = subprocess.run(['curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
        '--data-binary', payload, 'http://host/api/sections.php'], capture_output=True, text=True)
    print(f'{s[\"id\"]}: {r.stdout.strip()}')
"
```

### Проверка после чистки

```bash
curl -s http://host/data/sections.json | python3 -c "
import json, sys, re
for s in json.load(sys.stdin):
    u = re.findall(r'u-[a-zA-Z0-9-]{4,}', s.get('html','') + s.get('css',''))
    if u: print(f'⚠️ {s[\"id\"]}: {u}')
print('✅ Проверка завершена')
"
```

### Профилактика: как предотвратить появление новых `u-*` классов

1. **`avoidInlineStyle: false`** — новые стили → inline `style=""`, не классы
2. **Чистка на load** — удалять старые `u-*` классы при загрузке секции
3. **Чистка в component:create** — удалять `u-*` классы, которые всё же просочились (например, из CSS-правил)
4. **Чистка CSS** — удалять `u-*` CSS-правила, чтобы они не пересоздавали классы

**Важно:** Шаги 2-4 нужны, потому что sections.json может содержать старые данные с `u-*` классами от предыдущих сессий редактирования.

## 🚨 Проблема: gjs-tip внутри LI ломает textnode

**Симптом:** Из 4 LI в списке — первый и последний (только текст + `<a>`) редактируются, а второй и третий (текст + `<span class="tip">`) — нет.

**Причина:** Кастомный тип `gjs-tip` (зарегистрированный через `DomComponents.addType`) внутри LI фрагментирует textnode. GrapesJS создаёт textnode слева и справа от `gjs-tip`, и один из них теряет связь с родительским LI — перестаёт быть редактируемым.

**Фикс A — удалить регистрацию gjs-tip:**
Позволить GrapesJS обрабатывать span.tip как обычный HTML-элемент. Минус: теряется редактирование `data-tippy-content` через Traits.

**Компромиссный фикс — traits через component:create вместо addType:**

Вместо регистрации `gjs-tip` как кастомного типа (который ломает textnode), добавлять traits напрямую в `component:create`:

```javascript
editor.on('component:create', function(c) {
  // Для span.tip добавляем trait data-tippy-content (НЕ создаём кастомный тип!)
  var cls = c.getClasses() || [];
  if (cls.indexOf('tip') >= 0) {
    var tr = c.get('traits') || [];
    var names = tr.map(function(t) { return t.name; });
    if (names.indexOf('data-tippy-content') < 0) {
      tr.push({ type: 'text', name: 'data-tippy-content', label: 'Текст подсказки' });
      c.set('traits', tr);
    }
  }
});
```

Этот подход добавляет редактирование `data-tippy-content` в панель Traits **без** регистрации кастомного типа. Элемент остаётся обычным text-компонентом GrapesJS, textnode внутри LI не фрагментируются.

### 1. НЕ присваивать ID элементам без ID

**Симптом:** Элементы списка (LI) перестают редактироваться двойным кликом.

**Причина:** `model.setId()` на элементе, у которого изначально не было ID в HTML, ломает механизм редактирования текста в GrapesJS. GrapesJS ожидает, что элементы без ID управляются по-особому.

**Правило:** В `addUniqueClass` — `if (!id) return;` — пропускать элементы без ID, НЕ присваивать им ID. Только существующие ID получают уникальный класс.

### 2. `model.addClass(uid)` — правильный инструмент

`addClass()` добавляет класс **одновременно** на DOM-элемент и в коллекцию селекторов GrapesJS. Это единственный способ не сломать ни отображение, ни механизм CSS-правил.

### 3. `model.getSelectors().reset()` УДАЛЯЕТ классы с DOM

**Симптом:** После `selectors.reset()` элементы теряют все оригинальные классы (`.card`, `.btn`), глобальные стили site.css перестают работать, визуальное отображение ломается.

**Причина:** Селекторы GrapesJS синхронизируются с DOM-элементом. `reset()` очищает и селекторы, и DOM-классы.

### 4. `component:update` срабатывает ПОСЛЕ применения стиля

**Симптом:** Даже если обработчик `component:update` меняет селекторы правила на ID, визуально все элементы с тем же классом уже изменились — правило уже применилось к DOM.

### 5. `gjs-list-item` требует `editable: true`

**Симптом:** Текст внутри LI не редактируется двойным кликом. Вложенные ссылки редактируются, textnode — нет.

**Фикс:** Добавить `editable: true` в настройки компонента:

### 6. Кастомные компоненты внутри LI (gjs-tip, gjs-list) ломают редактирование соседнего текста

**Симптом:** Из 4 элементов списка — первый и последний (только текст + ссылка) редактируются, а второй и третий (текст + `<span class="tip">?</span>`) — нет.

**Причина:** Кастомные типы (`gjs-tip`, `gjs-list-item`) перехватывают часть DOM внутри LI. GrapesJS создаёт отдельные компоненты для textnode слева и справа от кастомного компонента, и textnode рядом с кастомным компонентом не корректно привязывается к родительскому LI — теряет возможность редактирования.

**Два возможных фикса:**

**Фикс A (простой) — удалить регистрацию проблемных кастомных типов:**
```javascript
// Просто не регистрировать эти типы — GrapesJS обработает как обычные элементы
// Удалить из registerComponentTypes:
dc.addType('gjs-tip', { ... });       // ❌
dc.addType('gjs-list-item', { ... });// ❌
dc.addType('gjs-list', { ... });     // ❌ (уже documented в pitfall про списки)
```

После удаления — LI, span.tip, OL/UL обрабатываются как обычные HTML-элементы, textnode внутри LI редактируется корректно. Недостаток: теряется редактирование tip-текста через Traits.

**Фикс B (компромиссный) — traits через component:create:**
Вместо `dc.addType('gjs-tip', ...)` — добавлять traits в `component:create` (см. выше). Это не ломает textnode, но даёт редактирование tip-текста.

**Правило:** Если внутри LI есть смешанный контент (текст + кастомные компоненты), то кастомный компонент внутри LI ломает textnode. Решение — либо не использовать кастомные типы для таких вложенных компонентов, либо размещать кастомные компоненты только на верхнем уровне секции, не внутри текстовых блоков.

### 7. `avoidInlineStyle: false` — обязательная настройка

**Симптом:** GrapesJS не использует inline-стили, даже когда они нужны.

**Фикс:** В конфигурации `grapesjs.init()` установить:
```javascript
editor = grapesjs.init({
  // ...
  avoidInlineStyle: false,  // разрешить inline-стили (true = только классовые CSS-правила)
  // ...
});
```
По умолчанию `avoidInlineStyle` = `false` в GrapesJS, но если в коде явно стоит `true` (как было в этом проекте), его нужно поменять. `false` — единственный режим, при котором GrapesJS может создавать как классовые, так и inline-стили. `true` жёстко запрещает inline.

```javascript
dc.addType('gjs-list-item', {
  isComponent: function(el) {
    if (el && el.tagName === 'LI') return { type: 'gjs-list-item' };
  },
  model: {
    init: function() { // или defaults:
      this.set('name', 'Элемент');
      this.set('draggable', true);
      this.set('droppable', false);
      this.set('editable', true); // ← обязательно
    }
  }
});
```

## Результат на DOM

```html
<div class="card u-ipm7f">...</div>    <!-- ✅ уникальный класс + оригинальный -->
<div class="card u-i34ii">...</div>    <!-- ✅ другой уникальный класс -->
<li>...</li>                            <!-- ✅ без лишнего ID, текст редактируется -->
```

При изменении стиля: `.card.u-ipm7f { width: 48% }` — правило применится только к одному элементу, т.к. `.u-ipm7f` уникален.
