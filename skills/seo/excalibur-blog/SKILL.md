---
name: excalibur-blog
description: "Автономный контент-завод: создание SEO/GEO-статей от темы до публикации в WordPress"
version: 2.3.0
author: Hermes Agent
platforms: [linux]
metadata:
  hermes:
    tags: [seo, blog, content, wordpress, automation]
---

# EXCALIBUR Blog — контент-завод для Hermes

Полностью автономное создание SEO/GEO-оптимизированных статей: от выбора темы до публикации в WordPress.

## Архитектура

Контент-завод работает внутри Hermes как навык. Пайплайн из 6 шагов:

```
[Пользователь] → Hermes:
  ① Genre Research (если указан жанр — delegate_task: изучить структуру)
  ② Topic Research (delegate_task с доступом к web/search)
  ③ Writer (Hermes пишет сам на основе research-notes)
  ④ Visuals + Audio (Pollinations + Pillow + edge-tts SSML)
  ⑤ QA (проверка картинок vision_analyze + проверка аудиофайла)
  ⑥ Publish (XML-RPC → WordPress)
```

### Pre-publish checklist (ОБЯЗАТЕЛЬНО перед wp.newPost)

**НИКОГДА не публиковать «голый текст». Каждая статья ДОЛЖНА иметь:**

- [ ] **Шапка** — Pillow-баннер с русским текстом (1200×630), вставлен в `post_content` первым элементом. Шаблон: `references/image-generation-workflow.md` → Step 4
- [ ] **2-3 inline-картинки** — Pollinations, единый стиль, светлые, проверены через vision_analyze. Шаблон: `references/image-generation-workflow.md` → Steps 1-3
- [ ] **Аудио-плеер** — edge-tts SSML (Svetlana, −8%, паузы), MP3 загружен в WP медиатеку, плеер вставлен перед CTA. Шаблон: `references/audio-player-embed.md`
- [ ] **Таблицы с инлайн-стилями** — если есть `<table>`, проверить border-collapse и фон заголовков
- [ ] **Адаптивные HTML-блоки** — сравнения, бары, карточки — не картинки, а HTML/CSS
- [ ] **FAQ** — 5-7 вопросов в конце
- [ ] **CTA** — блок «Что делать дальше» с 2-3 конкретными шагами
- [ ] **noindex проверен** — `curl -s URL | grep noindex` должен быть пуст
- [ ] **Номер статьи** — плашка `📝 Статья №N` в начале контента

**Порядок публикации (жёсткий):**
1. Сгенерировать 4 картинки → проверить vision_analyze → создать шапку Pillow
2. Сгенерировать аудио SSML → дождаться файла → проверить размер
3. Загрузить ВСЕ картинки + аудио в WP → получить URL'ы
4. Собрать HTML с картинками и плеером → опубликовать

Публикация без любого из этих пунктов = недоделанная статья. Пользователь заметит и укажет.

### Research через delegate_task
Для незнакомых тем (не лестницы) — делегировать research субагенту:
```
delegate_task(goal="Research topic X...", context="...", toolsets=["web","search"])
```
Субагент возвращает структурированный бриф с источниками, статистикой, методами.
Для лестниц — Hermes использует свою память (21 таблица БД, группа клиентов).

## Как использовать

### Важно: жанр статьи определяет КАК писать

Когда пользователь указывает жанр — **изучи жанр ДО написания**:
- «Рецензия на фильм» → delegate_task: исследовать структуру кинорецензии (лид → синопсис → анализ по компонентам → вердикт), затем писать СТРОГО в этом жанре
- «Обзор игры» → delegate_task: исследовать структуру игрового обзора
- «Интервью» → delegate_task: исследовать формат интервью
- «Новость» → delegate_task: исследовать структуру новостной заметки

**Главное правило:** если пользователь назвал жанр — это НЕ SEO-статья в свободной форме. НЕ подменять жанр похожим («рецензия» ≠ «ретроспектива к 25-летию», «обзор» ≠ «история создания», «интервью» ≠ «статья-портрет»). Сначала теория жанра, потом факты, потом текст.

### Быстрый запуск
```
Пользователь: «Напиши статью про [тема]»
Hermes: запускает пайплайн, через 20 мин: «Готово: URL статьи»
```

### С указанием структуры
```
Пользователь: «Статья про [тема]. H2: [план]. Ключи: [keywords]»
```

