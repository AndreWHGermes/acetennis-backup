# Category Colors & Icon Picker (current state)

## Текущее состояние (2026-07-02)

### 5 цветовых пресетов для категорий (Фёдор)

Категории имеют hex-цвет, который влияет на:
- Цветную точку перед названием категории на сайте
- Фон иконок меню
- Ховер-эффекты (бордер, левая полоска, стрелка, свечение)

### Data model (categories.json)

```json
{
  "id": "main",
  "name": "Основное",
  "order": 0,
  "color": "#3B82F6"
}
```

### 5 пресетов (hex)

| Кнопка | Hex | Название |
|--------|-----|----------|
| ⚫ | `#94A3B8` | серый |
| 🔵 | `#3B82F6` | синий |
| 🔷 | `#0EA5E9` | голубой |
| 🟢 | `#82B343` | зеленый |
| 🟡 | `#A3E635` | светло салатовый |

### Admin: CAT_COLORS (простой массив hex)

```js
const CAT_COLORS = ['#94A3B8','#3B82F6','#0EA5E9','#82B343','#A3E635'];
```

### Админка — inline 18px кружки

В `renderCategories()` — `<span class="cat-colors">` между input имени и кнопкой удаления:

```js
`<span class="cat-colors">${CAT_COLORS.map(h =>
  `<span class="cat-color-swatch${c.color===h?' active':''}"
    style="background:${h}"
    onclick="updateCategoryColor('${c.id}','${h}',event)"></span>`
).join('')}</span>`
```

CSS:
```css
.cat-colors{display:inline-flex;gap:4px;align-items:center;flex-shrink:0;padding:0 4px}
.cat-color-swatch{width:18px;height:18px;border-radius:50%;cursor:pointer;border:2px solid transparent;transition:all 0.15s;flex-shrink:0}
.cat-color-swatch:hover{transform:scale(1.25);border-color:var(--border)}
.cat-color-swatch.active{border-color:var(--text);box-shadow:0 0 0 2px #fff,0 0 0 4px currentColor}
```

### Сохранение цвета через POST с {id, color}

```js
async function updateCategoryColor(id, color, e) {
  e.stopPropagation();
  await fetch('/api/categories.php', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({id, color})
  });
  document.querySelectorAll('.cat-color-swatch').forEach(el => el.classList.remove('active'));
  e.target.classList.add('active');
  load();
}
```

API должен принимать color без name (не требовать name):

```php
if ($cat['id'] === $input['id']) {
    if (isset($input['name'])) $cat['name'] = $input['name'];
    if (isset($input['color'])) $cat['color'] = $input['color'];
    break;
}
```

### Сайт: ховер-эффекты через data-cat-color

В build.php каждый `<li>` меню получает `data-cat-color="{{color}}"`:

```php
$catColorAttr = !empty($catColors[$cat]) ? ' data-cat-color="' . $catColors[$cat] . '"' : '';
$menuHtml .= '<li onclick="openFullscreen(\'' . $s['id'] . '\')"' . $catColorAttr . '>';
```

Динамический CSS генерируется в build.php с нормализацией named colors → hex:

```php
function normalizeColor($c) {
    $map = ['gray'=>'#94A3B8','blue'=>'#3B82F6','sky'=>'#0EA5E9',
            'green'=>'#82B343','lime'=>'#A3E635','red'=>'#EF4444',
            'orange'=>'#F97316','purple'=>'#A855F7'];
    return $map[$c] ?? $c;
}
$catColorCss = '';
foreach ($catColors as $cat => $raw) {
    $c = normalizeColor($raw); $light = $c . '20'; $med = $c . '40';
    $catColorCss .= ".menu-category[data-cat-color=\"{$raw}\"]::before{background:{$c}}"
        . "[data-cat-color=\"{$raw}\"]:hover{border-color:{$c};box-shadow:0 4px 20px {$med},var(--shadow-md)}"
        . "[data-cat-color=\"{$raw}\"]:hover .menu-arrow{color:{$c};transform:translateX(6px)}"
        . "[data-cat-color=\"{$raw}\"]::after{background:{$c}}"
        . "[data-cat-color=\"{$raw}\"]::before{background:linear-gradient(135deg,{$light},transparent)}"
        . "[data-cat-color=\"{$raw}\"]:hover::before{background:linear-gradient(135deg,{$med},transparent)}"
        . "[data-cat-color=\"{$raw}\"] .menu-icon-wrap:not(:empty){background:{$light};color:{$c}}"
        . "[data-cat-color=\"{$raw}\"]:hover .menu-icon-wrap:not(:empty){background:{$c}60;color:#fff;transform:scale(1.12);box-shadow:0 0 16px {$med}}";
}
$output = str_replace('MCATCOLORS:CAT_COLORS_CSS', $catColorCss, $output);
```

head.html содержит placeholder:
```html
MCATCOLORS:CAT_COLORS_CSS
```

### Иконки: ❓ fallback, только текстовое поле (без кнопки, без модалки)

Поле ввода иконки — **просто текстовое поле** без кнопки «Выбрать» и без модалки.
Если иконка не задана (пусто или `file-text`) — показывается **❓**.

**Эволюция UX выбора иконки (Фёдор, 2026-07):**

| Этап | Состояние | Причина |
|------|-----------|---------|
| 1 | 🎨 кнопка + модалка с сеткой | Оригинальная реализация |
| 2 | ❌ кнопка удалена, ❌ модалка удалена, только текстовое поле | Фёдор: "палитра лишняя, две иконки зачем" |
| 3 | ✅ кнопка «Выбрать» (текст, не 🎨) + ✅ модалка восстановлена | Фёдор: "иконка не выбирается" |
| **4 (текущий)** | **❌ кнопки нет, ❌ модалки нет, только текстовое поле + ❓** | **Фёдор: "верни старый дизайн" — текстовое поле — стабильное предпочтение** |

**Применять ❓ в трёх местах:**
1. Админка — список секций (render)
2. Админка — модалка редактирования (openEditModal)
3. Сайт — сборка (build.php)

Без иконки (пусто) → тоже ❓. Очищать поле в openEditModal: если `icon === 'file-text'` — показать пустое поле, не `file-text`.

### Удаление категории: красная × с бордером (не 🗑️, не ✕)

🗑️ эмодзи через `btn btn-xs btn-icon` слишком маленький и плохо заметен.
Использовать кастомную кнопку `.btn-del-cat`:

```js
`<button class="btn-del-cat" onclick="deleteCategory('${c.id}')" title="Удалить категорию">×</button>`
```

CSS:
```css
.btn-del-cat {
  width: 28px; height: 28px; border-radius: 6px;
  border: 1px solid var(--red);
  background: var(--red-light);
  color: var(--red); font-size: 16px; font-weight: 700;
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; transition: var(--transition); line-height: 1;
}
.btn-del-cat:hover {
  background: var(--red); color: #fff;
  transform: scale(1.1); box-shadow: 0 0 12px rgba(239,68,68,0.4);
}
```

### Удалённый код (для чистки)

В админке (admin.php) удалены:
- Весь блок `<!-- Icon Picker Modal -->` (HTML)
- Константа `const ALL_ICONS = [...]`
- Весь блок `// ─── Icon Picker ───` (JS): `openIconPicker()`, `closeIconPicker()`, `renderIcons()`, `filterIcons()`, `selectIcon()`
- Кнопка «Выбрать» рядом с полем иконки

В admin.css удалены:
- Весь блок `/* ─── Icon Picker ─── */` (CSS): `.icon-picker-grid`, `.icon-picker-item`, `.icon-search`, `.icon-picker-count`
