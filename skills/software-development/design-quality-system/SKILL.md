---
name: design-quality-system
description: "HERMES DESIGN QUALITY STANDARD 2026 — система качества дизайна. Запрещено создавать дизайн из головы. 3 концепции, 6 критериев оценки, Golden Library, самокритика, финальная проверка против Stripe/Linear."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [design, quality, standards, references, golden-library, ui, ux]
    related_skills: [supergroup-team-protocol, design-quality-protocol]
---

# HERMES DESIGN QUALITY SYSTEM 2026

## Главный закон

**Запрещено создавать дизайн из головы.**
Разрешено: изучать лучшие решения рынка, комбинировать лучшие практики, улучшать найденные решения. Каждый новый дизайн основан на референсах, данных проекта и Organizational Playbook. Никогда не начинать дизайн с пустого листа.

## Запрещённое мышление
❌ «Давайте сделаем красиво.»
✅ «Давайте сделаем понятнее.»

## Эталонные сайты (Tier 1–3)
**Tier 1 — Product Design Elite:** Stripe, Linear, Vercel, Notion, Raycast, Apple
**Tier 2 — AI Companies:** Anthropic, OpenAI, Perplexity, Cursor, Resend
**Tier 3 — Premium Visual:** Tesla, Nike, Framer

## Когда использовать
- Любой проект, включающий дизайн/сайт/лендинг
- Перед делегированием Designer через delegate_task
- При проверке Critic результатов дизайна

## Обязательный этап — 3 концепции

Designer генерирует минимум 3 концепции:
1. **Conservative** — уровень Apple/Stripe (безопасный, проверенный)
2. **Commercial** — максимальная конверсия
3. **Premium** — визуальный вау-эффект без ущерба UX

Critic и Meta-Agent выбирают лучшую или собирают гибрид.

## Самокритика (Design Director)

Минимум 3 итерации: Designer → Design Director → Designer → Design Director → Designer

Design Director ищет:
- Шаблонность
- Перегруженность
- Лишние элементы
- Слабую типографику
- Плохую иерархию
- Отсутствие визуального фокуса

## Система оценки (6 критериев)

Каждый критерий 0-10. Минимум 8/10 каждый. Средний минимум 8.5/10.

| Критерий | Вопрос |
|---|---|
| **Clarity** | Насколько быстро понятен смысл экрана? |
| **Hierarchy** | Насколько очевидно, что главное? |
| **Premium** | Выглядит как продукт высокого класса? |
| **Simplicity** | Удалены ли все лишние элементы? |
| **Trust** | Вызывает ли интерфейс доверие? |
| **Modernity** | Соответствует практикам 2026? |

Пороги: ≥ 54/60 принять, 48-53/60 минорные правки, < 48/60 блокировка.

## Golden Library (обязательный этап)

Перед любым дизайн-проектом Designer ОБЯЗАН прочитать файлы Golden Library.

**Базовые (всегда):**
- `/opt/data/golden-library/sites/stripe-reference.md` — hero, CTA, отступы
- `/opt/data/golden-library/sites/linear-reference.md` — минимализм, типографика
- `/opt/data/golden-library/sites/vercel-reference.md` — композиция, асимметрия
- `/opt/data/golden-library/sites/apple-reference.md` — премиальность, визуал

**По нише:**
- Beauty/Wellness: `mira-behance-reference.md`
- Travel/Туризм: `aquora-travel-reference.md`
- Tech/Корпоративные: `iflow-brandbook-reference.md`
- Банки/Финансы: `realist-bank-brandbook-reference.md`

**Протокол:**
1. Прочитать файлы
2. Выписать ключевые приёмы (hero, цвета, типографика, отступы, композиция)
3. Сравнить черновик с каждым эталоном
4. Если хуже хотя бы одного эталона — доработать

## Законы дизайна

### Закон 3 секунд
Пользователь должен понять за 3 секунды: 1. Что предлагается? 2. Для кого? 3. Что делать?

### Закон одной мысли
Каждый экран — одна мысль. Hero отвечает на один вопрос.

### Закон пространства
Выбор между элементом и отступом → выбирай отступ. Отступы между секциями 80-160px.

### Закон типографики
Приоритет: Контент → Типографика → Композиция → Изображения → Эффекты.

### Закон премиальности
Создаётся: воздухом, сеткой, фото, контентом, последовательностью.
НЕ создаётся: стеклом, неоном, эффектами, сложными анимациями.

