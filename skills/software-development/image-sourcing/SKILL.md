---
name: image-sourcing
description: |
  Поиск и получение изображений для сайтов — без API-ключей, без GPU, бесплатно.
  Источники: Wikimedia Commons (реальные фото, поиск по словам),
  picsum.photos (случайные фото высокого качества),
  placehold.co (цветные заглушки с текстом).
  Используется Designer и Chief Programmer для наполнения сайтов картинками.
tags: [images, stock-photos, web-design, content, free, wikimedia, picsum]
tags: [images, stock-photos, web-design, content, free, wikimedia, picsum, quality-standards]
---
# Image Sourcing — Получение изображений для сайтов

## Overview

Инструмент для наполнения сайтов картинками без регистраций, API-ключей и GPU.
Fallback-цепочка из 3 источников: Wikimedia Commons → picsum.photos → placehold.co.

**Design Quality Standards v1.0: запрещены сток-фото с людьми, рукопожатиями, счастливыми менеджерами, фальшивыми офисами. Использовать только реальные продукты, процессы, кейсы, 3D-элементы.**

## When to use this skill

- Нужно найти фото по теме для сайта (лестница, офис, природа, интерьер)
- Нужна прямая ссылка на картинку для вставки в HTML
- Нужен placeholder-заглушка для прототипа
- Designer или Chief Programmer верстает сайт и нужны изображения
- Посмотреть, какие картинки уже скачаны

## Tool

`/opt/data/tools/image-tool.py` (также доступен как `image-tool`)

## Commands

```bash
# Найти и скачать картинку по теме
python3 /opt/data/tools/image-tool.py --find "wooden stairs modern interior"

# Получить прямую ссылку для HTML (не скачивая)
python3 /opt/data/tools/image-tool.py --find "modern kitchen" --url

# Placeholder-заглушка для прототипа
python3 /opt/data/tools/image-tool.py --placeholder "Фото скоро" --width 800 --height 600

# Посмотреть что уже скачано
python3 /opt/data/tools/image-tool.py --list
```

## Sources (fallback chain)

| Приоритет | Источник | Что даёт | Без ключа | 
|---|---|---|---|
| 1 | Wikimedia Commons API | Реальные фото по поисковому запросу | ✅ Да |
| 2 | picsum.photos | Случайные фото высокого качества (seed по запросу) | ✅ Да |
| 3 | placehold.co | Цветная заглушка с текстом (всегда срабатывает) | ✅ Да |

## Compression — Сжатие изображений

**Критично!** Wikimedia отдаёт оригиналы по 5-10MB. Для сайта нужно сжимать в 10-50 раз.

### Optimal pipeline (ffmpeg → WebP):

```bash
# 1. Скачать
python3 /opt/data/tools/image-tool.py --find "bali temple" --save /opt/data/images/

# 2. Сжать в WebP (max 1600px, quality 80)
ffmpeg -y -i /opt/data/images/original.jpg \
  -vf "scale='min(1600,iw)':'-1':flags=lanczos" \
  -quality 80 -compression_level 6 \
  /opt/data/images/optimized.webp
```

Результат типичного сжатия Wikimedia-фото:
| Исходник | После сжатия | Экономия |
|---|---|---|
| 10 MB (4000×3000) | 176 KB WebP | **98%** |
| 10.6 MB | 511 KB WebP | **95%** |
| 5.3 MB | 87 KB WebP | **98%** |

### JPEG fallback (для старых браузеров):

```bash
ffmpeg -y -i /opt/data/images/original.jpg \
  -vf "scale='min(1600,iw)':'-1':flags=lanczos" \
  -q:v 6 /opt/data/images/optimized_1600.jpg
```

### WebP vs JPEG:
- **WebP**: на 25-35% меньше при том же качестве. Поддержка: 97% браузеров (2026)
- **JPEG fallback**: используй только если старые браузеры критичны
- Для фоновых изображений: WebP с `<picture>` и JPEG fallback в `<img>`

