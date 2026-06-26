# Gutenberg Content Patterns — Hero Blocks, Typography, Lists, Tables

Reusable Gutenberg HTML snippets for building landing page content. All patterns are pure Gutenberg block markup — no custom PHP blocks needed. Copy-paste into page content or insert via wp-cli.

## 1. Hero Blocks — 6 Formats

### Hero 1: Text left + large image right (media-text)

```html
<!-- wp:media-text {"mediaId":90,"mediaType":"image","mediaUrl":"http://...jpg","imageFill":true,"mediaWidth":55,"align":"full","style":{"color":{"background":"#0f172a"},"spacing":{"padding":{"top":"3rem","bottom":"3rem","left":"2rem","right":"2rem"}}}} -->
<div class="wp-block-media-text alignfull is-image-fill" style="background-color:#0f172a;padding-top:3rem;padding-right:2rem;padding-bottom:3rem;padding-left:2rem;grid-template-columns:45% 55%"><figure class="wp-block-media-text__media"><img src="..." alt="" class="wp-image-90" style="object-position:50% 50%"/></figure><div class="wp-block-media-text__content">
<!-- wp:heading {"style":{"typography":{"fontSize":"clamp(2rem,4vw,3.5rem)","lineHeight":"1.1"}},"textColor":"base"} -->
<h2 class="wp-block-heading has-base-color has-text-color" style="font-size:clamp(2rem,4vw,3.5rem);line-height:1.1">Заголовок</h2>
<!-- /wp:heading -->
<!-- wp:paragraph {"textColor":"base"} -->
<p class="has-base-color has-text-color">Описание с ключевыми преимуществами.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button {"style":{"color":{"background":"#C9A84C","text":"#0f172a"}}} -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" style="background-color:#C9A84C;color:#0f172a">CTA</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons -->
</div></div>
<!-- /wp:media-text -->
```

**Key params:**
- `mediaWidth: 55` = image gets 55%, text gets 45%
- `grid-template-columns: 45% 55%` in inline style matches the mediaWidth inversion
- Dark background with white text (`has-base-color`)
- Gold accent button (`#C9A84C`)

### Hero 2: Image background + centered text (Cover)

```html
<!-- wp:cover {"align":"full","minHeight":80,"minHeightUnit":"vh","style":{"color":{"background":"#0f172a"},"spacing":{"padding":{"top":"7rem","bottom":"7rem","left":"2rem","right":"2rem"}}}} -->
<div class="wp-block-cover alignfull" style="padding-top:7rem;padding-right:2rem;padding-bottom:7rem;padding-left:2rem;min-height:80vh">
<span aria-hidden="true" class="wp-block-cover__background has-background-dim-30 has-background-dim"></span>
<img class="wp-block-cover__image-background wp-image-90" alt="" src="..." style="object-position:50% 50%" data-object-fit="cover"/>
<div class="wp-block-cover__inner-container is-layout-flow wp-block-cover-is-layout-flow">
<!-- wp:heading {"textAlign":"center","style":{"typography":{"fontSize":"clamp(2.5rem,6vw,4.5rem)","lineHeight":"1.1"}},"textColor":"base"} -->
<h1 class="wp-block-heading has-text-align-center has-base-color has-text-color" style="font-size:clamp(2.5rem,6vw,4.5rem);line-height:1.1">Текст</h1>
<!-- /wp:heading -->
<!-- wp:paragraph {"align":"center","style":{"typography":{"fontSize":"1.25rem"}},"textColor":"base"} -->
<p class="has-text-align-center has-base-color has-text-color" style="font-size:1.25rem">Подзаголовок</p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons"><!-- wp:button {"className":"is-style-outline"} -->
<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button">CTA</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons -->
</div></div>
<!-- /wp:cover -->
```

**Key params:**
- Image as `wp-block-cover__image-background` with `data-object-fit="cover"`
- `has-background-dim-30` = 30% dark overlay for text readability
- `is-style-outline` button for transparent style

### Hero 3: Text left + 2x2 grid of stats right

