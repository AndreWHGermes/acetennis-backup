---
title: Протокол качества дизайна Бизнес-Машины
name: design-quality-protocol
description: >-
  Единый протокол для всех агентов (Designer, Builder, Critic) по созданию
  сайтов с дизайном уровня Google. Определяет роли, Material 3 токены,
  проверки качества и последовательность работ.
version: 1.2.0
tags: [design, quality, material3, protocol, business-machine, react, tailwind]
---

# Протокол качества дизайна Бизнес-Машины

## Цель

Каждый сайт, выходящий из Бизнес-Машины, должен выглядеть так, будто его
делала дизайн-команда Google. Не «самопал», а **продуктовый дизайн**.

## Поддерживаемые платформы

Протокол работает для:
1. **WordPress** (Gutenberg-блоки, css/design-tokens.css)
2. **GrapesJS CMS** (секции с HTML/CSS, css/design-tokens.css)
3. **React SPA / Tailwind** (CSS-переменные в `@theme` блоке index.css — см. раздел React ниже)

Независимо от платформы — принципы Material 3, типографика, отступы кратные 4px, и чеклист критика одинаковы.

## Роли агентов

### 1. Дизайнер (Designer Agent) — кто создаёт дизайн-систему

**Запускается когда:** нужен новый сайт, новый раздел, редизайн.

**Что делает:**
1. Исследует референсы (топовые сайты отрасли, Stripe, Linear, Notion)
2. Изучает текущий UI (скриншоты, CSS-токены, компоненты)
3. Собирает дизайн-систему в формате DESIGN.md
4. **Обязательно использует Material 3 токены** (см. раздел «Дизайн-система» ниже)
5. Передает DESIGN.md + описание страниц Builder-у

**Запрещено:**
- Генерировать цвета «на глаз» — только из палитры бренда
- Использовать произвольные шрифты — только Inter или шрифт из проекта
- Делать отступы не кратные 4px

### 2. Строитель (Builder Agent) — кто собирает сайт

**Запускается когда:** есть утверждённый дизайн (DESIGN.md).

**Что делает:**
1. Берет DESIGN.md от Дизайнера
2. Для **WordPress**: создаёт Gutenberg-блоки с CSS-классами из дизайн-системы
3. Для **GrapesJS CMS**: собирает секции с HTML/CSS, используя токены
4. Для **React SPA**: обновляет компоненты (JSX), используя Tailwind-классы и CSS-переменные из проекта
5. Подключает `design-tokens.css` как единственный источник цветов/отступов/теней (для CMS/WordPress)
6. Для React SPA — проверяет что `npm run build` проходит без ошибок

**Запрещено:**
- Хардкодить цвета в CSS — только `var(--md-*)` или `var(--color-*)` или Tailwind theme-переменные
- Использовать `px` для отступов, кроме как в токенах — только `var(--md-space-*)` или Tailwind spacing
- Делать кнопки без `transition` и `hover`-состояния
- Использовать произвольные размеры шрифта — только из типографической шкалы DESIGN.md

### 3. Критик (Critic Agent) — кто проверяет качество

**Запускается когда:** Builder собрал страницу, перед выкаткой.

**Проверяет (чеклист):**
- [ ] **Отступы по сетке** — все margin/padding кратны 4px
- [ ] **Типографика** — не больше 2-х размеров шрифта на карточке (заголовок + тело)
- [ ] **Контраст** — текст на цветном фоне > 4.5:1
- [ ] **Тени** — карточки и модалки имеют аккуратные тени, не самодельные
- [ ] **Скругления** — все карточки одного радиуса
- [ ] **Ховеры** — все кликабельные элементы меняют состояние
- [ ] **Цвета** — нет `#xxxxxx` значений в CSS, только CSS-переменные
- [ ] **Шрифт** — везде единый шрифт, нигде не сброшен на системный
- [ ] **Мобильная версия** — сетка не ломается, элементы не вылезают за границы
- [ ] **Выравнивание** — все карточки в ряду одинаковой высоты
- [ ] **Нет редирект-лупа (P0)** — проверить цепочку `isLoggedIn()` → `redirectToCabinet()` на случай отсутствующей роли в localStorage. Признак: браузер показывает индикатор загрузки, страница перезагружается. Спросить пользователя: «видите ли вы значок обновления браузера?»
- [ ] **Нет CSS-фликера** — проверить `backdrop-filter` на sticky/fixed, `transition: all`, `.hidden` класс, двойные render-вызовы, debounce на resize, иконки/шрифты

