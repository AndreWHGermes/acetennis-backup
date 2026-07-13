---
name: gutenberg-content-building
description: Как правильно создавать контент из блоков Gutenberg на wp-demo. Формат HTML-комментариев, настройки layout, кастомные классы (bm-*, gbm-*), Cover блоки, Columns. Чтобы НЕ ломать страницу.
---

# Gutenberg Content Building

## 🎯 Цель
Создавать и редактировать контент WordPress-страниц так, чтобы ничего не ломалось. Никаких PHP-скриптов, только Gutenberg редактор через браузер или строго проверенные операции.

---

## 🏗️ HOME PAGE CONTENT ARCHITECTURE — планирование структуры

Когда задача — создать главную страницу (или любую ключевую страницу) из клиентских материалов (статей, текстов, описаний), применяй этот workflow:

### Фаза 1: Анализ материалов
- Прочитай ВСЕ исходные материалы (статьи, старый сайт)
- Выдели ключевые блоки: хиро, о школе, форматы, цены, УТП, отзывы, FAQ, CTA
- Пойми целевую аудиторию: есть ли дети + взрослые? Какие форматы?

### Фаза 2: Определение сетки (Grid Planning)

Для каждого блока выбери ширину и тип Gutenberg-блока:

| Сетка | Gutenberg-блок | Когда использовать |
|-------|---------------|-------------------|
| **Full-width** | Cover | Хиро, CTA, акцентные секции с фоном |
| **Full-width** | Group | FAQ, видеоанализ, сплошной текст |
| **Full-width + Table** | Group + core/table | Система уровней, сравнение форматов |
| **2 колонки (50/50)** | Media & Text | «О школе», «Дети», «Видеоуроки» — картинка + текст |
| **2 колонки (50/50)** | Columns | Проблема/решение, отзывы (цитаты) |
| **3 колонки (33/33/33)** | Columns | Три формата тренировок, три тарифа |

### Фаза 3: Создание layout-проекта (перед вёрсткой)

Перед тем как писать post_content, создай **документ раскладки** с ASCII-схемами каждого блока:
- Где картинка, где текст
- Какие кнопки/ссылки внутри
- Размер сетки

Это убережёт от:
- Перестановок блоков в процессе («поставь видеоуроки перед видеоанализом»)
- Пропущенных разделов («а где дети?»)
- Непонятного расположения CTA

```
┌───────────────┬──────────────────────────────────────┐
│               │  Заголовок                           │
│  [Картинка]   │  Текст описания                      │
│               │                                      │
│               │  • Пункт 1                           │
│               │  • Пункт 2                           │
│               │                                      │
│               │  [Кнопка]                            │
└───────────────┴──────────────────────────────────────┘
```

### Фаза 4: Написание контента (текст, не HTML)

Напиши полный текст каждого блока в markdown, компактно, списками. Без Gutenberg-разметки на этом этапе.

**Структура файла:**
```
# Главная страница — Название

## 1. Хиро — Cover full-width
[текст]

## 2. О школе — Media & Text 2 col
[текст]
...
```

### Фаза 5: Проверка с клиентом (2 файла)

Покажи layout-проект + контент. Клиент может:
- Попросить поменять порядок блоков
- Добавить/убрать блоки
- Исправить тональность

**Прототип для ревью (2 файла):**
1. `*-content.txt` — полный текст страницы (компактный, списками, маркдаун)
2. `*-layout.txt` — схема каждого блока (тип Gutenberg-блока, сетка, ASCII-рисунок)

**Деплой для ревью — сделай файлы доступными по прямой ссылке:**
```bash
# Скопировать на сервер в веб-директорию nginx
scp -i ~/.ssh/id_ed25519 content.md layout.md root@172.17.0.1:/var/www/robotgo/

# Фикс прав (scp ставит 600, nginx нужен 644)
ssh root@172.17.0.1 'chmod 644 /var/www/robotgo/*.txt /var/www/robotgo/*.html'

# Ссылка: http://91.132.57.16/filename.txt
# Если кодировка сбивается — charset utf-8 в nginx + HTML-обёртка
```

**Обновляй index.html на странице-хабе:**
```bash
ssh root@172.17.0.1 'cat > /var/www/robotgo/index.html << "HTML"'
```
Ссылки на все версии файлов в одном месте для клиента.

**Если клиент говорит «проблемы с кодировкой»:**
- Добавь `charset utf-8;` в nginx config для location /
- Или создай HTML-обёртку с `<meta charset="UTF-8">` и `<pre>`-тегом для содержимого

### Фаза 5.5: Schematic HTML Prototyping (перед Gutenberg)

После утверждения контента и layout-схемы, но ДО написания Gutenberg-разметки —
создай **схематичную чёрно-белую HTML-страницу** с работающей grid-сеткой:

**Цель:** показать клиенту, как блоки реально располагаются на странице,
до того как вкладывать время в Gutenberg-разметку.

**Правила схематичной версии:**
- Только чёрный, белый и оттенки серого — ни одного цвета
- Placeholder-изображения: `<div class="placeholder-img" style="border:1px dashed #888;background:#f0f0f0;min-height:160px;">Photo placeholder</div>`
- CSS Grid (12 колонок) для раскладки блоков
- Минимальные стили: border, padding, шрифт system-ui
- Каждый блок подписан label'ом (абсолютное позиционирование сверху)
- Таблицы, цитаты, списки — схематично, но читаемо
- Адаптивность: на мобильном все колонки схлопываются в 1

**Шаблон grid-системы:**
```css
.page-grid {
  max-width: 1100px;
  margin: 0 auto;
  padding: 20px;
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 20px;
}
.col-full { grid-column: 1 / -1; }
.col-6    { grid-column: span 6; }
.col-4    { grid-column: span 4; }
.col-3    { grid-column: span 3; }
@media (max-width: 768px) {
  .col-6, .col-4, .col-3 { grid-column: span 12; }
}
```

**После утверждения схематичной версии → Фаза 6 (Gutenberg).**

### Фаза 5.7: Value Verification (обязательно)

После создания (или обновления) контента страницы — проверь, что
все ценности/требования клиента отражены. Клиент может сообщить их
в свободной форме — составь чек-лист и проверь автоматически.

**Пример проверки (Python):**
```python
values = {
    "Несколько тренеров, большая школа": "несколько тренеров",
    "Индивидуальный подход": "индивидуальн",
    "Уникальный проект": "уникальн",
    "Автоматизация без звонков": "автоматизирован",
    "Строгие критерии перехода": "нормативы",
}
with open("page.html") as f:
    content = f.read().lower()
for label, keyword in values.items():
    if keyword.lower() in content:
        print(f"✅ {label}")
    else:
        print(f"❌ {label} — не найдено: '{keyword}'")
```