### Закон минимализма
После завершения: «Можно удалить ещё 20%?» Если да — удалить.

### Современные стандарты 2026
- Сетка: 8pt Grid или 12-column Grid
- Hero: заголовок 56-96px + подзаголовок + 1 CTA
- Desktop заголовки: 48-72px, Mobile: 32-48px
- Цвета: макс 2 (основной + акцент). Третий — только с причиной
- Карточки: только если группируют информацию. Не обязательны
- Иконки: только если помогают восприятию. Не как декор
- Анимации: только с функцией. Если удалить и UX не ухудшится → удалить

### Запрещённые сток-изображения
❌ Стоковые люди, рукопожатия, счастливые менеджеры, фальшивые офисы
❌ Эмодзи-иконки (✈ ◻ ▶ ♪ ❤ ★ ✓) — только Lucide SVG или Material Icons
❌ Текстовые символы вместо иконок
✅ Реальный продукт, реальные процессы, реальные кейсы, 3D элементы

### Финальная проверка (перед публикацией)
1. Этот экран хуже Stripe?
2. Этот экран хуже Linear?
3. Этот экран хуже Vercel?
4. Этот экран хуже Apple?
Если ДА хотя бы на один → найти причину, исправить, повторить.

## Материализация стандартов — Material 3 токены

Качество уровня Stripe/Linear достигается не магией, а **системным подходом к дизайну**.
В Бизнес-Машине это реализовано через Material 3 design tokens:

- `css/design-tokens.css` — полный набор токенов под бренд (#65b730 / #1d3454)
- Покрывает: цвета, типографику, spacing (4px), shape, elevation, transitions
- Старые переменные (`--brand-*`, `--green`, `--surface`) ссылаются на новые `--md-*`
- Токены подключены в CMS (GrapesJS) и WordPress (gbm-template)

**Правило:** ни один цвет, отступ или тень не хардкодятся. Только `var(--md-*)`.

## Протокол агентов для качества

Единый рабочий процесс для Designer → Builder → Critic описан в skill `design-quality-protocol`.
Он определяет роли, последовательность и чеклисты проверки.

## Common Pitfalls

### 1. Designer игнорирует Golden Library
**Симптом:** Designer генерирует дизайн «из головы», не прочитав эталонные файлы.
**Решение:** В контекст делегирования добавить: «ПРОЧИТАЙ /opt/data/golden-library/sites/stripe-reference.md перед началом.»
**Проверка Critic:** «Designer читал Golden Library?» — если нет, 0 баллов за Modernity.

### 2. Только одна концепция вместо трёх
**Симптом:** Designer выдаёт один вариант дизайна, нет выбора.
**Решение:** Контекст: «Сгенерируй МИНИМУМ 3 концепции: Conservative, Commercial, Premium. Не останавливайся на одной.»
**Проверка Critic:** «3 концепции сгенерированы?» — FAIL если нет.

### 3. Эмодзи вместо SVG-иконок
**Симптом:** 🎾❤★✈▶♪ в коде сайта.
**Решение:** Запрет в контексте: «НОЛЬ эмодзи. ТОЛЬКО Lucide SVG.»
**Проверка:** grep -c '🎾\|❤\|★\|✈\|▶\|♪' index.html — должен быть 0.

### 4. Тёмная тема вместо светлой (Hero тёмный)
**Симптом:** Designer делает Hero-секцию тёмной, игнорируя «только светлая тема».
**Решение:** Явно: «Hero section — тоже светлый. Никаких тёмных секций. ЗАПРЕЩЕНО.»
**Проверка Critic:** если Hero или любая секция тёмная → 0 за Modernity.

### 5. Designer выдумывает URL изображений\n**Симптом:** Scout собрал verified URL, Designer их не использовал, сгенерировал свои (битые).\n**Решение:** В контекст: «ИСПОЛЬЗУЙ ТОЛЬКО эти URL для изображений: [список]. НЕ генерируй свои.»\n**Проверка:** curl каждого URL после сборки.\n\n### 6. CSS классы в HTML без CSS-правил\n**Симптом:** В HTML есть классы (`.hero-bg`, `.hero__berries`, `.hero__overlay`, `.hero__berry--main`), но CSS для них не написан. Элементы рендерятся как пустые/невидимые, layout разваливается.\n**Причина:** Designer добавляет class names в HTML, но не пишет для них CSS-правила.\n**Решение:** После сборки HTML всегда прогонять проверку:\n```bash\nhtml_classes=$(grep -oP 'class=\"[^\"]*\"' index.html | grep -oP '(?<=class=\")[^\"]*' | tr ' ' '\\n' | sed 's/[[:space:]]*//g' | grep -v '^$' | sort -u)\ncss_classes=$(sed -n '/<style>/,/<\\/style>/p' index.html | grep -oP '\\.\\w[\\w-]*' | sed 's/^\\.//' | sort -u)\nfor cls in $html_classes; do\n  if ! echo \"$css_classes\" | grep -qx \"$cls\"; then\n    echo \"MISSING CSS: .$cls\"\n  fi\ndone\n```\n**Critic проверка:** «Все CSS-классы из HTML имеют CSS-правила?» — если нет, 0 баллов за Modernity и качество реализации.\n\n## Verification Checklist

- [ ] Golden Library прочитана (4 базовых + по нише)
- [ ] 3 концепции сгенерированы (Conservative, Commercial, Premium)
- [ ] Самокритика: 3+ итерации Designer → Design Director
- [ ] 6 критериев: все ≥ 8/10, средний ≥ 8.5/10
- [ ] Финальная проверка: не хуже Stripe/Linear/Vercel/Apple
- [ ] Нет эмодзи-иконок (только Lucide SVG)
- [ ] Нет сток-фото
- [ ] Hero заголовок 56-96px, отступы 80-160px
- [ ] Цветов ≤ 3
- [ ] **Все CSS-классы из HTML имеют CSS-правила** (grep-check: каждый className встречается и в CSS)
- [ ] Каждый блок отвечает на вопрос: зачем? какую задачу решает?

## 7. CSS Implementation Patterns for Gutenberg Blocks

When implementing a Gutenberg-based WordPress theme, these patterns prevent common layout/rendering bugs.

### 7.1 alignfull — Правильное растягивание на всю ширину

**Проблема:** `.entry-content` обычно имеет `padding` и `max-width`. Формула `calc(-50vw + 50%)` не учитывает padding родителя, из-за чего `50%` считается от content-box (1168px), а не от полного родителя (1200px). Блоки вылезают на ~40px с каждой стороны.

**Решение — два подхода:**

**А) Transform approach (рекомендуемый):**
```css
.alignfull {
    max-width: none;
    width: 100vw;
    margin-left: 50%;
    transform: translateX(-50%);
}
```

