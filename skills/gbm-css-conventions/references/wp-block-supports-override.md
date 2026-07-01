# WP Block Supports Inline Styles — How to Override

## Проблема

WordPress для каждого экземпляра блока генерирует inline `<style>` с уникальным хэш-классом:

```html
<style>
.wp-block-gallery.wp-block-gallery-2 {
    --wp--style--unstable-gallery-gap: var(--wp--style--gallery-gap-default, ...);
    gap: var(--wp--style--gallery-gap-default, ...);
}
</style>
```

Селектор `.wp-block-gallery.wp-block-gallery-2` имеет **специфичность 0,2,0**. Этот блок стилей вставляется в `<head>` ПОСЛЕ наших CSS-файлов, поэтому переопределить его обычным селектором `.wp-block-gallery` (0,1,1) нельзя — WP побеждает по source order.

## Решение: двойной класс + ID контейнера

```css
#primary .entry-content .wp-block-gallery.wp-block-gallery {
    gap: var(--content-block-gap);
    --wp--style--unstable-gallery-gap: var(--content-block-gap);
}
```

Специфичность: `#primary` (0,1,0) + `.entry-content` (0,1,1) + `.wp-block-gallery` (0,1,2) + `.wp-block-gallery` (0,2,2) = **0,2,3** — побеждает 0,2,0 от WP.

## Ключевой момент: два класса `.wp-block-gallery.wp-block-gallery`

Этот трюк удваивает классовый селектор, поднимая специфичность без добавления новых классов. WP генерирует `.wp-block-gallery.wp-block-gallery-2`, а мы отвечаем `.wp-block-gallery.wp-block-gallery` — у нас ID + удвоенный класс, у WP только два класса.

## Применимо к любым блокам с inline block-supports

Та же техника работает для `wp-block-group`, `wp-block-image`, `wp-block-columns` и любых других блоков, у которых WP добавляет inline-стили с хэш-классами.
