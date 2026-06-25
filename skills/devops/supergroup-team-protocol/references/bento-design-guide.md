# Bento-дизайн для сайтов местного бизнеса

> Bento-стиль — современный тренс UI/UX: асимметричная сетка карточек разного размера, вдохновлённая интерфейсами Apple Bento и Stripe. Отлично подходит для светлых, мобильных сайтов услуг.

## Когда использовать bento

- Сайт-визитка / лендинг местного бизнеса (стройка, ремонт, производство, клининг)
- Портфолио-ориентированный сайт (показать работы красиво)
- Пользователь явно попросил «bento-стиль», «сделай красиво», «modern дизайн»

## Цветовая схема (светлая тема)

| Назначение | Код | Описание |
|---|---|---|
| Фон страницы | `#F5F7FA` | Soft gray |
| Карточки | `#FFFFFF` | Белый |
| Основной акцент | `#3182CE` | Синий |
| Второй акцент | `#4FD1C5` | Бирюзовый |
| Тёплый (дерево/натуральное) | `#C05621` | Коричневый |
| Текст основной | `#2D3748` | Тёмно-серый |
| Текст второстепенный | `#718096` | Серый |

## Шрифты
- **Заголовки:** Playfair Display (Google Fonts) — элегантность, премиальность
- **Текст:** Inter (Google Fonts) — читаемость, современность
- Размер Hero h1: 26-28px mobile, 34-36px desktop

## Структура блоков (mobile-first, 420px → 640px)

```
┌─────────────────────────────────┐
│          HERO (градиент)         │  ← тёмный фон, CTA на всю ширину
├─────────────────────────────────┤
│  [benefit] [benefit]  ← 2×2     │  ← min-height: 160-180px
│  [benefit] [benefit]            │
├─────────────────────────────────┤
│  [кат1] [кат2] [кат3] [кат4]    │  ← 4×2 или 2×2, цветные рамки
│  [кат5] [кат6] [кат7] [кат8]    │
├─────────────────────────────────┤
│       КАЛЬКУЛЯТОР СТОИМОСТИ     │  ← селекты + цена «от»
├─────────────────────────────────┤
│    ┌──────────┐ ┌──────┐       │  ← BENTO: асимметричная сетка
│    │  large   │ │small │       │     Large = 2 колонки
│    │  (200px) │ │160px │       │     Wide = на 1.5 колонки
│    └──────────┘ └──────┘       │     Small = 1 колонка
│    ┌──────┐ ┌──────────┐       │
│    │small │ │  wide    │       │
│    └──────┘ └──────────┘       │
├─────────────────────────────────┤
│  ① → ② → ③ → ④                │  ← процесс работы
├─────────────────────────────────┤
│        ОТЗЫВЫ (карусель)        │
├─────────────────────────────────┤
│    FAQ (аккордеон)              │  ← первый пункт открыт
├─────────────────────────────────┤
│        ФОРМА ЗАЯВКИ             │
├─────────────────────────────────┤
│        КОНТАКТЫ + зона выезда   │
├─────────────────────────────────┤
│        FOOTER                   │
└─────────────────────────────────┘
```

## Bento-сетка портфолио (CSS)

```css
.portfolio-grid {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  grid-auto-rows: 160px;
  gap: 10px;
}
.portfolio-item:first-child {
  grid-column: 1 / 2;
  grid-row: 1 / 3;  /* 2 ряда */
}
.portfolio-item:nth-child(2) {
  grid-column: 2 / 4;  /* на 2 колонки */
}
```

## Sticky CTA (правильная техника)

```css
.sticky-bar {
  position: fixed;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 100%;
  max-width: 420px; /* совпадает с контейнером */
  display: flex;
  gap: 10px;
  padding: 10px 16px;
  background: #fff;
  box-shadow: 0 -2px 10px rgba(0,0,0,0.08);
  z-index: 200;
}
@media (min-width: 768px) {
  .sticky-bar { max-width: 640px; }
}
```

## Hero CTA (на всю ширину)

```css
.btn-hero {
  display: block;
  width: 100%;
  padding: 16px 20px;
  text-align: center;
  font-weight: 700;
  font-size: 16px;
  border-radius: 12px;
}
```

## Hover-эффекты (для всех карточек)

```css
.card {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  cursor: pointer;
}
.card:hover {
  transform: translateY(-4px) scale(1.015);
  box-shadow: 0 8px 25px rgba(0,0,0,0.1);
}
```

## FAQ-аккордеон

```html
<div class="faq-item">
  <div class="faq-q" onclick="toggleFaq(this)">
    Вопрос?
    <span class="faq-arrow">▼</span>
  </div>
  <div class="faq-a open">Ответ</div>
</div>
```

```css
.faq-a {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.3s ease;
}
.faq-a.open { max-height: 300px; }
```

```js
function toggleFaq(el) {
  const answer = el.nextElementSibling;
  const arrow = el.querySelector('.faq-arrow');
  answer.classList.toggle('open');
  arrow.textContent = answer.classList.contains('open') ? '▲' : '▼';
}
```

## Чеклист самопроверки перед показом

- [ ] Все блоки одинаковой ширины (browser_console)
- [ ] Sticky bar = контейнер по ширине
- [ ] Нет горизонтального скролла
- [ ] Hero CTA на всю ширину
- [ ] Карточки одной высоты (min-height)
- [ ] FAQ работает, первый открыт
- [ ] Hover-эффекты на кликабельном
- [ ] 0 JS-ошибок в консоли
- [ ] Select/input одного роста (46px)
- [ ] `box-sizing: border-box` глобально
- [ ] Скриншот отправлен через MEDIA:
