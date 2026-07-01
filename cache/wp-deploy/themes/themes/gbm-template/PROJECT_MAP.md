# 🗺️ ПОЛНАЯ КАРТА ПРОЕКТА G-Blocks (Gutenberg Blocks Theme)

> **Живой документ.** Обновляется после каждого значимого изменения.
> Перед любым изменением — прочитать этот файл. После изменения — добавить запись в «Историю изменений».

---

## ⚠️ ГЛАВНЫЕ ПРАВИЛА РАБОТЫ

1. Работаем только в `gbm-template/`. Директория `gbm-template_backup/` — резервная, НЕ редактируем.
2. **Перед изменением** → открыть `PROJECT_MAP.md` (этот файл) → понять структуру.
3. **После изменения** → обновить «Историю изменений» в этом файле.
4. Цвета, отступы, радиусы — только из `css/tokens.css`.
5. Новые `pg-*` стили → в `css/blocks/`.
6. UTF-8 без BOM во всех текстовых файлах.
7. PHP-функции — префикс `gbm-template_`.
8. Экранирование: `esc_html()`, `esc_attr()`, `esc_url()`, `wp_kses_post()`.

---

## 1. КОРНЕВЫЕ PHP-ФАЙЛЫ ТЕМЫ

### `functions.php` (1293 строки)
**Назначение:** Главный bootstrap-файл темы. Загружает всё.
**Содержит:**
- Константа `_S_VERSION`
- `gbm-template_setup()` — регистрация theme supports:
  - Текст домен (`gbm-template`), RSS-фиды, title-tag, post-thumbnails
  - Размеры изображений: `gbm-template-blog` (1600×900), `gbm-template-blog-single` (1920×1080)
  - Палитра Gutenberg (editor-color-palette), градиенты
  - Lightbox, custom-spacing, editor-spacing-sizes (XS–XL)
  - Меню: `menu-1` (Primary), `page-sidebar`, `footer-1`, `footer-2`
  - HTML5, custom-background, selective-refresh-widgets, custom-logo
- `gbm-template_get_resolved_editor_palette()` — резолвинг палитры редактора
- `gbm-template_force_editor_palette_settings()` — принудительная палитра
- Enqueue стилей и скриптов (фронт + редактор)
- Регистрация сайдбаров: `sidebar-blog`, `sidebar-page`, `sidebar-wiki`, `sidebar-footer-1`, `sidebar-footer-2`
- Подключение inc-файлов и виджета
- **Wiki Routing System:** `gbm-template_is_wiki_request()`, `gbm-template_is_wiki_context()`, `gbm-template_force_wiki_archive_query()`, `gbm-template_wiki_archive_template()`, `gbm-template_fix_wiki_menu_classes()`, `gbm-template_fix_wiki_menu_link_atts()`
- **Contact Form 7:** отключение autop, отключение CSS
- **Yandex Maps API Key** — хук `gbm-template_yandex_maps_api_key`

### `header.php`
**Назначение:** Шапка сайта.
**Содержит:** DOCTYPE, `<head>`, `wp_head()`, логотип (custom-logo), основное меню (`menu-1`), CTA-кнопки, off-canvas mobile menu trigger.

### `footer.php`
**Назначение:** Футер сайта.
**Содержит:** Бренд-блок, нижняя навигация (меню `footer-1`, `footer-2`), копирайт, `wp_footer()`, закрывающие теги.

### `index.php`
**Назначение:** Главная страница блога и fallback-архив.
**Содержит:** Hero-секцию блога, сетку карточек постов через `template-parts/content.php`, пагинацию.

### `archive.php`
**Назначение:** Архивы блога (категории, теги, таксономии, авторские архивы, даты).
**Содержит:** Заголовок архива, описание, сетку карточек, пагинацию.

### `single.php`
**Назначение:** Страница отдельного поста блога.
**Содержит:** Hero статьи (заголовок, featured image, мета), TOC (Table of Contents), контент, блок автора, сайдбар блога (`sidebar-blog.php`), комментарии.

### `page.php`
**Назначение:** Шаблон обычных страниц WordPress (без сайдбара).
**Содержит:** Контент страницы через `template-parts/content-page.php`, комментарии (если включены).

### `page-landing.php`
**Назначение:** Landing-page шаблон (полноширинный, без сайдбара, минималистичный).
**Содержит:** Контент без боковых колонок, максимальная ширина.

