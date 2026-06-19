---
name: ai-ui-prototyping
description: >-
  Use AI tools (ChatGPT, Lovable.dev, Claude, Midjourney) to generate mobile UI
  mockups and design systems. Covers prompt engineering for UI generation,
  structuring design-sets per role, and converting approved designs to
  production frontend code.
category: software-development
related_skills:
  - multi-model-llm-architecture
  - development-workflow
---

# AI UI Prototyping

Use this skill when generating UI mockups via AI tools for a new product/screen, or converting approved visual designs to working frontend code.

## Triggers

- User wants to see a visual mockup before coding
- Need to generate UI designs for multiple roles/screens
- User says "сделай макет" / "нарисуй интерфейс" / "как будет выглядеть"
- Need to iterate on design before building frontend

## Workflow

### Step 1: Define Design System First

Before generating any screens, establish the design system:

```yaml
colors:
  primary: "#1e40af"      # тёмно-синий
  accent: "#3b82f6"        # голубой
  surface: "#ffffff"
  background: "#f1f5f9"    # #f8fafc
  text: "#0f172a"
status_colors:
  lead: "#94a3b8"          # серый
  measurement: "#3b82f6"   # синий
  proposal: "#f59e0b"      # оранжевый
  contract: "#10b981"      # зелёный
  production: "#1d4ed8"    # тёмно-синий
  completed: "#047857"     # изумрудный
  cancelled: "#ef4444"     # красный
radius:
  card: 16px
  button: 12px
  avatar: 50%
typography:
  family: "Inter, system-ui, sans-serif"
```

### Step 2: Structure by Roles (дизайн-сет)

**Принцип: один экран = один промт.** Не пытайся сгенерировать все экраны одним промтом — качество падает.

Структура дизайн-сета:

```
БЛОК 1. Администратор (9 экранов)
  Экран 1. Главная / Заказы
  Экран 2. Детализация выручки
  Экран 3. Детализация заказов (канбан)
  ...

БЛОК 2. Менеджер (6 экранов)
  ...

БЛОК 3. Замерщик (5 экранов)
  ...

БЛОК 4. Производство (4 экрана)

БЛОК 5. Общие экраны (8 экранов)
```

### Step 3: Choose Generation Tool

| Tool | Best For | Output | Cost |
|------|----------|--------|------|
| **Claude Opus 4.8** (через OpenRouter) | Сложные многоэкранные макеты | HTML/CSS/JS | $0.001-0.01 |
| **ChatGPT/Claude** (текстовый промт → Lovable.dev) | Быстрые прототипы для утверждения | Изображения/макеты | $0-25/мес |
| **Midjourney / GPT Image Gen** | Отдельные экраны, визуальные референсы | PNG | $10-30/мес |
| **Figma AI** | Полноценный дизайн-системный подход | .fig | $12/мес |

**Рекомендация:** ChatGPT → Lovable.dev для быстрых прототипов, затем Claude Opus для сборки в живой HTML.

### Step 4: Prompt Engineering for UI Generation

**Структура промта для одного экрана:**

```
Создай мобильный экран (390px, iPhone 15 Pro) [НАЗВАНИЕ ЭКРАНА] для [СИСТЕМА].

ДИЗАЙН-СИСТЕМА:
[цвета, скругления, типографика]

ЧТО ИЗОБРАЖЕНО:
[поэлементное описание: шапка, блоки, кнопки, список, данные]

ДАННЫЕ ДЛЯ НАПОЛНЕНИЯ:
[реалистичные данные: имена, суммы, статусы]

СТИЛЬ: продуктовый дизайн уровня [Tinkoff / YouDo / Avito / Bitrix]
```

**Ключевые правила промта:**
- Один экран = один промт. Не смешивай экраны
- Укажи точную ширину (390px mobile-first)
- Опиши каждый элемент визуально (где, какого цвета, какого размера)
- Всегда давай реалистичные данные для наполнения
- Укажи ссылку на дизайн-систему (цвета из шага 1)

**Пример промта для Lovable.dev:**

Смотри `references/lovable-prompt-example.md`.

### Step 5: Iterate with User

- Покажи результат пользователю
- Спроси что менять/добавлять/убирать
- При итерациях меняй только конкретный экран, не весь дизайн-сет
- После утверждения — фиксируй дизайн как эталон

### Step 6: Convert Approved Design to Code

После утверждения дизайн-сета:
1. Бери утверждённые экраны как визуальный референс
2. Собирай фронтенд на Vue 3 + Tailwind CSS / чистый HTML+CSS
3. Прикручивай к готовому бэкенду (если есть)
4. Разворачивай на сервере

## Pitfalls

- **Lovable.dev может "не показать" результат** — генерирует, но не отдаёт. В таком случае используй Claude Opus напрямую через Python-скрипт к OpenRouter API
- **Один промт на все экраны** — качество страдает. Всегда разделяй
- **Данные-заглушки** — пользователь не видит реализма. Всегда используй реальные имена/суммы
- **Дизайн без согласования** — не начинай кодить, пока пользователь не утвердил внешний вид
- **ChatGPT может сгенерировать промты для Lovable, но Lovable не всегда может их отобразить** — имей запасной план (Claude Opus через Python)
