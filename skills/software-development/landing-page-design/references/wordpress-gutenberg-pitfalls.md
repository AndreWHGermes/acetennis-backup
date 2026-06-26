# WordPress Gutenberg — Alignments & Content Editing Pitfalls

## Alignfull — не растягивать на весь экран

Фёдор (разработчик) явно сказал: блоки не должны растягиваться на 100vw. WordPress Gutenberg по умолчанию генерирует `align="full"` в комментариях блоков, что добавляет класс `.alignfull` в HTML. Этот класс обычно делает блок на всю ширину.

**Правило:** `.alignfull` не должен иметь `width: 100vw` или `calc(-50vw + 50%)` если пользователь этого не просил. Стандартный CSS:

```css
/* Этого делать НЕ НАДО если пользователь не просил full-width */
.alignfull {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    max-width: 100vw;
    width: 100vw;
}
```

**Вместо этого:** `.alignfull` внутри `.entry-content` подчиняется контейнеру:

```css
.entry-content {
    padding: 2rem 1rem;
    max-width: 1200px;
    margin: 0 auto;
}

/* alignfull НЕ растягивается на весь экран */
.alignfull {
    max-width: 100%;
}
```

### Scrollbar-gutter

Если нужно, чтобы `alignfull` корректно работал с `100vw` при наличии скроллбара (разница между `100vw` и `document.documentElement.clientWidth` может составлять 15-17px):

```css
body {
    scrollbar-gutter: stable;
}
```

Это резервирует место под скроллбар, чтобы центровка элементов не сдвигалась. Полезно для страниц с длинным контентом, где скроллбар то появляется, то исчезает.

## Content Editing — Никогда не перезаписывать всю страницу

### ⚠️ КРИТИЧЕСКОЕ ПРАВИЛО: Не использовать `wp post update --post_content=...` для массового редактирования

**Проблема:** `wp post update` перезаписывает ВЕСЬ контент страницы. Если в команде ошибка или потерялись блоки — откат через ревизии возможен, но ревизий может не быть (если не включены или сделаны не в редакторе).

**Протокол:**
1. **Сначала сохранить бекап:** `docker exec wp-demo wp --allow-root post get 87 --field=post_content > backup.html`
2. **Редактировать через REST API PATCH** — по частям, не целиком
3. Если нужно удалить секцию — отредактировать локально, проверить, потом загрузить

### Передача контента в Docker-контейнер

При работе с WordPress в Docker (wp-cli):

```bash
# ПРАВИЛЬНО: через stdin с файлом (shell-safe)
docker exec -i wp-demo wp --allow-root post update 87 --post_content="$(cat /tmp/content.txt)" 2>/dev/null

# Если контент очень большой — передать через файл внутри контейнера
docker exec -i wp-demo sh -c "cat > /tmp/content.html" < local_file.html
docker exec wp-demo wp --allow-root post update 87 --post_content="$(cat /tmp/content.html)"
```

**Не использовать:** передачу контента напрямую в аргументе командной строки для больших HTML — shell ломает Gutenberg-разметку.

### Поиск ревизий

```bash
# Все ревизии поста
wp --allow-root post list --post_type=revision --post_parent=ID --fields=ID,post_date --format=csv --orderby=post_date --order=desc

# Проверить наличие контента в ревизии
wp --allow-root post get REVISION_ID --field=post_content | grep -c 'искомый текст'
```

Ревизии не всегда создаются при `wp post update` — они создаются только при редактировании через Gutenberg редактор.

## Cover блоки — alignfull в комментариях

Gutenberg Cover блоки с `align="full"` генерируют:
```html
<!-- wp:cover {"align":"full", ...} -->
<div class="wp-block-cover alignfull ...">
```

Даже если CSS `.alignfull` пустой, класс `alignfull` остаётся в HTML. Это нормально — он просто не делает блок full-width.

Для скругления углов Cover блоков:

```css
.entry-content > .wp-block-cover {
    border-radius: var(--radius-section);
}

.entry-content > .wp-block-cover.alignfull {
    border-radius: 0; /* full-width блоки без скругления */
}
```

## Editor warning «восстановить контент»

WordPress может показывать в редакторе: «Этот блок содержит неожиданное или неверное содержимое». Причины:
- Кастомные классы от GBM-плагина (GBlocks Block Modes) — `bm-card-hero`, `bm-card-split` и т.д.
- Завершающий `<!-- /wp:post-content -->` в HTML внутри `.entry-content`
- Невалидные вложенные блоки

Если ошибка появляется — проверить:
1. Нет ли лишних `<!-- /wp:... -->` закрывающих тегов
2. Нет ли завершающего `<!-- /wp:post-content -->` внутри контента (это добавляет WordPress, не нужно писать его вручную)
3. Кастомные GBM-классы могут вызывать предупреждение, если блок режим не зарегистрирован

