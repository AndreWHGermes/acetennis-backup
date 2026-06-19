# Диаграммы и картинки для статей

## Диаграммы (бесплатно, локально)

Генератор: `/opt/data/excalibur/scripts/diagram_gen.py`

4 типа диаграмм из JSON-спецификации. Все в едином пастельном стиле:
- Белый фон `#fafbfc`
- Карточки: белые, обводка `#e2e8f0`, тени `dropShadow`, скругления 14px
- Акцентная полоса сверху карточки (5px)
- Мягкая палитра: серый `#64748b`, янтарный `#f59e0b`, зелёный `#10b981`, фиолетовый `#8b5cf6`

### flow — блок-схема
```json
{"title":"Заголовок","nodes":[{"label":"УЗЕЛ 1","sublabel":"Пояснение","color":"#64748b"},{"label":"УЗЕЛ 2","sublabel":"Пояснение","color":"#f59e0b"}]}
```

### bars — горизонтальные столбцы
```json
{"title":"Заголовок","bars":[{"label":"Метод","value":85,"color":"#10b981"},{"label":"Метод 2","value":20,"color":"#ef4444"}]}
```

### timeline — временная шкала
```json
{"title":"Заголовок","items":[{"date":"Дни 1-3","text":"Что происходит","color":"#8b5cf6"},{"date":"Дни 4-7","text":"Следующий этап","color":"#f59e0b"}]}
```

### comparison — до/после
```json
{"title":"Заголовок","left":{"label":"ДО","items":["пункт 1","пункт 2"]},"right":{"label":"ПОСЛЕ","items":["пункт 1","пункт 2"]}}
```

### Пайплайн: SVG → PNG → WordPress

WordPress вырезает inline `<svg>` из контента постов (фильтр kses). Пайплайн:

```bash
# 1. Генерация SVG
/opt/hermes/.venv/bin/python3 /opt/data/excalibur/scripts/diagram_gen.py \
  --type flow --spec '{"title":"...","nodes":[...]}' --output diagram.svg

# 2. SVG → PNG
/opt/hermes/.venv/bin/python3 -c "
import cairosvg
cairosvg.svg2png(url='diagram.svg', write_to='diagram.png', output_width=1600, output_height=800, scale=2)
"

# 3. Загрузка в WP (из Python)
import xmlrpc.client
wp = xmlrpc.client.ServerProxy('https://TARGET/xmlrpc.php')
with open('diagram.png', 'rb') as f:
    raw = f.read()
data = {'name': 'diagram.png', 'type': 'image/png', 'bits': xmlrpc.client.Binary(raw), 'overwrite': True}
result = wp.wp.uploadFile(1, 'admin', 'PASS', data)
img_url = result['url']
```

cairosvg установлен в `/opt/hermes/.venv/lib/python3.13/site-packages/cairosvg`. Запускать через `/opt/hermes/.venv/bin/python3`.

## Бесплатные картинки (Pollinations.ai)

**Pollinations.ai** — полностью бесплатно, без регистрации, без API-ключа. Модель Flux.

```bash
curl -s --max-time 90 -o image.jpg \
  "https://image.pollinations.ai/prompt/DESCRIPTION?model=flux&width=1024&height=768&nologo=true"
```

### Ограничения
- 1 конкурентный запрос на IP (ошибка "Queue full" при параллельных запросах)
- 30-90 сек на генерацию
- Выход: JPEG, ~886×665 (реальный), ~50-90KB
- Лимит: ~50-100 запросов/час (оценочно)

### Правила хороших промптов для статей

1. **Английский язык** — Flux лучше понимает английский
2. **Персонажи и эмоции** — "person sitting in cozy room with phone looking tired but calm", "person stepping into sunlit garden feeling joyful and free"
3. **Стиль — единый для всех картинок статьи:** выбрать ОДИН стилевой суффикс и повторять во всех промптах. Например: `bright airy semi-flat vector illustration soft pastel colors white background friendly character design clean lines`
4. **СВЕТЛЫЕ тона ОБЯЗАТЕЛЬНО:** `bright airy`, `soft pastel colors`, `white background`, `sunlight`, `warm atmosphere`. НИКОГДА: `dark`, `dramatic lighting`, `shadow`, `night`, `noir`, `gritty`
5. **Композиция:** "close-up", "medium shot person in environment", "person in foreground"
6. **Запрещено:** абстрактные концепты без людей, текст в изображении, сложные сцены с множеством объектов, тёмные/мрачные сцены

### Чеклист: изображения готовы к публикации

- [ ] Все картинки светлые (белый/кремовый фон, мягкие тона)
- [ ] Все картинки в ОДНОМ стиле (одинаковый стилевой суффикс)
- [ ] Визуально проверены через vision_analyze — да/нет
- [ ] Есть персонажи с выраженными эмоциями
- [ ] Хочется нажать и рассмотреть (привлекательные)

### Загрузка в WordPress

```python
# Как и диаграммы — через XML-RPC wp.uploadFile с MIME image/jpeg
```

## Визуальный стиль по темам

Фиксируется в `article.meta.json` → поле `visual_style`:

| Тема | Стиль | Палитра | Тип картинок |
|---|---|---|---|
| `psychology-minimal` | Минимализм, метафоры | Пастель, серо-голубой | Эмоциональные персонажи |
| `stairs-warm` | Тёплое дерево, архитектура | Кремовый, коричневый | Фото лестниц, схемы |
| `tennis-bright` | Спорт, энергия | Зелёный, белый | Корты, движение |

Промпт для картинок адаптируется под `visual_style` + `cover_scene_hint` из meta.json.
