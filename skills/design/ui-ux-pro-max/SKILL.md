---
name: ui-ux-pro-max
category: design
description: AI-powered UI/UX design intelligence toolkit. Анализирует и рекомендует стили, цвета, шрифты, структуру страниц для веб-проектов. Генерирует дизайн-системы в формате Material 3.
tags: [design, material3, design-system, tokens, ui, ux]
---

# UI UX Pro Max Skill

Полный toolkit для генерации дизайн-систем уровня Google. 
Использует Material 3 токены, базу стилей и UX-паттернов.

> **Важно:** после генерации дизайн-системы, сохрани результат в DESIGN.md
> и передай Builder-у для сборки. Обратись к skill `design-quality-protocol`
> для полного цикла.

## Установка

```bash
cd /opt/data/ui-ux-pro-max-skill
source .venv/bin/activate
```

## Быстрый старт для нового проекта

### Шаг 1. Собрать референсы
```bash
python3 src/ui-ux-pro-max/scripts/search.py "tennis school website" --domain product -n 5
python3 src/ui-ux-pro-max/scripts/search.py "modern landing" --domain landing -n 3
```

### Шаг 2. Сгенерировать дизайн-систему в формате Material 3
```bash
python3 src/ui-ux-pro-max/scripts/design_system.py \
  --product "Теннисная школа" \
  --description "Сайт клуба с расписанием, тренерами, тарифами" \
  --primary "#65b730" \
  --secondary "#1d3454"
```

### Шаг 3. Сохранить результат
Сгенерированный DESIGN.md содержит:
- Палитру в формате Material 3
- Типографическую шкалу (Inter)
- Spacing (4px сетка)
- Компонентную систему (Button, Card, Form)
- Референсы анимаций

## Поиск стилей

### Поиск UI-стилей
```bash
python3 src/ui-ux-pro-max/scripts/search.py "glassmorphism" --domain style -n 3
```

### Поиск цветовых палитр
```bash
python3 src/ui-ux-pro-max/scripts/search.py "corporate green" --domain color -n 3
```

### Поиск типографики
```bash
python3 src/ui-ux-pro-max/scripts/search.py "modern sans-serif" --domain typography -n 3
```

### Поиск структуры лендинга
```bash
python3 src/ui-ux-pro-max/scripts/search.py "saas landing" --domain landing -n 3
```

### Поиск UX-паттернов
```bash
python3 src/ui-ux-pro-max/scripts/search.py "form design" --domain ux -n 3
```

## Принципы генерации дизайн-системы

При генерации дизайн-системы через `design_system.py` или вручную — 
ОБЯЗАТЕЛЬНО соблюдать Material 3 архитектуру:

### Цвета
```
--md-primary              # основной цвет бренда
--md-on-primary           # текст на primary
--md-primary-container    # фон primary элементов
--md-secondary            # вторичный цвет
--md-surface              # фон страницы
--md-surface-variant      # альтернативный фон
--md-outline              # границы
--md-outline-variant      # слабые границы
```

### Типографика (4 уровня)
- **Display** — 2.25rem/36px (только hero секции)
- **Headline** — 2rem/32px, 1.75rem/28px (заголовки секций)
- **Title** — 1.25rem/20px (заголовки карточек)
- **Body** — 1rem/16px (основной текст)

### Spacing (4px grid)
Все отступы строго кратны 4px. Использовать `var(--md-space-N)`.

---

## Справочная информация

- `design-quality-protocol` — полный протокол работы агентов
- `css/design-tokens.css` — готовые токены для подключения в тему/CMS
- [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) — оригинальный репозиторий
