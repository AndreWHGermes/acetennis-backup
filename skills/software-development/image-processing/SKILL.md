---
name: image-processing
description: | 
  Полный цикл работы с изображениями для сайтов: поиск PNG с прозрачным фоном, 
  скачивание на сервер, конвертация в WebP, оптимизация, вставка в HTML.
  Обязательный шаг перед финальной выдачей сайта.
tags: [images, webp, optimization, png, cwebp, deployment]
---

# Image Processing Skill

## 🚨 ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА

### 1. Только локальные файлы, никаких CDN
**Никогда не используй прямые ссылки на сторонние CDN (w7.pngwing.com, unsplash.com, freepik.com и т.д.) в финальном HTML.**
Все изображения → скачать на сервер → конвертировать в WebP → ссылаться локально.

### 2. Проверять реальную прозрачность PNG
Не все «PNG с прозрачностью» имеют настоящий альфа-канал. Некоторые (особенно с pngwing.com) — Color type 2 (RGB, без прозрачности) или 3 (Indexed без tRNS). Они выглядят как белый фон или «шашечки» в браузере.

**Проверка подлинности прозрачности:**
```bash
curl -sL <PNG_URL> | python3 -c "
import sys; d=sys.stdin.buffer.read()
ct=d[25] if len(d)>25 else -1
has_trns=b'tRNS' in d
ok = ct==6 or (ct==3 and has_trns) or ct==4
print(f'Color type={ct}, tRNS={has_trns}, alpha={ok}')
if not ok: print('FAKE transparency — skip!')
"
```
Сохранять ТОЛЬКО если `alpha=True` (Color type 6=RGBA, 4=grayscale+alpha, 3 indexed с tRNS).

### 3. Убирать drop-shadow с прозрачных PNG
`filter: drop-shadow(...)` на PNG с прозрачным фоном выглядит как тень вокруг всего объекта, включая альфа-канал. Если тень не нужна — убрать.

**Причина:** Фёдор (разработчик) указал что CDN-ссылки — плохая практика. Шашечки на фоне — результат использования PNG без реального альфа-канала.

---

## 🚨 КРИТИЧЕСКОЕ: Реальные ФОТОГРАФИИ, не клипарт!

**Пользователь требует НАТУРАЛЬНЫЕ ФОТОГРАФИИ продукта, не рисованные PNG-клипарты.**

Разница:
| Тип | Пример | Когда нужно |
|-----|--------|-------------|
| **Реальное фото** | Unsplash-фото клубники, еды, продуктов | 🏆 Всегда — пользователь хочет «сочную, аппетитную» картинку |
| **PNG клипарт/иллюстрация** | pngimg.com, pngwing.com — рисованные ягоды | ❌ Только если пользователь явно запросил «векторный стиль» |

**Проверка: является ли PNG реальным фото?**
```bash
# Если файл с pngimg.com/pngwing.com — скорее всего клипарт/иллюстрация
# Unsplash, Pexels, Pixabay — реальные фотографии
# 
# Если у картинки неестественно яркие цвета, идеальные формы,
# равномерное освещение — это клипарт/рендер, не фото
```

## Шаг 1: Поиск изображений

### Для реальных фотографий (приоритет):
- `unsplash.com` — лучшие бесплатные фото, всегда реальные снимки
- `pexels.com` — реальные фото
- `pixabay.com` — реальные фото

### Для PNG с прозрачным фоном (только если нужна прозрачность):
- `pngimg.com` — НАДЁЖНЫЙ источник RGBA PNG (Color type 6). Проверен: все PNG из категории strawberry имеют настоящий альфа-канал.
- `pngwing.com` — ❌ НЕНАДЁЖНЫЙ. Часто Color type 2 (RGB без прозрачности) или 3 (Indexed без tRNS). Фон белый, не прозрачный.
- `cleanpng.com` — тоже через JS, сложно извлечь прямые ссылки
- `pngegg.com` — редиректит на CleanPNG

### Процесс поиска:
```bash
# 1. Открыть сайт через browser_navigate
# 2. Найти подходящие изображения
# 3. Получить прямую ссылку
# 4. Проверить Content-Type
curl -sI <URL> | grep Content-Type  # → должен быть image/png или image/jpeg

# 5. Проверить что PNG имеет РЕАЛЬНУЮ прозрачность (см. правило 2 выше)
```

---

## Шаг 2: Скачивание на сервер

```bash
# SSH на хост
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1

# Создать папку images в проекте
mkdir -p /var/www/<project>/images

# Скачать PNG
curl -sL '<PNG_URL>' -o /var/www/<project>/images/<name>.png

# Проверить
ls -lh /var/www/<project>/images/
```