**Б) Margin approach (классический WP):**
```css
.alignfull {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    max-width: 100vw;
    width: 100vw;
}
```

**Важно про скроллбар:** Оба подхода дают погрешность ~7-8px при наличии вертикального скроллбара (scrollbar-width ~15-17px в зависимости от ОС). `50vw` включает скроллбар, а `50%` — нет. В большинстве случаев погрешность незаметна (скрыта `overflow: hidden` на `.site` или `body`). Если требуется идеальная точность — используйте `scrollbar-gutter: stable` на `body`.

**Снятие padding с entry-content (альтернатива):**
```css
.entry-content {
    padding: 2rem 0;
    max-width: 1200px;
    margin: 0 auto;
}
/* Не-full блоки получают padding */
.entry-content > *:not(.alignfull):not(.alignwide) {
    padding-left: 1rem;
    padding-right: 1rem;
    max-width: 100%;
}
```
Этот подход даёт `50% = 600px` (ровно половина от 1200px), и формула работает идеально — но только если в `.entry-content` нет горизонтального padding.

### 7.2 Картинки в карточках — aspect-ratio vs фиксированная высота

**Проблема:** Фиксированная `height: 220px` с `object-fit: cover` работает в сетках (ширина колонки ~500-600px), но ломается в слайдерах, где слайды узкие (350-500px). Картинка 1280×853 обрезается до полоски 350×220.

**Решение:** В слайдерах/скроллах — `aspect-ratio` вместо фиксированной высоты.
```css
/* Обычные карточки — фикс высота */
.bm-card-stack .wp-block-image img {
    width: 100%;
    height: 220px;
    object-fit: cover;
}

/* В слайдерах/скроллах — пропорционально */
.gbm-slider .bm-card-stack .wp-block-image img,
.gbm-scroll .bm-card-stack .wp-block-image img {
    height: auto !important;
    aspect-ratio: 16/9;
    object-fit: cover;
}
```

### 7.3 Галерея — колонки на мобильном