**Критик проводит также UX-аудит по страницам:**
1. Открывает каждую страницу/вкладку через browser_navigate
2. Делает визуальный скриншот (browser_vision с annotate=true)
3. Нажимает кнопки, проверяет фильтры, выпадающие списки
4. Проверяет пустые состояния (если данных нет — показано внятное сообщение)
5. Проверяет мобильную адаптивность (resize окна)
6. Для каждой страницы записывает: ✅/⚠️/❌ с описанием проблемы

**При большом количестве страниц (10+):**
Разделить аудит на параллельные волны по 5-6 страниц в каждой, чтобы не превысить лимит в 50 API-вызовов на одного subagent-критика.

**Если хотя бы один пункт не пройден** — возвращает Builder-у на доработку с указанием конкретного места.

---

## Дизайн-система (Material 3 для бренда)

### Цветовая палитра (по умолчанию для новых проектов)

```
Primary (зелёный):         #65b730
Secondary (тёмно-синий):   #1d3454
Tertiary (голубой):        #2563eb
Error (красный):           #dc2626

Surface:                   #ffffff
Background:                #f5f7fa
Surface variant:           #f2f5f0
```

Для существующих проектов (BormoStats и т.д.) — использовать существующие CSS-токены, не переопределять.

### Типографика

| Уровень | Размер | Вес | Применение |
|---------|--------|-----|------------|
| Display | 2.25rem (36px) | Bold | Герой, 404 |
| Headline | 2rem (32px) / 1.75rem (28px) | Bold | Заголовки секций |
| Title | 1.25rem (20px) | Semibold | Заголовки карточек |
| Body | 1rem (16px) | Regular | Основной текст |
| Label | 0.875rem (14px) | Medium | Кнопки, подписи |
| **Card value** | **mobile: 1rem (16px) → sm: 1.125rem (18px) → xl: 1.25rem (20px)** | **Semibold** | **Значение метрики на карточке — mobile-first, консервативно** ⚠️ |
| **Card label** | **0.625rem-0.75rem (10-12px)** | **Semibold** | **Заголовок карточки метрики** |

Шрифт везде: **Inter** (Google Fonts) или шрифт проекта.

### Отступы (4px сетка)

| Токен | Значение | Где использовать |
|-------|----------|------------------|
| `--md-space-1` | 4px | Микро-отступы (иконка от текста) |
| `--md-space-2` | 8px | Внутренние отступы (padding) |
| `--md-space-4` | 16px | Стандартный отступ между блоками |
| `--md-space-6` | 24px | Отступ между секциями |
| `--md-space-8` | 32px | Паддинг секций |
| `--md-space-12` | 48px | Крупные отступы |

### Тени (Elevation)

| Уровень | Токен | Где |
|---------|-------|-----|
| 1 | `--md-elevation-1` | Карточки в покое |
| 2 | `--md-elevation-2` | Карточки при ховере, dropdown |
| 3 | `--md-elevation-3` | Модалки, диалоги |
| 4 | `--md-elevation-4` | Popover, tooltip |
| 5 | `--md-elevation-5` | Toast, FAB |

---

## Процесс работы (последовательность)

```
┌─────────────┐     ┌────────────┐     ┌──────────┐     ┌──────────┐
│  Дизайнер   │────→│  Строитель │────→│  Критик  │────→│  Выкатка │
│ (DESIGN.md) │     │ (HTML/CSS) │     │ (Check)  │     │          │
└─────────────┘     └────────────┘     └──────────┘     └──────────┘
                         ↑                   ↓
                         └─── Доработка ─────┘
```

**Правила:**
- Критик — независимый, не он же Строитель
- Без прохождения Critic сайт не выкатывается
- Если Critic вернул — Builder фиксит и отдаёт на повторную проверку

---

## React SPA: как применять протокол

Для React-проектов (например, BormoStats с Tailwind v4):

### Дизайнер в React-проекте
- Создаёт DESIGN.md с точными Tailwind-классами (`text-sm`, `p-3`, `gap-2`, `text-[11px]`)
- Для размеров шрифта: указывает конкретные классы для mobile/tablet/desktop
- Учитывает существующие CSS-переменные (`--color-primary`, `--color-surface-container-low` и т.д.)
- Не предлагает новые CSS-файлы — дизайн реализуется через Tailwind utility-классы

