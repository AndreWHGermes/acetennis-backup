---
name: image-generation
title: Image Generation - изображения для сайтов
description: "Image Artist agent, image-gen.py tool, style library, free-to-paid chain, vector weights. Full pipeline: Designer briefing to prompt to generation to vision check to Chief handoff."
tags: [image-generation, image-artist, pollinations, huggingface, flux, kie-ai, prompt-engineering, style-library]
---

# Image Generation — изображения для сайтов

## Агент: Image Artist (🎭)

**Профиль (SOUL.md):** `/opt/data/profiles/image-artist/SOUL.md`
**Инструмент:** `/opt/data/tools/image-gen.py`
**Векторное голосование:** Добавлен в `agent-vectors.json` (14-й агент, 8 компетенций)
**Pipeline:** Этап "Изображения" после Проектирования, перед Реализацией.

Image Artist — отдельный агент (не Designer, не Chief). Его задача:
1. Получить задание от Designer: что за картинка, стиль, размер, куда
2. Выбрать источник по цепочке приоритетов
3. Составить промпт под выбранную модель
4. Сгенерировать или найти изображение
5. Проверить через vision (Gemini)
6. Отдать Chief для вставки в вёрстку

## 🚨 ЖЁСТКОЕ ПРАВИЛО: AI-ГЕНЕРАЦИЯ НЕ ДЛЯ ОСНОВНЫХ ФОТО

Пользователь явно сказал (25.06.2026, пересборка ЛенЯгода):

| Тип фото | Что использовать | AI генерация? |
|---|---|---|
| **Продукт (клубника, еда, товары) на Hero** | Unsplash / Wikimedia / Pexels | ❌ Только после одобрения |
| **Фото людей (команда, сборщики, клиенты)** | Pexels / Wikimedia / Яндекс.Карты | ❌ Запрещено |
| **Сорта продукции (крупным планом)** | Реальные фото со стока + удалить фон | ❌ Запрещено |
| **Ферма/производство/офис** | Яндекс.Карты/Google Maps / стоки | ❌ Запрещено |
| **Фоновые/декоративные картинки** | Wikimedia → Pollinations → Picsum | ✅ Бесплатные генераторы ок |
| **Абстрактные/случайные изображения** | Pollinations → Picsum | ✅ Бесплатные ок |

**Главное правило:** если изображение явно показывается клиенту (продукт, люди, сорта) — нужно реальное фото со стока. AI-генерация только для фоновых рандомных картинок. Платная генерация (Kie.ai) — только после предварительного согласования с пользователем.

**Unsplash — предпочтительный источник:** прямые ссылки работают стабильно, качество высокое, нет rate limit (у Wikimedia есть).
**Pexels — альтернатива** когда Unsplash не подходит.
**Wikimedia Commons — реальные фото, но есть rate limit** (429 после ~30 запросов). Качать с паузами 2-3 секунды между запросами.

**Для сортов продукции:** найти реальное фото похожего сорта → скачать → сделать PNG с прозрачным фоном (если нужно) → установить на сайт.

**Для фото фермы/команды:** Яндекс.Карты или Google Maps (скриншоты панорам) → скачать → использовать.

## Цепочка приоритетов (бесплатно → платно)

Правильный порядок для ИЗОБРАЖЕНИЙ:

```
Для ПРОДУКТА / ЛЮДЕЙ (реальные фото):
Шаг 1: Unsplash прямые ссылки — лучший источник, без rate limit ✅
Шаг 2: Pexels — альтернативный сток ✅
Шаг 3: Wikimedia Commons — реальные фото, качай с паузами 2-3 сек ✅
Шаг 4: Яндекс.Карты / Google Maps — скриншоты панорам для ферм/локаций
Шаг 5: Placehold.co — заглушка

Для ФОНОВЫХ / ДЕКОРАТИВНЫХ (AI генерация ок):
Шаг 1: Wikimedia Commons — реальные фото, бесплатно ✅
Шаг 2: Pollinations.ai — AI генерация, среднее качество, бесплатно ✅
Шаг 3: HuggingFace Flux/SDXL — высокое качество, бесплатно (нужен HF token)
Шаг 4: SVG вручную → cairosvg → PNG — для инфографики с текстом ✅
Шаг 5: Placehold.co — заглушка
```