### Только генерация тем
```
Пользователь: «Какие темы для блога лестниц сейчас актуальны?»
Hermes: предлагает топ-5 тем с данными Wordstat
```

## WordPress

**Два рабочих WordPress**, статьи можно публиковать в любой:

### Локальный (localhost)
- URL: http://localhost
- WP-CLI: `sudo -u www-data wp --path=/var/www/html`
- XML-RPC: `http://localhost/xmlrpc.php` (admin / excalibur2026!)
- Категория «Лестницы» (id=2)
- Снаружи не виден — нужен Caddy routing через хост

### Внешний (gptconnect.tw1.ru, Timeweb)
- URL: https://gptconnect.tw1.ru
- XML-RPC: `https://gptconnect.tw1.ru/xmlrpc.php` (admin / a6b7q3lk)
- ✅ Доступен снаружи — статьи живые сразу после публикации
- Использовать для быстрого теста, когда DNS/Caddy не настроены

### Публикация в любой WordPress:
```bash
python3 scripts/excalibur_publish_xmlrpc.py \
  --article-dir <path> \
  --wp-url 'https://TARGET/xmlrpc.php' \
  --wp-user USER --wp-pass PASS \
  --status publish
```

## Структура проекта

```
/opt/data/excalibur/
  scripts/           ← Python-скрипты (линтер, slop, publish)
  shared/            ← Контракты качества, anti-haltura
  memory/
    blog/articles/   ← Статьи (article.html + article.meta.json)
    topics/          ← Картотека тем (blog-topics.md)
    brief/           ← Брифы и факты
  skills/            ← Навыки субагентов (будет)
```

## Стандарты качества

- **Utility-only:** только статьи с практической пользой (how-to, чеклист, comparison)
- **HTML Linter:** PASS обязателен перед публикацией (SVG-теги в белом списке)
- **Slop Detector:** блокирует штампы и AI-воду
- **Объём:** 8 500–9 500 знаков текста (без HTML-тегов); для глубоких тем допускается до 12 000
- **Факты:** только проверенные, из research или fact-bank
- **FAQ:** 5–7 вопросов в конце статьи
- **Без:** эмодзи, «в современном мире», «подводя итог», оглавлений в теле статьи

### Крюки внимания (обязательно с v2)

После 50% текста читатель устаёт — внимание падает. **Каждый H2 в последних 40% статьи** должен содержать один из:
- **Вопрос-интрига:** «А что если...?», «Почему же тогда...?»
- **Микро-кейс:** 2-3 предложения реальной истории («Алексей, 32 года...»)
- **Негативный сценарий:** «Что будет если ничего не делать»

Перед FAQ обязателен блок **«Что будет если не сделать»** — 3-4 предложения с конкретными потерями.

### Авторский голос и вовлечение (обязательно с v3)

**Пользователь отвергает «нейтрально-экспертный» стиль.** Статья должна звучать как живой человек, а не как Википедия.

**Начало статьи — ТЁПЛОЕ, ЛИЧНОЕ:**
- Открывайте историей, наблюдением или личным опытом — НЕ статистикой
- «Мой знакомый полгода ходил к тренеру...» ✅
- «По данным ITF, 87% игроков...» ❌
- Читатель должен узнать себя в первом абзаце

**Авторская позиция — обязательна:**
- «Я видел...», «Я советую...», «По моему опыту...»
- Минимум одна спорная/личная мысль в статье
- Без безопасных формулировок

**Кейсы — живые, не синтетические:**
- «Михаил, 35 лет, менеджер...» ❌ (фейковый, чувствуется)
- «Мой знакомый полгода ходил к тренеру-чемпиону — стал играть хуже» ✅ (реальное наблюдение)
- Нет конкретного имени и возраста → нет доверия. Использовать наблюдения, а не выдуманных персонажей.

**Призыв к действию (CTA) — обязателен:**
- Последний раздел перед закрытием: «Что делать дальше»
- 2-3 конкретных шага, которые читатель может сделать прямо сейчас
- Ссылки на другие статьи блога по теме
- Без CTA статья теряет конверсию — читатель уходит и не возвращается

### SEO-структура от пользователя

Когда пользователь даёт готовую H2-структуру с ключевыми фразами и список дополнительных ключей:
- Использовать H2 **точно** как дал пользователь — это поисковые запросы
- Дополнительные ключи вплетать в текст естественно, без переспама
- Каждый H2 должен быть раскрыт содержательно, а не просто «для галочки»
- Если H2 образуют логическую дыру (заголовок есть, а контента под ним нет) — либо наполнить, либо предупредить пользователя

