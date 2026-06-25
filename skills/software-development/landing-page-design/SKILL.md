---
name: landing-page-design
description: |-
  Iterative landing page design with multi-agent workflow: Scout research → audience analysis → color palette → image sourcing/compression → HTML with contrast rules → Caddy deployment → Critic review → feedback loop.
  NOT about generic HTML/CSS — this is the full DESIGN-LED pipeline: research-driven palette, image-first layout, multi-round refinement.
tags: [design, landing-page, web-design, color-scheme, images, caddy, deployment]
related_skills: [image-sourcing, multi-agent-system, web-dashboard-development, vision-provider-configuration]
---

# Landing Page Design — Iterative pipeline

## Overview

Полный конвейер создания лендинга от исследования до деплоя по Design Quality Standards v1.0. Работает через мультиагентную систему (Scout → Designer → Chief Programmer → Critic).

**Design Quality Standards v1.0 в силе.** Перед началом работы загрузить `design-quality-standards` skill для: Reference Discovery (20 референсов), Design DNA, 50-балльной Critic системы, антипаттернов, Conversion First Design.

## When to use this skill

- Нужно создать лендинг с нуля (не дашборд, не админка)
- Есть дизайн-референсы или нужно их найти
- Нужно подобрать цвета под целевую аудиторию
- Нужны реальные изображения (не stock-заглушки)
- Требуется несколько итераций улучшения дизайна
- Пользователь отверг предыдущую версию как «нейросетевую/шаблонную»

## Modes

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

Для B2B-сайтов оптовых поставок — см. структуру в `references/b2b-wholesale-site-structure.md` (секции, цвета, ценообразование).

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

Запустить Scout на исследование топовых дизайнов:

```bash
# Цель: найти 3-5 лучших сайтов для вдохновения
# Источники: Awwwards SOTD, Lazarev, Linear, Lusion, Unseen Studio
# Анализировать: цвета, типографику, бордеры, лейауты, анимации
```

Ключевые вопросы к Scout:
- Какие цвета доминируют в нише ЦА?
- Какие дизайн-приёмы (bento, marquee, grain, video-bg) актуальны в 2026?
- Как обработаны карточки и бордеры (тени vs рамки vs flat)?
- Какие шрифтовые пары используются?

**Референсы для проверки (2026):**
- `https://www.awwwards.com/websites/sites_of_the_day/`
- `https://www.lazarev.agency/`
- `https://linear.app/`
- `https://lusion.co/`
- `https://monogrid.com/`
- `https://versett.com/`

### Phase 1: Define Color Palette

Цвета выбираются **от ЦА и их болей**, а не от личных предпочтений.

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

### Phase 2: Image Pipeline (см. image-sourcing skill)\n\n1. Скачать 3-5 изображений по теме через `image-tool.py`\n2. Сжать ffmpeg → WebP (max 1600px, quality 80)\n3. Сохранить WebP + JPEG fallback (1600px)\n4. **Нарезать квадратные превью 160×160 для карточек услуг/типов** (вместо эмодзи):\n\n```bash\n# Crop to square + resize for card icons\nffmpeg -y -i /opt/data/images/original.jpg \\\n  -vf \"crop=min(iw\\,ih):min(iw\\,ih),scale=160:160\" \\\n  -quality 80 /opt/data/images/crops/card_icon.webp\n```\n\nВ HTML карточки: `<div class=\"icon\"><img src=\"/images/crops/card.webp\" alt=\"\" width=\"40\" height=\"40\" style=\"border-radius:8px;object-fit:cover\"></div>`\n\nКаждая превьюшка весит 1-10KB — не влияет на скорость загрузки.

### Phase 3: HTML Development

**Рекомендуемые шрифты:**
- Заголовки: **Onest** (жирный 800-900) — современный гротеск с характером
- Текст: **Inter** (400-700) — читабельный, нейтральный
- Подключать через Google Fonts: `Onest:wght@400;500;600;700;800;900` + `Inter:wght@400;500;600;700;800;900`

**Дизайн-приёмы для современного/не-шаблонного вида:**
- Oversized типографика (Onest для заголовков)
- Нумерованные секции (`/01`, `/02`) как на Lazarev
- Bento grid с асимметрией
- Тонкие бордеры (1px) вместо теней (тени = generic/шаблонно)
- Цветные верхние бордеры на карточках (каждый свой цвет)
- Marquee/бегущая строка для премиум-ощущения
- Grain-текстура поверх страницы (как Linear)
- Разделители секций (hr) — editorial-стиль
- Аккордеон для FAQ, не спойлеры

**Все объявленные CSS-переменные должны быть использованы на видимых элементах.** Если объявил `--terracotta: #C26A4A`, он должен появиться на кнопках, заголовках, бордерах или hover-эффектах. Иначе пользователь заметит «терракот не используется» — дизайн оценят как незавершённый.