---

## Шаг 3: Конвертация в WebP

```bash
# Убедиться что cwebp установлен
ssh root@172.17.0.1 "which cwebp || apt-get install -y webp"

# Конвертация (качество 85 — оптимум)
ssh root@172.17.0.1 "
cd /var/www/<project>/images
cwebp -q 85 basket.png -o basket.webp
cwebp -q 85 large.png -o large.webp
cwebp -q 85 bush.png -o bush.webp
"

# Проверить сжатие
ssh root@172.17.0.1 "
cd /var/www/<project>/images
for f in *.webp; do
  png=\${f%.webp}.png
  orig=\$(stat -c%s \"\$png\" 2>/dev/null)
  webp=\$(stat -c%s \"\$f\" 2>/dev/null)
  pct=\$(( 100 - (webp * 100 / orig) ))
  echo \"\$f: \$((orig/1024))KB → \$((webp/1024))KB (-\${pct}%)\"
done
"

# Права доступа
ssh root@172.17.0.1 "chmod 644 /var/www/<project>/images/* && chown caddy:caddy /var/www/<project>/images/*"
```

### Параметры cwebp:\n| Параметр | Значение | Когда |\n|----------|----------|-------|\n| `-q 85` | Качество 85% | Стандартный — баланс качества/размера |\n| `-q 75` | Качество 75% | Если размер критичен |\n| `-q 95` | Качество 95% | Для Hero-изображений |\n| `-alpha_q 85` | Качество альфа-канала 85% | **Обязательно для PNG с прозрачностью!** Без него альфа может артефачить |\n| `-resize 920 0` | Ширина 920px | Уменьшить до нужного размера |\n\n**Формула для PNG с прозрачностью:** `cwebp -q 85 -alpha_q 85 input.png -o output.webp`

---

## Шаг 4: Обновление HTML

Заменить CDN-ссылки на локальные:

```python
# В HTML файле:
# Было: src="https://w7.pngwing.com/pngs/.../file.png"
# Стало: src="/images/file.webp"
```

**Важно:** пути должны быть относительными от корня сайта (`/images/...`), 
не абсолютными на диске. Caddy отдаёт их из `/var/www/<project>/images/`.

---

## Шаг 5: Проверка

```bash
# Проверить из внешнего браузера
browser_navigate("http://<url>/images/basket.webp")

# Проверить что в HTML нет внешних ссылок на изображения
grep -c 'unsplash\|pngwing\|freepik\|pixabay' /opt/data/<project>/index.html
# → должен вернуть 0

# Проверить консоль на 404
browser_console()
```

---

## 🚨 КРИТИЧЕСКОЕ: Проверка реальной прозрачности PNG

**Многие PNG с «прозрачным фоном» на самом деле НЕ имеют альфа-канала.**

PNGWing, PNGEgg и многие сайты выдают PNG с Color Type 2 (RGB) или 3 (Indexed без tRNS) — это значит, что у картинки **нет настоящей прозрачности**, а фон просто белый.

### Как проверить реальную прозрачность:

```bash
curl -s <URL> | python3 -c "
import sys
data=sys.stdin.buffer.read()
ct=data[25]  # Color type
trns=b'tRNS' in data
has_alpha = ct==6 or (ct==3 and trns) or ct==4
print(f'Color type: {ct}, Has real alpha: {has_alpha}')
if ct==6: print('✓ RGBA — real transparency')
elif ct==4: print('✓ Grayscale+Alpha — real transparency')
elif ct==3 and trns: print('✓ Indexed with tRNS — real transparency')
else: print('✗ NO real transparency — DO NOT USE')
"
```

| Color Type | Alpha | Годится? |
|---|---|---|
| 6 (RGBA) | ✅ Есть | ✅ Да |
| 4 (Grayscale+Alpha) | ✅ Есть | ✅ Да |
| 3 (Indexed) + tRNS | ✅ Прозрачность через палитру | ✅ Да |
| 2 (RGB) | ❌ Нет | ❌ НЕТ |
| 3 (Indexed) без tRNS | ❌ Нет | ❌ НЕТ |
| 0 (Grayscale) | ❌ Нет | ❌ НЕТ |

### Надёжные источники PNG с реальной прозрачностью:

| Источник | Качество | Примечание |
|---|---|---|
| **pngimg.com** | ✅ Все RGBA (Color Type 6) | URL: `https://pngimg.com/uploads/strawberry/strawberry_PNG2623.png` |
| Pixabay (PNG) | ⚠️ Нужно проверять | Часто блокирует ботов |
| Unsplash (JPEG) | ✅ Реальные фото | Нет прозрачности, но фото высокого качества |

