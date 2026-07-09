---
name: landing-page-design
description: |-
  Iterative landing page design with multi-agent workflow: Scout research → audience analysis → color palette → image sourcing/compression → HTML with contrast rules → Caddy deployment → Critic review → feedback loop.
  NOT about generic HTML/CSS — this is the full DESIGN-LED pipeline: research-driven palette, image-first layout, multi-round refinement.
tags: [design, landing-page, web-design, color-scheme, images, caddy, deployment]
related_skills: [image-sourcing, multi-agent-system, web-dashboard-development, vision-provider-configuration, design-quality-protocol]
---

# Landing Page Design — Iterative pipeline

## Overview

Полный конвейер создания лендинга от исследования до деплоя по Design Quality Standards v1.0. Работает через мультиагентную систему (Scout → Designer → Chief Programmer → Critic).

**Design Quality Standards v1.0 в силе.** Перед началом работы загрузить `design-quality-standards` skill для: Reference Discovery (20 референсов), Design DNA, 50-балльной Critic системы, антипаттернов, Conversion First Design.

**Material 3 Design Tokens — обязательно.** Все цвета, отступы, тени и скругления использовать через `var(--md-*)` из `design-tokens.css`. Набор токенов и протокол агентов — в skill `design-quality-protocol`.

## When to use this skill

- Нужно создать лендинг с нуля (не дашборд, не админка)
- Есть дизайн-референсы или нужно их найти
- Нужно подобрать цвета под целевую аудиторию
- Нужны реальные изображения (не stock-заглушки)
- Требуется несколько итераций улучшения дизайна
- Пользователь отверг предыдущую версию как «нейросетевую/шаблонную»

## Modes

### Content-First Pipeline (before any design)
Когда клиент даёт **сырой материал** (статьи, заметки, ценности) — не начинать с дизайна. Сначала сделать **контент-структуру страницы**:

1. **Анализ исходников** — прочитать все материалы, выделить ключевые тезисы, ценности, УТП
2. **Структурирование по блокам** — разбить на 12-16 блоков с типом контента (таблица, цитата, 2/3 колонки, список)
3. **Утверждение ценностей** — выписать все ценности из сообщений клиента. Проверить что каждая отражена на странице (скриптом grep). Если какая-то не найдена — добавить
4. **Схематичный прото-лейаут (ч/б, grid)** — создать HTML-страницу с:
   - CSS Grid (12 колонок), без цветов, только рамки и оттенки серого
   - Placeholder-изображения с подписями (не реальные фото)
   - Все блоки на своих местах, с контентом-каркасом
   - Адаптивная вёрстка (на мобильном всё в 1 колонку)
   - Хеш-метки на каждом блоке: тип Gutenberg-блока и ширина сетки
5. **Делегирование копирайтеру** — передать subagent-у: все исходные статьи, список ценностей, структуру блоков, стиль клиента. Требовать живой, честный текст без воды, без маркетинговых штампов
6. **Итерации по контенту** — пока клиент не утвердит текст, дизайн не начинать

**Когда использовать:** клиент дал тексты/заметки/ценности в свободной форме. Не начинать дизайн, пока структура контента не утверждена.

**🚨 Питфолл — перекос аудитории:** если материалы клиента про взрослых, не забыть про детей (и наоборот). Главная страница школы = все направления равноправно. Проверять: «оба направления видны в хиро, оба имеют отдельные карточки/блоки одинакового визуального веса.»

### 🚨 Питфолл — не прыгать в решение, не проверив бизнес-модель

Когда пользователь описывает бизнес — **не предполагай модель монетизации**. Сначала задай уточняющие вопросы:

| ❌ Плохо (предположил) | ✅ Хорошо (уточнил) |
|---|---|
| «У вас робот-собака → значит, продаёте товар агентствам?» | «У вас робот-собака. Какая модель: вы её продаёте, сдаёте в аренду, или сами выезжаете как оператор на мероприятия?» |
| «Нужен интернет-магазин с каталогом» | «Расскажите, как выглядит сделка с клиентом от А до Я» |

Пользователь может жёстко поправить («нет, у тебя неправильное понимание в корне»), если ты угадываешь модель. Лучше потратить 1 вопрос на уточнение, чем переделывать всю стратегию.

**Чеклист перед началом любого лендинга/сайта:**
1. Какой продукт/услуга? (товар, аренда, услуга с выездом, подписка)
2. Кто платит? (B2B, B2C, агентства, конечные клиенты)
3. Как происходит сделка? (онлайн-оплата, звонок, договор)
4. Регион? (один город, несколько, вся страна)

### 🚨 Client-oriented tone (CRITICAL)

После того как текст написан — проверить на резкие формулировки. Клиенты (особенно спортивные школы, клубы, сервисы) НЕ ПРИНИМАЮТ:

| ❌ Плохо (грубо/угрожающе) | ✅ Хорошо (клиентски) |
|---------------------------|----------------------|
| «Не пускаем тех, кто...» | «У нас комфортно тем, кто настроен на результат» |
| «Мы расстаёмся / попрощаемся» | «Такое не приживается в нашей атмосфере» |
| «Не слушаете — не растёте» | «Тренер главный не ради власти — чтобы вы прогрессировали» |
| «Докажите, что достойны» | «Мы проверяем уровень, чтобы вам было комфортно» |
| «Не пустим в группу» | «Посоветуем подтянуть базу, чтобы вы чувствовали уверенность» |
| «Без блата и понтов» | «Мы за честность — никто не попадёт в группу, где будет некомфортно» |
| «Хотите играть с сильными — докажите» | «Переход по решению тренера и нормативам — честно для всех» |

**Правило:** любую формулировку про «правила», «запреты», «отбор» переписать через ЗАБОТУ о клиенте, а не через ОГРАНИЧЕНИЯ. Смысл остаётся, тон становится мягче.

**Проверка после текста:**
```bash
grep -inE '(не пускаем|попрощаемся|не принимаем|докажите|расстаёмся|тормозить|не хочет)' homepage.html
```
Если есть совпадения — переписать.

### 🚨 Don't show code/raw content in chat — only deploy link

Пользователи (Фёдор, Михаил) НЕ хотят видеть код, JSON, команды, или тексты в чате. После каждого этапа — ТОЛЬКО ссылка на результат.

**Что нельзя отправлять в чат:**
- Куски HTML/CSS/кода
- Сырые данные, логи, вывод команд
- Полные тексты статей/блоков

**Что можно:**
- Прямая ссылка на файл (`http://server/file.html`)
- Краткое описание что сделано (2-3 строки, суть изменений)
- Вопросы по существу (не технические детали)

**Исключение:** если пользователь ЯВНО просит показать код.