### Визуальное оформление (обязательно с v2)

- **Таблицы:** всегда с инлайн-стилями. Публикатор авто-добавляет `border-collapse`, рамки, фон заголовков
- **Текстовые схемы:** вместо описания процессов — блок-схемы со стрелками в blockquote
- **Инфографика для мобильных:** сравнения, пошаговые схемы, бар-чарты — адаптивные HTML/CSS блоки вместо фиксированных картинок. Шаблоны: references/responsive-html-blocks.md
- **Диаграммы:** пастельный стиль — белые карточки, мягкие тени, скругления 14px, приглушённая палитра. Никаких ярких кричащих цветов. SVG в PNG через cairosvg (WordPress вырезает inline-SVG)
- **Аудио-плеер:** scripts/tts-player.js — плавающая кнопка Слушать через Web Speech API (русский TTS, бесплатно)
- **Картинки:** генерируются через Pollinations.ai (бесплатно, Flux). Всегда с персонажами и эмоциями, не абстрактная графика. «Чтобы хотелось нажать»
- **Промпты:** английский, стиль "semi-flat vector illustration", пастельные тона, СВЕТЛЫЕ (не тёмные!), единый стилевой суффикс для всех картинок статьи
- **Обязательные требования к картинкам:** (1) светлые — белый/кремовый фон, мягкие тона; (2) единый стиль — одинаковый суффикс во всех промптах; (3) персонажи с эмоциями; (4) проверка через vision_analyze перед загрузкой

Подробно: `references/diagrams-and-images.md`, `references/wordpress-targets.md`, `references/responsive-html-blocks.md`.

### Диаграммы (с v2 — пастельный стиль, тени, скруглённые карточки)

Генератор `/opt/data/excalibur/scripts/diagram_gen.py` — 4 типа диаграмм из JSON-спецификаций:

| Тип | Когда использовать |
|---|---|
| `flow` | Блок-схема процесса (дофаминовая петля, воронка продаж) |
| `bars` | Горизонтальные столбцы (сравнение эффективности методов) |
| `timeline` | Временная шкала (план на 30 дней, история изменений) |
| `comparison` | «До и После», две колонки |

Стиль: белые карточки на фоне `#fafbfc`, обводка `#e2e8f0`, тени `dropShadow`, мягкая палитра, скругления 14px.

```bash
/opt/hermes/.venv/bin/python3 /opt/data/excalibur/scripts/diagram_gen.py \
  --type flow --spec @/tmp/spec.json --output diagram.svg
```

**Форматы spec-файлов (ключи важны!):**

**flow** — `{"title":"...", "nodes": [{"label":"...", "sublabel":"...", "color":"#hex"}]}`
- Ключ `nodes` (НЕ `steps`), каждый: `label`, `sublabel` (опционально), `color`
- ViewBox фиксированный 900×200 — для 3-5 узлов оптимально

**bars** — `{"title":"...", "bars": [{"label":"...", "value":N, "max":100, "color":"#hex"}]}`
- Ключ `bars` (НЕ `items`), каждый: `label`, `value`, `max` (по умолчанию 100), `color`
- ViewBox: 700 × (60 + len(bars)*40)

**timeline** — `{"title":"...", "items": [{"date":"...", "text":"...", "color":"#hex"}]}`
**comparison** — `{"title":"...", "left":{"label":"До","items":[...]}, "right":{"label":"После","items":[...]}}`

Запись spec через Python: `json.dump(spec, f, ensure_ascii=False)`. Передача через `--spec @filepath` (с префиксом `@`).

SVG → PNG через `cairosvg` (WordPress вырезает inline-SVG), загрузка через XML-RPC `wp.uploadFile`.

### Бесплатные картинки (Pollinations.ai)

**Pollinations.ai** — без регистрации, без API-ключа, безлимитно. Модель Flux (отличное качество).

```bash
curl -o image.jpg "https://image.pollinations.ai/prompt/DESCRIPTION?model=flux&width=1024&height=768&nologo=true"
```

Промпты на английском, 30-90 сек на генерацию, JPEG ~60-80KB. Для обложек — 1024×768.

**Rate limit:** только 1 запрос одновременно на IP. Ошибка `Queue full for IP` означает что предыдущий запрос ещё обрабатывается. Генерировать картинки **строго последовательно**: `sleep 30` между запросами, при ошибке `sleep 60-90` и повторить. НИКОГДА не запускать параллельные curl — все попадут в одну очередь и вернут ошибки.

**Pollinations failure mode:** если ВСЕ промпты возвращают одинаковую абстракцию (туннель/ретро-футуризм) независимо от содержимого — Pollinations сломан. Проверить через vision_analyze: сгенерировать промпт на другую тему, сравнить. При совпадении — переключиться на Pillow-инфографику (`references/pillow-fallback.md`).

### Единый стиль изображений внутри статьи (ОБЯЗАТЕЛЬНО)

**Все картинки в одной статье должны быть выполнены в одинаковом художественном стиле.** Читатель не должен видеть перескок между фотореализмом, мультяшным стилем и абстракцией.

Как обеспечить:
1. Выбрать ОДИН стиль для статьи (например: `flat vector illustration`, `semi-flat textured digital illustration`, `watercolor style`)
2. Использовать одинаковый **стилевой суффикс** во всех промптах этой статьи
3. Проверять сгенерированные картинки визуально — одинаковый ли стиль отрисовки

Пример стилевого суффикса для одной статьи:
```
bright airy semi-flat vector illustration soft pastel colors white background friendly character design clean lines
```
Этот суффикс добавляется в КАЖДЫЙ промпт статьи. Меняется только сцена и эмоция.

### УНИКАЛЬНОСТЬ всех изображений (ОБЯЗАТЕЛЬНО)

**Шапка (featured image) и все картинки внутри статьи должны быть уникальными — никаких повторов.**
- Шапка ≠ первая картинка в статье
- Каждая картинка в статье — уникальный URL
- Всего для статьи нужно: 1 шапка + N картинок внутри (обычно 2-3) + диаграммы
- Проверить: `len(set(urls)) == len(urls)` перед публикацией

### Шапка (featured image) — триггерная, с инфографикой

**Шапка НЕ должна быть просто картинкой.** Это рекламный баннер статьи: заголовок + визуальный крючок.

**Как делать правильно:**
1. Сгенерировать фон через Pollinations — яркий, эмоциональный, привлекающий внимание
2. Наложить русский текст через Pillow (Pollinations НЕ умеет кириллицу)
3. Структура: заголовок крупно + подзаголовок + нижняя плашка с УТП
4. Шапка вставляется ПЕРВЫМ элементом в `post_content`, а НЕ как `post_thumbnail`
5. `post_thumbnail` выставлять в `''` (пусто) — иначе WordPress дублирует и обрезает

**Почему НЕ post_thumbnail:** WordPress обрезает featured image под размеры темы. Текст на шапке обрезается. Решение: шапка как обычный `<img>` в начале контента с `style="width:100%;height:auto;display:block;border-radius:12px"`.

**Структура шапки (Pillow):**
- Размер: 1200×630 (оптимально для соцсетей и WordPress)
- Верх: плашка «📝 Статья №N»
- Центр: заголовок крупно (DejaVu Sans Bold, 64pt) — контрастный цвет
- Подзаголовок: серый, 32pt
- Низ: тёмная полоса с жёлтым текстом — УТП статьи
- Декор: солнце/круг справа-сверху, акцентная линия

### Изображения должны быть СВЕТЛЫМИ (ОБЯЗАТЕЛЬНО)

**Пользователь не принимает тёмные/мрачные изображения для блога.** Картинки должны быть светлыми, воздушными, с белым или кремовым фоном.

Что ВСЕГДА включать в промпт:
- `bright airy` — светлая воздушная атмосфера
- `soft pastel colors` — мягкие пастельные цвета
- `white background` или `cream background` — светлый фон
- `sunlight` или `warm atmosphere` — теплое освещение

Что НИКОГДА не использовать (делает картинку мрачной):
- `dark room`, `dramatic lighting`, `dark atmosphere`, `night`, `shadow`
- `expression of exhaustion` без компенсации светлым фоном
- `gritty`, `noir`, `dystopian`

### Изображения не должны обрезаться на мобильных

**Диаграммы:** метки слева должны помещаться. Для `bars` запас 130px (`start_x=130` в diagram_gen.py).
**Все `<img>`:** `style="width:100%;height:auto;display:block"` — обязательный минимум.
**Шапка:** НЕ как post_thumbnail (см. выше).