### Для Hero-блока (предпочтительно):

Для главного экрана используй реальные фото (Unsplash), а не PNG:
- Фон: фото грядки/поля клубники
- Передний план: крупные сочные клубники (горка/куча)
- Никаких клипартов и иллюстраций — только реальные фотографии

Хорошие проверенные Unsplash фото для клубничного сайта:
- Грядка: `https://images.unsplash.com/photo-1565958000543-9dec3484c2f5?w=1920&q=85`
- Горка клубники: `https://images.unsplash.com/photo-1574856344991-aaa31b6f4ce3?w=900&q=85`
- Крупная клубника: `https://images.unsplash.com/photo-1601004890684-d8cbf643f5f2?w=800&q=85`
- Клубника на кусте: `https://images.unsplash.com/photo-1518635017498-87f514b751ba?w=800&q=85`

## 🚨 КРИТИЧЕСКОЕ: Баг с номерами строк при read_file + write_file

**НИКОГДА не используй read_file() + write_file() в execute_code для HTML-файлов.**

`read_file()` возвращает содержимое с нумерацией строк (`N|content`), и если это записать через `write_file()`, номера строк станут частью файла. При повторении номера утраиваются.

### Как правильно редактировать HTML:

```bash
# 1. Читать и писать напрямую через SSH
ssh user@host "cd /var/www/project && python3 << 'PYEOF'
import re
with open('index.html') as f:
    html = f.read()
# делаем изменения
html = html.replace('old', 'new')
with open('index.html', 'w') as f:
    f.write(html)
PYEOF"

# 2. Если номера строк уже попали в файл — чистить циклом:
python3 << 'PYEOF'
import re
with open('index.html') as f:
    content = f.read()
lines = content.split('\n')
fixed = []
for l in lines:
    while re.match(r'^\d+\|', l):
        l = re.sub(r'^\d+\|', '', l, count=1)
    fixed.append(l)
with open('index.html', 'w') as f:
    f.write('\n'.join(fixed))
PYEOF
```

### Проверка после деплоя (обязательно):

```bash
# 1. Проверить серверный файл
ssh host "grep -c '^[0-9]|[0-9]|' index.html" || echo "CLEAN"

# 2. browser_navigate снаружи — убедиться что страница отображается
browser_navigate("http://url")
browser_console()  # проверить нет ли ошибок
```

## 🛠 Как делать Hero с фоновой фотографией

### Базовый Hero (фон + текст)

```css
.hero{position:relative;min-height:100vh;overflow:hidden}
.hero-bg{position:absolute;top:0;left:0;right:0;bottom:0;z-index:0}
.hero-bg__img{width:100%;height:100%;object-fit:cover;border-radius:0}
.hero-bg__overlay{position:absolute;top:0;left:0;right:0;bottom:0;
  background:linear-gradient(135deg,rgba(0,0,0,0.55) 0%,rgba(0,0,0,0.35) 50%,rgba(0,0,0,0.1) 100%)}
```

### 🚀 Техника «Выглядывает снизу» (Peeking from bottom)

Когда нужно, чтобы продукт (клубника/еда/товар) «вырастал» из нижней части экрана, используя PNG с прозрачностью.

**HTML:**
```html
<section class="hero" id="hero">
  <!-- Background: real photo (field/context) -->
  <div class="hero-bg">
    <img src="/images/field.webp" alt="Фон" class="hero-bg__img">
    <div class="hero-bg__overlay"></div>
  </div>
  <!-- Products peeking from bottom — absolute layer -->
  <div class="hero__berries">
    <img src="/images/big.webp" alt="" class="hero__berry hero__berry--main">
    <img src="/images/three.webp" alt="" class="hero__berry hero__berry--side">
    <img src="/images/ripe.webp" alt="" class="hero__berry hero__berry--third">
  </div>
  <div class="container hero__inner">
    <div class="hero__content">
      <h1>Заголовок</h1>
      <p>Текст</p>
      <a href="#" class="btn">CTA</a>
    </div>
  </div>
</section>
```