```html
<!-- wp:cover {"align":"full","style":{"color":{"gradient":"linear-gradient(135deg,#0f172a 0%,#1e293b 100%)"},"spacing":{"padding":{"top":"5rem","bottom":"5rem","left":"2rem","right":"2rem"}}},"minHeight":60,"minHeightUnit":"vh"} -->
<div class="wp-block-cover alignfull" style="padding-top:5rem;padding-right:2rem;padding-bottom:5rem;padding-left:2rem;min-height:60vh"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-20 has-background-dim"></span><div class="wp-block-cover__inner-container is-layout-flow wp-block-cover-is-layout-flow">
<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column {"width":"40%"} -->
<div class="wp-block-column" style="flex-basis:40%">
<!-- wp:heading {"style":{"typography":{"fontSize":"clamp(2rem,4vw,3rem)","lineHeight":"1.1"}},"textColor":"base"} -->
<h2 class="wp-block-heading has-base-color has-text-color" style="font-size:clamp(2rem,4vw,3rem);line-height:1.1">Почему выбирают нас</h2>
<!-- /wp:heading -->
<!-- wp:paragraph {"textColor":"base"} -->
<p class="has-base-color has-text-color">Текст описания.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button {"style":{"color":{"background":"#0d9488","text":"#ffffff"}}} -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" style="background-color:#0d9488;color:#ffffff">CTA</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons -->
</div>
<!-- /wp:column -->
<!-- wp:column {"width":"60%"} -->
<div class="wp-block-column" style="flex-basis:60%">
<!-- wp:columns {"style":{"spacing":{"blockGap":"1rem"}}} -->
<div class="wp-block-columns" style="gap:1rem">
<!-- wp:column {"style":{"spacing":{"padding":{"top":"1.5rem","right":"1.5rem","bottom":"1.5rem","left":"1.5rem"}}},"backgroundColor":"base","className":"bm-card-stack"} -->
<div class="wp-block-column bm-card-stack has-base-background-color has-background" style="padding-top:1.5rem;padding-right:1.5rem;padding-bottom:1.5rem;padding-left:1.5rem;border-radius:12px">
<!-- wp:paragraph {"style":{"typography":{"fontSize":"2rem","fontWeight":"700"}},"textColor":"accent"} -->
<p class="has-accent-color has-text-color" style="font-size:2rem;font-weight:700">15+</p>
<!-- /wp:paragraph --><!-- wp:paragraph -->
<p>лет на рынке</p>
<!-- /wp:paragraph --></div>
<!-- /wp:column -->
<!-- wp:column {"class":"bm-card-stack","backgroundColor":"base"} -->...<!-- /wp:column -->
</div>
<!-- /wp:columns -->
<!-- second row same -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->
</div></div>
<!-- /wp:cover -->
```

### Hero 4: Dark with 3 big numbers + CTA

Simple centered layout with 3 large statistics numbers:

```html
<!-- wp:cover {"align":"full","style":{"color":{"gradient":"linear-gradient(135deg,#0a0a0a 0%,#1a1a2e 100%)"},"spacing":{"padding":{"top":"6rem","bottom":"6rem"}}},"minHeight":60,"minHeightUnit":"vh"} -->
<!-- columns with 3 items, each: large number (clamp 2.5-4rem) + label -->
<!-- centered CTA button -->
```

### Hero 5: Split image + text (light version)

Same as Hero 1 but with white background and dark text, checkmarks inline:

```html
<!-- wp:paragraph {"style":{"typography":{"fontSize":"0.9rem"}}} -->
<p class="wp-block-paragraph" style="font-size:0.9rem">
  <strong>✓ Бесплатно</strong> · <strong>✓ 3D-проект</strong> · <strong>✓ Доставка</strong>
</p>
<!-- /wp:paragraph -->
```

### Hero 6: CTA with stats gradient

```html
<!-- wp:cover {"align":"full","style":{"color":{"gradient":"linear-gradient(135deg,#0d9488 0%,#2563eb 100%)"},"spacing":{"padding":{"top":"5rem","bottom":"5rem"}}},"minHeight":50,"minHeightUnit":"vh"} -->
<!-- centered heading + subtext + 3 columns of stats (Бесплатно, 1 день, 5 лет) + white CTA button -->
```

## 2. Typography — all heading levels

```html
<!-- All 6 heading levels with responsive font sizes: -->
<!-- wp:heading {"level":1,"style":{"typography":{"fontSize":"clamp(2rem,4vw,3.5rem)"}}} -->
<h1 class="wp-block-heading" style="font-size:clamp(2rem,4vw,3.5rem)">H1 заголовок</h1>
<!-- /wp:heading -->

<!-- wp:heading {"level":2,"style":{"typography":{"fontSize":"clamp(1.5rem,3vw,2.5rem)"}}} -->
<h2 class="wp-block-heading" style="font-size:clamp(1.5rem,3vw,2.5rem)">H2 заголовок</h2>
<!-- /wp:heading -->

<!-- wp:heading {"level":3,"style":{"typography":{"fontSize":"clamp(1.25rem,2.5vw,1.75rem)"}}} -->
<h3 class="wp-block-heading" style="font-size:clamp(1.25rem,2.5vw,1.75rem)">H3 заголовок</h3>
<!-- /wp:heading -->

<!-- h4-h6 use theme defaults -->
```

