# DESIGN.md — Теннисная школа «Эйс»

> Демо-лендинг в дизайн-системе Material 3.
> Шрифт: **Inter** (Google Fonts)
> Иконки: **Lucide** (`data-lucide="..."`)

---

## 1. Бренд-палитра (Material 3 Tokens)

### Цвета бренда

| Роль           | Значение  | Пример использования                  |
| -------------- | --------- | ------------------------------------- |
| Primary        | `#65b730` | Основной цвет бренда, CTA-кнопки      |
| On Primary     | `#ffffff` | Текст на primary фоне                |
| Primary Container | `#d2f0b0` | Фон карточек, бейджей с primary оттенком |
| On Primary Container | `#1a3d00` | Текст на primary container        |
| Secondary      | `#1d3454` | Тёмно-синий — навигация, заголовки    |
| On Secondary   | `#ffffff` | Текст на secondary фоне              |
| Secondary Container | `#c3d5e8` | Боксы, контейнеры secondary        |
| On Secondary Container | `#001f33` | Текст на secondary container     |
| Tertiary       | `#2563eb` | Голубой — акценты, ссылки, ховеры    |
| On Tertiary    | `#ffffff` | Текст на tertiary фоне               |
| Surface        | `#fcfcf7` | Основной фон страницы                |
| On Surface     | `#1a1c18` | Основной текст                       |
| Surface Variant | `#e1e3da` | Альтернативный фон (секции)         |
| On Surface Variant | `#44483e` | Второстепенный текст              |
| Outline        | `#74786c` | Границы, рамки                       |
| Error          | `#ba1a1a` | Ошибки валидации формы               |
| On Error       | `#ffffff` | Текст на фоне ошибки                 |

### CSS Custom Properties

```css
:root {
  /* Primary */
  --md-primary: #65b730;
  --md-on-primary: #ffffff;
  --md-primary-container: #d2f0b0;
  --md-on-primary-container: #1a3d00;

  /* Secondary */
  --md-secondary: #1d3454;
  --md-on-secondary: #ffffff;
  --md-secondary-container: #c3d5e8;
  --md-on-secondary-container: #001f33;

  /* Tertiary */
  --md-tertiary: #2563eb;
  --md-on-tertiary: #ffffff;

  /* Surface */
  --md-surface: #fcfcf7;
  --md-on-surface: #1a1c18;
  --md-surface-variant: #e1e3da;
  --md-on-surface-variant: #44483e;
  --md-outline: #74786c;

  /* Error */
  --md-error: #ba1a1a;
  --md-on-error: #ffffff;

  /* Shape / Radius */
  --md-shape-none: 0px;
  --md-shape-xs: 4px;
  --md-shape-sm: 8px;
  --md-shape-md: 12px;
  --md-shape-lg: 16px;
  --md-shape-xl: 24px;
  --md-shape-full: 9999px;
}
```

---

## 2. Типографика

Шрифт: **Inter** (300 / 400 / 500 / 600 / 700).

```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

:root {
  --md-font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
```

### Стили

| Стиль              | Weight | Size   | Line-Height | Использование                     |
| ------------------ | ------ | ------ | ----------- | --------------------------------- |
| `.md-display-lg`   | 700    | 57px   | 64px        | Герой — главный заголовок        |
| `.md-display-md`   | 700    | 45px   | 52px        | Заголовки секций                 |
| `.md-display-sm`   | 600    | 36px   | 44px        | Подзаголовки секций              |
| `.md-headline-lg`  | 600    | 28px   | 36px        | Названия карточек тарифов        |
| `.md-headline-md`  | 600    | 24px   | 32px        | Имя тренера                       |
| `.md-headline-sm`  | 500    | 20px   | 28px        | Подзаголовки внутри секций       |
| `.md-title-lg`     | 500    | 18px   | 24px        | Меню, навигация                   |
| `.md-title-md`     | 500    | 16px   | 24px        | Кнопки, цены                      |
| `.md-title-sm`     | 500    | 14px   | 20px        | Подписи кнопок                    |
| `.md-body-lg`      | 400    | 16px   | 24px        | Основной текст                    |
| `.md-body-md`      | 400    | 14px   | 20px        | Текст поменьше                    |
| `.md-body-sm`      | 400    | 12px   | 16px        | Вспомогательный текст             |
| `.md-label-lg`     | 500    | 14px   | 20px        | Метки, бейджи                     |
| `.md-label-md`     | 500    | 12px   | 16px        | Маленькие метки                   |
| `.md-label-sm`     | 500    | 11px   | 16px        | Капшен — самые мелкие             |