### Строитель в React-проекте
- Реализует дизайн через JSX + Tailwind-классы внутри компонентов
- Использует существующие CSS-переменные из `@theme` в index.css
- Не создаёт отдельный `design-tokens.css` — токены уже в `@theme`
- Обязательно запускает `npm run build` для проверки

### Критик в React-проекте
- Проверяет JSX-компоненты на соответствие DESIGN.md
- Проверяет что build проходит
- Проверяет мобильную адаптивность (responsive классы)

---

## Куда подключать design-tokens.css

### GrapesJS CMS (одностраничники)
Файл уже в `/opt/data/cms-php/css/design-tokens.css`
Подключён в `templates/head.html` через `<link>` перед inline-стилями.

### WordPress (gbm-template)
Файл нужно скопировать в тему:
```
wp-content/themes/gbm-template/css/design-tokens.css
```
и подключить в `functions.php`:
```php
wp_enqueue_style('gbm-design-tokens', get_template_directory_uri() . '/css/design-tokens.css');
```

### React SPA / Tailwind
Design-tokens НЕ нужны отдельным файлом — токены живут в `@theme` блоке `index.css`.
Пример (index.css):
```css
@theme {
  --color-primary: #1D5E6B;
  --color-surface: #FBFCFE;
  --color-surface-container-low: #F0F3F5;
  ...
}
```
Все компоненты используют Tailwind-классы, которые компилируются в CSS-переменные.
Для инлайновых стилей (motion, анимации) — использовать `style={{ color: "var(--color-primary)" }}` через CSS-переменные.

---

## Справочные файлы

- `css/design-tokens.css` — полный набор Material 3 токенов под бренд
- `references/ux-audit-methodology.md` — пошаговая методология UX-аудита по страницам (browser-based, scaling для 10+ страниц)
- `references/page-flicker-diagnostics.md` — диагностика и исправление «моргания» страницы (backdrop-filter, transition:all, loading flash, иконки)
- `references/m3-component-patterns.md` — готовые блоки HTML+CSS для Hero, Pricing, Coach, Form, Footer
- `scripts/critic.py` — статическая проверка HTML на соответствие Material 3 стандартам
- `references/deployed-tokens.md` — где развёрнуты токены (CMS + WordPress), что содержат, принцип работы

## Демо-пример

Готовая страница с использованием всех компонентов:
http://91.132.57.16:8093/ace-demo.html

DESIGN.md для этого примера: `/opt/data/ace-demo/DESIGN.md`

## Запуск Critic

После сборки HTML-страницы запустить проверку:

```bash
python3 /opt/data/skills/design/design-quality-protocol/scripts/critic.py /путь/к/index.html
```

Если проверка не пройдена — доработать и проверить снова.
Только после прохождения всех проверок — деплой.

---

## Pitfalls — Mobile Dashboard Cards

1. **Metric value font size.** Users frequently complain about numbers being "огромные" (huge). Start at `text-base` (16px) `font-semibold` on mobile, step up gradually. Never default to `text-2xl font-bold` on a 2-column mobile grid.
2. **Card label compactness.** Label = `text-[10px] font-semibold tracking-[0.05em] uppercase`. Not `text-[11px]`. Not `tracking-wide`. Every pixel matters in 2-col.
3. **Card padding.** Mobile = `p-3` (12px). Not `p-4` (16px).
4. **Status badges.** HEALTH/READY = inline `rounded-full` chip with green/red dot + text. Not a nested component. Not a full-width StatusChip.
5. **Same-height cards.** All cards in one row: `flex flex-col h-full` on each card, `items-stretch` on the grid.
6. **Info modal background.** MUST be `var(--color-surface)` (white). Gray `--color-surface-container` looks broken.
7. **Tabular numbers.** All metric values need `font-mono` + `tabular-nums` so digit widths don't jump when values change.
8. **Data refresh indicator.** Dashboard should show "данные актуальны на HH:MM:SS" with a pulsing green dot. Auto-refresh every 60s prevents stale data.
9. **Backend crash recovery.** If the backend returns HTTP 500 with "Too many open files", restart the container and add `ulimits: nofile: 65536` to docker-compose. The frontend will show zeros until the backend recovers.
