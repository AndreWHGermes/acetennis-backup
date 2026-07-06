# Pixel Art Web Design — Reference Guide

## When to use
Для сайтов в нишах: гейминг, киберспорт, робототехника, технологии, ретро-бренды, развлечения, детские мероприятия. Когда пользователь хочет «не как у всех» — пиксельная эстетика даёт вау-фактор и уникальность.

## References found on Awwwards
- **«No Art»** by BORING studio — immersive music/art platform with pixel aesthetic
- **«Let Pixels Breathe»** (nominee Jul 2026) — interactive one-pager, pixel designer character
- **Awwwards filter**: `awwwards.com/websites/pixel-art/` — regularly updated nominations

## Core design elements

| Элемент | Реализация |
|---|---|
| **Шрифт заголовков** | `Press Start 2P` (Google Fonts) — классический пиксельный. Использовать только для заголовков, НЕ для основного текста |
| **Шрифт текста** | `Inter` или `Golos Text` — читабельный контраст к пиксельным заголовкам |
| **Углы** | Прямые (`border-radius: 0`) — острые пиксельные края, без скруглений |
| **Рамки** | Толстые рамки (`border: 3px solid`) вместо теней |
| **Фавикон** | Пиксель-арт 32×32px, чёткий, без сглаживания |
| **Иконки** | Lucide SVG (стандарт) — но убедись что они выглядят уместно рядом с пиксельной типографикой. Альтернатива: нарисованные вручную пиксельные SVG-иконки |
| **Цвета** | Ограниченная палитра (4-6 цветов, как в 8-bit палитре). Избегать сложных градиентов |
| **Фон** | Светлый тёплый (для аренды/услуг) или тёмный контрастный (для гейминга). Акцентный цвет — яркий (синий, зелёный, magenta) |

## CSS variables example for pixel aesthetic

```css
:root {
  --pixel-font: 'Press Start 2P', serif;
  --body-font: 'Inter', sans-serif;
  --bg: #FFF8F0;         /* тёплый светлый */
  --card-bg: #FFFFFF;
  --accent: #0088FF;      /* яркий синий акцент */
  --border: #2A2A2A;
  --text: #1A1A1A;
  --radius: 0px;          /* ПРЯМЫЕ углы — ключевой сигнал пиксель-стиля */
  --border-w: 3px;
}
```

## Font loading

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
```

## Pixel border vs shadow rule

Для пиксельного стиля используй `border` вместо `box-shadow` на карточках:
```css
.card {
  border: 3px solid var(--border);
  border-radius: 0;
  box-shadow: none;
}
```

Навесной эффект через `translate` + border:
```css
.card:hover {
  transform: translate(-2px, -2px);
  border-color: var(--accent);
}
```

## Pitfalls
- Press Start 2P — моноширинный и крупный. Для длинных заголовков (>40 символов) используй меньший кегль или обычный шрифт
- Не использовать пиксельный шрифт для body-текста — нечитаемо. Только заголовки H1-H2-H3
- Не злоупотреблять пиксельными элементами. Баланс: 80% современного дизайна + 20% пиксельных акцентов
- Pink/cyberpunk палитра подходит для гейминга, но не для B2B-услуг. Выбирать палитру от ЦА
