# Pillow Fallback — когда Pollinations недоступен

## When to use

Pollinations.ai может зависнуть на одном абстрактном паттерне (туннель/ретро-футуризм) для всех промптов. Признак: vision_analyze возвращает одно и то же описание для разных промптов.

**Проверка:** сгенерировать 2 промпта на РАЗНЫЕ темы, сравнить через vision_analyze. Если одинаковые — переходить на Pillow.

## Featured Image (шапка) — всегда Pillow

Шапка всё равно делается через Pillow (наложение русского текста). Без изменений.

## In-article Images

Когда Pollinations работает — генерировать через него. Когда сломан — заменить на адаптивные HTML-блоки (см. `references/responsive-html-blocks.md`).

HTML-блоки даже ЛУЧШЕ для мобильных — читаемый шрифт, адаптивная вёрстка.

## Pillow Design Patterns

### Gradient Background

```python
for y in range(H):
    r = int(start_r + y * dr)
    g = int(start_g + y * dg)
    b = int(start_b + y * db)
    for x in range(0, W, 4):  # speed optimization
        for dx in range(4):
            img.putpixel((x+dx, y), (r, g, b, 255))
```

### Thematic Elements

- Sun/circle: `draw.ellipse([x1, y1, x2, y2], fill=color)`
- Stars/dots: small ellipses scattered
- Silhouettes: polygon outlines with low-opacity fill
- Accent line: thin rectangle as decorative divider

### Typography

- **Font:** DejaVu Sans (full Cyrillic support)
- **Title:** Bold, 52-64pt, contrast color (yellow/white on dark bg)
- **Subtitle:** Regular, 26-32pt, semi-transparent white
- **Badge:** Bold, 18pt, white on translucent bg
- **Bottom bar:** Bold, 15pt, yellow on dark bar

### Color Palette

**Ocean/underwater:** deep blue → cyan gradient, gold/yellow accents
**Tennis/sports:** dark blue → bright cyan, yellow/white text
**Games/digital:** purple → blue gradient, red/pink accents
**Psychology/health:** navy → teal, warm gold

## Key Pillow Pitfalls

1. `rgba()` strings not supported — use tuples `(R,G,B,A)` in RGBA mode
2. Multiline text + anchor not supported — split manually
3. `rounded_rectangle` needs RGBA mode
4. Always `.convert('RGB')` before saving as JPEG
5. Pixel-by-pixel gradients: use step > 1 for speed (e.g., `range(0, W, 4)`)