**4 text sizes (paragraph):**
```html
<!-- Огромный: 2rem -->
<!-- wp:paragraph {"style":{"typography":{"fontSize":"2rem"}}} -->
<p style="font-size:2rem"><strong>Огромный</strong> — текст</p>
<!-- /wp:paragraph -->

<!-- Большой: 1.5rem -->
<!-- wp:paragraph {"style":{"typography":{"fontSize":"1.5rem"}}} -->
<p style="font-size:1.5rem"><strong>Большой</strong> — текст</p>
<!-- /wp:paragraph -->

<!-- Средний (дефолт): 1.125rem -->
<!-- wp:paragraph {"style":{"typography":{"fontSize":"1.125rem"}}} -->
<p style="font-size:1.125rem"><strong>Средний</strong> — текст</p>
<!-- /wp:paragraph -->

<!-- Маленький: 0.875rem -->
<!-- wp:paragraph {"style":{"typography":{"fontSize":"0.875rem"}}} -->
<p style="font-size:0.875rem"><strong>Маленький</strong> — подписи, сноски</p>
<!-- /wp:paragraph -->
```

## 3. Lists — styled

### Checkmark list (bm-list-check)
```html
<!-- wp:list {"className":"bm-list-check"} -->
<ul class="bm-list-check wp-block-list">
<li>Индивидуальное проектирование</li>
<li>3D-визуализация бесплатно</li>
<li>Профессиональный монтаж</li>
</ul>
<!-- /wp:list -->
```

```css
.bm-list-check { list-style: none !important; padding-left: 0 !important; }
.bm-list-check li {
    position: relative; padding-left: 2rem; margin-bottom: 0.75rem;
    line-height: 1.5;
}
.bm-list-check li::before {
    content: "✓"; position: absolute; left: 0; top: 0;
    color: #0d9488; font-weight: 700; font-size: 1.25rem;
}
```

### Numbered list (bm-list-number)
```html
<!-- wp:list {"ordered":true,"className":"bm-list-number"} -->
<ol class="bm-list-number wp-block-list">
<li>Заявка на сайте</li>
<li>Бесплатный замер</li>
<li>Дизайн-проект</li>
</ol>
<!-- /wp:list -->
```

```css
.bm-list-number { counter-reset: list-counter; list-style: none !important; padding-left: 0 !important; }
.bm-list-number li {
    counter-increment: list-counter;
    position: relative; padding-left: 2.5rem; margin-bottom: 0.75rem;
    line-height: 1.5;
}
.bm-list-number li::before {
    content: counter(list-counter);
    position: absolute; left: 0; top: 0;
    width: 1.75rem; height: 1.75rem;
    background: #0d9488; color: #fff;
    font-size: 0.8rem; font-weight: 700;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
}
```

## 4. Table — scrollable on mobile

```html
<!-- wp:group {"className":"bm-table-wrap"} -->
<div class="wp-block-group bm-table-wrap">
<!-- wp:table -->
<figure class="wp-block-table">
<table>
<thead><tr><th>Материал</th><th>Срок</th><th>Цена</th><th>Стиль</th><th>Вес</th><th>Уход</th></tr></thead>
<tbody>
<tr><td>Дуб массив</td><td>50+ лет</td><td>120 000 ₽</td><td>Классика</td><td>Тяжёлый</td><td>Лак/масло</td></tr>
<!-- more rows -->
</tbody>
</table>
</figure>
<!-- /wp:table -->
</div>
<!-- /wp:group -->
```

```css
.bm-table-wrap { overflow-x: auto !important; -webkit-overflow-scrolling: touch; margin: 1rem 0; }
.bm-table-wrap table { width: 100%; min-width: 600px; border-collapse: collapse; }
.bm-table-wrap th { background: #0f172a; color: #fff; padding: 0.75rem 1rem; text-align: left; font-weight: 600; white-space: nowrap; }
.bm-table-wrap td { padding: 0.75rem 1rem; border-bottom: 1px solid #e2e8f0; }
.bm-table-wrap tr:nth-child(even) td { background: #f8f9fa; }
.bm-table-wrap tr:hover td { background: #e2e8f0; }
```

**Responsive behaviour:**
- Table gets `min-width: 600px` so it's wider than mobile viewport
- Wrapper has `overflow-x: auto` + `-webkit-overflow-scrolling: touch` for smooth scroll
- User can swipe horizontally on mobile
