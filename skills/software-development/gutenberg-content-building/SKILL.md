---
name: gutenberg-content-building
description: Как правильно создавать контент из блоков Gutenberg на wp-demo. Формат HTML-комментариев, настройки layout, кастомные классы (bm-*, gbm-*), Cover блоки, Columns. Чтобы НЕ ломать страницу.
---

# Gutenberg Content Building

## 🎯 Цель
Создавать и редактировать контент WordPress-страниц так, чтобы ничего не ломалось. Никаких PHP-скриптов, только Gutenberg редактор через браузер или строго проверенные операции.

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