**Kie.ai ИСПОЛЬЗУЕТСЯ для изображений** — через playground API (см. ниже). Ошибочно принимал generate/jobs/createTask за image-эндпоинты. Правильный: playground/createTask + recordInfo (polling).

## Инструмент: image-gen.py

```bash
# Сгенерировать (авто-выбор источника)
python3 tools/image-gen.py --prompt "стеклянная лестница" --category hero

# Со стилем и размером
python3 tools/image-gen.py --prompt "..." --style premium --size "1200x900"

# Принудительно источник
python3 tools/image-gen.py --prompt "..." --source wikimedia
python3 tools/image-gen.py --prompt "..." --source pollinations
python3 tools/image-gen.py --prompt "..." --source huggingface  # нужен HF token
python3 tools/image-gen.py --prompt "..." --source kie

# Сохранить промпт в библиотеку
python3 tools/image-gen.py --prompt "..." --save-style --rating 5

# Список / стили
python3 tools/image-gen.py --list
python3 tools/image-gen.py --styles
```

## Стили (6)

| Стиль | Назначение |
|---|---|
| photorealistic | Hero, товары |
| premium | Премиум-сайты |
| minimal | Современные интерфейсы |
| illustration | Блоги, статьи |
| icon | Иконки для UI |
| background | Фоны, текстуры |

## Категории (6)

| Категория | Описание | Рекомендуемый стиль |
|---|---|---|
| hero | Главный экран | photorealistic |
| product | Карточка товара | premium |
| blog | Иллюстрация | illustration |
| icon | Иконка | icon |
| background | Фон | background |
| team | Фото команды | photorealistic |

## Промптинг — PROMPT FRAMEWORK v2.0

Image Artist использует 8-элементный фреймворк (см. `references/prompt-templates.md`):

| # | Элемент | Пример |
|---|---------|--------|
| 1 | **Subject** | floating wooden staircase |
| 2 | **Medium** | architectural photography |
| 3 | **Style** | photorealistic, premium |
| 4 | **Environment** | luxury villa interior |
| 5 | **Lighting** | soft natural, golden hour |
| 6 | **Color** | warm beige, wood tones |
| 7 | **Composition** | wide angle from below |
| 8 | **Mood** | luxurious, serene |

### Модель-специфичные правила

| Модель | Язык промпта | Длина | Сильные стороны |
|--------|-------------|-------|-----------------|
| Nano Banana (Kie) | Естественные предложения | 200-400 символов | Фотореализм, сцены |
| Pollinations | Keywords | 100-200 символов | Прототипы, иконки |
| HuggingFace Flux | Полные предложения | 200-500 символов | Детализация |

**Главное правило:** промпты ТОЛЬКО на английском. Никогда на русском.

### Антипаттерны

- ❌ «NOT ugly» — модели не понимают отрицание
- ❌ «красивая картинка» — русский язык
- ❌ keyword stuffing (8k, beautiful, nice, cool — мусор)
- ❌ Текст в картинке (AI не пишет читаемо)

## Kie.ai Image Generation — ✅ ИНТЕГРИРОВАНО в image-gen.py (26.06.2026)

**Статус:** Полностью рабочий endpoint через playground API. Встроен в image-gen.py.
**Эндпоинты:** `POST /api/v1/playground/createTask` + `GET /api/v1/playground/recordInfo?taskId={id}` (polling).
**Модель:** `google/nano-banana` — 4 cred = $0.02.
**Ключ:** Magilan SS (28 cred). Аккаунт Андрея: 0.5 cred.

**Источник:** GitHub — `andrewlwn77/kie-ai-mcp-server` (TypeScript, MCP сервер).

### 🚨 ЖЁСТКОЕ ПРАВИЛО: СНАЧАЛА ИЗУЧИ, ПОТОМ ПОДКЛЮЧАЙ

Пользователь явно потребовал этот порядок — нарушение = потеря доверия:

```
ШАГ 1: GitHub → ищи SDK, клиенты, MCP серверы, примеры кода
ШАГ 2: Документация → читай официальные docs
ШАГ 3: Web search → найди статьи, туториалы, чужой опыт
ШАГ 4: Тест сверхмалыми средствами → curl/1 cred, не больше
ШАГ 5: Только теперь → интеграция и генерация
```

**Запрещено:** тыкаться в API вслепую, тратить credits на догадки, пропускать шаги 1-3.