Это ловит пропущенные разделы до того, как клиент скажет «а где X?».

### Фаза 6: Только после утверждения → конвертация в Gutenberg

Когда клиент утвердил:
- ✅ Структуру и порядок блоков (Phase 3)
- ✅ Текст каждого блока (Phase 4)
- ✅ Визуальную раскладку на схематичной версии (Phase 5.5)

Только тогда превращать каждый блок в Gutenberg-разметку.

### 🚨 Pitfall: не пропускать Фазы 2, 3 и 5.5

Типичная ошибка — сразу писать Gutenberg-код, не продумав сетку.
Клиент просит «переставить блоки» или «поставить видеоуроки перед
видеоанализом» — приходится переписывать всю разметку.
Сначала план на бумаге, потом схематичный HTML, потом Gutenberg.

### 🚨 Pitfall: на главной должны быть ВСЕ направления

Если школа/клуб работает и с детьми, и со взрослыми — на главной
должны быть оба направления. Не сужать до одной аудитории без
явного указания заказчика. Клиент воспримет это как «ты меня
не услышал» и попросит переделать.

### 🚨 Pitfall: проверять ценности автоматически

Клиент может дать список ценностей/требований в свободной форме
(«у нас большая школа, автоматизация, строгие критерии...»).
Не «запоминай» их — составь чек-лист и проверь автоматически
скриптом (см. Фаза 5.7). Иначе одна ценность выпадет, и клиент
скажет «сделано слабо».

### 🚨 Pitfall: используйте subagent для больших объёмов

Когда нужно переработать 3+ статьи в структурированную главную
страницу — делегируй создание первого черновика subagent-у:

1. Сохрани исходные статьи в файлы на диск
2. Напиши детальный task-файл с требованиями к структуре, стилю, тону
3. Запусти delegate_task с toolsets=['file','terminal'], передав пути к файлам
4. Проверь и доработай результат

Это экономит 15-20 tool calls и даёт более качественный первый черновик.
Важно: задачи с 3+ исходными файлами — это порог для делегирования.

## 🔴 ЖЁСТКИЙ ЗАПРЕТ

### НИКОГДА:
1. **Не использовать `parse_blocks()` + `serialize_blocks()`** для редактирования контента — малейшая ошибка в innerBlocks/innerHTML/innerContent уничтожает страницу без возможности восстановления.
2. **Не удалять `-->` или `<!--` глобально** из post_content — это разрушает сериализацию ВСЕХ блоков.
3. **Не заменять строки в post_content** без предварительной проверки через `docker exec wp-demo php -r "echo get_post(ID)->post_content;"` — Gutenberg может отформатировать блок иначе, чем вы ожидаете (одна строка вместо многострочного, без атрибута `{"level":2}` и т.д.).
4. **Не использовать `str_replace` без бэкапа** — даже простая замена может не найти цель из-за несовпадения форматирования. Всегда сохраняй бэкап ДО попытки замены.

### Разрешено (с бэкапом):
- **PHP `str_replace` для точечных замен** — заменять точную строку, предварительно прочитав post_content и скопировав точный фрагмент для замены
- **Миграция Columns→Group** через str_replace (см. раздел МИГРАЦИЯ Columns → Group Grid)
- **Добавление градиента в Cover** через str_replace (см. раздел COVER + BACKGROUND GRADIENT)

## ✅ Протокол создания контента

### Шаг 1 — Бэкап
Сохранить ВНУТРИ Docker-контейнера (не через SSH setsid — файл умрёт с сессией):
```bash
# ✅ Внутри контейнера — persistent
docker exec wp-demo wp post get {ID} --field=post_content > /tmp/page_{ID}_bak.txt

# Или через PHP:
docker exec wp-demo php -r "file_put_contents('/tmp/page_111_bak.txt', get_post(111)->post_content);"
```

Полный протокол бэкапа и восстановления — см. скилл `wordpress-safe-editing`.

### Шаг 2 — Редактирование через Gutenberg
Только через браузер. Если браузер не справляется (тяжёлый редактор) — пропустить, попросить Фёдора.

### Шаг 3 — Проверка
```bash
wp post get {ID} --field=post_content | wc -c  # должно быть > 1000
curl -s -o /dev/null -w "%{http_code}" http://...  # должно быть 200
```

## 📦 Стандартные блоки Gutenberg

### Синтаксис комментариев
Каждый блок обрамлён HTML-комментариями с JSON-атрибутами:

```html
<!-- wp:blockname {"attr":"value"} -->
<div class="wp-block-blockname ...">...</div>
<!-- /wp:blockname -->
```

**Важно:** `--` в комментариях — это два дефиса, НЕ тире (`—`). Если заменить на тире — блок не распознается.

### core/heading — заголовок
```html
<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Текст заголовка</h2>
<!-- /wp:heading -->
```

Уровни: 1-6. `level` в JSON атрибутах соответствует тегу h1-h6.

### core/paragraph — абзац
```html
<!-- wp:paragraph -->
<p>Текст абзаца</p>
<!-- /wp:paragraph -->
```

С кастомным размером/цветом:
```html
<!-- wp:paragraph {"style":{"typography":{"fontSize":"2.5rem","fontWeight":"700"}},"textColor":"accent"} -->
<p class="has-accent-color has-text-color" style="font-size:2.5rem;font-weight:700">500+</p>
<!-- /wp:paragraph -->
```

### core/group — группа (контейнер)
Базовый контейнер. Используется для карточек, слайдеров, секций.

```html
<!-- wp:group {"className":"gbm-slider","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider">...</div>
<!-- /wp:group -->
```

**Критически важные параметры layout:**

| layout | Эффект | Когда использовать |
|---|---|---|
| `{"type":"constrained"}` | Добавляет max-width + padding | ❌ НЕ ДЛЯ СЛАЙДЕРОВ — ломает full-width |
| `{"type":"flex","flexWrap":"nowrap"}` | Flex-контейнер, дети в ряд | ✅ Для слайдеров, scroll-блоков |
| `{"type":"flex"}` | Flex-контейнер, перенос строк | ✅ Для обычных сеток |
| `{"type":"default"}` | Без доп. стилей | ✅ Для карточек bm-card-stack |
| (без layout) | Стандартное поведение Group | ✅ Если не нужны доп. стили |

