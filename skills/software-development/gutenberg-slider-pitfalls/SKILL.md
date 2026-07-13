---
name: gutenberg-slider-pitfalls
description: Правила и грабли по работе со слайдерами (gbm-slider), Gutenberg layout, Cover блоками, Swiper и CSS grid/flex на wp-demo. Включает workflow управленца, приоритет Gutenberg-настроек над CSS, запрет фиксированных значений.
---

# Gutenberg + Слайдеры — Правила, Грабли и Workflow

## 🏗️ ФИЛОСОФИЯ ПОДХОДА (предпочтения Фёдора)

1. **Gutenberg layout — первичен, CSS — вторичен.** Сначала менять настройки layout в post_content (flex→grid, columnCount), потом уже CSS. Не лезть в CSS, если можно решить через редактор.
2. **Никаких фиксированных значений.** Ни `height: 300px`, ни `min-height: 250px`. Только структурное растяжение: grid сам делает ячейки одной высоты, flex stretch растягивает детей.
3. **!important — только для inline-стилей.** Когда в HTML стоит `style="min-height:250px"` — только !important перебьёт. Во всех остальных случаях — специфичность селекторов (2-3 класса).
4. **Hermes = управленец, subagent = программист.** Фёдор ожидает, что Hermes делегирует техническую работу программистам, а сам координирует и проверяет результат. Не делать CSS-правки самому в tool call.
5. **Один программист → один файл.** Не параллелить subagents на один и тот же файл — они не видят правки друг друга, результат — мусор/corruption.

---

## 🚨 ТОП-12 ГРАБЛЕЙ

### 1. Cover блоки в слайдерах — inline min-height побеждает CSS
**Симптом:** Cover блок (`.wp-block-cover`) внутри слайдера не растягивается на всю высоту, остаётся 250px.
**Причина:** В post_content инлайн-стиль `style="min-height:250px"`. CSS-правила без `!important` НЕ перебивают инлайн.
**Решение (предпочтительное):** Перевести контейнер на Gutenberg grid layout — grid сам растягивает ячейки, Cover наследует высоту строки.
**Решение (CSS, если grid недоступен):** Только `!important` перебивает инлайн:
```css
.gbm-slider .wp-block-cover { min-height: 100% !important; }
```

### 2. WordPress is-layout-flex перебивает display:grid
**Симптом:** Поставил `.gbm-scroll { display: grid }`, а в браузере всё равно flex.
**Причина:** WordPress добавляет класс `.is-layout-flex` с `display:flex`. Один класс против одного — побеждает порядок (WordPress загружает CSS после плагина).
**Решение:** Селектор с 2 классами или изменение layout в post_content на grid.

### 3. is-layout-flex ставит align-items: center
**Симптом:** Дети flex-контейнера не растягиваются.
**Причина:** WordPress `.is-layout-flex { align-items: center }`.
**Решение:** Явно `align-items: stretch` с селектором в 2+ класса.

### 4. height: 100% в flex-row циклически ломается
**Симптом:** Дети flex-row с `height: 100%` не растягиваются.
**Причина:** В flex-row высота контейнера = max child, `height: 100%` от контейнера = циклическая зависимость → auto.
**Решение:** Использовать `display: grid; grid-auto-flow: column; grid-auto-columns: 1fr` вместо flex.

### 5. ::after на swiper-wrapper создаёт лишний слайд
**Симптом:** В Swiper на мобильном показывает N+1 слайд (пустой).
**Причина:** CSS псевдоэлемент `.swiper-wrapper::after` с `display:block` попадает как дополнительный flex-ребёнок Swiper.
**Решение:** Не добавлять `::after` на `swiper-wrapper`, если он используется Swiper'ом.

### 6. Изменение post_content через wp-cli — ВСЕГДА backup
**Симптом:** После `wp post update --post_content="..."` страница пустая или битая.
**Решение:**
```bash
# 1. Бэкап
docker exec wp-demo wp post get {ID} --field=post_content > /tmp/backup_{ID}.html
wc -c /tmp/backup_{ID}.html  # запомнить размер!

# 2. Обновить
docker exec wp-demo wp post update {ID} --post_content="$(cat /tmp/new_content.html)"

# 3. Проверить размер ПОСЛЕ (должен быть близок)
docker exec wp-demo wp post get {ID} --field=post_content | wc -c
```

