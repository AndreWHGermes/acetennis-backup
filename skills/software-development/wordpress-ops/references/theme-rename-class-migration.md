# Theme Rename & GBM Class Migration Workflow

> Опробовано 29.06.2026: переименование темы `gblocks` → `gbm-template` (Gutenberg Business Machine)
> и класса режима блока `mobile-stack-2` → `gbm-grid-2-mob`.

## 1. Theme Rename (gblocks → gbm-template)

### Когда нужно
- Пользователь хочет переименовать тему WordPress
- Нужно сохранить всю функциональность, но сменить имя, слаг, текстовый домен

### Шаги

**Шаг 1 — Копировать директорию:**
```bash
cp -r /path/to/themes/gblocks /path/to/themes/gbm-template
```

**Шаг 2 — style.css header:**
- `Theme Name: gblocks` → `Theme Name: gbm-template`
- `Text Domain: gblocks` → `Text Domain: gbm-template`
- `Theme URI`, `Description`, `Author` по желанию

**Шаг 3 — style-rtl.css:**
Те же поля, что в style.css.

**Шаг 4 — Bulk text domain replacement в PHP-файлах:**
```bash
# Single quotes
find ... -name '*.php' -exec sed -i "s/'gblocks'/'gbm-template'/g" {} \;
# Double quotes
find ... -name '*.php' -exec sed -i 's/"gblocks"/"gbm-template"/g' {} \;
```

**Шаг 5 — Function prefix:**
```bash
# gblocks_ → gbm_template_ в PHP
find ... -name '*.php' -exec sed -i 's/gblocks_/gbm_template_/g' {} \;
```

**Шаг 6 — Enqueue handles:**
```bash
# 'gblocks- → 'gbm-template- в PHP
find ... -name '*.php' -exec sed -i "s/'gblocks-/'gbm-template-/g" {} \;
# "gblocks- → "gbm-template-
find ... -name '*.php' -exec sed -i 's/"gblocks-/"gbm-template-/g' {} \;
```

**Шаг 7 — CSS class/id rename:**
```bash
# CSS classes .gblocks- → .gbm-template-
find ... -name '*.css' -exec sed -i 's/\.gblocks-/\.gbm-template-/g' {} \;
# CSS IDs #gblocks- → #gbm-template-
find ... -name '*.css' -exec sed -i 's/#gblocks-/#gbm-template-/g' {} \;
```

**Шаг 8 — JS variables/data-attributes:**
```bash
# All gblocks → gbm-template in JS
find ... -name '*.js' -exec sed -i 's/gblocks/gbm-template/g' {} \;
```

**Шаг 9 — Custom block registration:**
- `block.json`: `"name": "gblocks/card"` → `"name": "gbm-template/card"`
- `index.js`: `registerBlockType('gblocks/card', ...)` → `'gbm-template/card'`
- `inc/register-blocks.php`: script handles, block name references
- CSS в style.css и editor.css: `.wp-block-gblocks-card` → `.wp-block-gbm-template-card`

**Шаг 10 — PHP class names:**
```php
// Классы кастомных контролов Customizer
GBlocks_Customize_Heading_Control → GBM_Template_Customize_Heading_Control
```

**Шаг 11 — Customizer section/control IDs:**
В CSS и PHP: `gblocks_colors_full` → `gbm_template_colors_full`, `gblocks_palette` → `gbm_template_palette`

**Шаг 12 — .pot файл:**
Переименовать `languages/gblocks.pot` → `languages/gbm-template.pot`, обновить заголовок.

**Шаг 13 — Документация:**
- `PROJECT_MAP.md`, `template_map.md`, `TEMPLATE_WORKFLOW.md`
- `before_files.txt` (история)

### 🚨 КРИТИЧЕСКИЙ ПИТФОЛЛ: JS dot-property names with hyphens (блокирует весь скрипт)

**Шаг 8 (sed `gblocks` → `gbm-template` в JS) может сломать весь JS-файл.**

Когда sed заменяет `gblocks` на `gbm-template` в JavaScript-файлах, он затрагивает НЕ ТОЛЬКО строки и классы, но и **имена JS-свойств** (после точки).

**Проблема:** В оригинале было `el.gblocksNavContainer = navContainer` (camelCase, валидный JS). После замены стало `el.gbm-templateNavContainer = navContainer` — **синтаксическая ошибка!** JavaScript интерпретирует дефис как оператор вычитания, и весь скрипт падает с `SyntaxError`.

**Какие свойства ломаются (проверено 29.06.2026 на gblocks → gbm-template):**

| Было (валидно) | Стало (сломано) | Исправление |
|---|---|---|
| `el.gblocksNavContainer` | `el.gbm-templateNavContainer` ❌ | `el.gbmTemplateNavContainer` ✅ |
| `el.gblocksNavPrevEl` | `el.gbm-templateNavPrevEl` ❌ | `el.gbmTemplateNavPrevEl` ✅ |
| `el.gblocksNavNextEl` | `el.gbm-templateNavNextEl` ❌ | `el.gbmTemplateNavNextEl` ✅ |
| `el.gblocksSwiperInstance` | `el.gbm-templateSwiperInstance` ❌ | `el.gbmTemplateSwiperInstance` ✅ |
| `el.dataset.gblocksSwiperPrepared` | `el.dataset.gbm-templateSwiperPrepared` ❌ | `el.dataset.gbmTemplateSwiperPrepared` ✅ |

