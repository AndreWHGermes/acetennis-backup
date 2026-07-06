# GBM Slider Class Configuration

## Overview

Swiper breakpoints are configurable through CSS class names on Group blocks, avoiding hardcoded JS. The class format `gbm-slider-{desktop}-{tablet}` controls how many slides appear at each breakpoint. Mobile is always 1.12 (peek at next slide).

## Class Format

```
gbm-slider-{desktop}-{tablet}
```

| Класс | Десктоп (≥1024px) | Планшет (≥768px) | Мобильный |
|-------|-------------------|------------------|-----------|
| `gbm-slider` | 1 | 1 | 1.12 |
| `gbm-slider-2-2` | 2 | 2 | 1.12 |
| `gbm-slider-3-2` | 3 | 2 | 1.12 |
| `gbm-slider-3-3` | 3 | 3 | 1.12 |
| `gbm-slider-4-2` | 4 | 2 | 1.12 |
| `gbm-slider-4-3` | 4 | 3 | 1.12 |
| `gbm-slider-mob` | сетка (не слайдер) | сетка | 1.12 |

### Ограничения
- Десктоп: макс 4
- Планшет: макс 3  
- Мобильный: всегда 1.12

## Как это работает в коде

### `buildSwiperOptions()` в `gutenberg-scripts.js`

Функция парсит классы блока регуляркой и строит Swiper breakpoints:

```js
function buildSwiperOptions( el ) {
    var match;
    var desktopSlides = null;
    var tabletSlides = null;
    
    // Новый формат: gbm-slider-4-2
    match = el.className.match( /gbm-slider-(\d+)-(\d+)/ );
    if ( match ) {
        desktopSlides = parseFloat( match[1] );
        tabletSlides = parseFloat( match[2] );
    }
    
    // Старый legacy формат: gbm-slider-2 / gbm-slider-3
    if ( desktopSlides === null ) {
        if ( el.classList.contains( 'gbm-slider-2' ) ) {
            desktopSlides = 2;
            tabletSlides = 2;
        } else if ( el.classList.contains( 'gbm-slider-3' ) ) {
            desktopSlides = 3;
            tabletSlides = 2;
        }
    }
    
    // gbm-slider — всегда 1
    if ( desktopSlides === null && el.classList.contains( 'gbm-slider' ) ) {
        desktopSlides = 1;
        tabletSlides = 1;
    }
    
    return {
        slidesPerView: 1.12,   // mobile always peek
        spaceBetween: 16,
        slidesOffsetAfter: mobilePad * 2,
        breakpoints: {
            768: {
                slidesPerView: tabletSlides !== null ? tabletSlides : 1.12,
                spaceBetween: 20,
                slidesOffsetBefore: 0,
                slidesOffsetAfter: 0
            },
            1024: {
                slidesPerView: desktopSlides !== null ? desktopSlides : 1.12,
                spaceBetween: 24,
                slidesOffsetBefore: 0,
                slidesOffsetAfter: 0
            }
        }
    };
}
```

### `isSwiperMode()` — обнаружение слайдера

```js
function isSwiperMode( el ) {
    if ( ! isManagedBlock( el ) ) return false;
    
    // Новый формат
    if ( /gbm-slider-\d+-\d+/.test( el.className ) ) return true;
    
    // Старые классы
    if ( el.classList.contains( 'gbm-slider' ) ) return true;
    if ( el.classList.contains( 'gbm-slider-2' ) || el.classList.contains( 'gbm-slider-3' ) ) return true;
    
    // Только на мобильном
    if ( el.classList.contains( 'gbm-slider-mob' ) && mobileMediaQuery.matches ) return true;
    
    return false;
}
```

## Добавление новых режимов в БД

Режимы хранятся в таблице `wp_gblocks_block_modes`. Для каждого classname нужна запись:

```sql
INSERT INTO wp_gblocks_block_modes 
(block_name, control_label, option_label, option_class, sort_order, is_active)
VALUES 
('core/group-grid', 'Режим сетки', 'Слайдер 4-3 (десктоп 4, планшет 3)', 'gbm-slider-4-3', 32, 1);
```

Или через PHP:

```php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$table_name = $wpdb->prefix . 'gblocks_block_modes';
$wpdb->insert( $table_name, array(
    'block_name'    => 'core/group-grid',
    'control_label' => 'Режим сетки',
    'option_label'  => 'Слайдер 4-3 (десктоп 4, планшет 3)',
    'option_class'  => 'gbm-slider-4-3',
    'sort_order'    => 32,
    'is_active'     => 1
) );
```

Режимы показываются в редакторе автоматически (editor.js читает их из БД).

## Совместимость со старыми классами

- `gbm-slider-2` и `gbm-slider-3` НЕ удалять — legacy контент их использует
- `gbm-slider-mob` — работает как и раньше (слайдер только на мобильном)
- `gbm-slider` — работает как и раньше (всегда 1)
- Новый код парсит сначала `gbm-slider-N-M`, потом падает на старые

## Файлы, которые нужно трогать

| Файл | Действие | Путь в контейнере |
|------|----------|-------------------|
| `gutenberg-scripts.js` | `buildSwiperOptions()` + `isSwiperMode()` | `/var/www/html/wp-content/themes/gbm-template/js/gutenberg-scripts.js` |
| `editor.js` | Обычно не нужно (читает из БД) | `/var/www/html/wp-content/plugins/gblocks-block-modes/assets/editor.js` |
| `gblocks-block-modes.php` | Обычно не нужно | `/var/www/html/wp-content/plugins/gblocks-block-modes/gblocks-block-modes.php` |

## Проверка после изменений

```bash
# 1. Проверить JS синтаксис
docker exec wp-demo sh -c "node --check /var/www/html/wp-content/themes/gbm-template/js/gutenberg-scripts.js 2>&1"

# 2. Проверить новые режимы в БД
docker exec -i wp-demo php -r '
require_once "/var/www/html/wp-load.php";
global $wpdb;
$rows = $wpdb->get_results("SELECT * FROM {$wpdb->prefix}gblocks_block_modes ORDER BY block_name, sort_order");
foreach ($rows as $r) {
    printf("%-25s %-20s %s\n", $r->block_name, $r->option_class, $r->option_label);
}
'

# 3. Визуальная проверка на странице
# browser_navigate + browser_vision
```