### 7. Несколько subagents на один файл — гарантированный мусор
**Симптом:** Второй программист перетирает изменения первого, или в CSS попадает мусор.
**Причина:** Subagents не видят контекст друг друга.
**Решение:** ОДИН subagent = ВСЕ изменения одного файла. Не параллелить на файлы.

### 8. JSON в HTML атрибутах — грязные кавычки
**Решение:** Всегда через htmlspecialchars + json_encode:
```php
echo 'data-options="' . htmlspecialchars(json_encode($data), ENT_QUOTES) . '"';
```

### 9. После делегации — ОБЯЗАТЕЛЬНО проверить результат
**Правило:** После того как subagent отрапортовал "done", Hermes ПРОВЕРЯЕТ сам:
1. browser_navigate на страницу (не пустая?)
2. browser_console: измерить высоты/структуру
3. browser_vision: скриншот (не пустая, карточки ровные?)
4. Если сломано — восстановить из бэкапа, переделегировать с уточнениями

### 10. Subagent результат VS реальность — не доверять на слово
**Симптом:** Subagent пишет "Всё ок, файл изменён", а на деле страница пустая или файл не тронут.
**Правило:** Всегда проверять file modification + browser. Subagent может врать или ошибаться.

### 11. Cover + !important на мобильном ломает Cover везде
**Симптом:** Добавил `min-height: 100% !important` на Cover в слайдере — и Cover блоки вне слайдера схлопнулись.
**Причина:** Селектор слишком широкий.
**Решение:** Ограничивать селектор конкретным слайдером: `.gbm-scroll .wp-block-cover` (не просто `.wp-block-cover`).

### 12. После отката бэкапа — проверить страницу визуально
**Симптом:** Восстановил post_content и CSS из бэкапов, страница пустая.
**Решение:** После любого отката: browser_navigate + browser_vision. Если пусто — возможна проблема с кэшем или бэкап тоже битый.

### 13. gbm-slider-mob: JS не запускается на десктопе — CSS для `.swiper-*` классов мёртвый код
**Симптом:** На десктопе gbm-slider-mob показывает только 1 карточку в grid, или карточки разной высоты, или CSS-правила для `.swiper-wrapper` не работают.
**Причина:** `gutenberg-scripts.js` → `isSwiperMode()` проверяет `gbm-slider-mob` только при `mobileMediaQuery.matches` (max-width: 767px). На десктопе Swiper-структура НЕ СОЗДАЁТСЯ. Ни `.swiper-wrapper`, ни `.swiper-slide` НЕ СУЩЕСТВУЮТ в DOM на десктопе.
**Следствие:** CSS-правила `.gbm-slider-mob .swiper-wrapper { ... }` и `.gbm-slider-mob .swiper-slide { ... }` на desktop — мёртвый код. Они НИЧЕГО не таргетят.
**Диагностика:** `document.querySelector('.gbm-slider-mob .swiper-wrapper')` → `null` на десктопе (даже при наличии правил в CSS).
**Решение:** Для стилизации gbm-slider-mob на десктопе таргетить REAL DOM-детей, а не Swiper-классы:
```css
.gbm-slider-mob.swiper { display: grid; grid-template-columns: repeat(3, 1fr); }
.gbm-slider-mob.swiper > * { /* прямые карточки, а не swiper-slide */ }
```
Проверять фактические классы детей: `.gbm-slider-mob.swiper > .wp-block-group, .gbm-slider-mob.swiper > .wp-block-cover`.

### 14. `getComputedStyle(gridTemplateColumns)` возвращает разрешённые px
**Симптом:** `getComputedStyle(el).gridTemplateColumns` показывает `"592px 272px 272px"` вместо `"1fr 1fr 1fr"`.
**Причина:** Это нормальное поведение браузера — computed style разрешает `1fr` в пиксели.
**Решение:** Не путать с неправильным CSS. Чтобы проверить, что реально в CSS — читать файл через `cat`/`grep`, не computed style.

### 15. `align-items: center` от `is-layout-flex` ломает stretch даже в CSS Grid
**Симптом:** В Grid-контейнере карточки разной высоты, хотя grid должен stretch.
**Причина:** WordPress Group с `layout: flex` получает `.is-layout-flex { align-items: center }`. Даже при `display: grid`, если не переопределён `align-items` — дети центрируются по вертикали.
**Решение:** Явно `align-items: stretch` с селектором в 2+ класса (не ниже специфичности `is-layout-flex`):
```css
.gbm-slider-mob.swiper { align-items: stretch; }
```