**Цена нарушения:** 144 credits потрачено на неправильные эндпоинты (84 на музыку + 52 на мёртвый callback) — потому что не изучил сначала.

**Конкретно для image API:** ищи по "kie.ai playground createTask" или "kie ai mcp server" на GitHub. TypeScript/Python код — самый точный источник, docs могут отставать.

### 🖼️ Правильный API для изображений

**Создание задачи (Nano Banana):**
```json
POST /api/v1/playground/createTask
{
  "model": "google/nano-banana",
  "input": {
    "prompt": "A surreal painting of a giant banana floating in space"
  }
}
```

Ответ: `{"code":200,"msg":"success","data":{"taskId":"hex...","recordId":"hex..."}}`

**Проверка статуса (polling):**
```text
GET /api/v1/playground/recordInfo?taskId={taskId}
```

Ответ при готовности содержит `resultJson` с URL:
```json
{
  "code": 200,
  "data": {
    "state": "success",
    "resultJson": "{\"resultUrls\":[\"https://tempfile.aiquickdraw.com/workers/nano/image_xxx.png\"]}",
    "creditsConsumed": 4.0,
    "costTime": 15
  }
}
```

**Параметры recordInfo:**
- `taskId` (string, query param) — ID задачи из createTask

**Поля результата:**
- `resultJson.resultUrls[0]` — URL скачанного изображения
- `state` — "waiting" → "success" или "FAILED"
- `creditsConsumed` — сколько credits потрачено
- `costTime` — секунд на генерацию

### ⚠️ КРИТИЧЕСКАЯ ОШИБКА: какие эндпоинты НЕ РАБОТАЮТ для изображений

| Эндпоинт | Ошибка | Последствия |
|---|---|---|
| ❌ `POST /api/v1/generate` | музыкальный (Suno AI) | Потрачено 84 cred на треки |
| ❌ `POST /api/v1/jobs/createTask` | callback не приходит | Потрачено 52 cred без результата |
| ❌ `POST /api/v1/playground/createTask` БЕЗ `model` | 500 Server exception | Неправильный формат |

**Правильный формат:** С `model` и `input` внутри, как в TypeScript коде. Без callbackUrl — результат забирается через polling (до 60 сек). **Интегрировано в image-gen.py** — при `--source kie` или если бесплатные источники не справились.

### ⚠️ CDN скачивание: curl, не urllib

CDN `tempfile.aiquickdraw.com` блокирует Python urllib (HTTP 403). Скачивание только через curl с заголовками:

```bash
curl -sL -o output.png \
  -H "User-Agent: Mozilla/5.0" \
  -H "Referer: https://api.kie.ai/" \
  --max-time 30 \
  "https://tempfile.aiquickdraw.com/workers/nano/image_xxx.png"
```

В `image-gen.py` generate_kie() использует subprocess.run + curl — НЕ urllib для скачивания.

### 💰 Cost discipline: сначала подтверди эндпоинт, потом трать credits

Правило: перед любым платным запросом — curl на бесплатный эндпоинт или `code:200` check. Не гадать.

**Потрачено на ошибки:** 144 credits (84 музыка + 52 мёртвый callback) — 3 месяца бюджета Magilan.

### 📋 Процесс генерации (проверено 25.06.2026, встроено в image-gen.py)

```python
import json, urllib.request, time

# 1. Создать задачу
payload = {"model": "google/nano-banana", "input": {"prompt": "..."}}
req = urllib.request.Request('https://api.kie.ai/api/v1/playground/createTask',
    data=json.dumps(payload).encode(), method='POST')
req.add_header('Authorization', f'Bearer {API_KEY}')
req.add_header('Content-Type', 'application/json')

with urllib.request.urlopen(req, timeout=30) as resp:
    result = json.loads(resp.read())
    task_id = result['data']['taskId']

# 2. Polling статуса
for _ in range(20):
    time.sleep(3)
    req = urllib.request.Request(
        f'https://api.kie.ai/api/v1/playground/recordInfo?taskId={task_id}',
        method='GET')
    req.add_header('Authorization', f'Bearer {API_KEY}')
    
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        state = data['data'].get('state', '')
        
        if state == 'success':
            result_json = json.loads(data['data']['resultJson'])
            image_url = result_json['resultUrls'][0]
            # Скачать image_url
            break
        elif state == 'FAILED':
            break
```

