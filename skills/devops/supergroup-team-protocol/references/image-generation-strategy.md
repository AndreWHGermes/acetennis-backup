# Image Generation Strategy (26.06.2026)

**Статус:** Image Artist (🎭) реализован и работает. Полный pipeline: генерация → overlay → иконки → WebP.

## ✅ ТЕКУЩИЕ ВОЗМОЖНОСТИ

### AI-генерация

| Инструмент | Источник | Качество | Цена | Статус |
|---|---|---|---|---|
| `image-gen.py --source pollinations` | Pollinations.ai | 🟡 Среднее | Бесплатно | ✅ Работает (HTTP 200, ~50-90KB) |
| `image-gen.py --source kie` | Kie.ai Nano Banana | 🟢🔥 Отличное | 4 cred = $0.02 | ✅ Работает (playground API + polling) |
| `image-gen.py --source wikimedia` | Wikimedia Commons | 🟡 Среднее | Бесплатно | ✅ Работает (реальные фото) |
| `image-gen.py --source huggingface` | HuggingFace Flux/SDXL | 🟢🔥 Высокое | Бесплатно | ⏸ Нужен HF токен |

### Наложение текста и графики (поверх AI-картинок)

| Инструмент | Движок | Для чего |
|---|---|---|
| `image-overlay.py --text` | ffmpeg drawtext | Быстрая подпись, водяной знак |
| `image-overlay.py --card --title` | Pillow (Python) | Карточка, фигуры, стрелки |
| `image-overlay.py --banner` | cairosvg (SVG) | Градиентный баннер с кнопками |

### SVG-иконки (вместо AI-генерации и эмодзи)

| Инструмент | Источник | Иконок | Статус |
|---|---|---|---|
| `icon-sourcing.py --search` | Lucide, Tabler, Feather, Heroicons, Phosphor | **9191 локально** | ✅ 37MB на диске, 0.1-0.2 сек поиск |

## 🏗️ АРХИТЕКТУРА: Image Artist (🎭)

### Роль в pipeline

```
🎨 Designer (макет) → 🎭 Image Artist (изображения) → 💻 Chief Programmer (вёрстка)
```

### 4 трека работы

```
TRACK 1 (AI-фото):     image-gen.py → image-overlay.py (текст) → WebP
TRACK 2 (реальное фото): image-tool.py → image-overlay.py (бейдж) → WebP  
TRACK 3 (иконки):       icon-sourcing.py → inline SVG / файл
TRACK 4 (схемы/баннеры): SVG вручную → cairosvg → PNG
```

### SOUL.md

`/opt/data/profiles/image-artist/SOUL.md` — полностью обновлён (v2.0, 26.06.2026).
Содержит: 10-шаговый процесс, фреймворк промптинга, полный инструментарий.

### Инструменты

- `/opt/data/tools/image-gen.py` — AI-генерация (Kie/Pollinations/Wikimedia)
- `/opt/data/tools/image-overlay.py` — наложение русского текста и графики
- `/opt/data/tools/icon-sourcing.py` — SVG-иконки (5 библиотек, 9191 шт)
- `/opt/data/tools/image-tool.py` — поиск реальных фото (Wikimedia)

### Агентские векторы

- `agent-vectors.json` — image-artist зарегистрирован (8 компетенций, включая overlay, иконки)
- `vector-vote.py` — image-artist в списке агентов

## ⏸ ЧТО НЕ РАБОТАЕТ / НЕ НАСТРОЕНО

| Сервис | Причина |
|---|---|
| HuggingFace Flux (бесплатно) | Нет HF токена. Регистрация блокируется CloudFront WAF. |
| ComfyUI | Не установлен. Нет GPU. |
| Midjourney / DALL-E / Flux Pro | Нет API-ключей, есть Kie.ai (дешевле). |
| Ollama (llava/moondream) | CPU — слишком медленно (30-60 сек). Удалены. |

## 🔄 Идеальный конвейер для сайта (на текущий момент)

```
1. image-gen.py --prompt "..." --source kie  →  1.5MB PNG, 12 сек, 4 cred
2. image-overlay.py --input ... --title "..." --card → русский текст на фото
3. icon-sourcing.py --search телефон → SVG иконки для UI
4. ffmpeg → WebP (качество 80, макс 1600px)
5. → Chief Programmer
```

См. также: `image-generation` skill, `icon-sourcing` skill, `image-processing` skill.