**🔥 Критично:** `constrained` добавляет padding-left/padding-right и `max-width` на контейнер. Если слайдер использует `width: 100vw !important` + `margin-left: calc(-50vw + 50%)` для full-width — `constrained` сломает выравнивание. Всегда менять на `flex` для слайдеров.

### core/cover — обложка
Блок-контейнер с фоновым цветом/градиентом/изображением и оверлеем.

```html
<!-- wp:cover {"overlayColor":"accent","dimRatio":20,"minHeight":300,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:300px">
  <span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">
    <!-- сюда кладутся вложенные блоки -->
  </div>
</div>
<!-- /wp:cover -->
```

**Параметры:**
- `overlayColor` — цвет из палитры (accent, vivid-cyan-blue, vivid-purple, luminous-vivid-orange)
- `dimRatio` — 0 (прозрачный) до 100 (чёрный). **20-30 — оптимально**, не темнит сильно
- `minHeight` — минимальная высота в px
- `align` — `"full"` (на всю ширину) или `"wide"` (широкий)
- `tagName` — тег контейнера (обычно `"div"`)
- `style.color.gradient` — для градиента вместо overlayColor

**🔥 Критично:** Если задан `overlayColor` без `dimRatio` — оверлей может быть полностью чёрным. Всегда указывать `dimRatio`.