### 💰 Цены (из README MCP сервера + проверка)

| Модель | Credits | USD |
|---|---|---|
| google/nano-banana (1K) | **4** | $0.02 |
| gpt-image-2 (1K) | 6 | $0.03 |
| gpt-image-2 (2K) | 10 | $0.05 |
| gpt-image-2 (4K) | 16 | $0.08 |
| Flux-2 Flex (1K) | 14 | $0.07 |
| Flux-2 Flex (2K) | 24 | $0.12 |

1 credit = $0.005.

### 🔑 Аккаунты (25.06.2026)

| Аккаунт | Баланс | playground API |
|---|---|---|
| Андрей (standard) | **0.5 cred** ($0.003) | НЕТ credits |
| Magilan SS (standard) | **28 cred** ($0.14) | ✅ РАБОТАЕТ |

**Важно:** extended ключ Андрея мёртв (401). Для изображений используй Magilan.

### 🎵 Music Generation (если вдруг понадобится)

```json
POST /api/v1/generate
{"model":"V4_5","prompt":"описание трека","callBackUrl":"...","customMode":1,"instrumental":1}
```
- Через webhook.site (HTTPS), не наш сервер
- Модели: V3_5-V5_5, все внутри — chirp-auk (Suno AI)

### 🔬 Методология: как исследовать незнакомое API

🚨 **Пользователь явно потребовал этот порядок** — нарушение = потеря доверия:

```
ШАГ 1: GitHub → ищи SDK, клиенты, MCP серверы, примеры кода
ШАГ 2: Документация → читай официальные docs
ШАГ 3: Web search → найди статьи, туториалы, чужой опыт
ШАГ 4: Тест сверхмалыми средствами → curl/1 cred, не больше
ШАГ 5: Только теперь → интеграция и генерация
```

**Запрещено:** тыкаться в API вслепую, тратить credits на догадки, пропускать шаги 1-3.

**Цена нарушения:** 144 credits потрачено на неправильные эндпоинты (84 на музыку + 52 на мёртвый callback) — потому что не изучил сначала.

### 🚨 Callback-сервер (не используется, legacy)

Callback-сервер на порту 8090/8093 создавался для `jobs/createTask`, который не работает. **Для изображений используется polling через playground/recordInfo, не callback.** Сервер можно не запускать — достаточно прямых API вызовов.

### Файлы

- `tools/kie-callback-server.py` — callback сервер (legacy, для jobs/createTask)
- `references/kie-github-mcp-server.md` — анализ MCP сервера с GitHub (референс)

## HuggingFace Flux (бесплатно, с токеном)

- Токен: `state/hf_token.json`
- Модели: `black-forest-labs/FLUX.1-dev`, `stabilityai/stable-diffusion-xl-base-1.0`
- 30k запросов/день бесплатно через Inference API
- **Token only**: для использования HF достаточно передать `hf_...` токен в `image-gen.py`
- **Registration blocked**: агент НЕ МОЖЕТ зарегистрироваться на HF (CloudFront WAF блокирует серверный IP)
  - Единственный путь: пользователь регистрируется вручную и создаёт токен, или ПК-агент через домашний IP
- Для подключения: huggingface.co/join

## Проверка качества (vision)

После генерации — обязательно проверить через vision_analyze:
- Открыть файл
- Сравнить с промптом
- Если не совпадает — перегенерировать

## 🚨 КРИТИЧЕСКОЕ: AI НЕ РИСУЕТ ТЕКСТ (ограничение)

**AI-генераторы (Pollinations, Kie.ai, Flux, SDXL) НЕ МОГУТ корректно отобразить текст на изображении.**

При попытке сгенерировать инфографику со схемой, подписями агентов, названиями — весь текст выходит нечитаемым:
- Буквы размыты, искажены, перемешаны
- Структура (уровни, блоки) — абстрактная имитация, а не точная схема
- Стрелки отсутствуют или не указывают направление

**Последствия:** AI-инфографика выглядит красиво с расстояния, но бесполезна для понимания — текста нет, связи неясны, схема не работает как источник информации.

### Что делать вместо этого

