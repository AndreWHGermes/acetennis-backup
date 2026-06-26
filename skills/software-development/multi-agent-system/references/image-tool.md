# Image Generation Pipeline for Бизнес-Машина

Three tools: `image-tool.py` (legacy, Wikimedia-only), `image-gen.py` (AI generation), `image-overlay.py` (text/graphics overlay), `icon-sourcing.py` (SVG icons).

## Core Tool: image-gen.py

`/opt/data/tools/image-gen.py` — универсальный генератор с цепочкой приоритетов:

1. **Wikimedia Commons** (бесплатно) — реальные фото по ключевым словам
2. **Pollinations.ai** (бесплатно) — AI-генерация, без ключа, HTTP 200
3. **Kie.ai Nano Banana** (платно, 4 cred = $0.02) — лучшее качество, polling API

```bash
python3 /opt/data/tools/image-gen.py --prompt "..." --category hero --style photorealistic
python3 /opt/data/tools/image-gen.py --prompt "..." --source kie
python3 /opt/data/tools/image-gen.py --list
```

## Text/Graphics Overlay: image-overlay.py

AI не пишет текст. После генерации — наложение через `image-overlay.py`:

```bash
# Русский текст внизу
python3 /opt/data/tools/image-overlay.py --input photo.jpg --text "Бизнес-Машина"

# Бейдж акции
python3 /opt/data/tools/image-overlay.py --input photo.jpg --badge "СКИДКА 30%"

# Карточка с заголовком
python3 /opt/data/tools/image-overlay.py --input photo.jpg --title "Заголовок" --card

# SVG-баннер с градиентом
python3 /opt/data/tools/image-overlay.py --input photo.jpg --text "Бренд" --banner
```

Три движка: ffmpeg drawtext (быстрый), Pillow/Python (сложная графика), cairosvg (SVG).

## SVG Icons: icon-sourcing.py

Иконки — не через AI, а из готовых SVG-библиотек. Все иконки скачаны локально (9191 шт, ~37MB).

```bash
python3 /opt/data/tools/icon-sourcing.py --search телефон   # 0.1-0.2 сек, локально
python3 /opt/data/tools/icon-sourcing.py --search mail --inline
python3 /opt/data/tools/icon-sourcing.py --libs
```

5 библиотек: Lucide (1987), Tabler (5093), Phosphor (1512), Heroicons (312), Feather (287).

## Full Image Pipeline (4 tracks)

```
TRACK 1 (AI photo): image-gen.py → image-overlay.py → WebP
TRACK 2 (real photo): image-tool.py → image-overlay.py → WebP
TRACK 3 (icons): icon-sourcing.py → inline SVG / file
TRACK 4 (schemas): SVG manually → cairosvg → PNG
```

See also: `image-generation` skill (prompt framework, Kie API), `icon-sourcing` skill (local icon libs), `image-processing` skill (WebP, overlays), Image Artist SOUL.md (`/opt/data/profiles/image-artist/SOUL.md`).

## Integration into Website Pipeline

When Chief Programmer builds a landing page:

1. Determine image needs per section (hero, about, features, gallery)
2. For photos: generate (Kie/Pollinations) or find (Wikimedia)
3. For Russian text/CTAs: overlay after generation
4. For icons: use icon-sourcing.py (never emoji!)
5. Compress all to WebP before deployment

The Image Artist agent (🎭) handles tracks 1-2. Icons and schemas may be done by Designer or Chief directly.