### Эмоциональный промптинг

Чтобы получить персонажей с выраженными эмоциями:
- Эмоция: `genuine happiness`, `feeling liberated`, `relief and hope`, `joyful smile`
- Действие/сцену: конкретный персонаж в конкретной ситуации
- Освещение: `golden sunlight streaming`, `warm atmosphere` (только светлое!)
- Стиль: единый для всех картинок статьи (см. выше)
- Антипример: `Person walking away from phone` — модель может нарисовать человека всё ещё с телефоном. Лучше: `Person stepping through doorway into sunlit garden phone left behind on table feeling liberated`

### Яркий цепляющий заголовок

Заголовок статьи должен быть **кликбейтным, но честным**:
- Число в заголовке: «3 часа», «7 методов», «30 дней»
- Глагол действия: «крадёт», «забрать», «вернуть»
- Обращение к боли читателя: «вашей жизни», «почему вы не можете»
- Без: «Как перестать...» (скучно), «Руководство по...» (канцелярит)

Примеры хороших заголовков:
- «Телефон крадёт 3 часа вашей жизни. Как забрать их обратно»
- «Почему вы снова взяли телефон — даже когда обещали не играть»
- «7 методов против игровой зависимости: что работает, а что — пустая трата сил»

Подробно: `references/diagrams-and-images.md`, `references/emotional-prompting.md`.

## Публикация

### Способ 1: прямой XML-RPC (рекомендуется для одиночных статей)
Без файлов-посредников, без excalibur_publish_xmlrpc.py. Подходит когда статья формируется в коде Hermes:

```python
import xmlrpc.client, json

server = xmlrpc.client.ServerProxy("https://TARGET/xmlrpc.php")

# 1. Загрузить картинки
for path in ['img1.jpg', 'diagram.png']:
    with open(path, 'rb') as f:
        data = f.read()
    result = server.wp.uploadFile(1, USER, PASS, {
        'name': os.path.basename(path),
        'type': 'image/jpeg',
        'bits': xmlrpc.client.Binary(data),
        'overwrite': True
    })
    # result['url'] — URL, result['id'] — attachment ID для featured image

# 2. Создать пост
post_id = server.wp.newPost(1, USER, PASS, {
    'post_title': 'Заголовок',
    'post_content': html_content,
    'post_status': 'publish',
    'post_excerpt': 'Краткое описание',
})

# 3. Установить featured image
server.wp.editPost(1, USER, PASS, post_id, {'post_thumbnail': '101'})  # attachment ID как строка
```

**⚠️ f-strings + Gutenberg блоки:** WordPress посты содержат `<!-- wp:block {"key":"value"} -->` — фигурные скобки внутри f-строк вызывают `ValueError: Invalid format specifier`. Решение: собирать контент как список строк `parts = []`, вставлять URL через `parts.append(f'...{var}...')` по одному, в конце `'\n'.join(parts)`.

### Способ 2: через excalibur_publish_xmlrpc.py
Для статей, сохранённых как файлы article.html + article.meta.json:
- Публиковать в любой WordPress через XML-RPC
- Автоинлайн-стили для таблиц (чтобы не зависеть от CSS темы)
- Загружать featured image (cover.png если есть)
- Прописывать Yoast SEO-мету (title + description)

```bash
# Быстрая публикация на gptconnect.tw1.ru
python3 /opt/data/excalibur/scripts/excalibur_publish_xmlrpc.py \
  --article-dir memory/blog/articles/BXX-slug \
  --wp-url 'https://gptconnect.tw1.ru/xmlrpc.php' \
  --wp-user admin --wp-pass 'a6b7q3lk' --status publish

# Или локально
python3 /opt/data/excalibur/scripts/excalibur_publish_xmlrpc.py \
  --article-dir memory/blog/articles/BXX-slug --status draft
```

## Пайплайн одной статьи (ручной режим)

```bash
# 1. Создать директорию статьи
ARTICLE="memory/blog/articles/B01-<slug>"
mkdir -p "$ARTICLE/cover"

# 2. Написать article.html + article.meta.json

# 3. Проверить качество
python3 scripts/excalibur_blog_html_linter.py "$ARTICLE/article.html"
python3 scripts/excalibur_blog_slop_detector.py "$ARTICLE/article.html"

# 4. Опубликовать
python3 scripts/excalibur_publish_xmlrpc.py --article-dir "$ARTICLE" --status draft
```