### 17. JS проверяет конкретные имена классов — при переименовании оба слоя должны совпадать

**Симптом:** Слайдер не инициализируется, хотя в DOM есть класс `gbm-slider-3`. Карточки рендерятся как обычная сетка (grid/flex), без Swiper-структуры.

**Причина:** JS-функции `isSwiperMode()` и `buildSwiperOptions()` проверяют конкретные имена классов на DOM-элементе. Если в контенте `gbm-slider-3`, а JS проверяет `slider-pc-3` — функция возвращает `false`, и Swiper не создаётся.

**Где в JS проверяются классы (gutenberg-scripts.js):**
- `isSwiperMode()` — проверяет `gbm-slider`, `gbm-slider-2`, `gbm-slider-3`, `gbm-slider-mob`
- `buildSwiperOptions()` — проверяет `gbm-reviews`, `gbm-slider`, `gbm-slider-2`, `gbm-slider-3`
- `isNativeRail()` — проверяет `gbm-scroll-row`, `gbm-scroll-row-mini`

**Где в CSS нужны те же имена:**
- `css/blocks/reviews.css` — стили для `.gbm-reviews`, `.gbm-reviews-nav`, `.gbm-rev-*`
- `css/blocks/services.css` — `.gbm-services`
- `css/blocks/trust.css` — `.gbm-trust`
- `css/blocks/steps-list.css` — `.gbm-steps-list`
- `css/blocks/details.css` — `.gbm-details-*`

**Диагностика:**
```javascript
// Проверить, находит ли JS слайдер
var el = document.querySelector('.gbm-slider-3');
console.log('element found:', !!el);
console.log('classList:', el ? el.className : 'N/A');
// Проверить имена, которые ищет isSwiperMode:
console.log('has gbm-slider:', el ? el.classList.contains('gbm-slider') : 'N/A');
console.log('has gbm-slider-3:', el ? el.classList.contains('gbm-slider-3') : 'N/A');
```

**Решение:** Убедиться, что имена в JS, CSS и контенте (БД) синхронизированы. См. `wordpress-ops/references/theme-rename-class-migration.md` для полного списка старых и новых классов.

### 19. Переименование префикса (gblocks→gbm-template) ломает JS dot-property names

**Симптом:** Слайдер не инициализируется, в консоли браузера `SyntaxError: Invalid left-hand side in assignment`. JS-файл отрабатывает частично.

**Причина:** При замене префикса `gblocks` → `gbm-template` через sed, **JavaScript dot-property names** (el.gblocksNavContainer) превратились в `el.gbm-templateNavContainer` — с дефисом. В JS `gbm-template` в имени свойства после точки — это вычитание, а не свойство → SyntaxError.

**Оригинал (работает):**
```javascript
el.gblocksNavContainer = navContainer;      // валидный JS
el.gblocksSwiperInstance = swiper;           // валидный JS
```

**После rename (сломано):**
```javascript
el.gbm-templateNavContainer = navContainer;  // SyntaxError! gbm минус template...
el.gbm-templateSwiperInstance = swiper;      // SyntaxError!
el.dataset.gbm-templateSwiperPrepared = '1'; // SyntaxError!
```

**Фикс:** Заменить дефисные имена на camelCase:
```javascript
el.gbmTemplateNavContainer = navContainer;   // ✅
el.gbmTemplateSwiperInstance = swiper;       // ✅
el.dataset.gbmTemplateSwiperPrepared = '1';  // ✅ (dataset camelCase → data-gbm-template-swiper-prepared)
```

**Где может возникнуть:** `el.*`, `this.*` имена с дефисом после точки. `dataset.*` тоже, но dataset camelCase работает корректно.

**Диагностика:**
```bash
# Найти потенциально сломанные JS свойства
grep -nP '\.\w+-\w+' js/*.js | grep -v 'dataset\.\|classList\.\|\.custom-\|swiper-\|button-\|aria-'
```

**Ключевая проверка после rename:**
```bash
# Сравнить backup с новой версией — искать "дефис в имени свойства"
diff <(grep -n '\.gblocks\w*' backup.js) <(grep -n '\.gbm-\w*' new.js)
```