Gutenberg gallery (`wp-block-gallery has-nested-images`) на мобильном нужно форсировать 2 колонки:
```css
@media (max-width: 781px) {
    .wp-block-gallery.has-nested-images {
        grid-template-columns: repeat(2, 1fr) !important;
    }
}
```

Брейкпоинт 781px — стандартный WP breakpoint для mobile/tablet перехода.

### 7.4 Swiper слайдеры — конфигурация

Gutenberg блоки-слайдеры инициализируются JS через классы (GBM подход). Типовые конфиги:

| Класс | slidesPerView (десктоп) | slidesPerView (мобильный) | Когда использовать |
|---|---|---|---|
| `gbm-slider` | 1 | 'auto' (75%) | Одиночный слайд на весь экран |
| `gbm-slider-2` | 2 | 'auto' (75%) | Два слайда в ряд |
| `gbm-slider-3` | 3 | 'auto' (75%) | Три слайда в ряд |
| `gbm-slider-mob` | null (не инициализируется) | 'auto' (75%) | Только на мобильных |

**CSS-требования для слайдеров:**
```css
.gbm-slider-X.swiper {
    display: block !important;
    overflow: hidden;
    padding-bottom: 2.5rem; /* место под пагинацию */
}
.gbm-slider-X.swiper .swiper-wrapper {
    display: flex !important;
    width: 100% !important;
}
.gbm-slider-X.swiper .swiper-slide {
    flex-shrink: 0 !important;
    height: auto !important;
}
```

**Навигация (стрелки):**
```css
.gbm-sw-arrow-next, .gbm-sw-arrow-prev {
    width: 40px;
    height: 40px;
    background: rgba(255,255,255,0.9);
    border-radius: 50%;
    box-shadow: 0 2px 8px rgba(0,0,0,0.12);
}
```

### 7.5 Скролл блоки (CSS only)

Для горизонтального скролла на мобильных без JS (Swiper):
```css
@media (max-width: 781px) {
    .gbm-scroll, .gbm-scroll-sm {
        display: flex !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        scroll-snap-type: x mandatory;
        gap: 1rem;
    }
    .gbm-scroll > *, .gbm-scroll > * > * {
        flex: 0 0 auto;
        scroll-snap-align: start;
    }
    .gbm-scroll > * { width: 75%; }       /* видно край следующей */
    .gbm-scroll-sm > * { width: 40%; }    /* компактный */
}
```

### 7.6 CSS Cache Bust

При изменении CSS файлов темы WordPress браузер может кэшировать старую версию. Форсировать обновление:
- В консоли браузера: `el.href = el.href.replace('ver=1.0.0', 'ver=1.0.1')`
- На сервере: изменить `BM_THEME_VERSION` в `functions.php`
- Временно: добавить `?cb=timestamp` к URL

### 7.7 Типы GBM карточек (BM Theme)

| Класс | Структура | Внешний вид | Когда использовать |
|---|---|---|---|
| `bm-card-stack` | image + `.card-body` (padding 1.5rem) | Белая, тень, подъём при hover | Универсальная карточка |
| `bm-card-gradient` | Cover блок с градиентом | Градиентный фон, текст белый | Выделение, CTA |
| `bm-card-split` | Columns (текст | картинка) | Две половины | Показать продукт + описание |
| `bm-card-hero` | Cover с картинкой и overlay | Картинка на весь фон | Hero-секции (заголовок + CTA) |

Все карточки имеют `border-radius: var(--radius-card)` (12px) и `overflow: hidden`.

## One-Shot Recipes

### Подготовка контекста для Designer
```
⚠️ ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА ДИЗАЙНА:
1. Прочитай /opt/data/golden-library/sites/stripe-reference.md
2. Сгенерируй 3 концепции: Conservative, Commercial, Premium
3. После каждой итерации — самокритика (Design Director)
4. Запрещено: эмодзи, сток-фото, дизайн из головы
5. Hero: светлый, заголовок 56-96px, 1 CTA
6. Отступы между секциями: 80-160px
7. Цветов: макс 3
8. В конце ответа: чеклист ✅
```

### Проверка Critic
```
1. Golden Library прочитана?
2. 3 концепции?
3. Самокритика 3+?
4. Нет эмодзи?
5. Нет сток-фото?
6. Уровень Stripe/Linear?
→ Clarity / Hierarchy / Premium / Simplicity / Trust / Modernity (каждый ≥ 8/10)
```