```css
.md-display-lg { font-family: var(--md-font-family); font-weight: 700; font-size: 57px; line-height: 64px; }
.md-display-md { font-family: var(--md-font-family); font-weight: 700; font-size: 45px; line-height: 52px; }
.md-display-sm { font-family: var(--md-font-family); font-weight: 600; font-size: 36px; line-height: 44px; }
.md-headline-lg { font-family: var(--md-font-family); font-weight: 600; font-size: 28px; line-height: 36px; }
.md-headline-md { font-family: var(--md-font-family); font-weight: 500; font-size: 24px; line-height: 32px; }
.md-headline-sm { font-family: var(--md-font-family); font-weight: 500; font-size: 20px; line-height: 28px; }
.md-title-lg  { font-family: var(--md-font-family); font-weight: 500; font-size: 18px; line-height: 24px; }
.md-title-md  { font-family: var(--md-font-family); font-weight: 500; font-size: 16px; line-height: 24px; }
.md-title-sm  { font-family: var(--md-font-family); font-weight: 500; font-size: 14px; line-height: 20px; }
.md-body-lg   { font-family: var(--md-font-family); font-weight: 400; font-size: 16px; line-height: 24px; }
.md-body-md   { font-family: var(--md-font-family); font-weight: 400; font-size: 14px; line-height: 20px; }
.md-body-sm   { font-family: var(--md-font-family); font-weight: 400; font-size: 12px; line-height: 16px; }
.md-label-lg  { font-family: var(--md-font-family); font-weight: 500; font-size: 14px; line-height: 20px; }
.md-label-md  { font-family: var(--md-font-family); font-weight: 500; font-size: 12px; line-height: 16px; }
.md-label-sm  { font-family: var(--md-font-family); font-weight: 500; font-size: 11px; line-height: 16px; text-transform: uppercase; letter-spacing: 0.5px; }
```

---

## 3. Spacing (4px Grid)

```css
:root {
  --md-space-1: 4px;
  --md-space-2: 8px;
  --md-space-3: 12px;
  --md-space-4: 16px;
  --md-space-5: 20px;
  --md-space-6: 24px;
  --md-space-7: 28px;
  --md-space-8: 32px;
  --md-space-9: 36px;
  --md-space-10: 40px;
  --md-space-12: 48px;
  --md-space-14: 56px;
  --md-space-15: 60px;
  --md-space-16: 64px;
  --md-space-20: 80px;
  --md-space-24: 96px;
}
```

| Переменная     | px    | Использование                   |
| -------------- | ----- | ------------------------------- |
| `--md-space-1` | 4px   | Микро-отступы, иконки           |
| `--md-space-2` | 8px   | Отступ внутри кнопок            |
| `--md-space-3` | 12px  | Padding в карточках (min)       |
| `--md-space-4` | 16px  | Padding в карточках, формах     |
| `--md-space-5` | 20px  | Отступ между элементами         |
| `--md-space-6` | 24px  | Gap между карточками            |
| `--md-space-8` | 32px  | Отступ внутри секций            |
| `--md-space-10`| 40px  | Расстояние между секциями       |
| `--md-space-15`| 60px  | Крупные отступы (Hero → секция) |
| `--md-space-16`| 64px  | Padding секций (desktop)        |
| `--md-space-20`| 80px  | Hero padding                    |
| `--md-space-24`| 96px  | Максимальные отбивки            |

---

## 4. Elevation (5 уровней теней)

```css
:root {
  --md-elevation-0: none;
  --md-elevation-1: 0px 1px 3px 0px rgba(0,0,0,0.08), 0px 1px 2px 0px rgba(0,0,0,0.04);
  --md-elevation-2: 0px 2px 6px 0px rgba(0,0,0,0.08), 0px 1px 3px 0px rgba(0,0,0,0.04);
  --md-elevation-3: 0px 4px 12px 0px rgba(0,0,0,0.08), 0px 2px 4px 0px rgba(0,0,0,0.04);
  --md-elevation-4: 0px 6px 20px 0px rgba(0,0,0,0.08), 0px 3px 6px 0px rgba(0,0,0,0.04);
  --md-elevation-5: 0px 8px 30px 0px rgba(0,0,0,0.10), 0px 4px 8px 0px rgba(0,0,0,0.04);
}
```

| Level | Использование                          |
| ----- | -------------------------------------- |
| 0     | Плоские элементы, фон                  |
| 1     | Инпуты формы, мелкие элементы          |
| 2     | Карточки тарифов, карточки тренеров    |
| 3     | Карточка при ховере, модалки           |
| 4     | CTA-кнопка при ховере, sticky-шапка    |
| 5     | Наведённая карточка тарифа (акцент)    |

---

## 5. Компоненты

### 5.1 Hero

#### HTML-структура