### 20. Вынос стилей слайдера в отдельный CSS-файл — воркфлоу через SSH + SCP + docker cp

Когда слайдер-стили разрастаются в `gutenberg-styles.css`, их следует вынести в отдельный `css/slider.css`:
**Workflow через SSH + Docker:**

```bash
# 1. Создать файл локально
cat > /tmp/slider.css << 'EOF'
/* Slider styles */
...
EOF

# 2. SCP на хост (работает и прямой IP, и Docker gateway)
scp -i ~/.ssh/id_ed25519 /tmp/slider.css root@91.132.57.16:/tmp/
# Альтернатива через Docker gateway: scp -i ~/.ssh/id_rsa ... root@172.17.0.1:/tmp/
ssh root@91.132.57.16 'docker cp /tmp/slider.css wp-demo:/var/www/html/wp-content/themes/gbm-template/css/slider.css'

# 3. Удалить старые стили из gutenberg-styles.css
ssh root@91.132.57.16 'docker exec wp-demo bash -c "cd /var/www/html/wp-content/themes/gbm-template/css && sed -i \\\"476,483d;244,252d;254,370d\\\" gutenberg-styles.css\"'

# 4. Подключить в functions.php после gbm-template-swiper
# Лучше: скопировать файл наружу, отредактировать, скопировать обратно
ssh root@91.132.57.16 'docker cp wp-demo:/var/www/html/wp-content/themes/gbm-template/functions.php /tmp/'
scp -i ~/.ssh/id_ed25519 root@91.132.57.16:/tmp/functions.php /tmp/
# Отредактировать /tmp/functions.php локально
scp -i ~/.ssh/id_ed25519 /tmp/functions.php root@91.132.57.16:/tmp/
ssh root@91.132.57.16 'docker cp /tmp/functions.php wp-demo:/var/www/html/wp-content/themes/gbm-template/functions.php'
```

**Питфолл:** `sed` внутри `docker exec` с double-escaped `$` приводит к поломке PHP. Для `functions.php` (содержит `$`-переменные) — **всегда** копировать наружу, редактировать локально, копировать обратно. Не использовать `sed -i` на PHP-файлах через docker exec.

**Dependencies при подключении:** `slider.css` должен зависеть от `gbm-template-swiper` (Swiper bundle CSS), чтобы каскад работал:
```php
wp_enqueue_style('gbm-template-slider', $theme_uri . '/css/slider.css', array('gbm-template-swiper'), $theme_css_ver);
```

**Симптом:** CSS-правило `.wp-block-gallery { gap: 20px; }` не работает, а в браузере gap = `0.5em` (~8px). Или другое свойство не переопределяется.

**Причина:** WordPress добавляет в `<head>` inline `<style>` блок для каждого блока с уникальным хэш-классом:
```css
.wp-block-gallery.wp-block-gallery-2 {              /* specificity 0,2,0 */
    gap: var(--wp--style--gallery-gap-default, 0.5em);
}
```

Даже если ваш CSS имеет ID-селектор (specificity 0,1,2), если inline стиль загружен ПОЗЖЕ вашего CSS в `<head>` и селекторы равной специфичности — inline побеждает по source order.

**Решение:** Использовать селектор с двумя классами + ID для гарантированного переопределения:
```css
/* specificity 0,2,3 — выше чем .wp-block-gallery.wp-block-gallery-2 (0,2,0) */
#primary .entry-content .wp-block-gallery.wp-block-gallery {
    gap: var(--content-block-gap);
    --wp--style--unstable-gallery-gap: var(--content-block-gap);
}
```

**Диагностика:**
```javascript
// Найти inline-style блок WordPress для конкретного блока
var styleSheets = document.styleSheets;
for (var i = 0; i < styleSheets.length; i++) {
    try {
        var rules = styleSheets[i].cssRules || styleSheets[i].rules;
        for (var j = 0; j < rules.length; j++) {
            if (rules[j].selectorText && rules[j].selectorText.includes('wp-block-gallery-')) {
                console.log(rules[j].selectorText, rules[j].style.gap);
            }
        }
    } catch(e) {}
}
```

**Где проявляется:** Любые блоки с layout-настройками — gallery, columns, group с пользовательскими классами. WordPress автоматически генерирует `.wp-block-{name}-{hash}` правила для gap, width, grid-column и т.д.

### 22. Подключение slider.css в functions.php — НЕ использовать sed на PHP-файлах с `$`