**CSS:**
```css
.hero{position:relative;min-height:100vh;display:flex;align-items:flex-end;overflow:hidden}
.hero-bg{position:absolute;inset:0;z-index:0}
.hero-bg__img{width:100%;height:100%;object-fit:cover;border-radius:0}
.hero-bg__overlay{position:absolute;inset:0;
  background:linear-gradient(180deg,rgba(255,245,240,0.92) 0%,rgba(255,245,240,0.5) 55%,rgba(255,245,240,0.05) 100%);
  border-radius:0}
/* Berries layer — absolute, peeks below */
.hero__berries{position:absolute;bottom:-20px;left:0;right:0;z-index:1;
  display:flex;justify-content:center;align-items:flex-end;pointer-events:none}
@media(min-width:768px){.hero__berries{bottom:-30px}}
.hero__berry{display:block;border-radius:0;height:auto;
  filter:drop-shadow(0 12px 40px rgba(139,26,26,0.2))}
.hero__berry--main{width:clamp(160px,45vw,420px);margin-right:clamp(-20px,-5vw,-8px)}
.hero__berry--side{width:clamp(130px,32vw,320px);margin-left:clamp(-20px,-5vw,-8px);
  margin-bottom:clamp(-10px,-2vw,-5px)}
.hero__berry--third{width:clamp(100px,25vw,260px);display:none}
@media(min-width:768px){.hero__berry--third{display:block;
  margin-left:clamp(-15px,-3vw,-5px);margin-bottom:clamp(-5px,-1vw,-2px)}}
/* Content layer — z-index above berries */
.hero__inner{position:relative;z-index:2;display:flex;
  padding-bottom:clamp(200px,45vw,350px)}
@media(min-width:768px){.hero__inner{padding-bottom:clamp(100px,15vw,200px)}}
.hero__content{max-width:600px}
```

**Принцип работы:**
1. `hero` — `overflow:hidden` обрезает фон, но berries с `bottom:-20px` выходят за нижнюю границу
2. `hero__berries` — position:absolute, z-index:1 (над фоном z-index:0, под текстом z-index:2)
3. `hero__inner` — padding-bottom даёт пространство, чтобы berries были видны
4. Изображения с `drop-shadow` — тень тоже «выглядывает» снизу
5. `pointer-events:none` — клики проходят сквозь berries, текст кликабелен
6. На мобилке: текст сверху, berries снизу через absolute bottom
7. На десктопе: текст слева, berries справа/снизу

**Источник PNG с прозрачностью для продуктов:**
pngimg.com — URL pattern: `https://pngimg.com/uploads/<category>/<name>_PNG<ID>.png`
- Найти ID: открыть страницу https://pngimg.com/images/food/strawberry/ → в консоли найти ссылки вида `https://pngimg.com/uploads/strawberry/small/strawberry_PNG2636.png`
- Большой вариант (без /small/): `https://pngimg.com/uploads/strawberry/strawberry_PNG2636.png`
- Все PNG с pngimg.com имеют реальную прозрачность (Color Type 6 = RGBA)

**Конвертация в WebP с сохранением прозрачности:**
```bash
cwebp -q 85 -alpha_q 85 input.png -o output.webp
# -alpha_q 85 — качество альфа-канала (важно для прозрачности!)
```

**Проверенные ID клубники с pngimg.com:**
| Изображение | ID | Размер | Вес (PNG) | Вес (WebP q85) |
|---|---|---|---|---|
| Огромная клубника | PNG2636 | 1841x2320 | 4.1 MB | 277 KB |
| Три клубники (горсть) | PNG2625 | 3439x2296 | 2.0 MB | 373 KB |
| Спелые клубники | PNG2630 | 2689x1920 | 4.5 MB | 378 KB |

## Памятка по типовым изображениям

| Назначение | Тип картинки | Где искать | Формат |
|------------|-------------|------------|--------|
| Hero/Главная | Реальное фото продукта (крупно, сочно) | Unsplash, Pexels | JPEG/WebP (фон естественный) |
| Каталог/Продукт | Реальное фото продукта | Unsplash | JPEG/WebP |
| О нас/Ферма | Реальное фото с места | Unsplash | JPEG/WebP |
| Иконки/SVG | Lucide/Tabler SVG (не эмодзи!) | `icon-sourcing.py --search` | SVG (локально) |
| Декоративные элементы | SVG-иллюстрации | Встроить inline SVG | SVG |

### Важные правила:
1. **Hero-изображение** — не тяжелее 200KB после сжатия. Unsplash: `?w=1200&q=80`
2. **Карточки товаров** — объект должен быть виден, фон естественный. `object-fit: cover` для квадратных карточек, `object-fit: contain` для продуктовых.
3. **Никаких теней** (`drop-shadow`) на продуктах с прозрачным фоном — это создаёт неестественный ореол.
4. **Никаких иллюстраций/клипарта** для продуктов питания — только реальные фотографии.

---

## Типичные ошибки