### `page-with-sidebar.php`
**Назначение:** Шаблон «Страница с сайдбаром» (Template Name).
**Содержит:** Контент + сайдбар (`sidebar-page.php`), условный класс `content-layout--no-sidebar`.

### `search.php`
**Назначение:** Страница результатов поиска.
**Содержит:** Заголовок с запросом, карточки через `template-parts/content-search.php`, пагинацию.

### `404.php`
**Назначение:** Страница ошибки 404.
**Содержит:** Сообщение «Страница не найдена», ссылка на главную, форма поиска.

### `comments.php`
**Назначение:** Шаблон комментариев и формы комментариев.
**Содержит:** Список комментариев (`wp_list_comments`), форму, защиту от спама.

### `archive-wiki.php`
**Назначение:** Архив wiki-раздела (кастомный post type «wiki»).
**Содержит:** Заголовок wiki-архива, сетку карточек через `template-parts/content-wiki.php`, пагинацию.

### `single-wiki.php`
**Назначение:** Страница отдельного wiki-материала.
**Содержит:** Контент wiki-статьи, сайдбар wiki (`sidebar-wiki.php`).

### `sidebar.php`
**Назначение:** Основной (дефолтный) сайдбар.
**Содержит:** Динамические виджеты через `dynamic_sidebar()`.

### `sidebar-blog.php`
**Назначение:** Сайдбар блога.
**Содержит:** Карточка автора, архивные виджеты, TOC (sticky на десктопе).

### `sidebar-page.php`
**Назначение:** Сайдбар страниц.
**Содержит:** Меню `page-sidebar` + динамические виджеты.

### `sidebar-wiki.php`
**Назначение:** Сайдбар wiki-раздела.
**Содержит:** Навигацию по wiki + динамические виджеты.

### `style.css`
**Назначение:** Ранее — базовые стили темы. Сейчас — **импорт-хаб** для всех CSS-модулей.
**Содержит:** WordPress-комментарий (Theme Name, Version, etc.), импорты CSS-модулей:
- `css/tokens.css`, `css/reset.css`
- `css/typography.css`, `css/tables.css`, `css/forms.css`, `css/comments.css`
- `css/widgets.css`, `css/media.css`, `css/navigation.css`, `css/footer.css`
- `css/hero.css`, `css/content.css`, `css/layout.css`, `css/utilities.css`
- `css/plugins.css`
- Все блоки из `css/blocks/` (через `@import url()`)

### `style-rtl.css`
**Назначение:** RTL-версия стилей (для языков с письмом справа-налево).

---

## 2. CSS-МОДУЛИ (`css/`)

### `css/tokens.css` (616 строк) 🔑
**Назначение:** **ЕДИНСТВЕННЫЙ источник истины** для всех визуальных параметров.
**Содержит:**
- Шкалы: `--scale-1px`, `--space-step`, `--font-step`, `--radius-step`
- Цветовая архитектура: **brand / accent / neutral / white / black** + успех, инфо, предупреждение, опасность
- Семантические роли: `--bg-base`, `--bg-surface`, `--bg-inverse`, `--text-primary`, `--text-secondary`, `--text-muted`, `--text-inverse`, `--text-on-primary`, `--accent-*`, `--accent-bg-*`
- Типографика: шрифты, размеры h1–h6, вес, line-height, letter-spacing
- Spacing (4px–120px)
- Радиусы: `--radius-sm/md/lg/full`
- Тени: `--shadow-sm/md/lg`
- UI-токены: кнопки, карточки, модалки, бейджи
- Адаптивные токены (desktop / tablet / mobile)

### `css/reset.css`
**Назначение:** CSS-ресет (normalize.css v8.0.1).
**Содержит:** Сброс margin/padding, box-sizing, нормализация элементов.

### `css/typography.css`
**Назначение:** Типографика темы.
**Содержит:** Стили body, h1–h6, параграфы, списки, цитаты, ссылки, код, предварительное форматирование, HR.

### `css/tables.css`
**Назначение:** Стили таблиц.
**Содержит:** Базовые таблицы, zebra-striping, адаптивность, заголовки.

### `css/forms.css`
**Назначение:** Базовые стили форм.
**Содержит:** Input, textarea, select, checkbox, radio, кнопки.

### `css/comments.css`
**Назначение:** Стили комментариев.
**Содержит:** Список комментариев, форма, аватары, мета, вложенность.