| Нужно | Решение |
|---|---|
| Фото продукта / Hero | AI-генерация (Pollinations → Kie) ✅ |
| Иллюстрация к статье | AI-генерация ✅ |
| Иконка | **icon-sourcing.py** (Lucide/Tabler SVG) ✅ |
| **Русский текст на фото** | **image-overlay.py --text / --badge / --card** ✅ |
| **Баннер с градиентом и кнопкой** | **image-overlay.py --banner** (SVG→PNG) ✅ |
| **Инфографика со схемой и текстом** | **SVG вручную → cairosvg → PNG** ✅ |
| **Плакат / презентация / архитектура** | **SVG вручную → cairosvg → PNG** ✅ |

### После генерации: наложение текста и графики

AI-генератор создал картинку, но на ней нет текста? Используй `image-overlay.py`:

```bash
# Добавить русский текст внизу
python3 /opt/data/tools/image-overlay.py --input photo.jpg \
  --text "Бизнес-Машина" --position bottom

# Добавить бейдж акции
python3 /opt/data/tools/image-overlay.py --input photo.jpg \
  --badge "СКИДКА 30%" --text "Лестницы под заказ"

# Информационная карточка с заголовком
python3 /opt/data/tools/image-overlay.py --input photo.jpg \
  --title "Заголовок" --desc "Описание" --card

# Водяной знак
python3 /opt/data/tools/image-overlay.py --input photo.jpg \
  --text "БИЗНЕС-МАШИНА" --watermark

# SVG-баннер с градиентом
python3 /opt/data/tools/image-overlay.py --input photo.jpg \
  --text "Бизнес-Машина" --desc "AI-агенты" --banner
```

Три движка: ffmpeg drawtext (быстрый), Pillow (карточки/фигуры), cairosvg (баннеры).

## Инфографика и схемы с текстом (SVG → PNG)

Когда нужна схема с подписями, названиями агентов, стрелками, уровнями — используй SVG.

### Процесс

```bash
# 1. Создать SVG-файл вручную
#    - Использовать <text> для русского текста
#    - <rect> для блоков
#    - <line> со стрелками для связей
#    - <linearGradient> для цветовой кодировки уровней
#    - Проверить XML: экранировать & как &amp; в тексте

# 2. Конвертировать в PNG через cairosvg
pip install cairosvg 2>/dev/null || uv pip install cairosvg
python3 -c "
import cairosvg
cairosvg.svg2png(
    url='/opt/data/images/schema.svg',
    write_to='/opt/data/images/schema.png',
    output_width=2400,
    output_height=3360
)
"

# 3. Отправить пользователю через MEDIA:
#    MEDIA:/opt/data/images/schema.png
```

### Структура SVG-инфографики

| Элемент | Тег | Назначение |
|---|---|---|
| Фон | `<rect>` + gradient | Светлый/тёмный фон |
| Заголовки | `<text font-weight="bold" font-size="36">` | Названия уровней |
| Блоки агентов | `<rect rx="10">` + тень | Карточки агентов |
| Текст | `<text>` | Имена, описания |
| Иконки | emoji в `<text font-size="30">` | Визуальные метки |
| Стрелки | `<line marker-end="url(#arrow)">` | Связи между блоками |
| Легенда | Отдельный блок в углу | Цветовые обозначения |
| Подвал | `<rect>` + `<text>` | Версия, подпись |

### Правила SVG-инфографики