## Pitfalls

1. **Локальный WordPress не виден снаружи** — для быстрого теста публиковать на gptconnect.tw1.ru (XML-RPC открыт). На локальный — только когда настроен Caddy routing с хоста.

2. **Изображения слишком тёмные** — пользователь отвергает мрачные картинки. Всегда включать `bright airy`, `soft pastel colors`, `white background`, `sunlight` в промпт. Убрать `dark`, `dramatic`, `shadow`, `night`. Проверить визуально перед загрузкой.

3. **Разный стиль у картинок в одной статье** — недопустимо. Выбрать один стилевой суффикс и использовать его во ВСЕХ промптах статьи. Проверить визуально: все 3 картинки должны выглядеть как из одной серии.

4. **Нумерация статей** — каждая статья получает плашку `📝 Статья №N` в начале контента. Номер — по порядку публикации (считать через `wp.getPosts` с `orderby=date`, `order=ASC`). Плашка: `<p style="display:inline-block;background:#f1f5f9;color:#64748b;padding:4px 12px;border-radius:20px;font-size:13px;margin:0 0 10px 0">📝 Статья №N</p>`. Добавлять при публикации и ретроактивно к старым статьям.

5. **BOM в скриптах** — Windows-файлы EXCALIBUR'а содержат U+FEFF. Исправлено: `sed -i '1s/^\\xEF\\xBB\\xBF//' *.py`.
6. **MariaDB** — запускать через `sudo /usr/sbin/mariadbd --user=mysql --datadir=/var/lib/mysql` (фоновым процессом). `/usr/sbin` не в PATH. Init-скрипт зависает.
7. **PHP-FPM + Nginx** — после перезагрузки контейнера перезапустить: `sudo /etc/init.d/php8.4-fpm start && sudo nginx`.
8. **REST API POST не работает** — использовать только XML-RPC (`wp.newPost`). Application Passwords глючат на некоторых инстансах.
9. **HTML Linter и Slop Detector** — принимают путь к файлу напрямую (`article.html`), не `--article-dir`.
10. **Slop WARNING — не блокер** для научных/технических тем. Длинные предложения и Flesch 40-50 оправданы.
11. **SVG в статьях** — SVG-теги добавлены в белый список линтера. Использовать inline `<svg>` без внешних файлов.
12. **Таблицы без линий на WP** — тема может не давать CSS. Публикатор авто-инжектит инлайн-стили в `<table>`, `<th>`, `<td>`.
13. **WordPress CSS fix** — если тема игнорирует таблицы, можно создать custom_css пост через XML-RPC: `wp.newPost` с `post_type='custom_css'`, `post_status='publish'`, `post_content='table{border-collapse:collapse}...'`. Работает на gptconnect.tw1.ru.
14. **Reg.ru DNS API** — `zone/add_alias` даёт NO_PARAM для не-ресселлерских аккаунтов. Обход: `tune_parking` → `remove_record` → ... но add_alias всё равно может не работать. Последнее средство: добавлять A-записи через веб-интерфейс Reg.ru.
15. **SSH к хосту** — `sshpass -p '@ceTenn1s' ssh root@91.132.57.16`. Caddy reload: `caddy reload --config /etc/caddy/Caddyfile`.
16. **SVG в WordPress** — WordPress вырезает inline `<svg>` из постов (фильтр kses). Решение: конвертировать SVG→PNG через cairosvg (`/opt/hermes/.venv/bin/python3 -c "import cairosvg; cairosvg.svg2png(...)"`) и загрузить как `<img>` + featured image через XML-RPC `wp.uploadFile`. SVG в локальном HTML — допустимо для линтера, но перед публикацией всегда конвертировать в PNG.
17. **Таблицы на gptconnect.tw1.ru** — тема Twenty Twenty-Five не стилизует `<table>`. Публикатор авто-инжектит инлайн-стили. Дополнительно можно создать custom_css пост через XML-RPC (`post_type='custom_css'`) с глобальным CSS для таблиц. Оба метода работают.
18. **Pollinations.ai: последовательные запросы** — строго 1 за раз на IP. Ошибка `Queue full for IP` = предыдущий ещё в очереди. Ждать 30+ сек, при повторной ошибке 60-90 сек. Параллельные curl в фоне НЕ работают.
19. **f-strings ломают Gutenberg** — фигурные скобки `{"key":"value"}` в WordPress-блоках интерпретируются Python как format specifier → `ValueError`. Паттерн: `parts = []`, `parts.append(f'...{url}...')`, `'\n'.join(parts)`.
20. **diagram_gen.py: пустая диаграмма** — если SVG < 500 байт, значит неправильные ключи в spec. flow требует `nodes` (не `steps`), bars требует `bars` (не `items`). Проверить: `cat diagram.svg | wc -c`.
21. **WP editPost thumbnail** — `post_thumbnail` передаётся как строка (attachment ID), не число. `server.wp.editPost(1, USER, PASS, post_id, {'post_thumbnail': '115'})`.
22. **Шапка НЕ как post_thumbnail** — WordPress обрезает featured image под тему. Текст на шапке обрезается. Вставлять шапку ПЕРВЫМ элементом в `post_content`, а `post_thumbnail` ставить в `''`. Стиль: `width:100%;height:auto;display:block;border-radius:12px`.
23. **Дубликаты картинок** — шапка не должна повторяться в статье. Проверить: все URL в контенте уникальны (`len(set(urls)) == len(urls)`).
24. **Диаграмма bars обрезается на мобильном** — `start_x=130` в diagram_gen.py (НЕ 40). Иначе метки слева не видны на телефоне.
25. **Заголовок статьи** — яркий, с цифрами и глаголами. Без «Как перестать...», «Руководство по...». Пример: «Телефон крадёт 3 часа вашей жизни. Как забрать их обратно».
26. **Русский текст на шапке** — только через Pillow. Pollinations НЕ умеет кириллицу — будут кракозябры.
27. **Pollinations может зависнуть на одном паттерне** — если ВСЕ промпты возвращают одинаковую абстрактную картинку (туннель, ретро-футуризм, геометрия) независимо от содержимого промпта — Pollinations сломан для этого IP. Проверить: сгенерировать тестовый промпт на другую тему, сравнить с предыдущими через vision_analyze. Если картинки идентичны — переходить на Pillow-only режим (см. `references/pillow-fallback.md`).
28. **Pillow: multiline text + anchor** — `draw.text(xy, 'line1\\nline2', anchor='mt')` падает с `ValueError: anchor not supported for multiline text`. Решение: разбивать на строки вручную и рисовать каждую отдельно.
29. **Pillow: rgba() в fill/outline** — `fill='rgba(255,255,255,0.3)'` не работает. Использовать кортежи: `fill=(255,255,255,76)` в RGBA-режиме.
30. **Pillow: rounded_rectangle требует RGBA** — `draw.rounded_rectangle(..., fill=(R,G,B,A))` работает только в режиме `'RGBA'`, не `'RGB'`.
31. **Инфографика слишком мелкая на телефоне** — Pillow-картинки с шрифтами 9-13pt нечитаемы на 390px экранах. Решение: вместо фиксированных картинок использовать адаптивные HTML/CSS блоки (flex-карточки, HTML-бары). Шаблоны: `references/responsive-html-blocks.md`. Это же решение использовать когда Pollinations сломан.
32. **Аудио-плеер для статей** — скрипт `scripts/tts-player.js` (Web Speech API, быстро но робот) и `scripts/generate-audio.py` (edge-tts, качественный нейроголос). Внедрение: загрузить JS в медиатеку WordPress + сгенерировать MP3 через edge-tts. Подробно: `references/audio-player.md`.
33. **noindex на WordPress** — Настройки → Чтение → галочка «Попросить поисковые системы не индексировать сайт». Если включена — ВСЕ страницы получают `<meta name='robots' content='noindex, nofollow' />`. Проверить: `curl -s URL | grep noindex`. Снять: зайти в wp-admin → Настройки → Чтение → снять галочку → Сохранить. Или через browser console: `document.querySelector('input[name=\\\"blog_public\\\"]').checked = false; document.querySelector('#submit').click()`. После публикации каждого нового WordPress-инстанса — проверять этот флаг.
34. **Монотонный голос в TTS** — edge-tts с сырым текстом читает без интонации, игнорируя точки/запятые. Решение: SSML с явными тегами. После каждой точки — `<break time="400ms"/>`, после запятой — `<break time="150ms"/>`. Вопросы: `<prosody pitch="+15%">...</prosody>`. Скорость: `-8%` для естественного темпа. Конвертер: `text_to_ssml()` в `scripts/generate-audio.py`. Генерировать через `edge_tts.Communicate(ssml, voice).save()`. Подробно: `references/audio-player.md`.
35. **Аудио-тест пользователю** — перед генерацией полной статьи отправить тестовый фрагмент через `send_message(target='telegram', message='MEDIA:/tmp/test.mp3')`. Пользователь оценивает качество — только потом генерировать всю статью. Экономит время на перегенерации.
36. **Аудио-хостинг: не через Timeweb** — gptconnect.tw1.ru на Timeweb-хостинге: нет SSH, `wp.uploadFile` для больших MP3 (5–15MB) ненадёжен. Решение: хостить MP3 на своём сервере через Caddy `/audio/*` → `/var/www/audio/`. Статьи вставляют `<audio src="https://spbstairs.info/audio/...">`. Подробно: `references/audio-player.md` → «Audio Hosting Strategy».
37. **WP-креды: локальные ≠ Timeweb** — локальный WP: `admin`/`excalibur2026!`. gptconnect.tw1.ru: `admin`/`a6b7q3lk`. Не перепутать — XML-RPC возвращает 500 на неверных кредах. Креды всегда брать из `references/wordpress-targets.md`, не из кода по умолчанию.
38. **Подмена жанра** — пользователь сказал «рецензия» — это НЕ ретроспектива к юбилею, НЕ «история создания», НЕ «почему фильм до сих пор работает». Это рецензия: лид → синопсис → анализ компонентов → вердикт. Пользователь сказал «обзор игры» — это НЕ «история издательства» и НЕ «обзор жанра». Если сомневаешься в жанре — delegate_task на исследование жанра ДО написания статьи. Перепутанный жанр → переписывание статьи с нуля и потеря времени.
39. **Публикация без картинок и аудио** — пользователь ожидает полный пакет: шапка, inline-изображения, аудио-плеер. Публикация «голого текста» расценивается как недоделанная работа. Pre-publish checklist (см. Архитектура) обязателен к заполнению перед КАЖДОЙ публикацией. Если картинки не сгенерированы или аудио не готово — НЕ публиковать. Сообщить пользователю статус и доделать.
40. **Inline onclick ломается в XML-RPC** — кнопки плеера с `onclick="...сложный код с кавычками..."` превращаются в сырой мусор после `wp.editPost`. WordPress (или прослойка XML-RPC) пережёвывает вложенные кавычки внутри атрибутов. Решение: использовать простые `document.getElementById('article-audio').playbackRate=X` без вложенных вызовов, а стилизацию активной кнопки вынести в отдельный `<script>`-блок. Шаблон: `references/audio-player-embed.md`.

