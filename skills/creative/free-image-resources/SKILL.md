---
name: free-image-resources
description: "Бесплатные ресурсы для изображений, иконок и визуала (без API-ключей)"
version: 1.0.0
author: Hermes
platforms: [linux, macos, windows]
---

# Бесплатные ресурсы для изображений

## 🎨 Иконки (SVG, без API-ключа)

### Heroicons
- `https://heroicons.com/` — SVG иконки от Tailwind Labs
- Использование: `<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">...`
- CDN не нужен — просто копируй SVG код

### Lucide Icons
- `https://lucide.dev/icons/` — открытые SVG иконки
- CDN: `https://unpkg.com/lucide-static@latest/icons/название.svg`

### Tabler Icons
- `https://tabler-icons.io/` — 5200+ бесплатных SVG иконок
- CDN: `https://cdn.jsdelivr.net/npm/@tabler/icons/icons/название.svg`

## 🤖 AI-генерация: Pollinations.ai (рекомендуется)

**Pollinations.ai** — бесплатный AI-генератор изображений (Flux модель). Без регистрации, без API-ключа, через простой HTTP GET.

```
https://image.pollinations.ai/prompt/{описание}?model=flux&width=1024&height=768&nologo=true
```

**Параметры:**
- `model=flux` — модель (лучшее качество)
- `width=N&height=N` — размер (для шапки статьи: 1200×630)
- `nologo=true` — без водяного знака

**Промптинг для стабильного качества:**
- Добавляй стиль в конец: `flat vector illustration soft pastel colors cream white background`
- Для единого стиля внутри статьи — используй ОДИНАКОВЫЙ суффикс стиля во всех промптах
- Для светлых/воздушных картинок: `bright airy`, `white background`, `pastel`
- Избегай слов `dark`, `night`, `dramatic`, `cyberpunk` — получаются мрачные картинки

### ⚠️ Ограничения Pollinations.ai

**Rate limiting (Queue full):**
- **1 запрос одновременно** с одного IP
- При превышении: `Queue full for IP: ... 1 requests already queued (max: 1)`
- **Решение:** генерировать строго последовательно, с паузой 60-90 секунд между запросами
- После ошибки «Queue full» — ждать 60+ секунд и повторять

**Pattern-stuck (залипание на одном паттерне):**
- Иногда Flux игнорирует промпт и генерирует одно и то же абстрактное изображение
- Проявляется: любой промпт → одинаковый киберпанк/туннель
- **Решение:** полностью сменить тему промпта, использовать `?` вместо `/` в URL, подождать 2+ минуты
- Если не помогает после 3 попыток — переключиться на Pillow-инфографику (см. ниже)

**Проверка что пришла картинка, а не ошибка:**
- После curl: `head -c 5 output.png | xxd`
- Картинка: начинается с `ffd8` (JPEG) или `8950` (PNG)
- Ошибка: начинается с `7b22` (JSON: `{"error":"..."}`)
- Если ошибка — ждать 30+ секунд и повторять

**Русский текст:**
- Pollinations НЕ умеет надёжно генерировать русский текст на изображениях
- Буквы искажаются, слова нечитаемы
- **Решение:** генерировать фон через Pollinations, затем накладывать текст через Pillow

### 🎨 Pillow-инфографика для шапок (русский текст)

Когда нужен гарантированно читаемый русский текст на шапке статьи:

```python
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
img = Image.new('RGB', (W, H), '#f8fafc')  # светлый фон
draw = ImageDraw.Draw(img)

# Шрифты с кириллицей (есть на сервере):
font_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
font_sub = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 32)

# Заголовок (две строки, контрастные цвета)
draw.text((W//2, 280), 'ТЕЛЕФОН КРАДЁТ', font=font_title, fill='#1e40af', anchor='mm')
draw.text((W//2, 370), '3 ЧАСА ВАШЕЙ ЖИЗНИ', font=font_title, fill='#dc2626', anchor='mm')
draw.text((W//2, 440), 'Как забрать их обратно', font=font_sub, fill='#64748b', anchor='mt')

img.save('featured.jpg', quality=90)
```

Доступные кириллические шрифты на сервере:
- `DejaVu Sans` / `DejaVu Sans Bold` — чистый sans-serif
- `DejaVu Serif` / `DejaVu Serif Bold` — с засечками
- `Liberation Sans` / `Liberation Serif` — метрически совместимы с Arial/Times
- `FreeSans` / `FreeSerif` — расширенный набор символов

### 🖼️ Стоковые фото (нужен бесплатный ключ)

### Pexels (рекомендую)
- Бесплатно: 200 запросов/час
- Регистрация: https://www.pexels.com/api/
- Потом: `curl -H "Authorization: API_KEY" "https://api.pexels.com/v1/search?query=business&per_page=5"`

### Unsplash
- Бесплатно: 50 запросов/час
- Регистрация: https://unsplash.com/developers

## 🎯 Для MVP без картинок

Использовать CSS вместо изображений:
- CSS градиенты (linear-gradient, radial-gradient)
- CSS фигуры (border-radius, clip-path)
- Тени (box-shadow, drop-shadow)
- Анимированные SVG прямо в HTML
- Эмодзи как иконки (через `<span>`)

## 🖋️ Редакционные стандарты для иллюстраций

При оформлении статьи с несколькими картинками:

1. **Шапка ≠ картинка в статье** — featured image и первое изображение внутри статьи должны быть РАЗНЫМИ. Дублирование недопустимо.
2. **Все картинки уникальны** — ни одно изображение не должно повторяться в пределах одной статьи.
3. **Единый стиль** — все иллюстрации в одной статье выполняются в одинаковой стилистике (одинаковый суффикс стиля в промптах).
4. **Светлая палитра** — избегать тёмных/мрачных тонов. Предпочтение: пастельные цвета, белый/кремовый фон, воздушная атмосфера.
5. **Шапка с текстом** — featured image желательно делать с инфографикой/заголовком (через Pillow), а не просто картинкой.

## 🔧 Практическое использование

При генерации HTML/CSS через popular-web-designs:
1. SVG-иконки из Heroicons/Tabler
2. CSS-градиенты вместо фоновых изображений
3. Границы и тени вместо фото-бэкграундов
4. Эмодзи для UI-элементов

## 📎 Связанные референсы

- `references/article-illustration-workflow.md` — полный процесс: генерация → Pillow-шапка → XML-RPC загрузка → публикация

## ⚠️ Pitfalls

- **Pollinations Queue full**: ждать 60-90 сек между запросами. Никогда не запускать 2 запроса параллельно.
- **Pattern-stuck**: если 3 запроса подряд дают одинаковую абстракцию — переключиться на Pillow-инфографику.
- **Русский текст через AI**: не рассчитывать что генератор напишет читаемые русские буквы. Всегда использовать Pillow для текста.
- **Тёмные картинки**: Pollinations по умолчанию склонен к драматичному/тёмному стилю. Явно указывать `bright`, `pastel`, `white background`, `airy`.
