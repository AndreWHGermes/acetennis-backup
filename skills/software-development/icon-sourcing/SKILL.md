---
name: icon-sourcing
description: "SVG-иконки для сайтов: поиск, скачивание и вставка иконок из открытых библиотек (Lucide, Tabler, Heroicons, Feather, Phosphor). Семантический поиск по тегам/категориям, рейтинг и вес иконок, локальное хранение всех 9191 иконок."
tags: [svg, icons, ui, lucide, tabler, heroicons, feather, phosphor, web-design, icon-sourcing, semantic-search, rating]
---

# Icon Sourcing — SVG иконки для сайтов

> v2.0 (26.06.2026) — добавлены: рейтинг иконок, локальное хранение всех библиотек, весовая сортировка

## 🎯 Назначение

Находить и вставлять **SVG-иконки** в сайты Бизнес-Машины, **вместо**:
- ❌ Эмодзи-иконок (✈ ◻ ▶ ♪ ❤ ★ ✓) — запрещены стандартами качества
- ❌ AI-генерации пиксельных иконок (не масштабируются, не меняют цвет)
- ❌ Ручной отрисовки каждого SVG с нуля

**Правильный подход:** берём готовые качественные SVG из открытых библиотек →
  - вставляем inline (можно управлять цветом через CSS `color` / `stroke`)
  - или подключаем как файл
  - или используем Lucide JS для динамической загрузки

## 📦 5 библиотек — ВСЕ ЛОКАЛЬНО (26.06.2026)

Все иконки скачаны и сохранены локально на сервере — `/opt/data/icons/{lib}/{name}.svg`. 
**Не требуется интернет для доступа.** ~37MB на диске, 9191 иконка.

| Библиотека | Иконок | Размер | Стиль |
|---|---|---|---|
| **Lucide** ⭐ | 1 987 | 7.9 MB | stroke 1.5px, currentColor |
| **Tabler**  | 5 093 | 21 MB | stroke 2px, currentColor |
| **Phosphor** | 1 512 | 6.0 MB | fill, currentColor |
| **Heroicons** | 312 | 1.3 MB | stroke 1.5px, currentColor |
| **Feather** | 287 | 1.2 MB | stroke 2px, currentColor |

**Рекомендуемые:** Lucide (чистый стиль) + Tabler (самые полные, есть stairs/лестница)

**Как работает:** `icon-sourcing.py` сначала проверяет локальную директорию (0.1-0.2 сек), если нет — скачивает с CDN и кеширует локально.

## 🛠 Инструмент

`/opt/data/tools/icon-sourcing.py`

```bash
# Поиск + скачивание (авто-выбор библиотеки)
python3 /opt/data/tools/icon-sourcing.py --search stairs

# Поиск с конкретной библиотеки
python3 /opt/data/tools/icon-sourcing.py --search phone --lib lucide

# Inline SVG (вставить прямо в HTML)
python3 /opt/data/tools/icon-sourcing.py --search mail --inline

# Сохранить локально (автоматически)
python3 /opt/data/tools/icon-sourcing.py --search дом --save

# Список скачанного
python3 /opt/data/tools/icon-sourcing.py --list

# Показать библиотеки
python3 /opt/data/tools/icon-sourcing.py --libs

# Fallback: простая фигура
python3 /opt/data/tools/icon-sourcing.py --draw house
```

### Поиск по ключевым словам

Поддерживаются русские и английские запросы:
- `stairs`, `лестница`, `ступеньки` → Tabler stairs
- `phone`, `телефон`, `звонок` → Lucide phone
- `дом`, `home`, `здание`, `building`, `офис`, `office`
- `mail`, `email`, `почта` → Lucide mail
- `instagram`, `facebook`, `vk`, `youtube`, `telegram`, `whatsapp` → Tabler brand-icons

## 📋 Использование в HTML

### 1. Inline SVG (рекомендуется — управление цветом через CSS)

```html
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" 
     viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
  <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
  <polyline points="9 22 9 12 15 12 15 22"/>
</svg>
```
Цвет меняется через CSS: `svg { color: #3182CE; }` или `stroke: #3182CE;`

### 2. Как файл

```html
<img src="/icons/lucide/home.svg" alt="" width="24" height="24">
```

### 3. Lucide JS (для десятков иконок на странице)

```html
<script src="https://unpkg.com/lucide@latest"></script>
<!-- В HTML: -->
<i data-lucide="home"></i>
<i data-lucide="phone"></i>
<i data-lucide="mail"></i>
```