1. **XML-экранирование:** любой `&` в тексте → `&amp;` (иначе SVG не откроется)
2. **Размер:** viewBox под контент, output_width=2400 для чёткости
3. **Цветовая кодировка:** каждый уровень своим цветом (синий, оранжевый, зелёный)
4. **Тень:** `<filter id="shadow">` для блоков — придаёт глубину
5. **Шрифты:** используй system fonts (Arial/Helvetica/sans-serif) — не требуют загрузки
6. **Контраст:** текст на градиенте — белый; текст на белом фоне — тёмный (#4A5568)

### Файлы

- templates/svg-infographic-template.svg — шаблон SVG-инфографики
- profiles/image-artist/SOUL.md
- tools/image-gen.py
- tools/agent-vectors.json
- tools/pipeline-builder.py (этап "Изображения")
- tools/vector-vote.py (image-artist зарегистрирован)
- images/ — сгенерированные изображения
- image-styles/ — библиотека стилей
- state/kie_accounts.json
- state/hf_token.json
- **references/kie-pricing-models.md** (полный прайсинг image-моделей, методика исследования API)

## История
- **26.06.2026 (v2.2):** Added critical rule: real stock photos for product/people, AI only for background/decorative. Updated priority chain (real photos first tier, AI second tier). Added Wikimedia rate limit pitfall and Unsplash 29B error handling.
- **26.06.2026 (v2.1):** Added image-overlay.py as the solution for Russian text on AI-generated images. Updated "Что делать вместо этого" table with icon-sourcing and overlay. Added related skill reference to icon-sourcing.
- **26.06.2026 (v2.0 — PROMPT FRAMEWORK + STABLE PIPELINE):** Полное обновление Image Artist:
  - 8-элементный фреймворк промптов (Subject/Medium/Style/Environment/Lighting/Color/Composition/Mood)
  - Модель-специфичные правила: Nano Banana (sentences 200-400), Pollinations (keywords 100-200), Flux (sentences 200-500)
  - Антипаттерны: русский язык, NOT, keyword stuffing, текст в картинке
  - Продвинутые техники: Gradient, Action, Atmosphere-first, Detail Zoning, Style Fusion
  - SOUL.md Image Artist полностью переписан (8-шаговый процесс, чеклист, запреты)
  - `image-gen.py`: generate_kie теперь работает через playground API + polling (не заглушка)
  - Skill image-generation обновлён с новыми знаниями
  - Добавлено 🚨 правило «Сначала изучи, потом подключай» (урок после 144 потраченных впустую credits)
  - Добавлен CDN download pitfall (tempfile.aiquickdraw.com блокирует urllib → curl с headers)
  - Добавлен раздел Cost discipline
- **25.06.2026 (v1.3):** Выяснил, что Kie.ai — не image-генератор. V-модели (V3_5-V5_5) генерируют музыку через Suno AI (chirp-auk). Image-модели из marketplace (google/nano-banana, gpt-image-2) возвращают "model error" на всех ключах. Extended ключ Андрея мёртв (401). Потрачено 84 credits на музыку вместо картинок.
- **25.06.2026 (v1.2):** Кардинальное обновление Kie.ai раздела: платформа оказалась музыкальной (Suno AI, chirp-auk), а не image-генератором. Все V-модели генерируют треки. Image-модели недоступны на всех ключах. Extended ключ мёртв (401). Добавлены: методология исследования недокументированного API (webhook.site, параметры int/string, баланс до/после), критическое ограничение AI на текст в изображениях, процесс SVG→PNG для инфографики.
- **25.06.2026 (v1.1):** Исправлены модели Kie.ai API (реальные имена: V3_5-V5_5, не marketplace). Добавлены обязательные параметры customMode/instrumental (int 1). Добавлен webhook.site callback workaround.
- **25.06.2026:** Image Artist SOUL.md + image-gen.py + 6 стилей + pipeline integration. Agent vectors registered. Kie.ai 2 accounts (~172.5 credits). Pollinations working (HTTP 200). HF Flux ready (needs token).

## Related / sibling skills (overlap — curator may consolidate)

This skill focuses on AI-powered image generation (Pollinations, HuggingFace Flux, Kie.ai) and the Image Artist agent. Several sibling skills cover complementary territory:

| Skill | What it covers | Overlap |
|---|---|---|
| `image-sourcing` (software-development) | Wikimedia Commons, Picsum, Placeholder; WebP compression via ffmpeg; crop-to-icon; SCP deployment to host Caddy | **Wikimedia sourcing merged** — image-gen.py now wraps Wikimedia too. Compression and deployment knowledge lives here. |
| `image-processing` (software-development) | PNG real-transparency check (Color Type 6), pngimg.com sourcing, Hero peeking technique, cwebp optimization, line-number sanitization | **PNG-specific workflow** not covered by image-gen.py. Consult for: verifying alpha channels, Hero berry-overlay CSS, batch WebP conversion on host. |
| `icon-sourcing` (software-development) | **NEW** — SVG icons from Lucide, Tabler, Heroicons, Feather, Phosphor. Tool: icon-sourcing.py | **Replaces AI-generated icon prompts** — use SVG libraries instead of AI pixel gen for icons. See section "Что делать вместо этого". |
| `image-processing-setup-and-fallback` (software-development) | Vision provider config, vision failure fallbacks | **Orthogonal** — vision is consumed by Image Artist for QA, not image generation itself. |