## Связанные файлы

- `references/film-review-genre.md` — структура кинорецензии, отличия от ретроспективы, типичные ошибки
- `references/direct-publish-workflow.md` — шаблон execute_code для публикации, порядок загрузки медиа, pre-publish checklist
- `references/diagrams-and-images.md` — генератор диаграмм (4 типа), Pollinations.ai, SVG→PNG пайплайн
- `references/image-generation-workflow.md` — ПОЛНЫЙ шаблон: промпты → Pollinations → vision_analyze → Pillow-шапка → загрузка в WP
- `references/audio-player-embed.md` — ПОЛНЫЙ шаблон: SSML-генерация → плеер HTML (не ломается в XML-RPC) → загрузка в WP
- `references/wordpress-targets.md` — все рабочие WordPress-инстансы, креды, быстрые команды
- `references/regru-dns-pitfall.md` — DNS Reg.ru API: add_alias NO_PARAM для не-ресселлеров
- `references/emotional-prompting.md` — эмоциональный промптинг для Pollinations
- `references/pillow-fallback.md` — Pillow-инфографика когда Pollinations недоступен
- `references/responsive-html-blocks.md` — адаптивные HTML-блоки для мобильных (сравнения, шаги, чарты)
- `references/audio-player.md` — аудио-плеер: Web Speech API + edge-tts нейроголос
- `scripts/tts-player.js` — JS-плеер (Web Speech API)
- `scripts/generate-audio.py` — генерация MP3 через edge-tts (Svetlana Neural)
- `/opt/data/excalibur/scripts/diagram_gen.py` — генератор SVG-диаграмм из JSON-спецификаций
- `/opt/data/excalibur/scripts/excalibur_blog_html_linter.py` — линтер (SVG в белом списке)
- `/opt/data/excalibur/shared/excalibur-article-writing-contract.md` — полный контракт писателя