```html
<section class="hero">
  <div class="hero__content">
    <span class="hero__badge md-label-lg">Теннисная школа</span>
    <h1 class="hero__title md-display-lg">Теннисная школа «Эйс»</h1>
    <p class="hero__subtitle md-headline-sm">
      Профессиональное обучение большому теннису для детей и взрослых.
      Индивидуальный подход, опытные тренеры, современные корты.
    </p>
    <button class="md-button md-button--primary">
      <i data-lucide="tennis" class="md-button__icon"></i>
      Записаться
    </button>
  </div>
  <div class="hero__visual">
    <!-- Декоративный элемент / фоновая графика -->
  </div>
</section>
```

#### CSS

```css
.hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--md-space-20) var(--md-space-16);
  background: linear-gradient(135deg, var(--md-surface) 0%, var(--md-primary-container) 100%);
  min-height: 90vh;
}

.hero__content {
  max-width: 640px;
  display: flex;
  flex-direction: column;
  gap: var(--md-space-6);
}

.hero__badge {
  display: inline-flex;
  align-items: center;
  padding: var(--md-space-1) var(--md-space-3);
  background: var(--md-primary);
  color: var(--md-on-primary);
  border-radius: var(--md-shape-full);
  width: fit-content;
}

.hero__title {
  color: var(--md-on-surface);
  margin: 0;
}

.hero__subtitle {
  color: var(--md-on-surface-variant);
  margin: 0;
}

.hero__visual {
  width: 480px;
  height: 480px;
  background: radial-gradient(circle at center, var(--md-primary) 0%, transparent 70%);
  opacity: 0.15;
  border-radius: var(--md-shape-full);
}

@media (max-width: 768px) {
  .hero {
    flex-direction: column;
    padding: var(--md-space-10) var(--md-space-6);
    text-align: center;
  }
  .hero__visual { display: none; }
}
```

---

### 5.2 Card (тарифы)

#### HTML-структура

```html
<section class="pricing section">
  <div class="section__header">
    <h2 class="section__title md-display-sm">Выберите свой формат</h2>
    <p class="section__subtitle md-body-lg">Тарифы на любой уровень подготовки</p>
  </div>

  <div class="pricing__grid">
    <!-- Карточка 1: Индивидуально -->
    <article class="md-card md-card--pricing">
      <div class="md-card__header">
        <i data-lucide="user" class="md-card__icon"></i>
        <h3 class="md-card__title md-headline-lg">Индивидуально</h3>
      </div>
      <div class="md-card__body">
        <div class="md-card__price">
          <span class="md-card__price-value md-display-md">3 500</span>
          <span class="md-card__price-currency md-title-lg">₽ / час</span>
        </div>
        <ul class="md-card__features">
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Личный тренер</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Гибкое расписание</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Видеоанализ техники</li>
        </ul>
      </div>
      <div class="md-card__footer">
        <button class="md-button md-button--outline">Выбрать</button>
      </div>
    </article>

    <!-- Карточка 2: Группа (рекомендуемая) -->
    <article class="md-card md-card--pricing md-card--featured">
      <span class="md-card__badge md-label-md">Популярное</span>
      <div class="md-card__header">
        <i data-lucide="users" class="md-card__icon"></i>
        <h3 class="md-card__title md-headline-lg">Группа</h3>
      </div>
      <div class="md-card__body">
        <div class="md-card__price">
          <span class="md-card__price-value md-display-md">1 800</span>
          <span class="md-card__price-currency md-title-lg">₽ / занятие</span>
        </div>
        <ul class="md-card__features">
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>До 4 человек в группе</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Спарринг-партнёры</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Турнирная практика</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Скидка на абонемент</li>
        </ul>
      </div>
      <div class="md-card__footer">
        <button class="md-button md-button--primary">Выбрать</button>
      </div>
    </article>

    <!-- Карточка 3: Абонемент -->
    <article class="md-card md-card--pricing">
      <div class="md-card__header">
        <i data-lucide="crown" class="md-card__icon"></i>
        <h3 class="md-card__title md-headline-lg">Абонемент</h3>
      </div>
      <div class="md-card__body">
        <div class="md-card__price">
          <span class="md-card__price-value md-display-md">12 000</span>
          <span class="md-card__price-currency md-title-lg">₽ / месяц</span>
        </div>
        <ul class="md-card__features">
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>8 занятий в месяц</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Любой формат</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Фитнес-тест</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Приоритетная запись</li>
          <li class="md-card__feature"><i data-lucide="check" class="md-card__check"></i>Скидка 10% на экипировку</li>
        </ul>
      </div>
      <div class="md-card__footer">
        <button class="md-button md-button--outline">Выбрать</button>
      </div>
    </article>
  </div>
</section>
```

#### CSS

