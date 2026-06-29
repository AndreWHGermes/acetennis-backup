# Slider Card Types (тестовая страница)

Созданы 28.06.2026 для страницы «Тест слайдеров — все режимы» (ID 159).

## Тип A — Карточка с картинкой сверху

```html
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <!-- wp:image {"sizeSlug":"medium_large","linkDestination":"none"} -->
  <figure class="wp-block-image size-medium_large">
    <img src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" alt=""/>
  </figure>
  <!-- /wp:image -->
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Заголовок</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Описание</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->
```

## Тип B — Cover с картинкой на фоне, текст по центру

```html
<!-- wp:cover {"url":"http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg","dimRatio":40,"minHeight":250,"align":"","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:250px">
  <span aria-hidden="true" class="wp-block-cover__background has-background-dim-40 has-background-dim"></span>
  <img class="wp-block-cover__image-background" alt="" src="http://91.132.57.16:8095/wp-content/uploads/2026/06/stairs-bg.jpg" data-object-fit="cover"/>
  <div class="wp-block-cover__inner-container">
    <!-- wp:paragraph {"align":"center","style":{"color":{"text":"#ffffff"}},"fontSize":"large"} -->
    <p class="has-text-align-center has-large-font-size" style="color:#ffffff">Заголовок</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:cover -->
```

## Тип C — Текстовая карточка (bm-card-stack без картинки)

```html
<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
  <div class="card-body">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">Заголовок</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph -->
    <p>Текст карточки</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:group -->
```

## Тип D — Градиент слева направо (teal→transparent), текст слева 70%

```html
<!-- wp:cover {"overlayColor":"accent","style":{"color":{"gradient":"linear-gradient(135deg,#0d9488 0%,transparent 70%)"}},"dimRatio":0,"minHeight":250,"align":"","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:250px">
  <span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-0 has-background-dim"></span>
  <div class="wp-block-cover__inner-container" style="max-width:70%">
    <!-- wp:heading {"level":3,"style":{"color":{"text":"#ffffff"}}} -->
    <h3 class="wp-block-heading" style="color:#ffffff">Заголовок</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph {"style":{"color":{"text":"#ffffff"}}} -->
    <p style="color:#ffffff">Описание</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:cover -->
```

## Тип E — Градиент снизу вверх (transparent→teal), текст внизу, отступ 30%

```html
<!-- wp:cover {"overlayColor":"accent","style":{"color":{"gradient":"linear-gradient(0deg,#0d9488 0%,transparent 30%)"}},"dimRatio":0,"minHeight":250,"align":"","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:250px">
  <span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-0 has-background-dim"></span>
  <div class="wp-block-cover__inner-container" style="display:flex;flex-direction:column;justify-content:flex-end;height:100%;padding-top:30%">
    <!-- wp:heading {"level":3,"style":{"color":{"text":"#ffffff"}}} -->
    <h3 class="wp-block-heading" style="color:#ffffff">Заголовок</h3>
    <!-- /wp:heading -->
    <!-- wp:paragraph {"style":{"color":{"text":"#ffffff"}}} -->
    <p style="color:#ffffff">Описание</p>
    <!-- /wp:paragraph -->
  </div>
</div>
<!-- /wp:cover -->
```

## Примечания

- dimRatio:0 для типов D и E — градиент сам даёт цвет, оверлей не нужен
- Тип D: inner-container с `max-width:70%` ограничивает текст слева
- Тип E: inner-container с `justify-content:flex-end; padding-top:30%` прижимает текст к низу
- Для equal-height в смешанных наборах карточек: `.swiper-slide > * { height: 100% !important; flex: 1 1 auto; }`
