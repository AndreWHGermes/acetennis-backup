# Card Variants CSS — Reference

Полный CSS для карточек-вариантов. Копируй в `assets/css/cards.css` темы.

## bm-card-stack — Картинка сверху, текст снизу

Gutenberg структура:
```
Group (class: bm-card-stack)
  ├── Image (полная ширина)
  └── Group (class: card-body)
      ├── Heading (h3/h4)
      ├── Paragraph
      └── Buttons → Button
```

```css
.bm-card-stack {
    border-radius: var(--radius-card);
    overflow: hidden;
    background: var(--c-bg);
    box-shadow: var(--shadow-sm);
    transition: box-shadow var(--transition), transform var(--transition);
}
.bm-card-stack:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-4px);
}
.bm-card-stack .wp-block-image {
    margin: 0 !important;
}
.bm-card-split .wp-block-column:last-child img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

/* Mobile: image ALWAYS first, text below */
@media (max-width: 781px) {
    .bm-card-split .wp-block-columns {
        flex-direction: column-reverse !important;
    }
    .bm-card-split .wp-block-column {
        padding: 1.5rem !important;
    }
}

## bm-card-gradient — Градиентный фон
}
.bm-card-stack .card-body h3,
.bm-card-stack .card-body h4 {
    margin-top: 0;
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--c-text);
}
.bm-card-stack .card-body p {
    color: var(--c-text-light);
    font-size: 0.95rem;
    line-height: 1.6;
    margin-bottom: 1rem;
}
.bm-card-stack .card-body .wp-block-button {
    margin: 0;
}
```

## bm-card-split — Текст слева, картинка справа

Gutenberg структура:
```
Group (class: bm-card-split)
  └── Columns (50/50, gap:0)
      ├── Column → Heading + Paragraph + Buttons
      └── Column → Image (полная высота)
```

```css
.bm-card-split {
    border-radius: var(--radius-card);
    overflow: hidden;
    background: var(--c-bg);
    box-shadow: var(--shadow-sm);
}
.bm-card-split .wp-block-columns {
    margin: 0 !important;
    gap: 0 !important;
}
.bm-card-split .wp-block-column {
    padding: 2rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.bm-card-split .wp-block-column:last-child {
    padding: 0;
}
.bm-card-split .wp-block-column:last-child .wp-block-image {
    margin: 0 !important;
    height: 100%;
}
.bm-card-split .wp-block-column:last-child img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

/* Mobile: image ALWAYS first, text below */
@media (max-width: 781px) {
    .bm-card-split .wp-block-columns {
        flex-direction: column-reverse !important;
    }
    .bm-card-split .wp-block-column {
        padding: 1.5rem !important;
    }
}

## bm-card-gradient — Градиентный фон

Gutenberg структура:
```
Cover (class: bm-card-gradient, customOverlayColor: #0d9488)
  └── Heading + Paragraph + Buttons (is-style-outline)
```

```css
.bm-card-gradient {
    border-radius: var(--radius-card);
    overflow: hidden;
    min-height: 280px;
    display: flex;
    align-items: flex-end;
}
.bm-card-gradient .wp-block-cover__inner-container {
    padding: 2rem;
    width: 100%;
}
.bm-card-gradient .wp-block-cover__inner-container h3,
.bm-card-gradient .wp-block-cover__inner-container h4 {
    color: #fff;
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 0.5rem;
}
.bm-card-gradient .wp-block-cover__inner-container p {
    color: rgba(255,255,255,0.9);
    font-size: 1rem;
    line-height: 1.5;
    margin-bottom: 1rem;
}
.bm-card-gradient .wp-block-cover__inner-container .wp-block-button .wp-block-button__link {
    background: rgba(255,255,255,0.2);
    color: #fff;
    border: 1px solid rgba(255,255,255,0.3);
}
```

## bm-card-hero — Full-bleed hero с overlay

Gutenberg структура:
```
Cover (class: bm-card-hero, align: full, minHeight: 50vh)
  ├── Картинка (фон)
  ├── Overlay (dimRatio: 50)
  └── Heading + Paragraph + Buttons
```

```css
.bm-card-hero {
    border-radius: var(--radius-card);
    overflow: hidden;
    min-height: 400px;
    display: flex;
    align-items: center;
}
.bm-card-hero .wp-block-cover__inner-container {
    padding: 3rem;
    max-width: 600px;
}
.bm-card-hero .wp-block-cover__inner-container h2 {
    color: #fff;
    font-size: 2.5rem;
    font-weight: 700;
    line-height: 1.2;
    margin-bottom: 1rem;
}
.bm-card-hero .wp-block-cover__inner-container p {
    color: rgba(255,255,255,0.9);
    font-size: 1.125rem;
    line-height: 1.6;
    margin-bottom: 1.5rem;
}
```

## В слайдере — карточки full-height

```css
.gbm-slider .bm-card-stack {
    height: 100%;
    display: flex;
    flex-direction: column;
}
.gbm-slider .bm-card-stack .card-body {
    flex: 1;
    display: flex;
    flex-direction: column;
}
.gbm-slider .bm-card-stack .card-body .wp-block-button {
    margin-top: auto;
}
```