**Правило:** `el.gbm-templateNavContainer` — невалидно. `el.dataset.gbmTemplateNavContainer` — валидно (dataset использует camelCase → kebab-case автоматически).

**Где искать сломанные свойства:**
```bash
grep -nE 'el\.\w+-[a-z]' /path/to/*.js
```

**Как исправлять (после sed-замены):**
```bash
# Заменить gbm-template на gbmTemplate ТОЛЬКО в JS-свойствах (после точки)
sed -i 's/el\.gbm-template/el.gbmTemplate/g' /path/to/*.js
sed -i 's/el\.dataset\.gbm-template/el.dataset.gbmTemplate/g' /path/to/*.js
```

**Проверка после исправления:**
```bash
node --check /path/to/file.js && echo "VALID" || echo "SYNTAX ERROR"
```

### 🚨 Питфолл: старые GBM-классы не затрагиваются sed-заменами

`sed 's/gblocks/gbm-template/g'` меняет ТОЛЬКО префикс темы. GBM-режимы блоков (`slider-all`, `slider-pc-3`, `scroll-row`, `pg-reviews`, `pg-rev-text`, `pg-services`, `pg-trust`, `pg-steps-list`, `pg-details-*`) остаются нетронутыми, потому что они не содержат `gblocks`.

**После переименования темы нужно ОТДЕЛЬНО проверить и обновить эти классы** в JS и CSS файлах. Иначе слайдеры, отзывы, секции услуг и другие GBM-компоненты перестанут работать — JS будет проверять `slider-all` в DOM, а там `gbm-slider`.

**Список классов для проверки:**
- `slider-all` → `gbm-slider`
- `slider-pc-2` → `gbm-slider-2`
- `slider-pc-3` → `gbm-slider-3`
- `slider-mobile` → `gbm-slider-mob`
- `scroll-row` → `gbm-scroll-row`
- `scroll-row-mini` → `gbm-scroll-row-mini`
- `pg-reviews` → `gbm-reviews`
- `pg-review-card` → `gbm-review-card`
- `pg-reviews-nav` → `gbm-reviews-nav`
- `pg-rev-text` → `gbm-rev-text`
- `pg-rev-more` → `gbm-rev-more`
- `pg-rev-tag` → `gbm-rev-tag`
- `pg-rev-footer` → `gbm-rev-footer`
- `pg-rev-meta` → `gbm-rev-meta`
- `pg-services` → `gbm-services`
- `pg-trust` → `gbm-trust`
- `pg-steps-list` → `gbm-steps-list`
- `pg-details-help` → `gbm-details-help`
- `pg-details-content` → `gbm-details-content`
- `pg-details-modal` → `gbm-details-modal` (и все `pg-details-modal__*`)

**Как искать:**
```bash
grep -rn 'slider-all\|slider-pc-\|slider-mobile\|scroll-row\|pg-reviews\|pg-rev-\|pg-services\|pg-trust\|pg-steps\|pg-details\|pg-card\|pg-review' --include='*.js' --include='*.css' .
```

### Другие питфоллы

1. **Порядок sed-замен критичен.** Сначала текстовый домен (`'gblocks'` → `'gbm-template'`), потом префикс функций (`gblocks_` → `gbm_template_`), потом enqueue handles (`'gblocks-` → `'gbm-template-`), потом CSS/JS. Если перепутать — заменится лишнее.

2. **Не все `gblocks` в CSS — текстовый домен.** CSS-классы `.gblocks-swiper-host`, JavaScript-переменные и data-атрибуты (`el.dataset.gblocksSwiperPrepared`) — отдельные сущности. Нужно заменять их отдельно от текстового домена.

3. **Customizer section IDs в CSS.** CSS-файл `customizer-controls.css` содержит селекторы вида `#sub-accordion-section-gblocks_colors_full`. После переименования секций в PHP (`gblocks_colors_full` → `gbm_template_colors_full`), эти CSS-селекторы перестают работать. Нужно обновить и их.

4. **Double-conversion.** Если дважды запустить sed с `gblocks_` → `gbm_template_` на одном файле, вторые `_` в уже заменённых `gbm_template_` не пострадают (там нет `gblocks_`). Но если запустить с другим паттерном — может наложиться.

5. **Ссылки на `gblocks_backup/` в документации.** Если копия темы создана из резервной копии, документация может ссылаться на `gblocks_backup/`. Нужно либо удалить эти секции, либо обновить.

## 2. GBM Block Mode Class Migration (mobile-stack-2 → gbm-grid-2-mob)

### Когда нужно
- Пользователь хочет переименовать CSS-класс режима блока Gutenberg
- Старый класс: `mobile-stack-2`, новый: `gbm-grid-2-mob`

### Слои, которые нужно обновить