```css
.pricing__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--md-space-6);
  padding: var(--md-space-16);
  max-width: 1200px;
  margin-inline: auto;
}

.md-card--pricing {
  background: var(--md-surface);
  border: 1px solid var(--md-outline);
  border-radius: var(--md-shape-lg);
  padding: var(--md-space-8);
  display: flex;
  flex-direction: column;
  gap: var(--md-space-6);
  box-shadow: var(--md-elevation-2);
  transition: box-shadow 0.3s ease, transform 0.3s ease;
  position: relative;
}

.md-card--pricing:hover {
  box-shadow: var(--md-elevation-5);
  transform: translateY(-4px);
}

.md-card--featured {
  border: 2px solid var(--md-primary);
  box-shadow: var(--md-elevation-3);
}

.md-card--featured:hover {
  box-shadow: var(--md-elevation-5);
}

.md-card__badge {
  position: absolute;
  top: var(--md-space-3);
  right: var(--md-space-3);
  background: var(--md-primary);
  color: var(--md-on-primary);
  padding: var(--md-space-1) var(--md-space-3);
  border-radius: var(--md-shape-full);
}

.md-card__header {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--md-space-2);
  text-align: center;
}

.md-card__icon {
  width: 40px;
  height: 40px;
  color: var(--md-primary);
}

.md-card__title {
  color: var(--md-secondary);
  margin: 0;
}

.md-card__body {
  display: flex;
  flex-direction: column;
  gap: var(--md-space-5);
  flex: 1;
}

.md-card__price {
  text-align: center;
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: var(--md-space-2);
}

.md-card__price-value {
  color: var(--md-primary);
  line-height: 1;
}

.md-card__price-currency {
  color: var(--md-on-surface-variant);
}

.md-card__features {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: var(--md-space-3);
}

.md-card__feature {
  display: flex;
  align-items: center;
  gap: var(--md-space-2);
  color: var(--md-on-surface);
  font-family: var(--md-font-family);
  font-size: 14px;
}

.md-card__check {
  width: 18px;
  height: 18px;
  color: var(--md-primary);
  flex-shrink: 0;
}

.md-card__footer {
  display: flex;
  justify-content: center;
}

@media (max-width: 900px) {
  .pricing__grid {
    grid-template-columns: 1fr;
    padding: var(--md-space-6);
  }
}
```

---

### 5.3 Card (тренер)

#### HTML-структура

```html
<section class="coaches section">
  <div class="section__header">
    <h2 class="section__title md-display-sm">Наши тренеры</h2>
    <p class="section__subtitle md-body-lg">Профессионалы с опытом работы от 10 лет</p>
  </div>

  <div class="coaches__grid">
    <!-- Тренер 1 -->
    <article class="md-card md-card--coach">
      <div class="md-card__avatar">
        <div class="md-card__avatar-placeholder">
          <i data-lucide="user" class="md-card__avatar-icon"></i>
        </div>
      </div>
      <div class="md-card__info">
        <h3 class="md-card__name md-headline-md">Александр Кузнецов</h3>
        <span class="md-card__role md-label-lg">Старший тренер, КМС</span>
        <p class="md-card__bio md-body-md">
          Опыт преподавания — 14 лет. Работал с юниорами сборной России.
          Специализация: техника подачи и передвижения у сетки.
        </p>
        <div class="md-card__socials">
          <a href="#" class="md-card__social-link" aria-label="Instagram">
            <i data-lucide="instagram" class="md-card__social-icon"></i>
          </a>
          <a href="#" class="md-card__social-link" aria-label="Telegram">
            <i data-lucide="send" class="md-card__social-icon"></i>
          </a>
        </div>
      </div>
    </article>

    <!-- Тренер 2 -->
    <article class="md-card md-card--coach">
      <div class="md-card__avatar">
        <div class="md-card__avatar-placeholder md-card__avatar-placeholder--secondary">
          <i data-lucide="user" class="md-card__avatar-icon"></i>
        </div>
      </div>
      <div class="md-card__info">
        <h3 class="md-card__name md-headline-md">Елена Морозова</h3>
        <span class="md-card__role md-label-lg">Тренер по физподготовке</span>
        <p class="md-card__bio md-body-md">
          Мастер спорта по большому теннису. Автор методики «Теннис+» для
          комплексного развития юных спортсменов.
        </p>
        <div class="md-card__socials">
          <a href="#" class="md-card__social-link" aria-label="Instagram">
            <i data-lucide="instagram" class="md-card__social-icon"></i>
          </a>
          <a href="#" class="md-card__social-link" aria-label="Telegram">
            <i data-lucide="send" class="md-card__social-icon"></i>
          </a>
        </div>
      </div>
    </article>

    <!-- Тренер 3 -->
    <article class="md-card md-card--coach">
      <div class="md-card__avatar">
        <div class="md-card__avatar-placeholder md-card__avatar-placeholder--tertiary">
          <i data-lucide="user" class="md-card__avatar-icon"></i>
        </div>
      </div>
      <div class="md-card__info">
        <h3 class="md-card__name md-headline-md">Дмитрий Белов</h3>
        <span class="md-card__role md-label-lg">Тренер по тактике</span>
        <p class="md-card__bio md-body-md">
          Экс-участник ATP-тура. 12 лет тренерской практики.
          Специализация: тактическая подготовка, игра на харде и грунте.
        </p>
        <div class="md-card__socials">
          <a href="#" class="md-card__social-link" aria-label="Instagram">
            <i data-lucide="instagram" class="md-card__social-icon"></i>
          </a>
          <a href="#" class="md-card__social-link" aria-label="Telegram">
            <i data-lucide="send" class="md-card__social-icon"></i>
          </a>
        </div>
      </div>
    </article>
  </div>
</section>
```

