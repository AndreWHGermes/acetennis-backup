# Prompt Engineering для изображений v2.0

Фреймворк написания промптов для Image Artist. Основан на PromptingGuide.ai, практике работы с Gemini 2.5 Flash (Nano Banana), Flux, SDXL и Pollinations.

---

## 📐 PROMPT FRAMEWORK — 8 ЭЛЕМЕНТОВ

Универсальная структура из 8 элементов. Работает для любой модели.

```
1. SUBJECT (объект)     — что именно в центре кадра
2. MEDIUM (носитель)    — photo / illustration / 3D render / painting
3. STYLE (стиль)        — photorealistic / cinematic / minimal / premium
4. ENVIRONMENT (среда)  — где находится: интерьер, студия, природа
5. LIGHTING (свет)      — golden hour / soft natural / dramatic studio
6. COLOR (цвета)        — warm tones / cool palette / vibrant / muted
7. COMPOSITION (ракурс) — wide angle / close-up / low angle / eye-level
8. MOOD (настроение)    — serene / dramatic / cozy / luxurious / energetic
```

### Шаблон сборки

```
[SUBJECT], [MEDIUM], [STYLE].
Set in [ENVIRONMENT]. [LIGHTING] lighting.
[COLOR] color palette. [COMPOSITION] composition.
Mood: [MOOD]. Ultra detailed, sharp focus, 8K.
```

### Примеры

**Hero для сайта лестниц:**
> A modern floating wooden staircase with glass railings in a luxury villa interior, architectural photography.
> Soft natural lighting streaming through large windows, warm beige and wood color palette.
> Wide angle composition from below, emphasizing the elegant spiral shape.
> Mood: luxurious, serene. Ultra detailed, sharp focus, 8K.

**Продукт для клубничного сайта:**
> A mound of fresh ripe strawberries, macro food photography, photorealistic.
> Set on a rustic wooden table in soft morning sunlight.
> Vibrant red and green color palette, selective focus on the foreground berries with subtle bokeh background.
> Close-up composition from slightly above, shallow depth of field.
> Mood: fresh, appetizing, natural. Ultra detailed, sharp focus, 8K.

**Иконка UI:**
> A simple flat vector icon of a house, minimal design, transparent background, clean lines, white on solid color, 512x512, SVG style.

---

## 🧠 МОДЕЛЬ-СПЕЦИФИЧНЫЕ ПРАВИЛА

### Kie.ai Nano Banana (google/nano-banana) — 4 cred
- **Язык:** естественный английский, полные предложения
- **Длина:** 200-400 символов оптимально
- **Что хорошо:** фотореализм, сцены с объектами, еда, архитектура, товары
- **Что плохо:** текст (любой), абстрактные концепции
- **Стиль:** «расскажи фотографу что снимать»

### Pollinations.ai — бесплатно
- **Язык:** keywords, короткие фразы
- **Длина:** 100-200 символов
- **Что хорошо:** быстрые прототипы, иконки, абстракции
- **Что плохо:** сложные сцены, точное соответствие
- **Стиль:** keyword1, keyword2, keyword3, quality
- **Дополнительно:** `&model=flux` в URL для Flux

### HuggingFace Flux (FLUX.1-dev) — бесплатно (с токеном)
- **Язык:** естественные полные предложения (T5 encoder)
- **Длина:** 200-500 символов
- **Что хорошо:** высокая детализация, сложные сцены
- **Что плохо:** keyword-stuffing, short keyword lists

---

## 🎯 ПРОДВИНУТЫЕ ТЕХНИКИ

### Gradient Prompting — плавный переход стилей
```
A [subject] transitioning from [style A] to [style B],
blending elements of both seamlessly.
```
*Пример: A modern kitchen transitioning from minimalist Scandinavian to warm rustic, blending clean white surfaces with natural wood textures.*

### Action Prompting — движение и динамика
```
[Subject] [action verb]ing through [environment],
motion blur on [moving parts], [style], [lighting].
```
*Пример: A chef tossing fresh strawberries in a bright professional kitchen, motion blur on the flying berries, dynamic action shot, soft natural lighting.*

### Atmosphere-first — среда важнее объекта
```
[Atmosphere/mood], [lighting], [colors].
A [subject] in this environment, [composition].
```
*Пример: Warm and inviting, soft candlelight, amber and deep brown tones. A luxury wooden staircase in this setting, wide angle.*

### Detail Zoning — фокус и размытие
```
Sharp focus on [foreground element]. Soft blur on [background].
```
*Пример: Sharp focus on the intricate wooden railing carving. Soft blur on the living room in the background.*

### Style Fusion — смешение стилей
```
[Subject] in the style of [style A] with elements of [style B].
```
*Пример: A modern staircase in the style of minimalist Scandinavian design with elements of Japanese wabi-sabi aesthetics.*

---

## 📋 ЧЕКЛИСТ ХОРОШЕГО ПРОМПТА

Перед отправкой промпта в API — проверить:

- [ ] Есть **объект** (Subject)? (не «сделай красиво», а «деревянная лестница»)
- [ ] Есть **среда** (Environment)? (интерьер, улица, студия)
- [ ] Есть **освещение** (Lighting)? (естественный, студийный, контровой)
- [ ] Есть **стиль** (Style)? (photorealistic, minimal, premium)
- [ ] Есть **цвет** (Color)? (тёплый, холодный, монохромный)
- [ ] Есть **ракурс** (Composition)? (снизу, сверху, крупный план)
- [ ] Нет текста, который AI должен написать?
- [ ] На английском?
- [ ] Не превышает 1000 символов (для Nano Banana)?

---

## ❌ АНТИПАТТЕРНЫ

| Ошибка | Пример | Почему плохо |
|--------|--------|-------------|
| Слишком коротко | «стол» | Модель додумает лишнее |
| Только объект | «красная машина» | Без среды — непонятный фон |
| Русский язык | «деревянная лестница» | Модели обучались на английском |
| Требование текста | «напиши Business Machine» | AI пишет нечитаемый текст |
| Слишком длинно | >1000 символов для Nano Banana | Обрезается моделью |
| Keyword stuffing | «photo, 8k, beautiful, awesome, nice, cool, great, perfect» | Ничего не значит, шум |
| Отрицание через NOT | «NOT ugly, NOT low quality» | Модели плохо понимают NOT |

---

## 🔄 ПРОЦЕСС ИТЕРАЦИИ

1. Написать промпт по 8-элементному фреймворку
2. Выбрать модель под задачу
3. Сгенерировать
4. Проверить через vision_analyze:
   - **5/5** — идеально, в дело
   - **3-4/5** — приемлемо, можно улучшить
   - **1-2/5** — переписать промпт
5. Если плохо — уточнить какой элемент не совпал и поправить
6. После 3 неудач — сменить подход/источник

---

## 📚 Источники знаний

- **PromptingGuide.ai** — общий фреймворк промптинга
- **GitHub: andrewlwn77/kie-ai-mcp-server** — практический API Kie для изображений
- **GitHub: malteos/awesome-prompt-optimization** — curated collection ресурсов
- **ComfyUI docs** — практика Flux, SDXL, Nano Banana
- **Nano Banana (Gemini 2.5 Flash)** — нативное понимание естественного языка
