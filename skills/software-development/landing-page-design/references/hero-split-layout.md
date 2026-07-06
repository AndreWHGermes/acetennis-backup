# Hero Split Layout — Content in Container, Image from Center to Edge

## Use Case

Когда нужно, чтобы:
- Текстовая часть Hero оставалась в рамках центрированного контейнера (max-width 1200px)
- Картинка занимала правую половину экрана от центра до правого края
- На мобильных картинка уходила под текст

Такой лейаут выглядит премиально — контент не растянут, а визуал «вырывается» на полный экран.

## CSS Implementation

```css
.hero {
  position: relative;
  overflow: hidden;
  background: #fff;
}

/* Desktop: 2 колонки grid */
@media (min-width: 1000px) {
  .hero {
    display: grid;
    grid-template-columns: 1fr 1fr;  /* 50% текст / 50% картинка */
    align-items: stretch;
    min-height: 100vh;
  }
}

/* Левая колонка — текст */
.hero-text-wrap {
  display: flex;
  align-items: center;
  padding: 90px 40px 60px;
  min-height: 100vh;
}

/* На больших экранах — выравнивание левого края текста по сетке 1200px */
@media (min-width: 1200px) {
  .hero-text-wrap {
    padding-left: calc((100vw - 1200px) / 2 + 40px);
    padding-right: 60px;
  }
}

.hero-text {
  max-width: 580px;
  width: 100%;
}

/* Правая колонка — картинка cover */
.hero-image-wrap {
  display: none;  /* скрыта на мобильных */
  position: relative;
  overflow: hidden;
}

@media (min-width: 1000px) {
  .hero-image-wrap {
    display: block;
  }
}

.hero-image-wrap img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Мобильная картинка — под текстом */
.hero-mobile-img {
  display: block;
  width: 100%;
  max-height: 45vh;
  overflow: hidden;
}

@media (min-width: 1000px) {
  .hero-mobile-img {
    display: none;
  }
}

.hero-mobile-img img {
  width: 100%;
  height: 45vh;
  object-fit: cover;
  display: block;
}
```

## HTML Structure

```html
<section class="hero">
  <!-- Левая колонка: текст в контейнере -->
  <div class="hero-text-wrap">
    <div class="hero-text">
      <div class="hero-label">✦ LABEL</div>
      <h1 class="hero-title">ЗАГОЛОВОК</h1>
      <p class="hero-desc">Описание</p>
      <div class="hero-btns">
        <a href="#" class="hero-btn hero-btn-primary">CTA</a>
      </div>
      <!-- Фишки/бейджи (опционально) -->
      <div class="features-badges">...</div>
      
      <!-- Картинка для мобильных — под текстом -->
      <div class="hero-mobile-img">
        <img src="photo.jpg" alt="...">
      </div>
    </div>
  </div>
  
  <!-- Правая колонка: картинка на десктопе -->
  <div class="hero-image-wrap">
    <!-- Декоративная подложка (опционально) -->
    <div class="hero-bg-circle"></div>
    <img src="photo.jpg" alt="...">
    <!-- Декоративные элементы поверх (опционально) -->
    <svg class="deco">...</svg>
  </div>
</section>
```

## Вариант с флексом (альтернатива grid)

Если нужна более гибкая центровка:

```css
.hero {
  display: flex;
  align-items: center;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
}

.hero-text-wrap {
  flex: 1;  /* занимает левую половину */
  max-width: 50vw;
  /* padding-left для выравнивания по сетке */
}

.hero-image-wrap {
  flex: 1;  /* занимает правую половину */
  max-width: 50vw;
}
```

## Питфоллы

1. **Картинка не показывается на мобильных** — не забыть `.hero-mobile-img` для `< 1000px`. Без неё пользователь увидит пустой Hero на телефоне.
2. **Перекрытие контента** — если левая колонка не `position: relative; z-index: 2`, декорации из правой колонки могут налезть на текст.
3. **overflow:hidden на hero** — обязателен, иначе картинка вылезет за пределы секции при object-fit:cover.
4. **object-fit не работает** — только на absolute/fixed позиционированных элементах или если заданы width + height. Проверить что у `img` есть `position: absolute; width: 100%; height: 100%; object-fit: cover`.
5. **Горизонтальный скролл на мобильных** — `.hero-mobile-img img` не должен быть шире вьюпорта. `max-height: 45vh` + `object-fit: cover` + `overflow: hidden` на родителе.