#### CSS

```css
.coaches__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--md-space-6);
  padding: var(--md-space-16);
  max-width: 1200px;
  margin-inline: auto;
}

.md-card--coach {
  background: var(--md-surface);
  border: 1px solid var(--md-outline);
  border-radius: var(--md-shape-lg);
  padding: var(--md-space-8);
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: var(--md-space-5);
  box-shadow: var(--md-elevation-2);
  transition: box-shadow 0.3s ease, transform 0.3s ease;
}

.md-card--coach:hover {
  box-shadow: var(--md-elevation-4);
  transform: translateY(-3px);
}

.md-card__avatar {
  width: 120px;
  height: 120px;
  border-radius: var(--md-shape-full);
  overflow: hidden;
}

.md-card__avatar-placeholder {
  width: 100%;
  height: 100%;
  background: var(--md-primary-container);
  display: flex;
  align-items: center;
  justify-content: center;
}

.md-card__avatar-placeholder--secondary {
  background: var(--md-secondary-container);
}

.md-card__avatar-placeholder--tertiary {
  background: var(--md-primary-container);
}

.md-card__avatar-icon {
  width: 48px;
  height: 48px;
  color: var(--md-primary);
}

.md-card__avatar-placeholder--secondary .md-card__avatar-icon {
  color: var(--md-secondary);
}

.md-card__avatar-placeholder--tertiary .md-card__avatar-icon {
  color: var(--md-tertiary);
}

.md-card__info {
  display: flex;
  flex-direction: column;
  gap: var(--md-space-2);
}

.md-card__name {
  color: var(--md-secondary);
  margin: 0;
}

.md-card__role {
  color: var(--md-primary);
  margin: 0;
}

.md-card__bio {
  color: var(--md-on-surface-variant);
  margin: var(--md-space-3) 0 0;
}

.md-card__socials {
  display: flex;
  gap: var(--md-space-3);
  justify-content: center;
  margin-top: var(--md-space-3);
}

.md-card__social-link {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: var(--md-shape-full);
  background: var(--md-surface-variant);
  color: var(--md-on-surface-variant);
  transition: background 0.2s ease, color 0.2s ease;
}

.md-card__social-link:hover {
  background: var(--md-primary);
  color: var(--md-on-primary);
}

.md-card__social-icon {
  width: 18px;
  height: 18px;
}

@media (max-width: 900px) {
  .coaches__grid {
    grid-template-columns: 1fr;
    padding: var(--md-space-6);
  }
}
```

---

### 5.4 Form

#### HTML-структура

```html
<section class="signup section">
  <div class="section__header">
    <h2 class="section__title md-display-sm">Записаться на пробное занятие</h2>
    <p class="section__subtitle md-body-lg">
      Первое занятие — бесплатно. Заполните форму, и мы свяжемся с вами.
    </p>
  </div>

  <form class="md-form">
    <div class="md-form__fields">
      <!-- Имя -->
      <div class="md-form__field">
        <label class="md-form__label md-label-lg" for="name">Ваше имя</label>
        <div class="md-form__input-wrapper">
          <i data-lucide="user" class="md-form__input-icon"></i>
          <input
            type="text"
            id="name"
            class="md-form__input md-body-lg"
            placeholder="Иван Петров"
            required
          />
        </div>
      </div>

      <!-- Телефон -->
      <div class="md-form__field">
        <label class="md-form__label md-label-lg" for="phone">Телефон</label>
        <div class="md-form__input-wrapper">
          <i data-lucide="phone" class="md-form__input-icon"></i>
          <input
            type="tel"
            id="phone"
            class="md-form__input md-body-lg"
            placeholder="+7 (999) 123-45-67"
            required
          />
        </div>
      </div>

      <!-- Email -->
      <div class="md-form__field">
        <label class="md-form__label md-label-lg" for="email">Email</label>
        <div class="md-form__input-wrapper">
          <i data-lucide="mail" class="md-form__input-icon"></i>
          <input
            type="email"
            id="email"
            class="md-form__input md-body-lg"
            placeholder="ivan@example.com"
            required
          />
        </div>
      </div>
    </div>

    <button type="submit" class="md-button md-button--primary md-button--full">
      <i data-lucide="calendar-check" class="md-button__icon"></i>
      Записаться на пробное
    </button>

    <p class="md-form__disclaimer md-body-sm">
      Нажимая «Записаться», вы соглашаетесь с
      <a href="#" class="md-form__link">политикой обработки данных</a>.
    </p>
  </form>
</section>
```

