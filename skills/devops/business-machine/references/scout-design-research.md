# Scout Agent: Design Research Workflow

Рабочий процесс Скаута для поиска и извлечения дизайн-референсов. Используется при Cron-задачах и по запросу от Главного Программиста.

## Источники (приоритетный порядок)

1. **awwwards.com** — Sites of the Day (SOTD), фильтр DEV. Лучший источник премиум-дизайна.
2. **recent.design** (бывший godly.website) — фильтр Websites → SaaS/Agency.
3. **cruip.com** — премиум Tailwind-шаблоны ($29-79).
4. **htmlrev.com** — бесплатные шаблоны (Tailwind, Shadcn). Фильтровать: не брать minimal/clean/simple.
5. **land-book.com, themeforest.net** — часто за Cloudflare; пробовать, но не тратить >30s.

## Критерии «дорогого» дизайна (что искать)

- Асимметричная вёрстка, bento-сетки, разрыв сетки
- Анимации: GSAP, WebGL, Three.js, scroll-triggered
- Смелая типографика (крупные заголовки, нестандартные шрифты)
- Нестандартные цвета (НЕ #3B82F6 Bootstrap-синий)
- Parallax, зерно/шум (grain), стекломорфизм
- Тёмная тема с многоуровневой глубиной

**Не брать:** minimal, clean, simple, uniform grid 3×3, системные шрифты.

## Извлечение дизайн-деталей через browser_console

После загрузки сайта через `browser_navigate`, извлекай CSS через `browser_console`:

### Базовые цвета и шрифты
```js
JSON.stringify({
  bodyBg: getComputedStyle(document.body).backgroundColor,
  h1: { fontFamily: getComputedStyle(document.querySelector('h1')).fontFamily,
        fontSize: getComputedStyle(document.querySelector('h1')).fontSize,
        color: getComputedStyle(document.querySelector('h1')).color }
})
```

### Поиск всех уникальных цветов на странице
```js
JSON.stringify({
  allColors: [...new Set(
    Array.from(document.querySelectorAll('*')).map(el => getComputedStyle(el).color)
      .filter(c => c !== 'rgb(0, 0, 0)' && c !== 'rgb(255, 255, 255)')
  )].slice(0, 15)
})
```

### Тёмная тема: уровни глубины (Linear-style)
```js
JSON.stringify({
  bgLevels: Array.from(document.querySelectorAll('[class*=bg-level]')).map(el => ({
    cls: el.className.match(/bg-level-\d+/)?.[0],
    color: getComputedStyle(el).backgroundColor
  }))
})
```

## Параллельный поиск через delegate_task

Для охвата 2-3 источников одновременно — использовать `delegate_task` с двумя задачами:

```
Task 1: premium reference sites (awwwards, recent.design, известные SaaS)
  toolsets: ["browser", "terminal"]

Task 2: templates (htmlrev, GitHub, cruip)
  toolsets: ["web", "browser", "terminal"]
```

Каждый субагент получает конкретный `goal` с критериями отбора и `context` с форматом выдачи.

## Сохранение в Yonote

Коллекция: 🔍 Landing Scout (`d5f02fa8-072b-46bf-a35c-1db5751b7373`).

**Рабочий паттерн для cron (terminal + heredoc):**
```bash
# 1. Токен в файл (write_file + patch)
TOKEN=.../tmp/yonote_token.txt)
# 2. curl с heredoc
curl -s -X POST "https://expobaza.yonote.ru/api/documents.create" \
  -H "Authorization: Bearer *** -H "Content-Type: application/json" \
  -d @- << 'ENDPAYLOAD'
{"collectionId":"...","title":"...","text":"...","publish":true}
ENDPAYLOAD
```

**Важно:** execute_code и write_file маскируют токен Yonote в строковых литералах. Единственный надёжный путь в cron: `write_file(token_file)` → `patch(placeholder→token)` → `terminal(curl)`.

## Формат отчёта

Для каждого референса:
- **URL** (живая ссылка)
- **2-3 конкретных приёма** (не «хороший дизайн», а «bento-grid + grain-текстура + font-weight:450»)
- **Цветовая палитра** (hex)
- **Шрифты** (коммерческие названия, не системный стек)
- **Цена** (для шаблонов)

Перед добавлением проверять коллекцию на дубликаты. Если ничего нового — документ «Без находок» с объяснением.

## Pitfalls

- **Cloudflare:** land-book.com и themeforest.net блокируют браузер. Не тратить время на обход.
- **Мёртвые демо:** URL типа mainline.shadcnblocks.com могут быть 404 — проверять перед включением в отчёт.
- **execute_code маскирует токены:** в cron-режиме execute_code недоступен, а даже если доступен — токен в строке будет заменён на `***`. Использовать terminal + token file.
- **awwwards search:** поиск по «Elements» покажет UI-компоненты, не сайты. Использовать фильтр «Websites» или прямой URL Sites of the Day.