**Проблема:** `sed -i` внутри `docker exec` с double-escaped `$` для PHP-переменных всегда ломается — табуляция пропадает, кавычки теряются, `$` не подставляется (получается `twp_enqueue_style( gbm-template-slider,  . /css/slider.css, array( gbm-template-swiper ),  );` вместо правильной строки).

**✅ Правильный воркфлоу — копировать наружу, редактировать локально, копировать обратно:**

```bash
# 1. Copy from container → host (через SSH)
ssh root@91.132.57.16 'docker cp wp-demo:/var/www/html/wp-content/themes/gbm-template/functions.php /tmp/'
scp -o StrictHostKeyChecking=accept-new -i ~/.ssh/id_ed25519 root@91.132.57.16:/tmp/functions.php /tmp/

# 2. Edit locally (sed на локальной файловой системе — без docker exec)
sed -i '791s/.*/\twp_enqueue_style( ... )/' /tmp/functions.php

# 3. Copy back to host → container
scp -o StrictHostKeyChecking=accept-new -i ~/.ssh/id_ed25519 /tmp/functions.php root@91.132.57.16:/tmp/
ssh root@91.132.57.16 'docker cp /tmp/functions.php wp-demo:/var/www/html/wp-content/themes/gbm-template/functions.php'

# 4. Verify
ssh root@91.132.57.16 'docker exec wp-demo grep "slider" /var/www/html/wp-content/themes/gbm-template/functions.php'
```

**PHP-файлы с `$theme_uri`, `$swiper_css_ver` и т.д. НЕЛЬЗЯ редактировать через `sed` внутри `docker exec` — копировать наружу, править локально, копировать обратно.**

### 21. Gallery gap + caption — стилизация вложенных блоков

**Gallery gap** должен совпадать с grid-gap (`var(--content-block-gap)`) для визуальной унификации.

**Gallery caption** — WordPress уже имеет базовые стили для `has-nested-images`:
```css
.wp-block-gallery.has-nested-images figure.wp-block-image figcaption {
    position: absolute;
    bottom: 0;
    background: linear-gradient(0deg, #0006, #0000);
    font-size: 13px;
    text-align: center;
    padding: 1em;
}
```

Для более аккуратного вида:
```css
#primary .entry-content .wp-block-gallery.has-nested-images figure.wp-block-image figcaption {
    padding: var(--space-2xs) var(--space-xs);  /* 6px 8px — компактно */
    font-size: clamp(11px, 1vw, 13px);
    line-height: 1.3;
    text-align: left;
    text-shadow: 0 1px 3px rgba(0,0,0,0.5);
    background: linear-gradient(transparent 0%, rgba(0,0,0,0.55) 100%);
    pointer-events: none;  /* не мешает клику по фото */
}
```

**Важно:** Селектор с `#primary .entry-content` + несколькими вложенными классами имеет достаточную специфичность, чтобы перебить WP-дефолты.

### 18. Dynamic bullets: пагинация Swiper не влазит в одну строку (переносится на 2+ ряда)

**Симптом:** При 15+ слайдах точки пагинации переносятся на второй (и третий) ряд. Выглядит неаккуратно.

**Причина:** Обычная bullet-пагинация показывает все точки. CSS контейнера `swiper-pagination` использует `display: flex; flex-wrap: wrap`, что форсирует перенос.

**Решение:** Включить `dynamicBullets: true` в опциях Swiper. Добавляется во все слайдеры одновременно — для gbm-slider, gbm-slider-2, gbm-slider-3, gbm-slider-mob.

**Где править:** `gutenberg-scripts.js`, функция `buildSwiperOptions()`, секция `pagination`:

```js
pagination: {
    dynamicBullets: true,   // ← добавить первой строкой
    el: el.querySelector(':scope > .swiper-pagination'),
    clickable: true
}
```

Swiper показывает ~7 точек вокруг активной, остальные скрывает. Крайние точки автоматически становятся мельче (как призраки), давая понять что слайдов больше.

**⚠️ Важно — CSS нужно поправить!** Dynamic bullets не работают с `display: flex` и `transform: none !important` на контейнере пагинации, потому что Swiper сам управляет позиционированием через inline `transform: translateX(-50%)` и динамическую ширину.