## Usage in web projects

### Вставка сжатого WebP в HTML:

```html
<!-- Сжатый WebP — оптимальный вариант -->
<img src="/images/bali_temple.webp" 
     alt="Храм на Бали"
     loading="lazy"
     width="1600" height="1067">

<!-- С WebP + JPEG fallback -->
<picture>
  <source srcset="/images/bali_temple.webp" type="image/webp">
  <img src="/images/bali_temple_1600.jpg" alt="Храм на Бали" loading="lazy">
</picture>
```

### Фоновое изображение (CSS):

```css
.hero {
  background-image: url('/images/bali_temple.webp');
  background-size: cover;
}
```

### Локальное скачивание:

```
# Скачивается в /opt/data/images/
image-tool --find "office team meeting"
# → /opt/data/images/office_team_meeting_abc123.jpg
```

## Adding stock API keys (upgrade)

When user registers at any stock service, add the key:

```bash
# Unsplash (unsplash.com/developers) — 50 req/h, лучшее качество
export UNSPLASH_ACCESS_KEY="..."

# Pexels (pexels.com/api) — 200 req/h
export PEXELS_API_KEY="..."

# Pixabay (pixabay.com/api/docs) — 5000 req/h
export PIXABAY_API_KEY="..."
```

Update image-tool.py to check env vars and use these sources first.

## Future: AI generation

When GPU becomes available or user subscribes to Comfy Cloud:

```bash
# Install ComfyUI (see creative/comfyui skill)
# Generate images locally without API costs
comfy install
comfy model download --url "..." --relative-path models/checkpoints
```

## After you find an image: what next?

`image-sourcing` finds real photos. But for a complete website image, you usually need more:

| After finding/creating... | Use this tool | Skill |
|---|---|---|
| Need an **icon** (home, phone, menu) | `icon-sourcing.py --search телефон` | icon-sourcing |
| Need **Russian text** on the photo | `image-overlay.py --text "..."` | image-processing |
| Need a **badge / discount sticker** | `image-overlay.py --badge "СКИДКА 30%"` | image-processing |
| Need a **gradient banner** with text | `image-overlay.py --banner --text "..."` | image-processing |
| Need to **compress** for the web | `ffmpeg → WebP` | image-processing |
| Need a **different image entirely** (AI gen) | `image-gen.py --source kie` | image-generation |

**Full pipeline for a website hero section:**
```
1. image-tool.py --find "..."          → find photo
2. image-overlay.py --badge "..."      → add text/graphics
3. ffmpeg → WebP                       → compress for web
4. icon-sourcing.py --search телефон   → get SVG icons
5. All → Chief Programmer              → into HTML
```

### Square crop for card icons (replace emoji with real photos)

When building service/feature cards, **use real photo thumbnails instead of emoji icons**. The user explicitly rejects emoji/icons in business cards.

```bash
# Crop any image to a square, then scale to 160×160 WebP
ffmpeg -y -i /opt/data/images/original.jpg \
  -vf "crop=min(iw\,ih):min(iw\,ih),scale=160:160" \
  -quality 80 \
  /opt/data/images/crops/card_icon.webp
```

Then in the card HTML:
```html
<div class="icon"><img src="/images/crops/card_icon.webp" alt="" 
     width="40" height="40" style="border-radius:8px;object-fit:cover"></div>
```

Results: each icon is 1–10KB WebP, loads instantly. The `.icon` CSS container should use `display:flex;align-items:center;justify-content:center` to center the image.