| Слой | Файл | Что менять |
|------|------|------------|
| Плагин (defaults) | `gblocks-block-modes.php` | `'option_class' => 'mobile-stack-2'` → `'gbm-grid-2-mob'` |
| Migration function | `gblocks-block-modes.php` | Добавить `$wpdb->update()` для `mobile-stack-2` → `gbm-grid-2-mob` |
| Editor JS | `assets/editor.js` | `legacyModeToClassMap: {'stack-2': 'mobile-stack-2'} → 'gbm-grid-2-mob'` |
| Editor JS (reverse) | `assets/editor.js` | `classToLegacyModeMap: {'mobile-stack-2': 'stack-2'} → 'gbm-grid-2-mob': 'stack-2'` |
| Theme CSS | `gutenberg-styles.css` | `.mobile-stack-2` → `.gbm-grid-2-mob` |
| Block-specific CSS | `services.css`, `hero.css` и др. | `.pg-services.mobile-stack-2` → `.pg-services.gbm-grid-2-mob` |
| DB (post content) | `wp_posts.post_content` | `wp search-replace "mobile-stack-2" "gbm-grid-2-mob" --precise --all-tables` |
| DB (plugin table) | `wp_gblocks_block_modes` | Через миграцию или прямой `UPDATE` |
| Cache | — | `wp cache flush` |

### Migration function (добавить в `gblocks-block-modes.php`)

```php
// Добавить в существующую gbm_migrate_legacy_mode_names():
$wpdb->update(
    $table_name,
    array(
        'option_class' => 'gbm-grid-2-mob',
        'option_label' => '2 в ряд',
    ),
    array(
        'option_class' => 'mobile-stack-2',
    ),
    array( '%s', '%s' ),
    array( '%s' )
);
```

Вызов через WP-CLI:
```bash
docker exec wp-demo wp --allow-root eval "
    require_once WP_PLUGIN_DIR . '/gblocks-block-modes/gblocks-block-modes.php';
    gbm_migrate_legacy_mode_names();
"
```

### Проверка

```bash
# Проверить миграцию БД плагина
docker exec wp-demo wp --allow-root db query "SELECT * FROM wp_gblocks_block_modes WHERE option_class = 'gbm-grid-2-mob'"

# Проверить замену в контенте
docker exec wp-demo wp --allow-root search-replace "gbm-grid-2-mob" "gbm-grid-2-mob" --precise --dry-run

# Проверить, что старый класс не остался
docker exec wp-demo wp --allow-root search-replace "mobile-stack-2" "" --precise --dry-run
```

## 3. Deploy Theme + Plugin via Docker

Когда нужно загрузить ZIP-архивы темы/плагина на Docker-based WordPress.

### 🚨 Питфолл: в контейнере нет unzip

`docker exec wp-demo unzip ...` вернёт `exit code 127` (command not found).

### Правильный подход — unzip на хосте, docker cp директории

```bash
# На хосте
unzip /tmp/gbm-template.zip -d /tmp/gbm-template-out/
unzip /tmp/gblocks-block-modes.zip -d /tmp/gbm-plugin-out/

# Скопировать директории в контейнер
docker cp /tmp/gbm-template-out/gbm-template wp-demo:/var/www/html/wp-content/themes/
docker cp /tmp/gbm-plugin-out/gblocks-block-modes wp-demo:/var/www/html/wp-content/plugins/

# Пофиксить права
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/themes/gbm-template/
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/plugins/gblocks-block-modes/

# Активировать
docker exec wp-demo wp --allow-root theme activate gbm-template
docker exec wp-demo wp --allow-root plugin activate gblocks-block-modes
```

### Если tarball — tar внутри контейнера (tar есть)

```bash
tar czf /tmp/package.tar.gz -C /path/extracted-dir .
docker cp /tmp/package.tar.gz wp-demo:/tmp/
docker exec wp-demo tar xzf /tmp/package.tar.gz -C /var/www/html/wp-content/themes/
```

### Deploy отдельных файлов (CSS/JS) через cat pipe (без docker cp)

Для быстрого деплоя отдельных изменённых файлов (без копирования всей директории):

```bash
# От локальной машины на хост, в Docker контейнер
cat /path/to/local/file.js | ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  'docker exec -i wp-demo bash -c "cat > /var/www/html/wp-content/themes/gbm-template/js/file.js"'

# Для нескольких файлов — по одному SSH-соединению на файл
cat reviews.css | ssh ... 'docker exec -i wp-demo cat > /var/www/html/wp-content/themes/gbm-template/css/blocks/reviews.css'
```

**Преимущества перед `docker cp`:**
- Не нужно копировать на хост и потом в контейнер — один шаг
- Права наследуются от www-data (не root, как при `docker cp`)
- Работает для отдельных файлов без распаковки архивов

**Проверка после деплоя:**
```bash
# Проверить, что файл обновлён (по размеру или хэшу)
ssh ... 'docker exec wp-demo wc -c /var/www/html/wp-content/themes/gbm-template/js/file.js'

# Проверить, что изменения видны в браузере (по mtime/ver параметру)
curl -sI 'http://site/wp-content/themes/gbm-template/js/file.js' | grep -i 'last-modified'
```