**CSS-стили, которые нужно удалить из `.gbm-template-swiper-host > .swiper-pagination`:**
- `display: flex !important` (Swiper сам центрирует)
- `flex-wrap: wrap` (не нужно — dynamicBullets не переносятся)
- `gap: var(--space-xs, 8px)` (Swiper управляет расстоянием)
- `transform: none !important` (⚠️ критично — ломает центрирование)
- `height: auto !important` (Swiper сам ставит высоту)

**CSS-стили, которые нужно удалить из `.gbm-template-swiper-host .swiper-pagination-bullet`:**
- `width: 8px` (Swiper сам задаёт динамический размер)
- `height: 8px`
- `flex: 0 0 8px`

**Оставить:** цвета (`background: var(--text-muted)`), `opacity: 0.3`, `pointer-events: auto` — как fallback, Swiper ставит инлайн-стили поверх.

**Проверка после деплоя:**
```bash
# JS — dynamicBullets есть?
curl -sL http://site.com/wp-content/themes/gbm-template/js/gutenberg-scripts.js | grep -c 'dynamicBullets'
# → должно быть ≥ 1

# CSS — transform:none убран?
curl -sL http://site.com/wp-content/themes/gbm-template/css/gutenberg-styles.css | grep -A10 'swiper-pagination {' | grep -c 'transform: none'
# → должно быть 0 (только на других селекторах может остаться)
```

**Варианты на выбор (если dynamicBullets не подходит):**
- Fraction: `type: 'fraction'` — показывает «1 / 15»
- Progressbar: `type: 'progressbar'` — полоска заполнения
- Уменьшить точки: более маленькие + меньший gap (но при 20+ всё равно могут перенестись)

### 19. После `pg-*` → `gbm-*` миграции — CSS не применяется, пока не обновлены CSS файлы

**Симптом:** Отзывы отображаются на странице, но без стилей — карточки выглядят как неправильно свёрстанный текст. Функция "Читать полностью" не появляется.

**Причина:** Классы в контенте уже `gbm-rev-text`, `gbm-rev-more`, `gbm-rev-tag` и т.д., но CSS-файлы (особенно `css/blocks/reviews.css`) всё ещё содержат `.pg-rev-text`, `.pg-rev-more` и т.д. Стили не применяются, и текст не обрезается.

**Диагностика:**
```bash
grep -rn 'pg-reviews\|pg-rev-text\|pg-rev-more\|pg-rev-tag\|pg-rev-footer\|pg-rev-meta' --include='*.css' /path/to/theme/
```

**Решение:** Заменить в CSS `.pg-reviews` → `.gbm-reviews`, `.pg-rev-text` → `.gbm-rev-text` и т.д. во всех CSS файлах, включая `css/blocks/*.css`, `css/gutenberg-styles.css`, `css/gutenberg-editor.css`.
**Симптом:** После правки CSS/контента и `browser_navigate` — страница показывает старую версию.
**Решение:** Использовать cache-busting URL-параметр: `http://site.com/page/?t=12345`.
Либо проверить через `browser_console: document.querySelector('.gbm-slider-mob').children.length` — если не совпадает с ожиданиями, навигация закеширована.

---

## 🧠 СИСТЕМА КЛАССОВ СЛАЙДЕРА (реализовано 05.07.2026)

### Формат CSS-класса

```
gbm-slider-{desktop}-{tablet}
```

Где:
- `{desktop}` — кол-во слайдов на десктопе ≥1024px (1–4, целое)
- `{tablet}` — кол-во слайдов на планшете 768–1023px (1–3, целое)
- **Мобильный всегда 1.12** (с подглядыванием, не настраивается)

**Полный набор классов (core/group-grid):**
- `gbm-slider` — 1 слайд на всех разрешениях (остался как было)
- `gbm-slider-mob` — слайдер только на мобильном (остался как было)
- `gbm-slider-2-2` — десктоп 2, планшет 2
- `gbm-slider-3-2` — десктоп 3, планшет 2
- `gbm-slider-3-3` — десктоп 3, планшет 3
- `gbm-slider-4-2` — десктоп 4, планшет 2
- `gbm-slider-4-3` — десктоп 4, планшет 3

Старые `gbm-slider-2` и `gbm-slider-3` сохранены для legacy-контента (транслируются в desktop=2/3, tablet=2).

### Как работает в коде

**Файл:** `/var/www/html/wp-content/themes/gbm-template/js/gutenberg-scripts.js`