#### CSS

```css
.signup {
  background: var(--md-surface-variant);
}

.md-form {
  max-width: 520px;
  margin: 0 auto;
  padding: var(--md-space-8);
  background: var(--md-surface);
  border-radius: var(--md-shape-xl);
  box-shadow: var(--md-elevation-3);
  display: flex;
  flex-direction: column;
  gap: var(--md-space-6);
}

.md-form__fields {
  display: flex;
  flex-direction: column;
  gap: var(--md-space-5);
}

.md-form__field {
  display: flex;
  flex-direction: column;
  gap: var(--md-space-2);
}

.md-form__label {
  color: var(--md-on-surface);
}

.md-form__input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.md-form__input-icon {
  position: absolute;
  left: var(--md-space-4);
  width: 20px;
  height: 20px;
  color: var(--md-on-surface-variant);
  pointer-events: none;
}

.md-form__input {
  width: 100%;
  padding: var(--md-space-4) var(--md-space-4) var(--md-space-4) var(--md-space-10);
  border: 1px solid var(--md-outline);
  border-radius: var(--md-shape-sm);
  background: var(--md-surface);
  color: var(--md-on-surface);
  font-family: var(--md-font-family);
  outline: none;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.md-form__input::placeholder {
  color: var(--md-on-surface-variant);
  opacity: 0.6;
}

.md-form__input:focus {
  border-color: var(--md-primary);
  box-shadow: 0 0 0 3px rgba(101, 183, 48, 0.15);
}

.md-form__input--error {
  border-color: var(--md-error);
}

.md-form__input--error:focus {
  box-shadow: 0 0 0 3px rgba(186, 26, 26, 0.15);
}

.md-form__disclaimer {
  color: var(--md-on-surface-variant);
  text-align: center;
  margin: 0;
}

.md-form__link {
  color: var(--md-tertiary);
  text-decoration: underline;
}

.md-form__link:hover {
  color: var(--md-primary);
}

@media (max-width: 600px) {
  .md-form {
    padding: var(--md-space-6);
    margin: 0 var(--md-space-4);
  }
}
```

---

### 5.5 Button

#### HTML-структура (3 вариации)

```html
<!-- Primary Filled Button -->
<button class="md-button md-button--primary">
  <i data-lucide="tennis" class="md-button__icon"></i>
  Записаться
</button>

<!-- Outline Button -->
<button class="md-button md-button--outline">
  <i data-lucide="info" class="md-button__icon"></i>
  Подробнее
</button>

<!-- Text Button -->
<button class="md-button md-button--text">
  Узнать больше
  <i data-lucide="arrow-right" class="md-button__icon"></i>
</button>

<!-- Full-width modifier -->
<button class="md-button md-button--primary md-button--full">
  <i data-lucide="calendar-check" class="md-button__icon"></i>
  Записаться на пробное
</button>
```

#### CSS

```css
.md-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--md-space-2);
  padding: var(--md-space-3) var(--md-space-6);
  border: none;
  border-radius: var(--md-shape-full);
  font-family: var(--md-font-family);
  font-weight: 500;
  font-size: 16px;
  line-height: 24px;
  cursor: pointer;
  transition: background 0.25s ease, box-shadow 0.25s ease, transform 0.15s ease;
  text-decoration: none;
}

.md-button:active {
  transform: scale(0.97);
}

/* Primary filled */
.md-button--primary {
  background: var(--md-primary);
  color: var(--md-on-primary);
  box-shadow: var(--md-elevation-2);
}

.md-button--primary:hover {
  background: #55a028;
  box-shadow: var(--md-elevation-4);
}

.md-button--primary:focus-visible {
  outline: 2px solid var(--md-primary);
  outline-offset: 2px;
}

/* Outline */
.md-button--outline {
  background: transparent;
  color: var(--md-primary);
  border: 2px solid var(--md-primary);
}

.md-button--outline:hover {
  background: var(--md-primary-container);
  color: var(--md-on-primary-container);
}

/* Text */
.md-button--text {
  background: transparent;
  color: var(--md-primary);
  padding: var(--md-space-2) var(--md-space-4);
}

.md-button--text:hover {
  background: rgba(101, 183, 48, 0.08);
}

/* Full width */
.md-button--full {
  width: 100%;
}

/* Icon sizing */
.md-button__icon {
  width: 20px;
  height: 20px;
}
```