### 🧱 Block-by-block presentation (Андрей @mrAndrez)

Когда пользователь Андрей (владелец Бизнес-Машины) просит расписать структуру сайта/страницы — подавай материал **одним блоком = одним сообщением**. Не кидай всю структуру разом. Отправляй блок 1 → жди OK → блок 2 → OK → и так далее. Это помогает ему утверждать каждый элемент последовательно.

Когда Фёдор (@fedorkap) — наоборот, полную картину сразу, чтобы он мог работать.

### 🔄 Reverse Prompting — анализ референсных изображений

Когда пользователь присылает скриншоты сайтов/игр/интерфейсов как референсы:

1. **vision_analyze** — загрузить каждое изображение и получить детальное описание
2. **Структурировать разбор:** общая концепция → цветовая палитра (с HEX) → типографика → макет/компоновка → графические элементы → интерактив
3. **Сформулировать как «Do / Don't»:** что берём из референса, что не берём
4. **Создать Brand Guide HTML** (см. ниже) до начала вёрстки сайта

Пользователь может поправить цвета или стиль — принимай правки и пересоздавай гайд.

### 📐 Brand Guide First — Design System до лендинга

Перед тем как верстать сайт (лендинг, многостраничник), **сначала создай Brand Guide / Design System** — отдельную HTML-страницу, которая демонстрирует:

1. **Color palette** — плитка цветов с HEX, названиями и назначением
2. **Typography** — заголовки (H1-H3 в Pixelify Sans) и body (Inter)
3. **UI Components** — кнопки (primary/secondary/outline/dark), ценник, карточка товара, инпуты, теги/бейджи, прогресс-бар, пиксельные декорации
4. **Hero preview** — как Hero-секция будет выглядеть на реальном сайте
5. **Usage rules** — Do / Don't для дизайнера

**Формат:** один self-contained HTML-файл (embedded CSS, Google Fonts, без JS). Деплой через Python http.server на доступном порту.

**Формат промпта для генерации:** см. `references/design-system-prompt-template.md` — этот промпт даёт лучший результат, чем описание словами.

**Когда не нужно:** пользователь уже дал готовый HTML/дизайн. Используй только для новых проектов без готового дизайна.

### Audience analysis before writing (mandatory for Content-First)

Before delegating to a copywriter or writing text yourself:

1. **Identify 2 key audiences** — ask who will read this page. For a school: adult amateur (30-50) + parent (30-45)
2. **Map pains** — what each audience fears/struggles with (e.g. adult: "стыдно начинать","сложно","скучно")
3. **Map desires** — what each audience REALLY wants (e.g. "удовольствие","компания","прогресс без стресса")
4. **Check current text against audience** — if it talks about "система","алгоритмы","нормативы" instead of "научим","подберём","будет комфортно" — rewrite

See `references/audience-analysis-template.md` for the full template.

### Content verification protocol

After writing all blocks, verify:
1. **All values extracted from client materials are reflected** — grep each keyword/theme
2. **No harsh/negative formulations** — grep for banned phrases (see выше)
3. **SEO structure is correct** — H1 → H2 → H3 hierarchy, meta description + keywords, Open Graph
4. **Both audiences visible** — if school, both adults and children sections exist with equal visual weight

**🚨 Питфолл — verify permissions после scp:**
```bash
scp file.html root@host:/var/www/site/
ssh root@host 'chmod 644 /var/www/site/file.html'
# Иначе nginx/Caddy вернёт 403 (файл root:root 600)
```

### Full Mode (multi-agent pipeline)
Полный цикл: Scout (референсы) → BA (ЦА/контент) → Designer (палитра/DNA) → Image Pipeline → Chief Programmer → Caddy → Critic → итерации. Использовать для сложных/коммерческих проектов, когда пользователь явно ожидает командную работу.

### Fast Track (direct creation)
Когда пользователь говорит «сделай сайт» в личном чате (не в супергруппе) и не требует командной работы — можно создать напрямую:
1. **BA analysis** (delegate_task) — ЦА, контент-стратегия, семантическое ядро, tone of voice. Пример готового анализа: `references/ba-content-strategy-example.md`
2. **Image sourcing** — найти фото через image-tool.py или прямые URL (см. image-sourcing skill). При блокировке поисковиков (Google, Yandex, Bing, DuckDuckGo все ставят капчу с этого сервера) — Wikimedia Commons через image-tool.py + Unsplash прямые ссылки для портретов тренеров
3. **Direct HTML** — написать сайт сам (inline CSS, современный дизайн, Leaflet карта, форма)
4. **Deploy** — через Caddy на хост (scp → Caddyfile → reload → verify)
5. **Verify** — curl + browser_navigate

Fast Track подходит когда: (а) проект одностраничный, (б) дизайн-референсы не требуются (ниша понятна), (в) пользователь в личном чате и ждёт быстрого результата.

Для B2B-сайтов оптовых поставок — см. готовые структуры:
- `references/b2b-wholesale-site-structure.md` — товарный B2B (салфетки, расходники, хозтовары)
- `references/b2b-farm-produce-site-structure.md` — сельскохозяйственный B2B (ягоды, овощи, фрукты)

#### 🚨 CRITICAL RULE: NO EMOJI ICONS — EVER
Пользователь неоднократно и жёстко отвергал сайты с эмодзи-иконками (🍽️💇🏥💪🏨🏢✈❤★▶♪📦). Это ТОП-1 причина недовольства.

**Правило:** Ни одного эмодзи-символа в HTML. ВСЕ иконки — инлайн Lucide SVG (скопировать код с lucide.dev/icons/НАЗВАНИЕ). Даже одна эмодзи-иконка = брак, сайт будет отвергнут.

При создании карточек аудитории, преимуществ, шагов процесса, контактов — всегда использовать Lucide SVG. Не эмодзи, не unicode-символы, не текстовые заменители.

**Проверка после вёрстки:**
```bash
grep -oP '[🍽️💇🏥💪🏨🏢✈❤★▶♪◻🎾📦💼🔍✅🎯💡🔑📝💰⭐🤝🚀]' index.html | sort | uniq -c | sort -rn
```
Любой вывод > 0 — нужно исправить.

## Site Recreation mode (улучшение существующего сайта)
Когда пользователь говорит «сделай такой же как этот сайт, но лучше» — не дизайн с нуля, а рекреация:

1. **Scrape original** — browser_navigate → извлечь весь контент (заголовки, тексты, цены, контакты, структуру секций)
2. **Download ALL assets** — найти все изображения через `curl -s [url] | grep -o 'src="[^"]*"' | grep -iE '\.(png|jpg|jpeg|webp)' | sort -u`, затем скачать каждое через `curl -sL -o local_name "url"`. Сохранить локально в `project/images/`
3. **Analyze weaknesses** — что плохо в оригинале (тяжёлый WordPress, мелкий текст, плохая типографика, отсутствие цен, нет мобильной версии)
4. **Build improved version** — сохранить всё содержимое, но переработать:
   - Современная типографика (крупные заголовки 48-64px)
   - Чёткая структура секций с заголовками
   - Цены с градациями (если есть скидки от объёма)
   - Целевая аудитория карточками (не списком)
   - Процесс работы визуально (шаги)
   - Форма захвата в CTA-секции
5. **Use original images — CRITICAL RULES:**
   - **Логотип: ОБЯЗАТЕЛЬНО использовать оригинальное изображение логотипа** с сайта. Не заменять текстовым логотипом (буква в кружке) или сгенерированным. Найти ссылку на логотип в HTML оригинала и скачать его.
   - ⚠️ Если оригинальный логотип — большая продуктовая фотография (800×900+ px) — проверить как он выглядит в навбаре при 36px высоте. Если выглядит как непонятный артефакт, найти более компактное изображение с сайта (меньший файл, подходящие пропорции) или использовать текстовый логотип.
   - **Фото товаров: каждый товар должен иметь реальное фото с оригинального сайта.** Не использовать эмодзи (✨☁️🧻📜) или абстрактные иконки вместо фото продукта.
   - **Галерея/контекстные фото:** добавить фотографии продукции «в работе» (в ресторанах, салонах и т.д.) из оригинального сайта.
   - Если фото товара нет на оригинале в явном виде — проверить все изображения на странице через `browser_get_images()`, скачать самые релевантные.
   - Встроить скачанные изображения (логотип, фото товаров, фото секций) в новую версию. Копировать на сервер в `/var/www/project/images/`
6. **Deploy + verify** — scp → Caddyfile → reload → curl verify

**Важно:** не выбрасывать контент оригинала. Сохранить все тексты, цены, контакты, реквизиты. Улучшение = подача, структура, дизайн, скорость — не удаление информации.

**Чеклист:** перед завершением работы пройти `references/site-recreation-checklist.md` — все пункты должны быть выполнены.

### Когда пользователь отвергает первую версию
- Пользователь предпочитает **«начать сначала»** (свежий подход), а не продолжать править ту же версию
- Не спрашивать «что исправить?» — взять замечания и сделать новую версию с нуля
- Максимум 2-3 итерации, потом перезапуск

## Phases

### Phase 0: Scout — Design Research

Запустить Scout на исследование топовых дизайнов. Цель: найти 3-5 лучших сайтов для вдохновения и проанализировать цвета, типографику, бордеры, лейауты, анимации.

**Источники для Scout (в порядке приоритета):**
1. **Awwwards SOTD** (`awwwards.com/websites/sites_of_the_day/`) — только раздел Sites of the Day (курируемые победители). НЕ бродить по общим галереям Awwwards.
2. **Recent / Godly** (`recent.design` → вкладка Websites) — бывший godly.website, фильтры: SaaS, Agency, Ecommerce
3. **Cruip** (`cruip.com`) — премиум HTML-шаблоны, демо доступны без блокировок
4. **Lapa Ninja** (`lapa.ninja`) — галерея лендингов
5. **Прямые визиты** на известные студии: Lazarev, Linear, Lusion, Monogrid, Versett

**⚠️ НЕДОСТУПНЫЕ источники (Cloudflare/DNS):**
- `land-book.com` — Cloudflare, полностью заблокирован
- `themeforest.net` — Cloudflare, полностью заблокирован
- Часть Awwwards SOTD-сайтов могут быть недоступны (DNS not resolved, сайт закрыт)

**Методика извлечения данных:**
- **Тяжёлые WebGL/JS сайты:** `browser_navigate` → `browser_vision` (визуальный анализ цветов, композиции, типографики). CSS-in-JS/JS-бандлы делают `grep` по hex-цветам бесполезным.
- **Статические/лёгкие сайты:** `curl -sL | grep -oP '#[0-9a-fA-F]{6}'` для извлечения палитры, плюс `browser_vision` для визуальной оценки.
- **Шаблоны (Cruip):** доступны через `browser_navigate` на preview-URL без блокировок.

Ключевые вопросы к Scout:
- Какие цвета доминируют в нише ЦА?
- Какие дизайн-приёмы (bento, marquee, grain, video-bg, WebGL, grid overlay) актуальны в 2026?
- Как обработаны карточки и бордеры (тени vs рамки vs flat)?
- Какие шрифтовые пары используются?

**⚠️ Важно:** не повторять прошлые находки. Если разведка ведётся в рамках recurring cron-job в коллекцию Yonote «🔍 Landing Scout» — сначала проверить `documents_list(collectionId=...)` и исключить ранее найденные сайты. Полный автономный workflow — `references/design-scout-cron-workflow.md`.

### Phase 1: Define Color Palette

Цвета выбираются **от ЦА и их болей**, а не от личных предпочтений.

**Доступные палитры:**
1. **Премиум-синяя** (стандарт) — спокойная, B2B, технологичная: `#5E8DBF` accent, `#F7F9FC` bg
2. **Mario-палитра** — яркая, игровая, праздничная, семейная: `#E52521` red, `#FBD000` gold, `#2E86C1` blue, `#27AE60` green, `#8B4513` brown. См. `references/mario-brand-guide.md`
3. **Пользовательская** — на основе референсов клиента

**Как выбрать:** спросить у пользователя. Если ниша — детские/семейные мероприятия, предложить Mario. Если B2B/корпораты — премиум-синюю. Пользователь может принести свой референс (картинку, скриншот игры, логотип) — адаптировать палитру под него.

**Дизайн-система промпт:** когда пользователь даёт развёрнутый промпт на дизайн-систему (с цветами, шрифтами, сеткой, компонентами) — не переспрашивать, а сразу брать в работу как specification. Сохранить как reference-файл для переиспользования. Пример формата: см. `references/mario-brand-guide.md` — Role + Project + Style + Colors + Typography + Grid + Components + Animations.

**Дизайн-система промпт:** когда пользователь даёт развёрнутый промпт на дизайн-систему (с цветами, шрифтами, сеткой, компонентами) — не переспрашивать, а сразу брать в работу как specification. Сохранить как reference-файл для переиспользования. Пример формата: см. `references/design-system-prompt-template.md` — Role + Project + Style + Colors + Typography + Grid + Components + Animations.

**Методика:** 60-20-10-8-2 (фон-карты-акцент-вторичный-детали)