**`isSwiperMode()`** — проверяет новый формат через regex:
```js
if ( /gbm-slider-\d+-\d+/.test( el.className ) ) {
    return true;
}
```

**`buildSwiperOptions()`** — парсит класс, строит breakpoints динамически:
```js
match = el.className.match( /gbm-slider-(\d+)-(\d+)/ );
if ( match ) {
    desktopSlides = parseFloat( match[1] );
    tabletSlides = parseFloat( match[2] );
}
// fallback на старые классы
if ( desktopSlides === null ) {
    if ( el.classList.contains( 'gbm-slider-2' ) ) { desktopSlides=2; tabletSlides=2; }
    else if ( el.classList.contains( 'gbm-slider-3' ) ) { desktopSlides=3; tabletSlides=2; }
}
if ( desktopSlides === null && el.classList.contains( 'gbm-slider' ) ) {
    desktopSlides=1; tabletSlides=1;
}
return {
    slidesPerView: 1.12,  // мобильный всегда 1.12
    breakpoints: {
        768:  { slidesPerView: tabletSlides ?? 1.12, spaceBetween: 20 },
        1024: { slidesPerView: desktopSlides ?? 1.12, spaceBetween: 24 }
    }
};
```

### Как добавить новый режим

Новые классы НЕ хардкодятся в JS/CSS. Достаточно добавить строку в таблицу `wp_gblocks_block_modes`:

```php
$wpdb->insert( $table, [
    'block_name'    => 'core/group-grid',  // или 'core/gallery'
    'control_label' => 'Режим сетки',
    'option_label'  => 'Слайдер 4-3 (десктоп 4, планшет 3)',
    'option_class'  => 'gbm-slider-4-3',
    'sort_order'    => 32,
    'is_active'     => 1,
]);
```

После этого класс появляется в редакторе Gutenberg (в InspectorControls → выпадашка режима). Frontend JS автоматически подхватит любой класс формата `gbm-slider-N-M` — не нужно трогать код.

### Разница между режимами

| Режим | Десктоп ≥1024 | Планшет 768-1023 | Мобильный <768 |
|-------|---------------|------------------|----------------|
| `gbm-slider` | 1 | 1 | 1.12 |
| `gbm-slider-mob` | сетка | сетка | 1.12 |
| `gbm-slider-2-2` | 2 | 2 | 1.12 |
| `gbm-slider-4-3` | 4 | 3 | 1.12 |

### Бэкап перед изменениями

Любые правки gutenberg-scripts.js, editor.js, gblocks-block-modes.php или wp_gblocks_block_modes таблицы:

```bash
# 1. Бэкап каждого файла с timestamp
docker exec wp-demo cp /path/to/file /path/to/file.bak.$(date +%Y%m%d_%H%M%S)

# 2. Бэкап БД через PHP (если нет mysqldump в контейнере)
docker exec -i wp-demo php << 'EOF'
<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$backup_file = '/tmp/wp-demo-backup-' . date('Ymd_His') . '.sql';
$tables = $wpdb->get_col('SHOW TABLES');
$output = "-- WordPress DB Backup: " . date('Y-m-d H:i:s') . "\n";
foreach ($tables as $table) {
    $create = $wpdb->get_row("SHOW CREATE TABLE `{$table}`", ARRAY_N);
    $output .= $create[1] . ";\n\n";
    $rows = $wpdb->get_results("SELECT * FROM `{$table}`", ARRAY_A);
    if (!empty($rows)) {
        $cols = array_keys($rows[0]);
        foreach ($rows as $row) {
            $vals = array_map(function($v) { return $v === null ? 'NULL' : "'" . str_replace("'", "\\'", $v) . "'"; }, array_values($row));
            $output .= "INSERT INTO `{$table}` (`" . implode('`, `', $cols) . "`) VALUES (" . implode(', ', $vals) . ");\n";
        }
    }
}
file_put_contents($backup_file, $output);
echo "Backup: " . filesize($backup_file) . " bytes\n";
EOF

# 3. Проверка JS после изменений — все скобки сбалансированы
CONTENT=$(docker exec wp-demo sh -c "cat /var/www/html/wp-content/themes/gbm-template/js/gutenberg-scripts.js")
OPEN_B=$(echo "$CONTENT" | grep -o "{" | wc -l)
CLOSE_B=$(echo "$CONTENT" | grep -o "}" | wc -l)
[ "$OPEN_B" = "$CLOSE_B" ] && echo "Braces OK: {$OPEN_B}" || echo "BRAVES MISMATCH: {$OPEN_B vs }{$CLOSE_B}"
OPEN_P=$(echo "$CONTENT" | grep -o "(" | wc -l)
CLOSE_P=$(echo "$CONTENT" | grep -o ")" | wc -l)
[ "$OPEN_P" = "$CLOSE_P" ] && echo "Parens OK: ({$OPEN_P}" || echo "PARENS MISMATCH: ({$OPEN_P vs ){$CLOSE_P}"
```