---

### 5.6 Footer

#### HTML-структура

```html
<footer class="footer">
  <div class="footer__inner">
    <div class="footer__brand">
      <h3 class="footer__logo md-headline-sm">Теннисная школа «Эйс»</h3>
      <p class="footer__tagline md-body-md">
        Большой теннис для всех — от новичков до профессионалов.
      </p>
    </div>

    <div class="footer__nav">
      <div class="footer__nav-group">
        <h4 class="footer__nav-title md-label-lg">Услуги</h4>
        <a href="#" class="footer__nav-link md-body-md">Индивидуальные занятия</a>
        <a href="#" class="footer__nav-link md-body-md">Групповые занятия</a>
        <a href="#" class="footer__nav-link md-body-md">Абонементы</a>
      </div>
      <div class="footer__nav-group">
        <h4 class="footer__nav-title md-label-lg">Контакты</h4>
        <a href="tel:+74951234567" class="footer__nav-link md-body-md">+7 (495) 123-45-67</a>
        <a href="mailto:info@ace-tennis.ru" class="footer__nav-link md-body-md">info@ace-tennis.ru</a>
        <span class="footer__nav-link md-body-md">ул. Спортивная, 10</span>
      </div>
    </div>

    <div class="footer__socials">
      <a href="#" class="footer__social-link" aria-label="Instagram">
        <i data-lucide="instagram" class="footer__social-icon"></i>
      </a>
      <a href="#" class="footer__social-link" aria-label="Telegram">
        <i data-lucide="send" class="footer__social-icon"></i>
      </a>
      <a href="#" class="footer__social-link" aria-label="YouTube">
        <i data-lucide="youtube" class="footer__social-icon"></i>
      </a>
      <a href="#" class="footer__social-link" aria-label="VK">
        <i data-lucide="globe" class="footer__social-icon"></i>
      </a>
    </div>

    <div class="footer__bottom">
      <p class="footer__copy md-body-sm">
        © 2025 Теннисная школа «Эйс». Все права защищены.
      </p>
    </div>
  </div>
</footer>
```

#### CSS

```css
.footer {
  background: var(--md-secondary);
  color: var(--md-on-secondary);
  padding: var(--md-space-16) var(--md-space-16) var(--md-space-8);
}

.footer__inner {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1.5fr 2fr 1fr;
  gap: var(--md-space-10);
}

.footer__brand {
  display: flex;
  flex-direction: column;
  gap: var(--md-space-3);
}

.footer__logo {
  color: var(--md-primary);
  margin: 0;
}

.footer__tagline {
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
}

.footer__nav {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--md-space-8);
}

.footer__nav-group {
  display: flex;
  flex-direction: column;
  gap: var(--md-space-2);
}

.footer__nav-title {
  color: var(--md-primary);
  margin: 0 0 var(--md-space-1);
}

.footer__nav-link {
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  transition: color 0.2s ease;
}

.footer__nav-link:hover {
  color: var(--md-primary);
}

.footer__socials {
  display: flex;
  gap: var(--md-space-3);
  justify-content: flex-end;
  align-items: flex-start;
}

.footer__social-link {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--md-shape-full);
  background: rgba(255, 255, 255, 0.1);
  color: var(--md-on-secondary);
  transition: background 0.25s ease, color 0.25s ease;
}

.footer__social-link:hover {
  background: var(--md-primary);
  color: var(--md-on-primary);
}

.footer__social-icon {
  width: 20px;
  height: 20px;
}

.footer__bottom {
  grid-column: 1 / -1;
  border-top: 1px solid rgba(255, 255, 255, 0.15);
  padding-top: var(--md-space-6);
  margin-top: var(--md-space-6);
  text-align: center;
}

.footer__copy {
  color: rgba(255, 255, 255, 0.5);
  margin: 0;
}

@media (max-width: 768px) {
  .footer__inner {
    grid-template-columns: 1fr;
    gap: var(--md-space-8);
  }
  .footer__nav {
    grid-template-columns: 1fr;
  }
  .footer__socials {
    justify-content: center;
  }
}
```

---

## 6. Референсы анимаций

### 6.1 fadeInUp

```css
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(24px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.md-animate-fade-in-up {
  animation: fadeInUp 0.5s cubic-bezier(0.4, 0, 0.2, 1) forwards;
}
```