## GBM Sliders & Scrolls — CSS Pitfalls

### 1. Битый CSS (незакрытый media-запрос)

**Проблема:** При добавлении CSS в конец `frontend.css` легко оставить media-запрос незакрытым (пропустить `}`). Это ломает ВСЕ стили после него — на десктопе перестают работать шрифты, сетки, отступы.

**Проверка:** После любого редактирования CSS-файла:
```bash
# Проверить парность скобок
grep -c '{' file.css | xargs -I{} echo "opens: {}"
grep -c '}' file.css | xargs -I{} echo "closes: {}"
# должны быть равны
```

**Добавление через heredoc в Docker:**
```bash
# ПРАВИЛЬНО (через cat >>, EOF без кавычек):
ssh host 'docker exec -i container bash -c "cat >> /path/to/file.css"' << 'CSSEOF'
.new-rule { property: value; }
CSSEOF

# НЕПРАВИЛЬНО — shell ломает CSS из-за экранирования
```

### 2. Картинки в слайдерах: aspect-ratio вместо фиксированной высоты

**Проблема:** В карточках `.bm-card-stack` картинки имеют `height: 220px; object-fit: cover`. В слайдерах карточки узкие (350-600px), при 220px высоты картинка обрезается до полоски.

**Фикс:** Переопределить высоту для картинок внутри слайдеров/скроллов:

```css
.gbm-slider .bm-card-stack .wp-block-image img,
.gbm-slider-2 .bm-card-stack .wp-block-image img,
.gbm-slider-3 .bm-card-stack .wp-block-image img,
.gbm-slider-mob .bm-card-stack .wp-block-image img,
.gbm-scroll .bm-card-stack .wp-block-image img,
.gbm-scroll-sm .bm-card-stack .wp-block-image img {
    height: auto !important;
    aspect-ratio: 16/9;
    object-fit: cover;
}
```

### 3. Первый/последний слайд обрезан padding'ом

**Проблема:** На мобильных первый слайд имеет `padding-left: 24px`, последний — `padding-right: 24px`. Картинка с `object-fit: cover` выглядит сдвинутой.

**Фикс:** Скорректировать `object-position`:

```css
@media (max-width: 781px) {
    .gbm-slider-2.swiper .swiper-slide:first-child .wp-block-image img,
    .gbm-slider-3.swiper .swiper-slide:first-child .wp-block-image img,
    .gbm-slider-mob.swiper .swiper-slide:first-child .wp-block-image img {
        object-position: right center;
    }
    .gbm-slider-2.swiper .swiper-slide:last-child .wp-block-image img,
    .gbm-slider-3.swiper .swiper-slide:last-child .wp-block-image img,
    .gbm-slider-mob.swiper .swiper-slide:last-child .wp-block-image img {
        object-position: left center;
    }
}
```

### 4. Галерея — 2 колонки на мобильном

```css
@media (max-width: 781px) {
    .wp-block-gallery.has-nested-images {
        grid-template-columns: repeat(2, 1fr) !important;
    }
}
```

### 5. Стилизация навигации Swiper

```css
/* Стрелки: белый круг 40px с тенью */
.gbm-slider.swiper .swiper-button-next,
.gbm-slider.swiper .swiper-button-prev {
    width: 40px;
    height: 40px;
    background: rgba(255,255,255,0.9);
    border-radius: 50%;
    box-shadow: 0 2px 8px rgba(0,0,0,0.12);
}
.gbm-slider.swiper .swiper-button-next::after,
.gbm-slider.swiper .swiper-button-prev::after {
    font-size: 16px;
    font-weight: 700;
    color: #333;
}

/* Пагинация: цвет акцента */
.gbm-slider.swiper .swiper-pagination-bullet {
    background: var(--wp--preset--color--accent, #0d9488);
    opacity: 0.4;
}
.gbm-slider.swiper .swiper-pagination-bullet-active {
    opacity: 1;
}
```

### 6. Удаление секций из контента через Python

Когда нужно удалить блоки Hero (или любые другие) из WordPress-поста:

```python
with open('content.txt') as f:
    content = f.read()

# Найти границы
marker = '6 Hero-блоков — разные форматы'
marker_pos = content.find(marker)
block_start = content[:marker_pos].rfind('<!-- wp:')

typ_pos = content.find('СЕКЦИЯ ТИПОГРАФИКИ')
before_typ = content[:typ_pos]
end_pos = before_typ.rfind('<!-- /wp:cover -->') + len('<!-- /wp:cover -->')

new_content = content[:block_start] + content[end_pos:]

with open('cleaned.txt', 'w') as f:
    f.write(new_content)
```