| Роль | % | Требования к контрасту |
|---|---|---|
| Background | 60% | Тёплый/холодный оттенок белого или кремового |
| Cards/sections | 20% | Белый или на 1-2 тона светлее фона |
| Primary accent | 10% | Кнопки, CTA, ключевые акценты |
| Secondary | 8% | Альтернативные блоки, тёмный фон |
| Details | 2% | Звёзды, иконки, редкие акценты |

**Правила контрастности — НЕ НАРУШАТЬ (для Designer):**
```
• Никогда тёмный текст на тёмном фоне (ниже #4A4038)
• Никогда светлый текст на светлом фоне (выше #D0C8BE)
• Если bg тёмный → ТОЛЬКО белый или near-white текст
• Если bg светлый → ТОЛЬКО #1C1814 (тёмный) или #6B5E52 (средний)
• Запрещено: текст #7A6E62 на белом фоне (контраст < 4.5:1)
```

Эти правила вставлять прямо в CSS как комментарий перед секцией стилей.

### Phase 2: Image Pipeline

#### 🚨 КРИТИЧЕСКОЕ ПРАВИЛО: РЕАЛЬНЫЕ ФОТО ДЛЯ ПРОДУКТА/ЛЮДЕЙ

Пользователь явно потребовал:

1. **Для фото продукта (клубника, еда, товары) и людей (фермеры, команда, сборщики) — ТОЛЬКО реальные стоковые фото.** Не AI-генерация.
2. **Источники по приоритету:** Unsplash (прямые ссылки) → Pexels → Wikimedia Commons → image-tool.py
3. **AI-генерация допустима только для:** фоновых/абстрактных изображений, рандомных декоративных картинок
4. **Платная генерация (Kie.ai, Midjourney)** — только с предварительного одобрения пользователя
5. **Для сортов продукции** — найти реальные фото каждого сорта, удалить фон (PNG с прозрачностью), установить на сайт
6. **Для фермы/производства/команды** — искать реальные фото через Яндекс.Карты/Google Maps (скриншоты панорам) или стоки

**Запрещено:** AI-генерация для Hero-фото продукта, фото команд, фото сортов товара. Пользователь сказал: «Если изображение прямо явно показывается клиенту — нужно либо оригинальную фотографию, либо супер-качественную генерацию (только после согласования)».

**Unsplash download pattern:**
```bash
curl -sL -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" \\
  "https://images.unsplash.com/photo-XXXXXXXXXXXXX?w=1200&q=90" \\
  -o /opt/data/images/project/filename.jpg
```

**Wikimedia Commons download pattern:**
```bash
# Get URL from API
URL=$(curl -s "https://commons.wikimedia.org/w/api.php?action=query&titles=File:filename.jpg&prop=imageinfo&iiprop=url&format=json" | python3 -c "import json,sys;d=json.load(sys.stdin);p=list(d['query']['pages'].values())[0];print(p.get('imageinfo',[{}])[0].get('url',''))")
curl -sL -A "Mozilla/5.0" "$URL" -o target.jpg
# Rate limit: max 1 req/2 sec to upload.wikimedia.org
```