### `css/widgets.css`
**Назначение:** Стили виджетов сайдбаров.
**Содержит:** Карточки виджетов, списки, заголовки, календарь, теги.

### `css/media.css`
**Назначение:** Медиа-элементы.
**Содержит:** Изображения, галереи, видео, audio, iframe, caption, responsive media.

### `css/navigation.css`
**Назначение:** Навигация.
**Содержит:** Десктопное меню, выпадающие подменю, accessibility.

### `css/footer.css`
**Назначение:** Футер сайта.
**Содержит:** Сетка футера (бранд + навигация + копирайт), адаптив.

### `css/hero.css`
**Назначение:** Hero-секции внутренних страниц.
**Содержит:** Page-hero (заголовок, подзаголовок, breadcrumbs, фоновое изображение), адаптив.

### `css/content.css`
**Назначение:** Базовый контентный слой.
**Содержит:** Entry-content, выравнивание, отступы контента.

### `css/layout.css`
**Назначение:** Основные layout-сетки.
**Содержит:** Контейнеры, grid-системы (content + sidebar), flex-утилиты, z-index.

### `css/utilities.css`
**Назначение:** Утилитарные классы.
**Содержит:** Спрятать/показать, выравнивания, отступы, цвета, типографика, flex/grid хелперы.

### `css/plugins.css`
**Назначение:** Плагинные интеграции.
**Содержит:** CF7, Jetpack, другие плагины — переопределения и стили.

### Специализированные CSS-модули:

#### `css/blog-layout.css`
**Назначение:** Layout блога и архивов.
**Содержит:** Hero блога (тёмный), сетка карточек, карточка поста, single article, TOC, author card.

#### `css/page-layout.css`
**Назначение:** Layout обычных страниц.
**Содержит:** Контент страниц, page-with-sidebar layout.

#### `css/wiki-layout.css`
**Назначение:** Layout wiki-раздела.
**Содержит:** Wiki-контент, карточки, навигация.

#### `css/gutenberg-styles.css`
**Назначение:** Gutenberg-стили на фронте.
**Содержит:** Карточки, section-классы, quote/pullquote, accordion, swiper-слайдеры, все базовые блоки.

#### `css/gutenberg-editor.css`
**Назначение:** Editor-only стили Gutenberg.
**Содержит:** Кастомизация панелей, превью блоков в редакторе.

#### `css/content-components.css`
**Назначение:** Повторяемые контентные компоненты.
**Содержит:** Card, widget, badge, breadcrumbs, списки.

#### `css/form-controls.css`
**Назначение:** Формы и элементы ввода (расширенные).
**Содержит:** Validation, field groups, сложные компоненты форм.

#### `css/cf7-styles.css`
**Назначение:** Стили Contact Form 7.
**Содержит:** Кастомизация CF7, расположение полей, кнопка, сообщения.

#### `css/off-canvas-menu.css`
**Назначение:** Мобильное off-canvas меню.
**Содержит:** Анимация выезда, затемнение фона, кнопка закрытия.

#### `css/callback-widget.css`
**Назначение:** Стили виджета обратного звонка.
**Содержит:** Кнопка звонка, поп-ап форма, анимации.

#### `css/customizer-controls.css`
**Назначение:** Стили контролов Customizer.
**Содержит:** Кастомизация панелей, полей, color pickers.

#### `css/gallery-lightbox.css`
**Назначение:** Стили лайтбокса.
**Содержит:** Модальное окно, затемнение, навигация, подписи.

#### `css/gallery-lightbox-overrides.css`
**Назначение:** Переопределение стилей лайтбокса (исправление конфликтов).

---

## 3. CSS-БЛОКИ GUTENBERG (`css/blocks/`)

### `css/blocks/hero.css`
**Назначение:** Hero-блок и hero-mainpage.
**Содержит:** Главный hero (фон, оверлей, заголовок, CTA), hero для внутренних страниц.

### `css/blocks/trust.css`
**Назначение:** Блок метрик/доверия `pg-trust`.
**Содержит:** Сетка метрик, анимированные счётчики, адаптив.

### `css/blocks/services.css`
**Назначение:** Карточки услуг `pg-services`.
**Содержит:** Сетка услуг, карточки (иконка, заголовок, описание), hover-эффекты.

