# Ace Demo — Material 3 Design System

**Дата:** 2026-07-03
**Проект:** Демо-лендинг школы тенниса «Эйс»
**Референс для:** всех будущих проектов Бизнес-Машины

Эта дизайн-система — эталон того, как должен выглядеть сайт
после внедрения Material 3 токенов.

## Быстрые ссылки

- **Готовая страница:** http://91.132.57.16:8093/ace-demo.html
- **DESIGN.md (полный):** /opt/data/ace-demo/DESIGN.md
- **HTML-шаблон:** /opt/data/ace-demo/index.html
- **Проверка Critic:** python3 /opt/data/ace-demo/critic.py /opt/data/ace-demo/index.html

## Что показывает демо

| Компонент | Material 3 фичи |
|-----------|----------------|
| Hero | Градиент brand, glassmorphism badge, stats row |
| Карточки тарифов | Elevation 1→3, glow, featured scale, hover подъём |
| Карточки тренеров | Аватар с паттерном, hover elevation |
| Форма | Focus-ring, grid-row, placeholder |
| Footer | 4-колоночный, social hover |
| Кнопки | Ripple-effect, hover translateY, elevation glow |

## Принципы для будущих проектов

1. **Только var(--md-*)** — ни одного hex-цвета в CSS
2. **4px сетка** — все отступы через --md-space-*
3. **3 уровня теней** — покой, hover, модалка
4. **Единый radius** — md-shape-sm для кнопок, md-shape-lg для карт
5. **fadeInUp + stagger** — анимация появления
6. **Inter** — единственный шрифт
7. **Critic перед выкаткой** — 12 проверок, 0 пропусков