**Запрещённые приёмы (просят «не нейросетевой дизайн»):**\n- Bootstrap-подобные карточки с толстыми тенями\n- Generic gradient hero\n- Roboto / Open Sans\n- Сине-белая корпоративная гамма\n- Тёмные темы (если не сказано иного)\n- **Эмодзи / Unicode-символы в качестве иконок** (🎾❤★✈▶♪) — любые. Только inline SVG (Lucide) или Material Icons\n- **Сток-фото** (люди в офисах, рукопожатия, счастливые менеджеры)\n- Эмодзи в качестве аватаров людей (тренеры, клиенты) — непрофессионально\n\n### B2B Extended Sections (optional, for wholesale sites)

Для B2B-сайтов оптовых поставок — после базовых секций добавить:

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

## Quality Steps (Mandatory Before Delivery)\n\n### 🚨 CRITICAL CHECK: Every CSS class must have a rule\n\nBefore any site is shown to the user, verify that **every CSS class used in the HTML has a corresponding CSS rule**. Without this check, the site can have invisible sections, broken layouts, and elements that don't render at all.\n\nDesigner frequently adds class names in HTML (especially for decorative elements like `.hero-bg`, `.hero__berries`, `.hero__overlay`, `.hero__berry--main`) but forgets to write the CSS rules for them. The browser just ignores those classes, and the elements render as unstyled blocks.\n\n**Mandatory check:**\n```bash\n# Extract all unique class names from HTML\nhtml_classes=$(grep -oP 'class="[^"]*"' index.html | grep -oP '(?<=class=")[^"]*' | tr ' ' '\\n' | sed 's/[[:space:]]*//g' | grep -v '^$' | sort -u)\n\n# Extract all unique class selectors from CSS\ncss_classes=$(sed -n '/<style>/,/<\\/style>/p' index.html | grep -oP '\\.\\w[\\w-]*' | sed 's/^\\.//' | sort -u)\n\n# Find missing ones\nfor cls in $html_classes; do\n  if ! echo "$css_classes" | grep -qx "$cls"; then\n    echo "MISSING CSS: .$cls"\n  fi\ndone\n```\n\n**Common offender classes (check these specifically):**\n- `.hero-bg`, `.hero-bg__img`, `.hero-bg__overlay` — background image containers that should be `position:absolute;inset:0;z-index:0`\n- `.hero__berries`, `.hero__berry`, `.hero__berry--main`, `.hero__berry--side` — decorative product images that need proper sizing\n- Any `*--*` BEM modifier pattern — most likely to be forgotten\n- Any overlay/gradient layer — needs `position:absolute` + `inset:0` + `z-index`\n\n**Fix pattern for hero background (the most common missing CSS):**\n```css\n.hero{position:relative;overflow:hidden}\n.hero-bg{position:absolute;inset:0;z-index:0}\n.hero-bg__img{width:100%;height:100%;object-fit:cover;border-radius:0}\n.hero-bg__overlay{position:absolute;inset:0;background:linear-gradient(135deg,rgba(255,245,240,0.92) 0%,rgba(255,245,240,0.5) 60%,rgba(255,245,240,0.1) 100%);border-radius:0}\n.hero__inner{position:relative;z-index:1}\n.hero__berries{flex:1;display:flex;justify-content:center;align-items:flex-end}\n.hero__berry--main{width:clamp(180px,60vw,500px);height:auto;object-fit:contain;border-radius:0}\n@media(min-width:768px){.hero__berry--main{width:clamp(280px,35vw,500px)}}\n.hero__berry--side{display:none}\n@media(min-width:768px){.hero__berry--side{display:block;position:absolute;bottom:40px;width:clamp(80px,12vw,160px);border-radius:0}}\n```\n\n### Golden Rule for Designer\n**Запрещено придумывать дизайн. Разрешено комбинировать лучшее из референсов.**\nПеред каждым экраном: «Почему этот экран хуже, чем на Stripe или Linear?»\nЕсли не можете ответить — дизайн недостаточно хорош.\n\n### 3-Level Reference System\nScout must find **30 references** organized in 3 levels, not just random sites:\n- **Level 1 — Product Design Elite:** Stripe, Linear, Vercel, Notion, Raycast, Resend, Clerk\n- **Level 2 — AI Companies:** OpenAI, Anthropic, Perplexity, Lovable, Cursor\n- **Level 3 — Premium Visual:** Apple, Tesla, Nike\n\nSearch real galleries (SiteInspire, Godly, Land-book, Lapa Ninja, One Page Love).\n**Forbidden:** Awwwards, Dribbble, Behance (beautiful but low conversion).\nTake screenshots of 5-7 best refs via browser_vision for Designer to study.\n\n### QA Testing Protocol\nBefore any result is shown to the user:\n1. **curl all links** — each must return 200\n2. **browser_vision screenshot** — verify layout (mobile + desktop)\n3. **Test forms** — POST to /api/lead doesn't throw 500\n4. **browser_console check** — no JS errors, no 404s\n5. **Verify external access** — not just local curl, but from outside\n\nIf any FAIL → result is blocked. Send "🔴 QA не пройден: [причина]" → fix → re-test.\n\n### Post-fix verification (mandatory)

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
# Copy files
scp index.html root@172.17.0.1:/var/www/site/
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

Перед показом пользователю:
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

## Common pitfalls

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