**Batch crop all card icons:**
```bash
# Define mappings: output=crop from source
declare -A CROPS
CROPS=(
  "work.webp:monkey_forest.jpg"
  "invest.webp:temple.jpg" 
  "family.webp:rice_terraces.jpg"
  "study.webp:beach.jpg"
  "pension.webp:sunset.jpg"
  "nomad.webp:coworking.jpg"
)
mkdir -p /opt/data/images/crops
for pair in "${!CROPS[@]}"; do
  out="$pair"; src="${CROPS[$pair]}"
  ffmpeg -y -i "/opt/data/images/$src" \
    -vf "crop=min(iw\,ih):min(iw\,ih),scale=160:160" \
    -quality 80 "/opt/data/images/crops/$out"
done
```

Then copy all crops to the host Caddy's image directory:
```bash
scp -i ~/.ssh/id_ed25519 /opt/data/images/crops/*.webp root@172.17.0.1:/var/www/sitename/images/
```

### Batch processing for full sites

When building a multi-section landing page (3-5+ images), batch process everything:

```bash
# 1. Find all needed images
python3 image-tool.py --find "bali temple" --save /opt/data/images/
python3 image-tool.py --find "rice terraces indonesia" --save /opt/data/images/
python3 image-tool.py --find "monkey forest bali" --save /opt/data/images/
python3 image-tool.py --find "indonesian beach sunset" --save /opt/data/images/

# 2. Batch compress all to WebP (max 1600px, quality 80)
for img in /opt/data/images/*.jpg; do
  webp_name="$(basename "$img" .jpg).webp"
  ffmpeg -y -i "$img" \
    -vf "scale='min(1600,iw)':'-1':flags=lanczos" \
    -quality 80 -compression_level 6 \
    "/opt/data/images/$webp_name"
done
```

### Deployment to Caddy (container-without-ports pattern)

When the Hermes container has no port mappings (`docker port hermes` shows nothing):

```bash
# 1. Create dirs on host
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "mkdir -p /var/www/site/images"

# 2. Copy HTML and images to host
scp -i ~/.ssh/id_ed25519 /opt/data/site.html root@172.17.0.1:/var/www/site/index.html
scp -i ~/.ssh/id_ed25519 /opt/data/images/*.webp root@172.17.0.1:/var/www/site/images/

# 3. Fix permissions (critical — Caddy runs as non-root)
ssh root@172.17.0.1 "chmod -R 644 /var/www/site/index.html /var/www/site/images/*.webp"

# 4. Add Caddy vhost on host
ssh root@172.17.0.1 'echo "http://site.91.132.57.16.nip.io {
    root * /var/www/site
    file_server
}" >> /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile'
```

This works because Caddy runs on the host (port 80) and serves files from the host filesystem.

## Pitfalls

- **English queries work better** for Wikimedia — запросы на английском дают больше результатов
- **Wikimedia лицензии** — все фото на Wikimedia Commons под свободными лицензиями (CC, Public Domain) — можно использовать на сайтах
- **Большие файлы** — Wikimedia отдаёт оригиналы, могут быть 1-10MB. Обязательно сжимать ffmpeg'ом (см. раздел Compression)
- **Placeholder — не на продакшен** — используй только для прототипов, замени на реальные фото перед запуском
- **Нет картинки по запросу** — picsum даёт случайное фото, не связанное с темой. Проверяй результат
- **WebP permissions** — при копировании через SCP на хост, файлы могут быть 600 (root-only). Caddy не сможет их прочитать. Ставь `chmod 644`
- **Контейнер без портов** — если контейнер не имеет портов, открытых наружу (`docker port` пуст), файлы нужно копировать на хост через SCP и отдавать через Caddy/nginx хоста, а не через Python http.server в контейнере
- **Проверять все изображения** — после деплоя обязательно curl'ом проверить HTTP 200 для каждого /images/*.webp
- **После поиска фото — подумай о тексте** — если на фото нужен русский текст, используй `image-overlay.py` (см. раздел "After you find an image" выше). AI не пишет текст.

## История
- **26.06.2026:** Added "After you find an image" cross-reference section linking to icon-sourcing, image-overlay, and image-generation. Full pipeline flow documented.