## 🚫 Когда НЕ использовать SVG-библиотеки

| Ситуация | Что делать |
|---|---|
| Нужна **фотография** | image-gen.py → Wikimedia / Kie.ai |
| Нужна **AI-иллюстрация** | image-gen.py → Pollinations / Kie.ai |
| Нужна **схема / инфографика с текстом** | SVG вручную → cairosvg → PNG |
| Нужна **кастомная сложная иконка** | Нарисовать SVG вручную или найти на Tabler (6000+) |
| Нужно **лого компании** | Отрисовать SVG вручную по брендбуку |

## 🔄 Где в Pipeline

После **Designer** (который говорит «тут нужна иконка дома, тут телефона»),
перед **Chief Programmer** (который верстает):

```
🎨 Designer → 🎭 Image Artist (для фото/AI) или 🎯 icon-sourcing (для иконок) → 💻 Chief
```

Обычно иконки не требуют отдельного агента — Designer или Chief сами вызывают `icon-sourcing.py`.

## 📁 Файлы

- `/opt/data/tools/icon-sourcing.py` — основной инструмент
- `/opt/data/icons/lucide/` — скачанные Lucide иконки
- `/opt/data/icons/tabler/` — скачанные Tabler иконки
- `/opt/data/icons/custom/` — SVG fallback фигуры
- `/opt/data/tools/image-gen.py` — для фото/AI (см. image-generation skill)

## 🧠 Семантический поиск по метаданным

Иконки ищутся не по имени файла, а по **семантике**: тегам, категориям, русским/английским ключевым словам. Индекс построен из метаданных Tabler и Lucide + 200+ русских семантических связей.

### Индекс: `/opt/data/icons/metadata/icon-index.json`

| Источник | Что даёт |
|---|---|
| **Tabler icons.json** | 5093 иконки с категориями + тегами |
| **Tabler tags.json** | 1737 иконок с расширенными тегами |
| **Русская разметка** | 200+ связей (синонимы, множественные числа, бизнес-термины) |
| **Стемминг** | «отзывы»→«отзыв», «заказы»→«заказ», «лестницы»→«лестница» |

### Примеры

| Запрос | Результат | Почему |
|--------|-----------|--------|
| «связь с клиентом» | phone | теги: call, mobile, contact |
| «написать письмо» | mail | теги: inbox, email, envelope |
| «купить товар» | shopping-bag | ключевое: купить |
| «замок безопасность» | lock | теги: security, password, secure |
| «отзывы» | heart | стемминг: отзывы→отзыв |
| «цены» | credit-card | ключевое: цены |
| «личный кабинет» | settings | ключевое: личный кабинет |
| «о компании» | building | ключевое: о компании |

### Вес и рейтинг

`Вес = рейтинг × 10 + log₂(использований) × 5`

- Рейтинг (1-5) обновляется по EMA (α=0.3)
- Семантика (теги/категории) имеет приоритет над популярностью
- Максимальный вес: 100

### Команды

```bash
# Семантический поиск
python3 icon-sourcing.py --search "написать письмо"
python3 icon-sourcing.py --search "замок безопасность"

# Оценить иконку
python3 icon-sourcing.py --rate lucide phone 5

# Топ иконок по весу
python3 icon-sourcing.py --top 10

# Статистика
python3 icon-sourcing.py --stats lucide/phone
```

## Связанные скиллы

- `image-generation` — AI-генерация изображений (Pollinations, Kie.ai, HuggingFace). Для фото/AI-картинок используй image-gen.py.
- `image-sourcing` — поиск реальных фото (Wikimedia Commons, Picsum). Для фото на сайт.
- `image-processing` — обработка: WebP, сжатие, PNG-прозрачность. Для подготовки изображений.

## 📜 История

- **26.06.2026 (v2.1):** Добавлен семантический поиск по метаданным. Индекс `/opt/data/icons/metadata/icon-index.json` — 9191 иконка с тегами/категориями/ключевыми словами из Tabler icons.json + tags.json + 200+ русских связей. Стемминг для множественных чисел. Поиск по смыслу: «написать письмо»→mail, «замок безопасность»→lock, «отзывы»→heart.
- **26.06.2026:** Создан. 5 библиотек (Lucide 1987, Tabler 5093, Feather 287, Heroicons 312, Phosphor 1512). Все иконки скачаны локально (~37MB). Добавлена система рейтингов (`--rate`, `--top`, `--stats`, вес = рейтинг × 10 + log₂(использований) × 5). Поиск с сортировкой по весу.