**Fallback chain when rate-limited:** Wikimedia commons → Pexels (different endpoint) → keep existing good photos from other sources (it's OK to reuse a good photo in multiple slots).\n\n1. Скачать 3-5 изображений по теме через `image-tool.py`\n2. Сжать ffmpeg → WebP (max 1600px, quality 80)\n3. Сохранить WebP + JPEG fallback (1600px)\n4. **Нарезать квадратные превью 160×160 для карточек услуг/типов** (вместо эмодзи):\n\n```bash\n# Crop to square + resize for card icons\nffmpeg -y -i /opt/data/images/original.jpg \\\n  -vf \"crop=min(iw\\,ih):min(iw\\,ih),scale=160:160\" \\\n  -quality 80 /opt/data/images/crops/card_icon.webp\n```\n\nВ HTML карточки: `<div class=\"icon\"><img src=\"/images/crops/card.webp\" alt=\"\" width=\"40\" height=\"40\" style=\"border-radius:8px;object-fit:cover\"></div>`\n\nКаждая превьюшка весит 1-10KB — не влияет на скорость загрузки.

### Phase 3: HTML Development

**Pixel-art aesthetic:** для ниш развлечения, гейминга, робототехники — см. `references/pixel-art-web-design.md` (шрифт Press Start 2P, прямые углы, пиксельные рамки, 32×32 фавикон).

**Robot Dog Rental competitor analysis:** `references/robot-dog-rental-competitors.md` — разбор l-e-r.ru, rent-robot.ru, robort.ru для быстрого входа в нишу аренды роботов.

**Рекомендуемые шрифты:****
- Заголовки: **Onest** (жирный 800-900) — современный гротеск с характером
- Текст: **Inter** (400-700) — читабельный, нейтральный
- Подключать через Google Fonts: `Onest:wght@400;500;600;700;800;900` + `Inter:wght@400;500;600;700;800;900`

**Дизайн-приёмы для современного/не-шаблонного вида:**
- Oversized типографика (Onest для заголовков)
- Нумерованные секции (`/01`, `/02`) как на Lazarev
- Bento grid с асимметрией
- **Мягкие тени на карточках (box-shadow) вместо бордеров/обводок с краю** — боковые/верхние бордеры на карточках выглядят дёшево, пользователь неоднократно их бракует
- Marquee/бегущая строка для премиум-ощущения
- Grain-текстура поверх страницы (как Linear)
- Разделители секций (hr) — editorial-стиль
- Аккордеон для FAQ, не спойлеры
- Секции разделяются отступами (80-160px), не бордерами
- Карточки ЦА/преимуществ — чистые, с box-shadow и hover-подъёмом, без border-top/border-left акцентных полосок

**Все объявленные CSS-переменные должны быть использованы на видимых элементах.** Если объявил `--terracotta: #C26A4A`, он должен появиться на кнопках, заголовках, бордерах или hover-эффектах. Иначе пользователь заметит «терракот не используется» — дизайн оценят как незавершённый.

#### ⚠️ Broken media-query pitfall

When appending CSS via heredoc, an unclosed `@media { }` block breaks ALL subsequent CSS on desktop. Always verify:
```bash
grep -c '{' frontend.css && grep -c '}' frontend.css  # must be equal
```

### 📸 Card images in sliders: use aspect-ratio

Cards inside sliders are narrow (350-600px). The default `height: 220px; object-fit: cover` crops images to a tiny strip. Override with:

```css
.gbm-slider .bm-card-stack .wp-block-image img,
.gbm-slider-2 .bm-card-stack .wp-block-image img,
.gbm-slider-3 .bm-card-stack .wp-block-image img {
    height: auto !important;
    aspect-ratio: 16/9;
    object-fit: cover;
}
```

### 🖼️ First/last slide — image cropped by padding

Mobile slides have `padding-left: 24px` (first) / `padding-right: 24px` (last). With `object-fit: cover`, the image appears shifted. Fix:

```css
@media (max-width: 781px) {
    .gbm-slider-2.swiper .swiper-slide:first-child .wp-block-image img,
    .gbm-slider-3.swiper .swiper-slide:first-child .wp-block-image img {
        object-position: right center;
    }
    .gbm-slider-2.swiper .swiper-slide:last-child .wp-block-image img,
    .gbm-slider-3.swiper .swiper-slide:last-child .wp-block-image img {
        object-position: left center;
    }
}
```

### 🖼️ Gallery — 2 columns on mobile

```css
@media (max-width: 781px) {
    .wp-block-gallery.has-nested-images {
        grid-template-columns: repeat(2, 1fr) !important;
    }
}
```

## Swiper Sliders — Mobile Offsets for Full-Width Container

When building a slider that should be full-width (container reaches edge-to-edge) but the first/last slides need a visual gap from the screen edge:

**Don't** use CSS padding or margin on the parent — breaks the full-width layout.

**Do** use Swiper's `slidesOffsetBefore` and `slidesOffsetAfter`:

```javascript
var config = {
    slidesPerView: 'auto',
    spaceBetween: 12,
    // Mobile: first slide 24px from left edge, last 24px from right
    slidesOffsetBefore: 24,
    slidesOffsetAfter: 24,
    breakpoints: {
        781: { // Desktop: no offset, slides fill normally
            slidesOffsetBefore: 0,
            slidesOffsetAfter: 0,
            slidesPerView: 1,
            spaceBetween: 0
        }
    }
};
```

**Key pattern:** 
- Set `slidesOffsetBefore/After` in base config (applies on mobile by default)
- Override to `0` in desktop breakpoints
- Container CSS: `width: 100vw; margin-left: calc(-50vw + 50%);` for full-width
- Combine with `slidesPerView: 'auto'` and `width: 75%` on slides for partial next-slide reveal

**⚠️ KNOWN CONFLICT: `slidesOffsetBefore/After` can break full-width on mobile.**

In Swiper's `auto` mode with percentage-width slides, `slidesOffsetBefore`/`slidesOffsetAfter` can cause the slider container to render incorrectly — the container stays full-width but slides don't position properly, making the slider appear to have no full-width effect.

**If Fedor reports "слайдеры не на всю ширину" after using offsets, use this CSS-padding alternative:**

```javascript
// ✅ Alternative without slidesOffsetBefore/After
var base = {
    slidesPerView: 'auto',
    spaceBetween: 12,
    // NO slidesOffsetBefore/After — handled via CSS instead
    breakpoints[781]: {
        slidesPerView: 1,
        spaceBetween: 0
    }
};
```

```css
/* CSS handles edge padding instead of Swiper config */
@media (max-width: 781px) {
    /* Full-width container */
    .gbm-slider.swiper,
    .gbm-slider-2.swiper {
        width: 100vw !important;
        margin-left: calc(-50vw + 50%) !important;
        margin-right: calc(-50vw + 50%) !important;
        max-width: none !important;
        border-radius: 0 !important;
        overflow: hidden !important;  /* CRITICAL: must be hidden, NOT visible */
    }
    /* Padding on swiper-wrapper creates the visual offset */
    .gbm-slider .swiper-wrapper,
    .gbm-slider-2 .swiper-wrapper {
        padding-left: 24px !important;
        padding-right: 24px !important;
    }
    /* Last slide needs extra right margin to match padding */
    .gbm-slider .swiper-slide:last-child,
    .gbm-slider-2 .swiper-slide:last-child {
        margin-right: 24px !important;
    }
}
```

The CSS approach keeps the container at true 100vw while giving the appearance of edge padding via `padding` on `.swiper-wrapper`. No Swiper config conflicts. Test on mobile after applying — the first slide should start ~24px from the left edge.

This works for ALL slider types (single, 2-col, 3-col, mobile-only) without changing container CSS.

**Запрещённые приёмы (просят «не нейросетевой дизайн»):**\n- Bootstrap-подобные карточки с толстыми тенями\n- Generic gradient hero\n- Roboto / Open Sans\n- Сине-белая корпоративная гамма\n- Тёмные темы (если не сказано иного)\n- **Эмодзи / Unicode-символы в качестве иконок** (🎾❤★✈▶♪) — любые. Только inline SVG (Lucide) или Material Icons\n- **Сток-фото** (люди в офисах, рукопожатия, счастливые менеджеры)\n- Эмодзи в качестве аватаров людей (тренеры, клиенты) — непрофессионально\n\n### B2B Extended Sections (optional, for wholesale sites)

Для B2B-сайтов оптовых поставок — после базовых секций добавить.

У этого навыка два референса для разных типов B2B-лендингов:
- `references/b2b-wholesale-site-structure.md` — для **товарного B2B** (салфетки, расходники, хозтовары). Зелёная гамма, каталог продукции, калькулятор доставки, интеграция с маркетплейсами.
- `references/b2b-farm-produce-site-structure.md` — для **сельскохозяйственного B2B** (ягоды, овощи, фрукты). Красная/тёплая гамма, сорта с латинскими названиями, процесс сбора урожая, сезонность май–октябрь, JSON-LD schema.org/Farm.

Выберите подходящий шаблон по типу бизнеса и следуйте его структуре секций.

Общий шаблон для B2B:

**Ozon / Marketplace section**
Если товар продаётся на маркетплейсах (Ozon, Wildberries):
- Заголовок «Также представлены на Ozon»
- Пояснение: малые партии на Ozon с быстрой доставкой, крупные оптом напрямую
- 3 карточки товаров с логотипом Ozon (SVG-синий круг с буквой O), ценой, рейтингом ★4.8

**Customer Reviews**
- 6 отзывов в сетке 3×2 от разных типов бизнеса
- Реалистичные тексты с именами, компаниями, звёздами 5/5, датами
- Отзывы должны отражать разные боли: качество, стабильность, цена, сервис

**Delivery Calculator**
JavaScript-калькулятор с JS-логикой:
- Товар (select), количество (number), адрес (select: СПб / ЛО)
- Логика: СПб бесплатно от 10 упаковок, ЛО бесплатно от 20
- Расчёт суммы по градациям цен
- Сообщение о минимальной партии
- Ссылка на Ozon для малых партий

**SEO Collapsible на карточках товаров**
Под каждой карточкой товара — кнопка «Подробнее о товаре»:
- Раскрывает SEO-текст 100-150 слов
- Описание, преимущества, для каких бизнесов, рекомендации
- Плавное раскрытие через max-height transition

## Quality Steps (Mandatory Before Delivery)\n\n### 🚨 CRITICAL CHECK: Every CSS class must have a rule\n\nBefore any site is shown to the user, verify that **every CSS class used in the HTML has a corresponding CSS rule**. Without this check, the site can have invisible sections, broken layouts, and elements that don't render at all.\n\nDesigner frequently adds class names in HTML (especially for decorative elements like `.hero-bg`, `.hero__berries`, `.hero__overlay`, `.hero__berry--main`) but forgets to write the CSS rules for them. The browser just ignores those classes, and the elements render as unstyled blocks.\n\n**Mandatory check:**\n```bash\n# Extract all unique class names from HTML\nhtml_classes=$(grep -oP 'class="[^"]*"' index.html | grep -oP '(?<=class=")[^"]*' | tr ' ' '\\n' | sed 's/[[:space:]]*//g' | grep -v '^$' | sort -u)\n\n# Extract all unique class selectors from CSS\ncss_classes=$(sed -n '/<style>/,/<\\/style>/p' index.html | grep -oP '\\.\\w[\\w-]*' | sed 's/^\\.//' | sort -u)\n\n# Find missing ones\nfor cls in $html_classes; do\n  if ! echo "$css_classes" | grep -qx "$cls"; then\n    echo "MISSING CSS: .$cls"\n  fi\ndone\n```\n\n**Common offender classes (check these specifically):**\n- `.hero-bg`, `.hero-bg__img`, `.hero-bg__overlay` — background image containers that should be `position:absolute;inset:0;z-index:0`\n- `.hero__berries`, `.hero__berry`, `.hero__berry--main`, `.hero__berry--side` — decorative product images that need proper sizing\n- Any `*--*` BEM modifier pattern — most likely to be forgotten\n- Any overlay/gradient layer — needs `position:absolute` + `inset:0` + `z-index`\n\n**Fix pattern for hero background (the most common missing CSS):**\n```css\n.hero{position:relative;overflow:hidden}\n.hero-bg{position:absolute;inset:0;z-index:0}\n.hero-bg__img{width:100%;height:100%;object-fit:cover;border-radius:0}\n.hero-bg__overlay{position:absolute;inset:0;background:linear-gradient(135deg,rgba(255,245,240,0.92) 0%,rgba(255,245,240,0.5) 60%,rgba(255,245,240,0.1) 100%);border-radius:0}\n.hero__inner{position:relative;z-index:1}\n.hero__berries{flex:1;display:flex;justify-content:center;align-items:flex-end}\n.hero__berry--main{width:clamp(180px,60vw,500px);height:auto;object-fit:contain;border-radius:0}\n@media(min-width:768px){.hero__berry--main{width:clamp(280px,35vw,500px)}}\n.hero__berry--side{display:none}\n@media(min-width:768px){.hero__berry--side{display:block;position:absolute;bottom:40px;width:clamp(80px,12vw,160px);border-radius:0}}\n```\n\n### Golden Rule for Designer\n**Запрещено придумывать дизайн. Разрешено комбинировать лучшее из референсов.**\nПеред каждым экраном: «Почему этот экран хуже, чем на Stripe или Linear?»\nЕсли не можете ответить — дизайн недостаточно хорош.\n\n### 3-Level Reference System\nScout must find **30 references** organized in 3 levels, not just random sites:\n- **Level 1 — Product Design Elite:** Stripe, Linear, Vercel, Notion, Raycast, Resend, Clerk\n- **Level 2 — AI Companies:** OpenAI, Anthropic, Perplexity, Lovable, Cursor\n- **Level 3 — Premium Visual:** Apple, Tesla, Nike\n\nSearch real galleries (SiteInspire, Godly, Land-book, Lapa Ninja, One Page Love).\nSearch real galleries (SiteInspire, Recent/Godly, Land-book, Lapa Ninja, One Page Love).
**Forbidden for Scout (general browsing):** Dribbble, Behance (beautiful but low conversion). Awwwards разрешён ТОЛЬКО в разделе Sites of the Day, НЕ в общих галереях.
Take screenshots of 5-7 best refs via browser_vision for Designer to study.\nTake screenshots of 5-7 best refs via browser_vision for Designer to study.\n\n### QA Testing Protocol\nBefore any result is shown to the user:\n1. **curl all links** — each must return 200\n2. **browser_vision screenshot** — verify layout (mobile + desktop)\n3. **Test forms** — POST to /api/lead doesn't throw 500\n4. **browser_console check** — no JS errors, no 404s\n5. **Verify external access** — not just local curl, but from outside\n\nIf any FAIL → result is blocked. Send "🔴 QA не пройден: [причина]" → fix → re-test.\n\n### Post-fix verification (mandatory)

After fixing any bug reported by user or Critic:

1. **Rebuild + redeploy** — don't just fix locally
2. **Verify ALL page types** — not just the fixed page. Check blog, geo, service pages
3. **Check mobile menu** — `id="mobileMenu"` must exist on every subpage
4. **Check tables render** — blog articles with pipe tables must show proper <table> HTML
5. **browser_console** — zero JS errors on all page types
6. **Give link immediately** — don't ask "where to deploy"

The user (Fyodor) said: "После того как ты что-то сделал, обязательно проверь, что все нормально работает."

### Self-Check Block\nEvery agent must end their response with a checklist:\n```\n✅ Emoji icons: absent (Lucide SVG only)\n✅ Stock photos: absent\n✅ CSS: all HTML classes have rules (grep check passed)\n✅ Self-contained HTML: yes\n✅ Adaptive: mobile-first\n🧪 QA:\n✅ Links: all 200\n✅ Layout: ok (mobile + desktop)\n✅ Forms: work\n✅ Console: clean\n```

### Phase 3a: Common Site Sections

Для сайтов школ, курсов, услуг — **обязательные секции**, добавляемые после «О школе»:

**Курсы / Программы (`#courses`)**
- 6-8 карточек курсов: иконка, название, длительность, размер группы, описание, цена
- Цветная верхняя полоса на каждой карточке (чередовать 2-3 цвета из палитры)
- Ссылка «Записаться →» на форму внизу
- Цена: Onest, зелёный цвет; бесплатные — терракотовый

**Расписание (`#schedule`)**
- Сетка: будни, суббота, воскресенье, запись
- Часы работы, время групп, особенности каждого дня

**Отзывы (`#testimonials`)**
- 3 карточки: звёзды (★★★★★), текст, автор (инициал-аватар + имя + стаж)

**Форма записи с выбором программы**
- Поля: Имя, Телефон, выпадающий список (все разделы курсов)
- Антиспам: honeypot-поле
- После отправки — блок благодарности

**JSON-LD структурированные данные**
```json
{
    "@context": "https://schema.org",
    "@type": "SportsActivityLocation",
    "name": "Название",
    "sport": "Padel",
    "address": { ... },
    "geo": { ... },
    "openingHours": "Mo-Su 07:00-23:00",
    "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Курсы",
        "itemListElement": [
            {"@type":"Offer","name":"Курс","price":"0","priceCurrency":"RUB"}
        ]
    }
}
```
### 🚨 PHP-container deployment (builder container, port 8094)

На этом сервере контейнер `builder` (порт 8094) монтирует `/opt/data/builder` с хоста в `/var/www/html`. Для деплоя статического HTML в builder:

```bash
# 1. Найти правильный путь на хосте
# Хост-путь для builder: /opt/data/builder/ (НЕ /opt/hermes/data/builder/)
# Контейнер Hermes: /opt/data → хост /opt/hermes/data
# Поэтому write_file в /opt/data/builder/ попадает НЕ туда!

# 2. Скопировать через SSH base64 pipe (надёжнее pipe через cat)
base64 /путь/к/файлу.html | ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_rsa root@172.17.0.1 "base64 -d > /opt/data/builder/файл.html"

# 3. Проверить
curl -s --connect-timeout 3 -o /dev/null -w "%{http_code}" "http://91.132.57.16:8094/файл.html"

# 4. Для изображений — скопировать туда же
base64 /путь/к/изображению.jpg | ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_rsa root@172.17.0.1 "base64 -d > /opt/data/builder/изображение.jpg"

# Альтернатива (PHP-контейнер может перехватывать .html → CMS):
# Если PHP возвращает CMS-страницу вместо вашего HTML — файл попал не в тот каталог.
# Проверить размер: curl -s URL | wc -c. Если размер совпадает с исходным — всё ок.
```

**Pitfall — builder container mounts:** контейнер `hermes` имеет `/opt/data` → хост `/opt/hermes/data`. Контейнер `builder` имеет `/opt/data/builder` (хост) → `/var/www/html`. Это РАЗНЫЕ пути. `cp` внутри контейнера Hermes в `/opt/data/builder/` попадает в `/opt/hermes/data/builder/` на хосте, НЕ в `/opt/data/builder/`. Используй SSH base64.

### 🔄 Pixel-reference reconstruction workflow

Когда пользователь (особенно Фёдор или Андрей) присылает скриншоты/референсы:

1. **vision_analyze** с развёрнутым запросом (координаты, размеры, цвета, отступы, шрифты)
2. **Извлечь точные параметры:** цветовая палитра HEX, размеры шрифтов в px, толщина бордеров, border-radius, отступы, ширина колонок
3. **Воспроизвести 1:1** — CSS должен соответствовать референсу с точностью до px
4. **Показать результат** → получить фидбек → исправить → снова показать
5. **Версионирование:** v1, v2, v3, v4 — сохранять каждую версию отдельным файлом

**Фёдор (@fedorkap)** — предпочитает видеть полную картину сразу, pixel-анализ с координатами. Подаёт обратную связь в формате «надо чтобы…» — брать и исправлять, не переспрашивать.

**Hero layout для Фёдора (стандарт):** контент внутри центрированного контейнера 1200px, картинка справа от середины экрана до правого края (50vw, left: auto, right: 0). На мобильных картинка — под текстом на всю ширину. См. `references/hero-split-layout.md` для готового CSS + HTML шаблона.

**Андрей (@mrAndrez)** — предпочитает блочную подачу (один блок = одно сообщение), утверждает последовательно.

# Copy files\nscp index.html root@172.17.0.1:/var/www/site/
scp images/*.webp root@172.17.0.1:/var/www/site/images/

# Fix perms
ssh root@172.17.0.1 "chmod -R 644 /var/www/site/"

# Add Caddy vhost
ssh root@172.17.0.1 'echo "http://site.91.132.57.16.nip.io {
    root * /var/www/site
    file_server
}" >> /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile'
```

### Phase 5: Deploy Verification + Critic Review

**Критический шаг — не пропускать.** Пользователь explicitly сказал: «Никогда не давай недоделанных результатов которые нельзя открыть и посмотреть. Проверяй всегда.»
**🚨 ЗАПОМНИ: всегда проверяй что ссылка открывается в браузере (browser_navigate) перед отправкой пользователю. Не только curl с сервера.**

#### Deployment: give link immediately (mandatory rule)

**After any fix, bug correction, or design iteration — DEPLOY IMMEDIATELY and give the URL.**
Do NOT ask:
- "Куда деплоить?"
- "На какой URL?"
- "Может на другой порт?"

Just do it in one step:
1. Copy files to host (`scp -r`)
2. Update Caddy if needed
3. Fix permissions (`chmod 644 + chown caddy:caddy`)
4. Reload Caddy (`caddy fmt --overwrite && caddy reload`)
5. Verify with curl + browser_navigate
6. **Send link** — `http://91.132.57.16:8088/`

The user said explicitly: "Всегда после исправления сразу давай мне ссылку чтоб я на неё нажал и проверил."

### External Verification Protocol (обязательно)

После scp + caddy reload необходимо проверить, что сайт **действительно доступен снаружи**, а не только локально:

```bash
# 1. Проверить DNS резолвится (публичный DNS, не локальный)
curl -s "https://dns.google/resolve?name=<domain>&type=A" | python3 -c "import json,sys; d=json.load(sys.stdin); print('OK' if d.get('Answer') else 'FAIL')"

# 2. Проверить HTTP 200 через сам сервер (проверка Caddy)
curl -s -o /dev/null -w "local: %{http_code}\n" http://<domain>/

# 3. Проверить доступность порта извне
curl -s -o /dev/null -w "port_check: %{http_code}\n" -H "Host: <domain>" http://<server_ip>/

# 4. Browser snapshot — визуальная проверка структуры (ОБЯЗАТЕЛЬНО)
browser_navigate(url)
browser_snapshot()
browser_console()  # проверить на 404 изображений и JS-ошибки
```

#### Fallback URL (обязательно)

**Всегда предоставлять запасную ссылку** в дополнение к основной:
- Основная: `http://project.91.132.57.16.nip.io`
- Запасная: `http://91.132.57.16:<port>` — порт 8087, если он свободен
- Причины: nip.io может не резолвиться у пользователя, порт 80 часто блокируется провайдерами/мобильными операторами

Использовать для запасного доступа отдельный блок в Caddyfile:
```
http://:8087 {
    root * /var/www/project
    file_server
}
```

#### Critic Review

Перед показом пользователю запустить автоматическую проверку:
```bash
python3 /opt/data/skills/design/design-quality-protocol/scripts/critic.py /путь/к/index.html
```

1. ✅ Проверить HTTP 200 на всех ресурсах (HTML + каждое изображение)
2. ✅ Проверить структуру: все ли секции видны в DOM
3. ✅ Измерить скорость загрузки (`curl -w '%{time_total}'`)
4. ✅ Предоставить **две ссылки**: основную + запасную (порт 8087)
5. ✅ Показать пользователю → ждать фидбек

Если пользователь недоволен:
- Спросить конкретно: цвет, бордеры, расположение, контент
- Не предлагать варианты — сделать новую версию сразу
- Максимум 3-4 итерации

## User preferences (this user)

- **Только светлые тёплые темы.** Никаких тёмных/чёрных тем.
- **Не «нейросетевой»/шаблонный дизайн.** Избегать: generic gradient hero, Roboto, box-shadow, сине-белая гамма.
- **Цвета от ЦА и болей**, а не random palette.
- **Картинки обязательны** — реальные фото, не placeholder'ы.
- **Проверять публичную ссылку** после деплоя, не только локально.
- **Итерации:** пользователь даёт конкретные правки → сразу новая версия.

## WordPress Gutenberg pitfalls

See `references/content-from-client-materials.md` for the content-first pipeline workflow when client provides raw articles/notes as source material.

See `references/wordpress-gutenberg-pitfalls.md` for:
- `.alignfull` handling — blocks should NOT stretch to 100vw unless user asks
- Content editing protocol — never overwrite entire post via `wp post update`
- Docker → WordPress file transfer patterns
- Gutenberg Cover blocks and alignfull
- Editor warning «восстановить контент» causes

## Common pitfalls

- **Карточки с боковыми/верхними бордерами — бракуются пользователем.** Не использовать `border-top: 4px solid` или `::before` с цветной полосой слева на карточках ЦА/преимуществ. Пользователь явно сказал: «Блоки с боковой или верхней обводкой с краю выделенной так делать не надо». Вместо этого — box-shadow и hover-подъём.
- **AI-генерация для продуктовых фото — бракуется.** Пользователь сказал: «Если ты используешь картинки на сайте, где изображён товар или люди, то нужно фотографическое качество». Для Hero, сортов, команды — ТОЛЬКО реальные стоковые фото (Unsplash, Pexels, Wikimedia). AI генерация — только для фоновых/декоративных/абстрактных изображений. Платная генерация — только с предварительного одобрения.
- **Поисковики могут быть заблокированы** — с сервера 91.132.57.16 Яндекс, Google, DuckDuckGo, Bing все блокируют запросы (капча). Для геоданных используй Nominatim OSM напрямую. Для фото — Wikimedia Commons через image-tool.py (работает без ключей), Unsplash прямые ссылки для портретов. Для остального — browser через sandbox.
- **Nominatim OSM: меняй User-Agent** — ставь `-A "Mozilla/5.0 ..."`. При превышении лимита — Access Denied на час.
- **Overpass API возвращает 406** — если Content-Type не указан, используй `--data-urlencode` + `-H "Content-Type: application/x-www-form-urlencoded"`.
- **Обёртка в контейнере, контейнер без портов** — не запускать python http.server в контейнере. Копировать на хост в Caddy.
- **WebP не отображается** — проверить `chmod 644` на файлах. Caddy может читать 644, но не 600.
- **object-fit: cover обрезает товарные фото** — для карточек товаров всегда использовать `object-fit: contain` (плюс `padding` для отступов). `object-fit: cover` только для фоновых/декоративных изображений (hero, баннеры). Пользователь заметит обрезанный товар и скажет «картинка вылезает за рамки».
- **Контраст зелёного + белого текста** — `#0D9E6C` + белый проходит (4.8:1). `#1A7A5C` + белый ещё лучше (5.5:1+).
- **Не заливать один блок зелёным и соседний тоже зелёным** — зелёный использовать ТОЛЬКО на одном блоке на секцию, остальные белые/светлые.
- **После копирования на хост** — всегда `chmod -R 644` для файлов и `chmod 755` для директорий. `chmod 644` для файлов, если Caddy запущен от пользователя www-data (иначе Content-Length: 0). Проверить `ls -la` после копирования.
- **Caddy «http://» префикс обязателен** — когда `auto_https disable_redirects` в глобальной конфигурации, запись `domain.com { ... }` без `http://` работает некорректно (возвращает Content-Length: 0). Правильно: `http://domain.com { ... }`.
- **Изображения для блога** — если реальных 3+ изображений нет, использовать одни и те же фото в разных секциях (это нормально для прототипа).
- **Маркер на карте — точный адрес, не улица целиком** — нельзя ставить точку в середину улицы. Нужен конкретный номер дома. Если адрес неизвестен — спросить у пользователя, иначе карта выглядит неправдоподобно.
- **Все CSS-переменные должны быть задействованы** — после написания стилей проверить: каждый `--color` из `:root` используется хотя бы в одном правиле. Иначе дизайн воспринимается как незавершённый.
- **Cover block: не ставить белый фон (#ffffff) + has-base-color (белый текст)** — текст становится невидимым. Если Cover белый — текст должен быть тёмным. Если текст белый — фон должен быть тёмным/градиентом/с картинкой. Иначе Hero секция выглядит как пустой белый квадрат.
- **Cloudflare блокирует источники дизайн-референсов** — land-book.com и themeforest.net полностью недоступны через browser/terminal (Cloudflare challenge). Не тратить время на повторные попытки. Использовать альтернативы: Recent/Godly, прямые визиты на сайты студий.
- **CSS-in-JS мешает извлечению палитры через grep** — современные WebGL/JS-сайты не хранят hex-цвета в статическом CSS. Использовать browser_vision для визуального анализа цветов, композиции, типографики вместо grep по HTML.
- **WordPress: обновлять страницу с Gutenberg-контентом через файл** — `wp post update 87 --allow-root --post_content="$(cat /tmp/content.html)"`. Не через REST API (401 на application passwords на localhost) и не через --post_content с длинной строкой (shell ломает Gutenberg-разметку). Скопировать файл в контейнер: `docker exec -i wp-demo sh -c "cat > /tmp/content.html" < local_file.html`.
- **Fullscreen overlay scroll-lock: восстановить body на ВСЕХ путях закрытия** — популярный паттерн: при открытии fullscreen/модалки `document.body` получает `position: fixed; top: -scrollY + "px"; overflow: hidden; width: 100%`. При закрытии через кнопку стили очищаются + `scrollTo`. Но если есть **swipe-to-close (touchend)** или **Escape**, на этих путях часто забывают восстановить `position`, `top`, `width` и `scrollTo`. Симптом: скролл страницы не возвращается. **Проверка:** grep по всем обработчикам close/swipe/Escape — каждый должен очищать overflow, position, top, width и вызывать `window.scrollTo(0, _sp)`.