---

## ✅ ПРОВЕРЕННЫЕ РЕШЕНИЯ

### Приоритет способов решения (от лучшего к худшему)

| Способ | Пример | Когда |
|--------|--------|-------|
| **Gutenberg layout** | `layout:{"type":"grid","columnCount":4}` | Всегда первым делом |
| **CSS structural** | `align-items: stretch` + 2 класса селектор | Если layout не даёт stretch |
| **CSS !important** | `min-height: 100% !important` | Только для перебивания inline-стилей |

### Равная высота: Gutenberg grid (предпочтительно)

В post_content заменить layout:
```json
// Было (flex — сломает stretch)
"layout":{"type":"flex","flexWrap":"nowrap"}

// Стало (grid — сам растягивает)
"layout":{"type":"grid","columnCount":4}
```
WordPress добавит `.is-layout-grid` + `grid-template-columns: repeat(4, 1fr)`. Если CSS контейнера перебивает display — удалить CSS-правило.

### Равная высота: structural CSS (без !important)

```css
/* Для gbm-scroll на мобильном — только stretch, без height */
@media (max-width: 781px) {
    .gbm-scroll,
    .gbm-scroll-sm {
        align-items: stretch;
    }
}
```

### Удаление лишнего слайда (::after)

Удалить из CSS строку с `gbm-slider-mob.swiper .swiper-wrapper::after`.

### Важно: JS не создаёт Swiper-элементы на десктопе для gbm-slider-mob

При `window.innerWidth >= 782` frontend.js пропускает gbm-slider-mob целиком — `.swiper-wrapper` и `.swiper-slide` НЕ СУЩЕСТВУЮТ в DOM.  
Детальный разбор: `references/swiper-mob-desktop-grid-debug.md`

---

### 23. `bento-grid-mobile` — не путать направление

Класс `.bento-grid-mobile` **сохраняет десктопные колонки на мобильном**, а не наоборот.
Добавляется в CSS-классы группы. Механизм: `:not(.bento-grid-mobile)` на дефолтном мобильном
правиле — группа с этим классом не схлопывается в 1 колонку.

**Не повторять ошибку:** первая реализация форсировала 1 колонку на десктопе,
но имя класса подразумевает защиту от mobile-схлопывания (grid behaves like on desktop).

Подробнее: `gbm-css-conventions` → references/bento-grid-mobile-class.md

---

## 🔧 SSH + Docker протокол

**Hermes блокирует `setsid`.** Использовать SSH через Docker gateway IP с ключами:

```bash
# Чтение файла
ssh -i ~/.ssh/id_rsa root@172.17.0.1 'docker exec wp-demo cat /путь'

# WP-CLI
ssh -i ~/.ssh/id_rsa root@172.17.0.1 'docker exec wp-demo wp --allow-root post get {ID} --field=post_content'

# PHP скрипт через pipe
cat script.php | ssh -i ~/.ssh/id_rsa root@172.17.0.1 'docker exec -i wp-demo php'

# Shell команда
ssh -i ~/.ssh/id_rsa root@172.17.0.1 'docker exec wp-demo sh -c "команда"'
```

Контейнер: wp-demo
Активная тема: gbm-template (/var/www/html/wp-content/themes/gbm-template/)
Плагин слайдеров: gblocks-block-modes (/var/www/html/wp-content/plugins/gblocks-block-modes/)
Frontend JS (Swiper): /var/www/html/wp-content/themes/gbm-template/js/gutenberg-scripts.js
Editor JS (режимы): /var/www/html/wp-content/plugins/gblocks-block-modes/assets/editor.js
Swiper bundle: /var/www/html/wp-content/themes/gbm-template/js/vendor/swiper/swiper-bundle.min.js