### `css/blocks/media-text.css`
**Назначение:** Media-text секции.
**Содержит:** Layout «изображение слева/справа», адаптивное перестроение.

### `css/blocks/steps-list.css` (ранее steps.css)
**Назначение:** Вертикальные шаги `pg-steps-list` с CSS-нумерацией.
**Содержит:** Counter-based нумерацию, разделители, вертикальный список.

### `css/blocks/reviews.css`
**Назначение:** Отзывы `pg-reviews`.
**Содержит:** Сетка отзывов, карточка (фото, имя, текст, рейтинг), слайдер-режим.

### `css/blocks/faq.css`
**Назначение:** FAQ и аккордеон.
**Содержит:** Вопросы/ответы, анимация раскрытия, индикаторы.

### `css/blocks/details.css`
**Назначение:** Стилизованные HTML5 `<details>` / `<summary>`.
**Содержит:** Кастомные маркеры, анимация.

### `css/blocks/tables.css`
**Назначение:** Стили таблиц.
**Содержит:** Границы, zebra-striping, адаптивность, заголовки.

---

## 4. PHP-INCLUDES (`inc/`)

### `inc/gutenberg.php` 🔑
**Назначение:** Ядро Gutenberg-интеграции.
**Содержит:**
- `gbm-template_get_color_palette()` — палитра редактора (slug → CSS-переменная)
- `gbm-template_get_gradient_presets()` — градиенты
- Регистрация editor assets
- Shared block styles (фронт + редактор)
- Wide/full-width поддержка
- Регистрация кастомных блоков
- Фильтры разрешённых блоков
- Генерация динамических стилей из Customizer

### `inc/template-tags.php` (505 строк)
**Назначение:** Template tags для шаблонов.
**Содержит:**
- `gbm-template_posted_on()`, `gbm-template_posted_by()` — дата/автор
- `gbm-template_entry_footer()` — категории, теги, комментарии
- `gbm-template_post_thumbnail()` — featured image с fallback
- `gbm-template_get_default_hero_image()` — URL дефолтного hero
- `gbm-template_get_blog_hero_image()` — URL blog hero
- `gbm-template_get_attachment_hero_image_url()` — URL hero из attachment
- `gbm-template_get_context_hero_image_url()` — URL hero по контексту
- `gbm-template_get_single_post_toc_data()` — извлечение H2 для TOC
- `gbm-template_render_breadcrumbs()` — вывод хлебных крошек
- `gbm-template_render_page_hero()` — вывод hero для внутренних страниц

### `inc/template-functions.php`
**Назначение:** Вспомогательные функции для шаблонов.
**Содержит:** Body classes, post classes, активный сайдбар, layout-утилиты.

### `inc/custom-header.php`
**Назначение:** Поддержка custom header.
**Содержит:** Регистрация изображения шапки, размеры, параметры.

### `inc/customizer.php`
**Назначение:** Интеграция с WordPress Customizer.
**Содержит:**
- Панели: цвета, типографика, layout
- Настройки цветов (brand, accent, neutral, white, black, success, info, warning, danger)
- Выбор шрифтов (заголовки + текст)
- Настройки layout (ширина контента, отступы)
- Динамическая генерация CSS-переменных
- Zen Colors Policy (только из палитры темы)

### `inc/seo.php` (495 строк)
**Назначение:** SEO-функции темы.
**Содержит:**
- `gbm-template_cleanup_wp_head()` — удаление лишнего из `<head>`
- `gbm-template_disable_wp_embed()` — отключение embeds
- `gbm-template_get_current_url()` — чистый URL
- `gbm-template_get_canonical_url()` — канонический URL
- `gbm-template_get_meta_description()` — мета-описание
- `gbm-template_print_seo_meta()` — вывод meta-тегов
- `gbm-template_wp_robots()` — robots meta для 404, поиска, attachment
- `gbm-template_get_breadcrumb_items()` — генерация breadcrumbs
- `gbm-template_print_schema()` — JSON-LD: Organization, WebSite, BreadcrumbList, Article

### `inc/jetpack.php` (67 строк)
**Назначение:** Совместимость с Jetpack.
**Содержит:** Infinite Scroll, responsive videos, content options.

---

## 5. JAVASCRIPT (`js/`)

### `js/gutenberg-scripts.js` 🔑
**Назначение:** Фронтовая логика Gutenberg-блоков.
**Содержит:** Progress bar, accordion, native rails, Swiper slider, Intersection Observer.

