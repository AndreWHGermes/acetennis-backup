# Mario-Inspired Brand Guide — Robot Dog Website

## Concept
Цветовая палитра Super Mario, адаптированная для премиального сайта аренды робота-собаки. Без спрайтов и прямого копирования — только цвета и пиксельная эстетика как намёк.

## Color Palette

| Name | HEX | Source | Usage |
|---|---|---|---|
| **Mario Red** | `#E52521` | Mario's hat | CTA buttons, headings, primary accent |
| **Coin Gold** | `#FBD000` | Coins | Prices, badges, highlights |
| **Sky Blue** | `#2E86C1` | Sky/overalls | Secondary buttons, links |
| **Pipe Green** | `#27AE60` | Pipes/plants | Success, "available date", confirm |
| **Brick Brown** | `#8B4513` | Bricks | Pixel corners, frames, decorative lines |
| **Dark** | `#1A1A2E` | — | Text, footer background |
| **Cloud White** | `#F8FAFC` | Clouds | Page background |
| **White** | `#FFFFFF` | — | Cards, surfaces |

## Typography

| Role | Font | Size |
|---|---|---|
| Headings (H1-H3) | `Pixelify Sans` | 36-48px |
| Navigation | `Pixelify Sans` | 14px |
| Prices | `Pixelify Sans` | 22-28px |
| Buttons | `Pixelify Sans` | 14-16px |
| Body text | `Inter` | 15-17px |
| Captions | `Inter` | 12-13px |

## Design System HTML (brand guide template)

См. готовый бренд-гайд: `/opt/data/robotdog-brand-guide.html`
Деплой: `python3 -m http.server <port>` из `/opt/data/`

## Component Guidelines

### Buttons
- Красный `#E52521` для основных CTA (Заказать, Забронировать)
- Синий `#2E86C1` для второстепенных (Подробнее, Смотреть видео)
- Пиксельные уголки (`::before`/`::after` с 2px бордером)
- Hover: translateY(-2px), более тёмный оттенок

### Prices
- Жёлтый `#FBD000` на тёмном фоне `#1A1A2E`
- Зачёркнутая старая цена рядом с новой
- Пиксельные уголки вокруг цены

### Cards
- Белые на `#F8FAFC` фоне
- Тонкий бордер `1px solid` или `2px solid`
- Пиксельные уголки (8px от края)
- Бейдж сверху (красный или жёлтый)

### Tags
- Красный `#E52521` — POPULAR, ХИТ
- Жёлтый `#FBD000` — NEW, СКИДКА
- Коричневый `#8B4513` outline — второстепенные

### Pixel Decorations
- Маленькие крестики (4x12px)
- Точки 4x4px
- Пунктирные линии (4px бордер/2px gap)
- Уголки (L-образные, 6-8px)

## Don't
- ✗ Без спрайтов Mario, труб, грибов, облаков
- ✗ Без эмодзи-иконок (только SVG)
- ✗ Не больше 10% пиксельных элементов
- ✗ Не использовать пиксельный шрифт для body текста
- ✗ Без тёмной темы