### 6.2 fadeIn

```css
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.md-animate-fade-in {
  animation: fadeIn 0.4s ease forwards;
}
```

### 6.3 Stagger (задержки для сеток)

Используйте классы задержки на элементах внутри сетки:

```css
.md-stagger-1  { animation-delay: 0.05s; }
.md-stagger-2  { animation-delay: 0.10s; }
.md-stagger-3  { animation-delay: 0.15s; }
.md-stagger-4  { animation-delay: 0.20s; }
.md-stagger-5  { animation-delay: 0.25s; }
.md-stagger-6  { animation-delay: 0.30s; }
```

### 6.4 Пример применения на сетке тарифов

```html
<div class="pricing__grid">
  <article class="md-card md-card--pricing md-animate-fade-in-up md-stagger-1">…</article>
  <article class="md-card md-card--pricing md-card--featured md-animate-fade-in-up md-stagger-2">…</article>
  <article class="md-card md-card--pricing md-animate-fade-in-up md-stagger-3">…</article>
</div>
```

### 6.5 Hover micro-interactions

```css
/* Карточка — подъём + тень */
.md-card--pricing,
.md-card--coach {
  transition: box-shadow 0.3s ease, transform 0.3s ease;
}

.md-card--pricing:hover,
.md-card--coach:hover {
  transform: translateY(-4px);
  box-shadow: var(--md-elevation-5);
}

/* Кнопка — scale на клик */
.md-button {
  transition: background 0.25s ease, box-shadow 0.25s ease, transform 0.15s ease;
}

.md-button:active {
  transform: scale(0.97);
}

/* Cсылки соцсетей — смена фона */
.footer__social-link,
.md-card__social-link {
  transition: background 0.25s ease, color 0.25s ease;
}

/* Инпут — фокус с подсветкой */
.md-form__input {
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
```

### 6.6 Scroll-trigger (рекомендация)

Для появления элементов при скролле используйте **Intersection Observer API** (vanilla JS):

```js
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add('md-animate-fade-in-up');
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.15 });

document.querySelectorAll('[data-animate]').forEach((el) => observer.observe(el));
```

Разметка:

```html
<div class="pricing__grid" data-animate>
  <article class="md-card md-card--pricing md-stagger-1">…</article>
  …
</div>
```

---

## 7. Глобальные стили и layout

```css
/* Reset */
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

html {
  scroll-behavior: smooth;
}

body {
  font-family: var(--md-font-family);
  background: var(--md-surface);
  color: var(--md-on-surface);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Section — общий контейнер для секций */
.section {
  padding: var(--md-space-16);
}

.section__header {
  text-align: center;
  margin-bottom: var(--md-space-10);
}

.section__title {
  color: var(--md-secondary);
  margin: 0 0 var(--md-space-3);
}

.section__subtitle {
  color: var(--md-on-surface-variant);
  margin: 0;
}

/* Link */
a {
  color: var(--md-tertiary);
  text-decoration: none;
  transition: color 0.2s ease;
}

a:hover {
  color: var(--md-primary);
}

/* Container */
.container {
  max-width: 1200px;
  margin-inline: auto;
  padding-inline: var(--md-space-6);
}
```

---

## 8. Полная структура страницы

```html
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Теннисная школа «Эйс»</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
  <script src="https://unpkg.com/lucide@latest"></script>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <!-- Navbar (опционально) -->
  <nav class="navbar">…</nav>

  <!-- 1. Hero -->
  <section class="hero">…</section>

  <!-- 2. Тарифы -->
  <section class="pricing section">…</section>

  <!-- 3. Тренеры -->
  <section class="coaches section">…</section>

  <!-- 4. Форма записи -->
  <section class="signup section">…</section>

  <!-- 5. Footer -->
  <footer class="footer">…</footer>

  <script>
    lucide.createIcons();
    // + Intersection Observer для анимаций по скроллу
  </script>
</body>
</html>
```

---

## Резюме

| Раздел          | Ключевые токены CSS                                         |
| --------------- | ----------------------------------------------------------- |
| **Hero**        | `--md-surface`, `--md-primary-container`, `--md-primary`    |
| **Pricing**     | `--md-elevation-2`, `--md-primary`, `--md-secondary`        |
| **Coaches**     | `--md-shape-full`, `--md-primary-container`, `--md-surface` |
| **Form**        | `--md-shape-xl`, `--md-elevation-3`, `--md-outline`         |
| **Button**      | `--md-shape-full`, `--md-elevation-2`                       |
| **Footer**      | `--md-secondary`, `--md-primary`                            |
| **Animations**  | `fadeInUp`, `stagger-*`                                     |