### `js/navigation.js`
**Назначение:** Десктопная навигация.
**Содержит:** Выпадающие подменю, клавиатурная навигация, ARIA.

### `js/off-canvas-menu.js`
**Назначение:** Мобильное off-canvas меню.
**Содержит:** Открытие/закрытие, блокировка скролла, Escape/click outside.

### `js/customizer.js`
**Назначение:** Live-preview в Customizer.
**Содержит:** Обновление CSS-переменных в реальном времени.

### `js/callback-widget.js`
**Назначение:** Виджет обратного звонка.
**Содержит:** Поп-ап, AJAX-отправка, валидация телефона.

### `js/gallery-lightbox.js`
**Назначение:** Лайтбокс для галерей.
**Содержит:** Модальное окно, навигация, swipe на мобильных.

---

## 6. TEMPLATE PARTS (`template-parts/`)

### `template-parts/content.php`
**Назначение:** Карточка поста в ленте + полный контент single.
**Содержит:** Featured image, заголовок, excerpt, полный контент, мета.

### `template-parts/content-none.php`
**Назначение:** Fallback «Ничего не найдено».
**Содержит:** Сообщение + форма поиска.

### `template-parts/content-page.php`
**Назначение:** Partial контента страницы.
**Содержит:** Заголовок, featured image, полный контент.

### `template-parts/content-search.php`
**Назначение:** Карточка в результатах поиска.
**Содержит:** Заголовок, excerpt с подсветкой, ссылка.

### `template-parts/content-wiki.php`
**Назначение:** Карточка wiki-материала.
**Содержит:** Заголовок, excerpt, ссылка.

---

## 7. WIDGET (`widget/`)

### `widget/callback-widget.php`
**Назначение:** Кастомный WordPress Widget «Обратный звонок».
**Содержит:** Класс `Callback_Widget` (extends `WP_Widget`), форму в админке, вывод на фронте (кнопка + поп-ап форма с AJAX).

---

## 8. ИЗОБРАЖЕНИЯ (`images/`)

| Файл | Назначение |
|------|-----------|
| `images/hero.webp` | Единая hero-обложка темы (основной визуал) |
| `images/hero-1920.webp` | Hero-обложка 1920px (альтернативный размер) |
| `images/noimage.webp` | Fallback для карточек без featured image |
| `images/blog.webp` | Hero-изображение для блога |
| `images/blog-1920.webp` | Blog hero 1920px (альтернативный размер) |
| `images/petr_graf_avatar.webp` | Аватар автора |

---

## 9. ИНСТРУМЕНТЫ (`tools/`)

### `tools/check-encoding.ps1`
**Назначение:** PowerShell-скрипт проверки кодировки.
**Содержит:** Проверка PHP, CSS, JS, MD файлов на UTF-8 BOM и корректность кириллицы.

---

## 10. ЯЗЫКИ (`languages/`)

| Файл | Назначение |
|------|-----------|
| `languages/gbm-template.pot` | POT-файл переводов (шаблон для .po/.mo) |
| `languages/readme.txt` | Описание структуры переводов |

---

## 11. КОНФИГУРАЦИОННЫЕ ФАЙЛЫ

| Файл | Назначение |
|------|-----------|
| `.editorconfig` | Отступы, кодировки, переносы строк |
| `.eslintrc` | ESLint для JavaScript |
| `.stylelintrc.json` | Stylelint для CSS |
| `composer.json` | PHP-зависимости (PHPCS, WPCS) |
| `package.json` | Node.js-зависимости (`@wordpress/scripts`, `node-sass`, `rtlcss`, `dir-archiver`) |
| `phpcs.xml.dist` | PHP CodeSniffer (WordPress Coding Standards) |
| `readme.txt` | Описание темы для WordPress.org |
| `LICENSE` | GPL-2.0-or-later |
| `screenshot.png` | Скриншот темы (1200×900) |
| `before_files.txt` | Список файлов до изменений (архив) |

---

## 12. ПЛАГИН РЕДАКТОРА (внешний)

### `plugins/gbm-template-block-modes/gbm-template-block-modes.php`
**Назначение:** WordPress-плагин для режимов блоков Gutenberg.
**Содержит:** Регистрация БД, UI выбора режима, хранение в className.

### `plugins/gbm-template-block-modes/assets/editor.js`
**Назначение:** Editor UI плагина.
**Содержит:** Интерфейс выбора режимов, миграция `data-acet-mobile-mode`.