**Доступные цвета палитры:**
- `accent` — teal (#0d9488)
- `vivid-cyan-blue` — cyan
- `vivid-purple` — purple
- `luminous-vivid-orange` — orange
- `pale-cyan-blue` — light cyan
- `vivid-green-cyan` — green

### core/columns + core/column — колонки
```html
<!-- wp:columns {"align":"full"} -->
<div class="wp-block-columns alignfull">
  
  <!-- wp:column -->
  <div class="wp-block-column">
    <!-- контент колонки -->
  </div>
  <!-- /wp:column -->
  
  <!-- wp:column -->
  <div class="wp-block-column">
    <!-- контент колонки -->
  </div>
  <!-- /wp:column -->
  
</div>
<!-- /wp:columns -->
```

### core/separator — разделитель
```html
<!-- wp:separator -->
<hr class="wp-block-separator has-alpha-channel-opacity"/>
<!-- /wp:separator -->
```

### core/spacer — отступ
```html
<!-- wp:spacer {"height":"20px"} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->
```

### core/image — изображение
```html
<!-- wp:image {"id":90,"sizeSlug":"medium_large","linkDestination":"none"} -->
<figure class="wp-block-image size-medium_large">
  <img src="http://example.com/image.jpg" alt="" class="wp-image-90"/>
</figure>
<!-- /wp:image -->
```

### core/buttons + core/button — кнопки
```html
<!-- wp:buttons -->
<div class="wp-block-buttons">
  <!-- wp:button {"className":"is-style-outline"} -->
  <div class="wp-block-button is-style-outline">
    <a class="wp-block-button__link wp-element-button">Подробнее</a>
  </div>
  <!-- /wp:button -->
</div>
<!-- /wp:buttons -->
```

## 🎨 Кастомные классы темы BM Theme

### bm-card-stack — карточка с тенью
Класс для Group блока. Белый фон, тень, подъём при наведении. Подходит для карточек с картинкой (сверху) и текстом.

```html
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <!-- картинка (опционально) -->
  <div class="card-body">
    <!-- заголовок + текст + кнопка -->
  </div>
</div>
<!-- /wp:group -->
```

**Структура:** Image → `.card-body` → Heading → Paragraph → Buttons.

### bm-card-gradient — карточка с градиентом
Класс для Cover блока. Градиентный фон, белый текст.

```html
<!-- wp:cover {"style":{"color":{"gradient":"linear-gradient(135deg,#0d9488 0%,#0f766e 100%)"}},"className":"bm-card-gradient","minHeight":400,"overlayColor":"accent","dimRatio":30} -->
<div class="wp-block-cover bm-card-gradient" style="min-height:400px">...</div>
<!-- /wp:cover -->
```

**НЕ является core/cover**, а core/group с CSS-градиентом. Если нужно починить — искать в post_content как `core/cover` с классом `bm-card-gradient`.

### bm-card-split — сплит-карточка
Карточка с текстом слева и изображением справа.

### bm-card-grow — карточка с увеличением при наведении

## 🔧 Режимы GBM (классы gbm-*)

Режимы назначаются через редактор: Inspector → "Режим блока" → выбор из списка.

| Класс | Тип | Описание |
|---|---|---|
| `gbm-slider` | Swiper | 1 слайд, пагинация + стрелки |
| `gbm-slider-2` | Swiper | Десктоп 2, мобильный 1 слайд |
| `gbm-slider-3` | Swiper | Десктоп 3, мобильный 1 слайд |
| `gbm-slider-mob` | Swiper | Только на мобильном |
| `gbm-slider-free` | Swiper + freeMode | Свободное листание как scroll |
| `gbm-scroll` | CSS scroll | Flex, 75% ширина карточек, mobile only |
| `gbm-scroll-sm` | CSS scroll | Flex, 40% ширина, mobile only |
| `gbm-grid-2-mob` | CSS grid | 2 колонки, mobile only |
| `gbm-hide-mob` | CSS | Скрыть на мобильном |
| `gbm-quote-accent` | CSS | Цитата с акцентом |

**Важно:** Режимы добавляют класс к Group блоку. Layout блока при этом должен быть `flex` (не `constrained`), иначе слайдер сломается.

## 🔥 МИГРАЦИЯ Columns → Group Grid

**Когда:** Нужно заменить `core/columns` + `core/column` на `core/group` с grid layout, чтобы колонки правильно стакались на мобильном.

**Почему:** Columns на мобильном сжимают 4 колонки в ряд — текст наезжает. Group Grid автоматически распределяет дочерние элементы и на мобильном схлопывается в 1 колонку.

**Процедура через PHP (безопасно, с бэкапом):**

```php
require_once '/var/www/html/wp-load.php';
// 1. Backup
file_put_contents('/tmp/bak.txt', get_post(POST_ID)->post_content);
// 2. Replace block comments AND HTML classes
$c = get_post(POST_ID)->post_content;
$c = str_replace('<!-- wp:columns ', '<!-- wp:group {"layout":{"type":"grid"}} ', $c);
$c = str_replace('<!-- wp:columns -->', '<!-- wp:group {"layout":{"type":"grid"}} -->', $c);
$c = str_replace('<!-- /wp:columns -->', '<!-- /wp:group -->', $c);
$c = str_replace('<!-- wp:column -->', '<!-- wp:group -->', $c);
$c = str_replace('<!-- /wp:column -->', '<!-- /wp:group -->', $c);
$c = str_replace('wp-block-columns', 'wp-block-group', $c);  // HTML-классы!
$c = str_replace('wp-block-column', 'wp-block-group', $c);   // HTML-классы!
wp_update_post(['ID' => POST_ID, 'post_content' => $c]);
```

**⚠️ Важно:** заменять И HTML-классы. Если заменить только комментарии — WordPress всё равно сгенерирует `.wp-block-columns` из старого HTML.

**Проверка:** в консоли браузера `document.querySelectorAll('.wp-block-columns').length` должно быть 0.

## 🔥 COVER + BACKGROUND GRADIENT

Чтобы Cover блок имел не только overlay, но и фоновый градиент, добавь `style.color.gradient` в атрибуты:

```php
// Safe PHP str_replace approach
$old = '{"overlayColor":"accent","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"}';
$new = '{"overlayColor":"accent","style":{"color":{"gradient":"linear-gradient(135deg,#ccfbf1 0%,#e0f2fe 100%)"}},"dimRatio":20,"minHeight":200,"align":"full","tagName":"div"}';
$c = str_replace('<!-- wp:cover '.$old, '<!-- wp:cover '.$new, $c);
```

**Совет:** используй светлые пастельные градиенты, которые сочетаются с overlayColor (teal → светло-бирюзовый, cyan → голубой, purple → лавандовый, orange → жёлтый).

## 🔥 PHP SECTION BOUNDARY — ОПАСНОСТЬ

**Проблема:** При попытке обернуть секции в Cover через PHP, поиск границ через `strpos($content, '<!-- wp:heading')` находит **все** заголовки, включая вложенные `h4` внутри Columns.

**Симптом:** Секция 3 с 4 колонками разрывается — первый элемент (15+) остаётся в Cover, остальные (500+, 98%, 5 лет) выпадают наружу.

**Причина:** `h4` заголовки ("Лет опыта", "Проектов" и т.д.) — это тоже `<!-- wp:heading -->` с параметром `level:4`. Скрипт воспринимает их как границу новой секции.

**Решение:** не определять границы секций автоматически. Только:
- Ручное указание точной позиции вставки
- Или оборачивание уже готового известного куска контента

## 🔥 COVER FULL-WIDTH НА МОБИЛЬНОМ

Cover блоки с `align: "full"` на мобильном могут не растягиваться на всю ширину из-за padding родительского контейнера.

**CSS для sections.css:**
```css
@media (max-width: 781px) {
    .wp-block-cover.alignfull {
        width: 100vw !important;
        max-width: none !important;
        margin-left: calc(-50vw + 50%) !important;
        margin-right: calc(-50vw + 50%) !important;
        border-radius: 0 !important;
    }
}
```

## 🎯 COVER + SLIDER паттерн

Обёртка слайдера в Cover блок:

```html
<!-- wp:cover {"overlayColor":"accent","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px">
  <span class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">
    <!-- wp:heading {"level":3,"style":{"color":{"text":"#ffffff"}}} -->
    <h3 class="wp-block-heading" style="color:#ffffff">🎯 Cover + Слайдер gbm-slider</h3>
    <!-- /wp:heading -->
    <!-- wp:group {"className":"gbm-slider swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
    <div class="wp-block-group gbm-slider swiper">...</div>
    <!-- /wp:group -->
  </div>
</div>
<!-- /wp:cover -->
```

## 📄 СОЗДАНИЕ НОВОЙ СТРАНИЦЫ ИЗ ИСХОДНОГО ТЕКСТА

Когда нужно создать новую страницу из внешнего исходного текста (старый сайт, статья, материалы клиента) с использованием GBM-блоков:

### Workflow

1. **Получить исходный текст** — curl страницы источника или прочитать файл
2. **Спланировать структуру** — разбить на секции (хиро, о школе, форматы, уровни, отзывы, FAQ, CTA)
3. **Написать Gutenberg-разметку** в файле на диске (полные HTML-комментарии блоков)
4. **Создать страницу через wp-cli** с помощью stdin pipe (избегая shell escaping проблем)

### Создание через stdin (рекомендуется)

```bash
# Записать пост-контент в файл на хосте
cat > /tmp/new-page.html << 'ENDOFCONTENT'
<!-- wp:group ... -->...<!-- /wp:group -->
ENDOFCONTENT

# Скопировать в контейнер
scp -i ~/.ssh/id_ed25519 /tmp/new-page.html root@172.17.0.1:/tmp/

# Создать страницу — pipe со stdin (избегает shell escaping)
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i wp-demo wp --allow-root post create \
    --post_type=page \
    --post_title='Название страницы' \
    --post_status=publish" < /tmp/new-page.html
```

**⚠️ Почему не `--post_content="$(cat file)"`:**  
Shell экранирует кавычки, доллары и обратные слеши в HTML/Gutenberg-разметке, ломая структуру. `docker exec -i ... < file` передаёт байты напрямую в stdin контейнера, минуя shell.

### Создание через файл внутри контейнера (альтернатива)

Если нужно дважды использовать контент (dry-run + publish):

```bash
# Копировать в контейнер
docker cp /tmp/new-page.html wp-demo:/tmp/

# Создать страницу внутри контейнера из файла
docker exec wp-demo wp --allow-root post create \
  --post_type=page \
  --post_title='Название' \
  --post_status=publish \
  --post_content="$(cat /tmp/new-page.html)"
```

**Шаг после создания — установить шаблон страницы:**

Для landing-страниц (полноэкранных, без сайдбара) установи шаблон `page-landing.php`:

```bash
docker exec wp-demo wp --allow-root post meta update {ID} _wp_page_template page-landing.php
```

Если нужна обычная страница с сайдбаром — пропусти этот шаг (по умолчанию `page.php`).

**🚨 Pitfall: НЕ ставить новую страницу как главную без явной просьбы**

Когда пользователь просит «сделай страницу из этого текста» — создавай её как **отдельную страницу**, НЕ меняй `page_on_front`. 

Замена главной (front page) делается только по прямому указанию: «сделай эту страницу главной» или «поставь на главную». Даже если новая страница похожа на лендинг — это не значит что её надо ставить на главную.

Если ошибся и поставил новую страницу как главную:
```bash
docker exec wp-demo wp --allow-root option update page_on_front {OLD_FRONT_PAGE_ID}
```

**Проверка после создания:**
```bash
# Проверить, что контент сохранился (должен быть > 1000 байт)
docker exec wp-demo wp --allow-root post get {ID} --field=post_content | wc -c

# Проверить, что GBM-классы видны на фронте
curl -sL http://site.com/?page_id={ID} | grep -oP 'gbm-grid-2-mob|gbm-slider-3|gbm-template-card' | sort | uniq -c
```

### Структура типовой страницы (паттерн Ace Tennis)

При создании страницы из исходного текста школы/клуба/услуги используй эту архитектуру блоков.

**Ключевой принцип:** каждая секция — отдельный Cover блок. Никаких Group блоков на верхнем уровне.
Чередование: brand-darker → white → brand-lighter → white → brand-lighter → white → …

| Секция | Cover (фон) | Внутренняя сетка | Классы |
|--------|-------------|-----------------|--------|
| Хиро | brand-darker | Group (flex, center) | — |
| О школе + Ценности | white | `gbm-grid-2-mob` | `gbm-template-card` |
| Направления | brand-lighter | `gbm-grid-2-mob` | `gbm-template-card` |
| Форматы | white | `gbm-slider-mob` | `gbm-template/card` |
| Уровни (таблица) | brand-lighter | core/table | — |
| Выбор формата | white | Group (grid, 2 col, без mob-класса) | `gbm-template-card` |
| Видео | brand-lighter | `gbm-grid-2-mob` | `gbm-template-card` |
| Комьюнити | white | `gbm-slider-mob` | `gbm-template/card` |
| Правила | brand-lighter | `gbm-slider-mob` | `gbm-template/card` |
| Отзывы | white | `gbm-reviews gbm-slider-3` | card |
| FAQ | brand-lighter | Group (vertical, border-bottom) | — |
| CTA | brand-darker | Group (flex, center) | — |

**Важно:** gbm-template-card и gbm-template/card — разные сущности. Первый — CSS-класс на wp:group, второй — кастомный блок. Оба работают.

### 🚨 Pitfall: brand-lighter фоны не нравятся клиенту

Фёдор явно сказал: «Мне не нравятся серо-синие фоны». `brand-lighter` (`#e1eaf4`) — это серо-синий оттенок, который выглядит «дёшево» и «как-то не очень».

**Правило:** для секций используй только:
- `brand-darker` (тёмно-синий) — для хиро, CTA, акцентных секций
- `white` (белый) — для всех контентных секций (текст, карточки, таблицы, FAQ)
- **Никогда не используй `brand-lighter`** как фоновый цвет для секций

Если нужен акцентный фон между секциями — используй чередование white / brand-darker (с картинкой) / white, без brand-lighter.

### CTA блоки с фоновой картинкой + тёмный оверлей

Для контрастных CTA-секций используй Cover блок с `url` (фоновое изображение), `dimRatio: 70` и `overlayColor: "brand-darker"`:

```html
<!-- wp:cover {"url":"https://example.com/image.jpg","dimRatio":70,"overlayColor":"brand-darker","isUserOverlayColor":true,"style":{"spacing":{"padding":{"top":"var:preset|spacing|xl","bottom":"var:preset|spacing|xl"}}},"layout":{"type":"constrained"}} -->
<div class="wp-block-cover" style="padding-top:var(--wp--preset--spacing--xl);padding-bottom:var(--wp--preset--spacing--xl)">
  <span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-70 has-background-dim"></span>
  <img class="wp-block-cover__image-background" alt="" src="https://example.com/image.jpg" data-object-fit="cover"/>
  <div class="wp-block-cover__inner-container">
    <!-- контент CTA: заголовок, текст, кнопки -->
  </div>
</div>
<!-- /wp:cover -->
```

Параметры:
- `url` — ссылка на фоновое изображение (из оригинального сайта клиента)
- `dimRatio: 70` — 70% непрозрачности оверлея (хорошо затемняет, текст читается)
- `overlayColor: "brand-darker"` — тёмно-синий оверлей
- Текст внутри — белый (`has-white-color`) или accent-light для акцентов

### 🚨 Pitfall: 42KB+ post_content может обрезаться

WordPress post_content — поле `longtext` (4GB лимит), но `wp-cli` через stdin может иметь ограничения shell/terminal. Для страниц >50KB:
- Разбей на части и создавай по секциям
- Или используй `docker cp` + внутри-контейнерный подход с PHP `wp_update_post()`

### 🚨 Правило: каждая секция — внутри Cover блока

Все секции страницы должны быть обёрнуты в `<!-- wp:cover -->` блок. Никаких голых `<!-- wp:group -->` на верхнем уровне.

**Чередование фонов:**
- `brand-darker` (тёмный) — для хиро и CTA (контрастные акцентные секции)
- `white` (белый) — для контентных секций (текст, карточки)
- `brand-lighter` (светло-голубой) — для акцентных секций с фоном

```html
<!-- wp:cover {"overlayColor":"white","isUserOverlayColor":true,"isDark":false,"style":{"spacing":{"padding":{"top":"var:preset|spacing|xl","bottom":"var:preset|spacing|xl"}}},"layout":{"type":"constrained"}} -->
<div class="wp-block-cover is-light" style="padding-top:var(--wp--preset--spacing--xl);padding-bottom:var(--wp--preset--spacing--xl)">
  <span aria-hidden="true" class="wp-block-cover__background has-white-background-color has-background-dim-100 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">
    <!-- контент секции здесь -->
  </div>
</div>
<!-- /wp:cover -->
```

Параметры для всех Cover блоков:
- `padding-top`/`padding-bottom`: `var:preset|spacing|xl` (clamp(48px, 4vw, 72px))
- `isDark: false` для светлых фонов (white, brand-lighter) — иначе текст может быть белым
- `isDark` не указывать (по умолчанию true) для тёмных фонов (brand-darker)
- `layout: {"type":"constrained"}` — даёт правильный max-width

### 🚨 Правило: всегда используй сетки (grid layout)

WordPress Group блоки с `layout: {"type":"grid"}` предпочтительнее Columns. Grid сам распределяет дочерние элементы, на мобильном схлопывается в 1 колонку (по умолчанию), карточки stretch на всю высоту.

Для мобильных сеток:
- `gbm-grid-2-mob` — 2 колонки на мобильном (для короткого контента: теги, иконки, цифры)
- `gbm-slider-mob` — 3+ колонки на десктопе, слайдер на мобильном
- plain grid без класса — 2+ колонки на десктопе, 1 колонка на мобильном (дефолт WP)

**Важно:** `gbm-grid-2-mob` на мобильном дробит экран пополам. Если текста много — он обрежется/наедет. Используй `gbm-grid-2-mob` только для короткого контента (списки тегов, заголовки + иконки). Для текстовых карточек — обычный grid layout без мобильного класса, WP сам сделает 1 колонку на мобильном.

### 🚨 Pitfall: после создания проверяй ВСЕ секции

```bash
# Быстрая проверка без браузера
curl -sL http://site.com/ | grep -oP 'gbm-[a-z0-9-]+' | sort | uniq -c | sort -rn
# Должны быть: gbm-template-card, gbm-grid-2-mob, gbm-slider-*, gbm-reviews
```

Если каких-то классов нет — значит блоки не распарсились (обычно проблема с `--` в комментариях, заменённых на тире `—`).

## ⚠️ БЭКАП ВНУТРИ КОНТЕЙНЕРА

Файлы, созданные через `setsid ssh` в `/tmp/` на хосте, **не сохраняются** между SSH сессиями. Каждая `setsid` — новый процесс с новым `/tmp`.

**Правильный бэкап — внутри Docker-контейнера:**
```bash
# ✅ Живёт, пока жив контейнер
docker exec wp-demo sh -c "wp post get 111 --field=post_content > /tmp/page111_bak.txt"

# или через PHP:
docker exec wp-demo php -r "file_put_contents('/tmp/page111_bak.txt', get_post(111)->post_content);"
```

**Проверка:**
```bash
docker exec wp-demo sh -c "wc -c /tmp/page111_bak.txt"
```

| Симптом | Причина | Решение |
|---|---|---|
| Слайды съехали влево | Layout `constrained` у Group блока | В редакторе → Block → Layout → сменить на Flex |
| Cover блок чёрный | `overlayColor` есть, `dimRatio` нет | Добавить `dimRatio: 20` |
| Все слайды видны сразу | `slidesPerView='auto'` на мобильном | В JS: base.slidesPerView = 1 |
| Slider не инициализирован | Файл frontend.js повреждён при передаче | Сверить md5, восстановить из .bak |
| HTML-комментарии видны как текст | `-->` удалён из post_content | Восстановить из ревизии |
| Scroll-блоки без scroll-snap | CSS файл перезаписан, потеряны стили | Восстановить из .bak CSS |
| bm-card-gradient не отображается | Класс `bm-card-gradient` на core/group, а ищется как core/cover | Проверить blockName блока |
| После правки контента страница пустая | serialize_blocks() сломал структуру | Восстановить из ревизии: `wp post get REV_ID --field=post_content | wp post update 111 --post_content=/dev/stdin` |
| PHP str_replace не нашёл блок | Gutenberg отформатировал блок иначе — одной строкой вместо многострочной, без атрибута `{"level":2}` или с другим порядком атрибутов | Прочитать post_content через `docker exec wp-demo php -r "echo get_post(ID)->post_content;"`, скопировать точный фрагмент. Не додумывать формат |
| Пользователь говорит «это старая страница, мы работаем с другой» | Создана новая страница, старый URL неактуален | Запросить список всех страниц: `docker exec wp-demo php -r "require_once '/var/www/html/wp-load.php'; \$pages = get_posts(['post_type'=>'page','post_status'=>'publish','numberposts'=>-1]); foreach(\$pages as \$p) echo \$p->ID.'|'.\$p->post_title.'|'.\$p->post_name.\"\\n\";"` — показать пользователю для выбора. Не угадывать. |
| Пропали кнопки Next/Prev | CSS скрыл `.swiper-button-next/prev` или в JS не создались | Проверить addSliderUI и CSS |

## 🧱 Bento Grid — архитектура (Cover → Grid → gbm-template/card)

Бенто-грид строится по схеме: **один Cover → два Group(grid) → карточки gbm-template/card**.

### Полная структура (с Gutenberg-комментариями)

```html
<!-- wp:cover {"overlayColor":"accent","isUserOverlayColor":true,"isDark":false,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover is-light">
  <span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-100 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">

    <!-- Grid 1 — обычная сетка (без скролла) -->
    <!-- wp:group {"style":{"spacing":{"padding":{"top":"30px","bottom":"30px"}}},"layout":{"type":"grid","columnCount":3}} -->
    <div class="wp-block-group" style="padding-top:30px;padding-bottom:30px">

      <!-- Карточка на 2 колонки -->
      <!-- wp:gbm-template/card {"style":{"layout":{"columnSpan":2,"rowSpan":4}}} -->
      <!-- wp:heading {"level":3} -->
      <h3 class="wp-block-heading">Большая карточка</h3>
      <!-- /wp:heading -->
      <!-- wp:paragraph -->
      <p>Описание</p>
      <!-- /wp:paragraph -->
      <!-- /wp:gbm-template/card -->

      <!-- Карточка на 1 колонку -->
      <!-- wp:gbm-template/card {"style":{"layout":{"columnSpan":1,"rowSpan":4}}} -->
      <!-- wp:heading {"level":3} -->
      <h3 class="wp-block-heading">Малая карточка</h3>
      <!-- /wp:heading -->
      <!-- wp:paragraph -->
      <p>Описание</p>
      <!-- /wp:paragraph -->
      <!-- /wp:gbm-template/card -->

    </div>
    <!-- /wp:group -->

    <!-- Grid 2 — слайдер на мобильном -->
    <!-- wp:group {"className":"gbm-slider-mob","layout":{"type":"grid","columnCount":3},"acetMobileMode":"slider"} -->
    <div class="wp-block-group gbm-slider-mob">

      <!-- 6 карточек с разными columnSpan/rowSpan -->
      <!-- wp:gbm-template/card {"style":{"layout":{"columnSpan":1,"rowSpan":4}}} -->
      ...
      <!-- /wp:gbm-template/card -->

    </div>
    <!-- /wp:group -->

  </div>
</div>
<!-- /wp:cover -->
```

### Параметры gbm-template/card

Атрибуты блока (в JSON `<!-- wp:gbm-template/card {...} -->`):

| Атрибут | Описание | Пример |
|---------|----------|--------|
| `style.layout.columnSpan` | Сколько колонок грида занимает | `1`, `2` |
| `style.layout.rowSpan` | Сколько рядов грида занимает | `1`, `3`, `4` |
| `className` | CSS-классы | `has-background has-black-background-color` |
| (inline style) | Фоновое изображение | `background-image: url(...)` |

Дополнительно (карточка с оверлеем на фоновом изображении):
```html
<!-- wp:gbm-template/card {"style":{"layout":{"columnSpan":2,"rowSpan":4}}} -->
<div class="wp-block-gbm-template-card has-background has-black-background-color wp-container-content-58b5c6c2"
     style="background-image: url(...);background-size: cover;">
  <div class="wp-block-gbm-template-card__overlay" style="background-color: #1e1515;opacity: 0.4;" aria-hidden="true"></div>
  <div class="wp-block-gbm-template-card__inner">
    ...
  </div>
</div>
<!-- /wp:gbm-template/card -->
```

### Параметры Group второго грида (слайдер)

```json
{
  "className": "gbm-slider-mob",
  "layout": {
    "type": "grid",
    "columnCount": 3
  },
  "acetMobileMode": "slider"
}
```

- `className: "gbm-slider-mob"` — активирует слайдер только на мобильном (CSS + JS)
- `acetMobileMode: "slider"` — кастомный атрибут для редактора (режим слайдера)
- layout grid с columnCount=3 — 3 колонки на десктопе

### 🚨 Pitfall: не копировать через `content.rendered`

При копировании структуры с одной страницы на другую через REST API:
- ❌ `content.rendered` — теряет Gutenberg-комментарии → Classic Block
- ✅ `content.raw` с `?context=edit` — сохраняет все комментарии → корректные блоки

Подробнее: `wordpress-content-editing-methods` → `references/copy-page-structure-via-rest.md`

### 🚨 Pitfall: когда копируешь структуру — НЕ изобретай

**Главное правило:** существующая рабочая страница — это спецификация. Если пользователь говорит «повтори то, что уже есть», не меняй:
- Количество групп/гридов внутри Cover
- Классы (не заменяй `gbm-slider-mob` на `scroll-row bento-grid-mobile` — это разные механизмы)
- Порядок карточек
- Размеры карточек (columnSpan/rowSpan)

Ошибка этого сеанса: на bento-grid-demo я заменил структуру — вместо одного Cover → Grid1 + Grid2 сделал два отдельных Cover, и вместо `gbm-slider-mob` использовал `scroll-row bento-grid-mobile`. Пользователь: «Создал не то. Нужно пытаться повторить то что уже есть».

**Workflow:** получи `content.raw` с `context=edit` со страницы-образца → модифицируй ТОЛЬКО текст и (если явно попросили) классы → PUT в целевую страницу. Не перестраивай архитектуру.

### 🚨 Pitfall: Grid 1 без `landing-grid-scroll` может не схлопнуться на мобильном

CSS-правила мобильного схлопывания (в `gutenberg-styles.css`) используют селектор:

```css
#primary .entry-content .is-layout-grid:not(.bento-grid-mobile) {
  grid-template-columns: minmax(0, 1fr);
}
```

Селектор требует родительский элемент `#primary`. Если `<main>` не имеет `id="primary"` или вёрстка страницы иная — правило не срабатывает, и Grid 1 остаётся многоколоночным. На мобильном карточки не помещаются и обрезаются справа.

**Решение:** добавь класс `landing-grid-scroll` на Grid 1. Он тоже участвует в мобильном схлопывании и не добавляет поведения скролла по умолчанию (только если нет класса `scroll-row`):

```css
#primary .entry-content .landing-grid-scroll.is-layout-grid:not(.bento-grid-mobile) {
  grid-template-columns: minmax(0, 1fr);
}
```

Без `landing-grid-scroll` Grid 1 полагается только на селектор `.is-layout-grid:not(.bento-grid-mobile)`, который может не сработать без `#primary`.

## 🧩 core/accordion — правильная HTML-структура

Аккордеон состоит из вложенных блоков: `accordion` → `accordion-item` → (`accordion-heading` + `accordion-panel`).

**Правильная структура каждого блока:**

### core/accordion (контейнер)
```html
<!-- wp:accordion {"autoclose":true} -->
<div class="wp-block-accordion">
  <!-- accordion-item блоки здесь -->
</div>
<!-- /wp:accordion -->
```

### core/accordion-item
```html
<!-- wp:accordion-item -->
<div class="wp-block-accordion-item">
  <!-- accordion-heading + accordion-panel -->
</div>
<!-- /wp:accordion-item -->
```

### 🚨 `data-wp-interactive` — обязателен на ВСЕХ 4 блоках аккордеона

Все 4 блока аккордеона (`core/accordion`, `core/accordion-item`, `core/accordion-heading`, `core/accordion-panel`) имеют `supports.interactivity: true` в `block.json`. Это значит, что `useBlockProps.save()` добавляет `data-wp-interactive="core/{block-name}"` в HTML-обёртку каждого блока. **Без этого атрибута блок будет invalid.**

```html
<div class="wp-block-accordion" data-wp-interactive="core/accordion">
  <div class="wp-block-accordion-item" data-wp-interactive="core/accordion-item">
```

### core/accordion-heading — КРИТИЧНО: HTML должен совпадать с save()
```html
<!-- wp:accordion-heading {"title":"Текст вопроса","level":3} -->
<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-1"><span class="wp-block-accordion-heading__toggle-title">Текст вопроса</span></button></div>
<!-- /wp:accordion-heading -->
```

**🔥 Критично:** HTML-обёртка ДОЛЖНА быть именно такой:
- `<div class="wp-block-accordion-heading">` (НЕ `<h3 class="...">`)
- Внутри: `<button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-N">`
- Внутри кнопки: `<span class="wp-block-accordion-heading__toggle-title">Текст</span>`

Зарегистрированный блок `core/accordion-heading` сохраняет HTML именно в таком формате. Gutenberg ищет текст по селектору `.wp-block-accordion-heading__toggle-title` — если его нет, блок помечается как invalid.

**Ошибка (невалидно):**
```html
<h3 class="wp-block-accordion-heading">Текст вопроса</h3>
```
→ Gutenberg не может найти `.__toggle-title`, блок invalid.

**Исправление через PHP (11+ элементов):**
```php
$counter = 0;
$content = preg_replace_callback(
    '/<!-- wp:accordion-heading \{.*?"title":"([^"]+).*?level":(\d+).*?\} -->\s*<h(\d) class="wp-block-accordion-heading">([^<]+)<\/h\d>\s*<!-- \/wp:accordion-heading -->/s',
    function($m) use (&$counter) {
        $counter++;
        return '<!-- wp:accordion-heading {"title":"' . $m[1] . '","level":' . $m[2] . '} -->' . "\n" .
               '<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-' . $counter . '"><span class="wp-block-accordion-heading__toggle-title">' . $m[4] . '</span></button></div>' . "\n" .
               '<!-- /wp:accordion-heading -->';
    },
    $content
);
```

### core/accordion-panel
```html
<!-- wp:accordion-panel -->
<div class="wp-block-accordion-panel">
  <!-- вложенные блоки (обычно paragraph) -->
</div>
<!-- /wp:accordion-panel -->
```

### 🚨 Pitfall: аккордеон сгенерированный не через Gutenberg

Весь аккордеон может быть создан через PHP-скрипт или скопирован со старого сайта. В этом случае HTML-обёртки почти наверняка не совпадают с save()-функциями зарегистрированных блоков.

**Признак:** в редакторе все accordion-heading блоки показывают «Этот блок содержит неожиданный или невалидный контент».

**Решение:** заменить `<h3 class="wp-block-accordion-heading">...` на правильную структуру с `button` + `span.__toggle-title` через PHP `preg_replace_callback` (см. выше).

## 🔥 Cover block: dimRatio и has-background-dim-X

**Проблема:** Cover блок помечается как invalid, если CSS-класс `has-background-dim-X` не соответствует значению атрибута `dimRatio`.

**Механизм проверки Gutenberg:**
1. Атрибут `dimRatio` хранится в JSON комментария блока (default: 100)
2. HTML-класс `has-background-dim-10` парсится как `dimRatio: 10`
3. Если значение в комментарии (или дефолтное 100) не совпадает с классом — блок invalid

**Пример невалидного блока:**
```html
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true} -->
<div class="wp-block-cover"><span ... class="has-background-dim-10 has-background-dim"></span>...
<!-- /wp:cover -->
```
→ `dimRatio` в комментарии не указан (default: 100), но HTML имеет `dim-10` → mismatch.

**Два способа исправить:**

| Вариант | Изменение |
|---------|-----------|
| 1. Добавить `dimRatio` в комментарий | `<!-- wp:cover {"dimRatio":10,"overlayColor":"brand-darker",...} -->` |
| 2. Сменить класс на `has-background-dim-100` | `class="has-background-dim-100 has-background-dim"` |

Вариант 1 предпочтительнее, если реально нужна полупрозрачность. Вариант 2 — если `dim-10` был случайным (скопирован с другого блока).

**Проверка:** все cover'ы с `dim-10` должны иметь `"dimRatio":10` в комментарии, с `dim-100` — не обязательно (дефолт).

### 🚨 Pitfall: `isUserOverlayColor` должен быть явно указан

Для core/cover блоков с кастомным `overlayColor` атрибут `isUserOverlayColor: true` должен быть явно в JSON комментария:

```html
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"dimRatio":10,"layout":{"type":"constrained"}} -->
```

Без `isUserOverlayColor` Gutenberg может не распознать цвет как пользовательский и пометить блок invalid.

### 🚨 Pitfall: `layout` в атрибутах cover

`layout: {"type":"constrained"}` — обязательный атрибут для cover секций. Без него cover может вести себя неправильно на десктопе (растягивается на всю ширину без ограничения контента).

## 🔍 Диагностика invalid блоков

Когда пользователь сообщает о невалидных блоках в редакторе:

### 1. PHP-проверка — parse_blocks()
```php
$blocks = parse_blocks(get_post(ID)->post_content);
foreach ($blocks as $i => $b) {
    if ($b['blockName'] === null) {
        echo "Block #$i: RAW (unparsed)\n";
    }
}
```
Все блоки с `blockName === null` — нераспознанные.

### 2. Проверка вложенных блоков
```php
foreach ($blocks as $i => $b) {
    if (!empty($b['innerBlocks'])) {
        foreach ($b['innerBlocks'] as $j => $ib) {
            if ($ib['blockName'] === null) {
                echo "Inner #$i.$j: RAW in " . $b['blockName'] . "\n";
            }
        }
    }
}
```

### 3. Проверка закрытия блоков
```bash
docker exec wp-demo php -r '
require "/var/www/html/wp-load.php";
$c = get_post(ID)->post_content;
preg_match_all("/<!-- wp:([^\s\/]+)/", $c, $o);
preg_match_all("/<!-- \/wp:([^\s\/]+)/", $c, $cl);
foreach (array_count_values($o[1]) as $type => $count) {
    $close = isset($cl[1]) ? (array_count_values($cl[1])[$type] ?? 0) : 0;
    if ($count !== $close) echo "MISMATCH: $type opens=$count closes=$close\n";
}
'
```

### 4. Проверка HTML-обёртки (главная причина invalid)
Сравни innerHTML блока с тем, что производит `save()` зарегистрированного блока. Простейший способ — вставить свежий блок через редактор, сохранить страницу, прочитать innerHTML через parse_blocks(), сравнить с проблемным.

**🔥 Важно: parse_blocks() НЕ показывает клиентскую валидацию.** `parse_blocks()` на сервере парсит HTML-комментарии и возвращает структуру блоков. Он НЕ запускает JS-функцию `save()`. Блок может:
- ✅ Корректно парситься на сервере (blockName !== null)
- ❌ Показываться как invalid в редакторе (HTML не совпадает с `save()`)

Для dynamic блоков (render_callback) `save()` обычно возвращает минимальный wrapper без layout-классов, которые добавляются render_callback-ом. При создании контента через `wp_insert_post()` используй такой же минимальный wrapper.

### 5. Сравнение с эталоном (самый надёжный метод)
Создай тестовую страницу с одним экземпляром проблемного блока через `wp_insert_post()`, прочитай сохранённый `post_content` — это эталонный формат. Сравни с проблемным контентом. Если форматы идентичны, а редактор всё равно показывает invalid — это баг Gutenberg или плагина/темы.

**Типичные причины invalid блоков (по опыту):**
| Блок | Ошибка | Исправление |
|------|--------|-------------|
| `core/accordion-heading` | `<h3>` вместо `<div><button><span>` | См. раздел Аккордеон |
| `core/cover` | `dim-10` без `dimRatio:10` | Добавить `dimRatio` или сменить класс |
| `core/cover` | Пропущен `has-background-dim` класс | Добавить класс |
| `core/group` с grid | Неправильный layout JSON | Проверить `"type":"grid"` |
| Любой блок | Лишние/пропущенные CSS-классы в HTML | Сверять с save() |

## 🚨 Аварийное восстановление

Если страница сломалась:

```bash
# 1. Найти последнюю рабочую ревизию
wp db query "SELECT ID, LENGTH(post_content) FROM wp_posts WHERE post_parent={ID} AND post_type='revision' ORDER BY ID DESC LIMIT 10"

# 2. Восстановить из ревизии с наибольшим размером (>1000)
wp post get {REV_ID} --field=post_content > /tmp/restore.txt
SIZE=$(wc -c < /tmp/restore.txt)
if [ $SIZE -gt 1000 ]; then
  wp post update {ID} --post_content="$(cat /tmp/restore.txt)"
fi
```

Если revision тоже пустая — последний шанс: проверить все revisions MySQL запросом.