1. ❌ **Использовать CDN-ссылку вместо локального файла** — внешний сервис может удалить картинку
2. ❌ **Не сжать PNG → потеря скорости** — 1.8MB PNG вместо 134KB WebP
3. ❌ **Неправильный путь** — `images/file.webp` без ведущего `/` не сработает
4. ❌ **Не выставить права** — chmod 644 + chown caddy:caddy
5. ❌ **Забыть удалить старые CDN-ссылки** — grep проверить

---

## 📝 Наложение текста и графики на изображения

AI-генераторы не умеют писать текст. Когда нужно добавить на картинку **русский текст, логотип, бейдж, графику** — используй `image-overlay.py`.

### Три движка

| Движок | Когда | Пример | 
|--------|-------|--------|
| **ffmpeg drawtext** | Простой текст на фото | `--text "Привет" --position bottom` |
| **Pillow (Python)** | Сложная графика, карточки, фигуры | `--card --title "Заголовок"` |
| **cairosvg (SVG)** | Баннеры с градиентом, кнопки | `--banner --gradient-from #3182CE` |

### Инструмент

`/opt/data/tools/image-overlay.py`

```bash
# Простой текст внизу (ffmpeg — быстрый)
python3 /opt/data/tools/image-overlay.py --input photo.jpg \\
  --text "Бизнес-Машина" --position bottom

# Водяной знак (полупрозрачный по центру)
python3 /opt/data/tools/image-overlay.py --input photo.jpg \\
  --text "БИЗНЕС-МАШИНА" --watermark

# Бейдж акции + текст
python3 /opt/data/tools/image-overlay.py --input photo.jpg \\
  --badge "СКИДКА 30%" --text "Лестницы под заказ"

# Информационная карточка (Pillow)
python3 /opt/data/tools/image-overlay.py --input photo.jpg \\
  --title "Бизнес-Машина" --desc "Платформа AI-агентов" \\
  --card --footer "© 2026"

# SVG-баннер с градиентом
python3 /opt/data/tools/image-overlay.py --input photo.jpg \\
  --text "Бизнес-Машина" --desc "AI-агенты для бизнеса" \\
  --badge "УЗНАТЬ" --banner

# Кастомный градиент
python3 /opt/data/tools/image-overlay.py --input photo.jpg \\
  --text "Акция" --banner \\
  --gradient-from "#EB4235" --gradient-to "#FC8181"
```

### Позиции текста

`top`, `bottom`, `center`, `top-left`, `top-right`, `bottom-left`, `bottom-right`

### Технические детали

- **Русский текст:** работает через все три движка (шрифты DejaVu/FreeSans/Liberation с кириллицей)
- **Прозрачность:** Pillow работает с RGBA, поддерживает альфа-канал
- **SVG:** cairosvg конвертирует SVG с русским текстом в PNG с высоким разрешением
- **Важно:** Pillow и cairosvg живут в uv venv (`/opt/hermes/.venv`). Из системного `python3` — добавлять venv в `sys.path` или запускать через `/opt/hermes/.venv/bin/python3`
- **Размер:** ffmpeg ~45KB, Pillow ~560KB (PNG), cairosvg ~280KB (PNG)
- **CDN скачивание изображений:** CDN `tempfile.aiquickdraw.com` (Kie.ai) блокирует Python urllib (HTTP 403). Использовать curl с `User-Agent: Mozilla/5.0` + `Referer: https://api.kie.ai/`. Обёртка встроена в `image-gen.py` generate_kie().

### Когда какой подход

| Нужно | Инструмент |
|-------|-----------|
| Подпись на фото (кратко) | `image-overlay.py` (ffmpeg) |
| Водяной знак | `image-overlay.py --watermark` |
| Карточка с иконками и текстом | `image-overlay.py --card` (Pillow) |
| Баннер с кнопкой и градиентом | `image-overlay.py --banner` (cairosvg) |
| Сложная графика (стрелки, схемы) | Pillow вручную (Python) |
| Иконки для UI | `icon-sourcing.py` (SVG) |

---

## 📜 История

- **26.06.2026:** Добавлен раздел «Наложение текста и графики на изображения» — `image-overlay.py` (три движка: ffmpeg drawtext, Pillow, cairosvg). Русский текст, бейджи, баннеры с градиентом.
- **25.06.2026:** Image processing skill создан. WebP, прозрачность PNG, Hero peeking technique.

## Связанные скиллы

| Skill | Что покрывает |
|---|---|
| `image-generation` | AI-генерация (Kie, Pollinations, Flux) |
| `icon-sourcing` | SVG-иконки (Lucide, Tabler) |
| `image-sourcing` | Реальные фото (Wikimedia, Unsplash) |
| `image-processing-setup-and-fallback` | Vision-proxy config, fallbacks |