---

## 13. ВНЕТЕМОВЫЕ ФАЙЛЫ

### `fedor2.html`
**Назначение:** Отдельный HTML-лендинг «ФЁДОР — Tennis · Power Coach».
**НЕ является частью WordPress-шаблона.** Полноценная HTML-страница (1449 строк) со встроенными стилями/скриптами.

---

## 14. АРХИТЕКТУРА CSS (схема подключения)

```
style.css (WordPress-комментарий + @import)
├── css/tokens.css              ← Токены (цвета, шрифты, spacing)
├── css/reset.css               ← Нормализация
├── css/typography.css          ← Типографика
├── css/tables.css              ← Таблицы
├── css/forms.css               ← Базовые формы
├── css/comments.css            ← Комментарии
├── css/widgets.css             ← Виджеты
├── css/media.css               ← Медиа
├── css/navigation.css          ← Навигация
├── css/footer.css              ← Футер
├── css/hero.css                ← Page-hero
├── css/content.css             ← Entry content
├── css/layout.css              ← Layout-сетки
├── css/utilities.css           ← Утилиты
├── css/plugins.css             ← Плагины
├── css/blog-layout.css         ← Блог
├── css/page-layout.css         ← Страницы
├── css/wiki-layout.css         ← Wiki
├── css/gutenberg-styles.css    ← Gutenberg фронт
├── css/gutenberg-editor.css    ← Gutenberg редактор
├── css/content-components.css  ← Компоненты
├── css/form-controls.css       ← Расширенные формы
├── css/cf7-styles.css          ← CF7
├── css/off-canvas-menu.css     ← Off-canvas
├── css/callback-widget.css     ← Callback
├── css/customizer-controls.css ← Customizer
├── css/gallery-lightbox.css    ← Лайтбокс
├── css/gallery-lightbox-overrides.css ← Override
└── css/blocks/                 ← Блоки Gutenberg
    ├── hero.css
    ├── trust.css
    ├── services.css
    ├── media-text.css
    ├── steps-list.css
    ├── reviews.css
    ├── faq.css
    ├── details.css
    └── tables.css
```

---

## 15. ДОПОЛНИТЕЛЬНЫЕ ФАЙЛЫ

### `template_map.md` (старая карта, 462 строки)
**Назначение:** Предыдущая версия карты проекта. Содержит описание до модульной реорганизации CSS. После создания `PROJECT_MAP.md` считается архивным.

### `TEMPLATE_WORKFLOW.md` (350 строк) 📋
**Назначение:** Регламент работы с шаблоном — обязательный документ.
**Содержит:** Правила кодировки, цвета через токены, типографика, добавление CSS/JS/PHP, Zen Colors Policy, техпроверки, финальный проход перед деплоем, порядок действий, категорические запреты.

---

## 16. КАНОНИЧЕСКИЕ ПРИНЦИПЫ

1. **Токены — единый источник истины:** все цвета, радиусы, spacing — из `css/tokens.css`
2. **Нет хардкода:** цвета не пишем hex/rgb/hsl вне токенов
3. **Нет дублирования переменных:** не создаём новую, если подходит существующая
4. **Заголовки:** `var(--header-font-family)`, `font-weight: 400`
5. **Выбор режима блока:** в `className`, не в `data-*`
6. **Swiper slider:** живёт в теме, не в плагине
7. **Префиксы:** PHP-функции — `gbm-template_`, CSS-классы — `pg-` для блоков

---

## 17. ИСТОРИЯ ИЗМЕНЕНИЙ

| Дата | Изменение | Автор |
|------|----------|-------|
| 25.05.2026 | Создан `PROJECT_MAP.md` — полная карта проекта с описанием каждого файла, архитектурой CSS, принципами. Включает все модули после реорганизации CSS. | Cline |
| 25.05.2026 | **Исправление меню:** восстановлен отсутствовавший `css/tokens.css`. Файл скопирован из бэкапа (`gbm-template_backup/css/tokens.css`). Без него не загружались CSS-переменные (--main-color, --site-header-link-color, --dropdown-bg и др.), из-за чего меню теряло все стили. | Cline |

---

> **Обновляйте этот файл после каждого значимого изменения!**
> Формат записи: `| ДД.ММ.ГГГГ | Краткое описание изменений | Автор |`