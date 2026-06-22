# Workarounds: Gutenberg Columns Layout

## Проблема

При программном редактировании `post_content` WordPress 7.0:
- `core/columns` игнорирует `className` и `anchor` атрибуты
- WP генерирует CSS класс `.wp-container-core-columns-is-layout-*` с `flex-wrap:nowrap`
- Все columns блоки по умолчанию — в одну строку, сколько бы колонок ни было

## Решение: CSS через позицию на странице

### nth-of-type

Определить какой по счёту `.wp-block-columns` на странице — целевой:

```css
/* Второй columns на странице — 3 колонки в ряду */
.wp-block-columns:nth-of-type(2) { flex-wrap: wrap !important; }
.wp-block-columns:nth-of-type(2) > .wp-block-column {
    flex-basis: calc(33.333% - 14px) !important;
    flex-grow: 0 !important;
}
@media (max-width: 768px) {
    .wp-block-columns:nth-of-type(2) > .wp-block-column { flex-basis: 100% !important; }
}
```

### nth-child on parent

Если columns лежат в разных родителях (каждая секция — свой `wp:group`), `nth-of-type` работает на уровне body.

### Container-based

Можно обернуть columns в `wp:group` с уникальным стилем/background. Затем CSS по контексту.

## Проверка позиции columns

```bash
# Посмотреть сколько columns на странице и их контекст
sudo curl -s http://site.com/ | grep -c 'wp-block-columns'
# Или с контекстом
sudo curl -s http://site.com/ | grep -n 'wp-block-columns' | head -10
```

## Исправление render.php для кастомных блоков

Если у кастомного блока (например, `robodog/card`) есть несколько стилей, и некоторые не должны показывать `background-image`:

```php
// В render.php: применять background-image только для стилей, которым он нужен
$use_bg = in_array($style, ['bg-gradient', 'bg-bottom']);
$bg_style = ($use_bg && $imageUrl) 
    ? 'background-image:url(' . esc_url($imageUrl) . ');background-size:cover;background-position:center' 
    : '';
```

Это предотвращает дублирование картинки (когда и `<img>` и `background-image` на одном элементе).
