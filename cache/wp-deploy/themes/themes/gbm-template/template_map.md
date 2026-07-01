# 🗺️ Полная карта проекта G-Blocks

> **Живая карта шаблона `gbm-template`.**
> Обновляем этот файл после каждого заметного изменения, чтобы всегда понимать:
> - где лежит логика темы;
> - какие файлы считаются системными;
> - что вынесено в плагин;
> - где искать фронтовый JS, Gutenberg-слой и блог.

---

## ⚠️ Главные правила

- Работаем только в `gbm-template/`.
- Резервные копии не трогаем: `gbm-template_backup/`.
- Цвета, отступы, радиусы и размеры берём из `css/tokens.css`.
- Новые `pg-*` стили по возможности держим в `css/blocks/`.
- Цвета, заданные в Gutenberg, не должны ломаться фронтовыми override-правилами.
- Пользовательские строки в PHP, JS, CSS и Markdown держим в UTF-8.

---

## 📁 КОРЕНЬ ТЕМЫ (корневые PHP-шаблоны)

### `functions.php`
**Назначение:** Главный bootstrap-файл темы.
**Содержит:**
- Константу `_S_VERSION` (версия темы).
- Подключение `inc/gutenberg.php` и `inc/seo.php`.
- `gbm-template_setup()` — регистрация всех theme supports:
  - Переводы (`load_theme_textdomain`).
  - RSS-фиды, title-tag, post-thumbnails.
  - Размеры изображений: `gbm-template-blog` (1600×900), `gbm-template-blog-single` (1920×1080).
  - Палитра Gutenberg (`editor-color-palette`) и градиенты.
  - Lightbox, custom-spacing, editor-spacing-sizes (XS–XL).
  - Меню: `menu-1` (Primary), `page-sidebar`, `footer-1`, `footer-2`.
  - HTML5 support, custom-background, selective-refresh-widgets, custom-logo.
- `gbm-template_get_resolved_editor_palette()` — резолвинг палитры редактора из Customizer/токенов.
- `gbm-template_force_editor_palette_settings()` — принудительная палитра в редакторе.
- Enqueue скриптов и стилей (фронт + редактор).
- Регистрация сайдбаров и виджетов.
- Подключение `inc/template-tags.php`, `inc/template-functions.php`, `inc/custom-header.php`, `inc/customizer.php`, `inc/jetpack.php`.
- Подключение виджета `widget/callback-widget.php`.
- Кастомные хуки и фильтры темы.

### `header.php`
**Назначение:** Шапка сайта.
**Содержит:** DOCTYPE, `<head>`, wp_head(), логотип (custom-logo), основное меню (`menu-1`), CTA-кнопки, off-canvas mobile menu trigger.

### `footer.php`
**Назначение:** Футер сайта.
**Содержит:** Бренд-блок, нижняя навигация (меню `footer-1` и `footer-2`), копирайт, wp_footer(), закрывающие теги.

### `index.php`
**Назначение:** Главная страница блога и fallback-архив (когда нет специализированного шаблона).
**Содержит:** hero-секцию блога, сетку карточек постов через `template-parts/content.php`, пагинацию.

### `archive.php`
**Назначение:** Архивы блога (категории, теги, таксономии, авторские архивы, архивы по датам).
**Содержит:** Заголовок архива, описание, сетку карточек, пагинацию.

### `single.php`
**Назначение:** Страница отдельного поста блога.
**Содержит:** Hero статьи (заголовок, featured image, мета-информация), TOC (Table of Contents), контент статьи, блок автора, сайдбар блога (`sidebar-blog.php`), комментарии.

### `page.php`
**Назначение:** Шаблон обычных страниц WordPress (без сайдбара).
**Содержит:** Контент страницы через `template-parts/content-page.php`, комментарии (если включены).

### `page-landing.php`
**Назначение:** Landing-page шаблон (полноширинный, без сайдбара, минималистичный).
**Содержит:** Контент страницы без боковых колонок, максимальная ширина.

### `page-with-sidebar.php`
**Назначение:** Шаблон страницы с сайдбаром (Template Name: «Страница с сайдбаром»).
**Содержит:** Контент страницы + сайдбар страницы (`sidebar-page.php`), условный класс `content-layout--no-sidebar` при отсутствии меню в `page-sidebar`.

### `search.php`
**Назначение:** Страница результатов поиска.
**Содержит:** Заголовок с поисковым запросом, карточки результатов через `template-parts/content-search.php`, пагинацию.

### `404.php`
**Назначение:** Страница ошибки 404.
**Содержит:** Сообщение «Страница не найдена», ссылку на главную, форму поиска.

### `comments.php`
**Назначение:** Шаблон комментариев и формы комментариев.
**Содержит:** Список комментариев (wp_list_comments), форму комментариев, защиту от спама.

### `archive-wiki.php`
**Назначение:** Архив wiki-раздела (кастомный post type «wiki»).
**Содержит:** Заголовок wiki-архива, сетку wiki-карточек через `template-parts/content-wiki.php`, пагинацию.

### `single-wiki.php`
**Назначение:** Страница отдельного wiki-материала.
**Содержит:** Контент wiki-статьи, сайдбар wiki (`sidebar-wiki.php`).

### `sidebar.php`
**Назначение:** Основной (дефолтный) сайдбар.
**Содержит:** Динамические виджеты через `dynamic_sidebar()`.

### `sidebar-blog.php`
**Назначение:** Сайдбар блога.
**Содержит:** Карточку автора, архивные виджеты (категории, теги, последние посты), TOC (на десктопе sticky).

### `sidebar-page.php`
**Назначение:** Сайдбар страниц.
**Содержит:** Меню `page-sidebar` и динамические виджеты.

### `sidebar-wiki.php`
**Назначение:** Сайдбар wiki-раздела.
**Содержит:** Навигацию по wiki и динамические виджеты.

### `style.css`
**Назначение:** Базовый слой темы + обязательный WordPress-комментарий (Theme Name, Description, Version, etc.).
**Содержит:** Общий layout, стили header, footer, типографический каркас, базовые стили body.

### `style-rtl.css`
**Назначение:** RTL-версия стилей (для языков с письмом справа-налево).
**Содержит:** Сгенерированные RTL-правила.

---

## 📁 CSS (стили)

### `css/tokens.css`
**Назначение:** 🔑 **Главный файл токенов темы** — единый источник истины для всех визуальных параметров.
**Содержит (616 строк):**
- Базовые шкалы: `--scale-1px`, `--space-step`, `--font-step`, `--radius-step`.
- Цветовую архитектуру: **brand / accent / neutral / white / black** + статусные цвета (success, info, warning, danger).
- Семантические роли: `--bg-base`, `--bg-surface`, `--bg-inverse`, `--text-primary`, `--text-secondary`, `--text-muted`, `--text-inverse`, `--text-on-primary`.
- Акцентные производные: `--accent-soft`, `--accent-border`, `--accent-bg-soft`, `--accent-bg-muted`.
- Типографику: семейства шрифтов, размеры заголовков h1–h6, вес, line-height, letter-spacing.
- Spacing-систему (от 4px до 120px).
- Радиусы: `--radius-sm`, `--radius-md`, `--radius-lg`, `--radius-full`.
- Тени: `--shadow-sm`, `--shadow-md`, `--shadow-lg`.
- UI-токены: кнопки, карточки, модальные окна, бейджи.
- Адаптивные токены (desktop / tablet / mobile).

### `css/reset.css`
**Назначение:** CSS-ресет на базе normalize.css v8.0.1.
**Содержит:** Сброс margin/padding, box-sizing, нормализацию элементов (h1, hr, pre, a, img, button, input, select, textarea, ul, ol, table, etc.).

### `css/blog-layout.css`
**Назначение:** Layout блога и архивов.
**Содержит:** Hero блога (тёмный), сетку карточек архива, карточку поста, single article (контент, featured image, мета-информация), TOC (десктопная sticky-колонка + мобильная inline-версия), author card, sidebar блога.

### `css/page-layout.css`
**Назначение:** Layout обычных страниц.
**Содержит:** Стили контента страниц, отступы, ширину контентной области, стили page-with-sidebar layout.

### `css/wiki-layout.css`
**Назначение:** Layout wiki-раздела.
**Содержит:** Стили wiki-контента, карточек wiki, навигации по wiki.

### `css/gutenberg-styles.css`
**Назначение:** Системный Gutenberg-слой на фронте.
**Содержит:** Стили для:
- Карточек (через токены).
- Section-классов (padding, margin, background).
- Quote / Pullquote.
- Accordion (раскрывающиеся блоки).
- Rails / Swiper-слайдеры.
- Базовые блоки Gutenberg (paragraph, heading, list, image, gallery, button, columns, group, cover, media-text, table, separator, spacer).

### `css/gutenberg-editor.css`
**Назначение:** Editor-only правки Gutenberg (загружаются только в админке).
**Содержит:** Стили для редактора блоков: кастомизация панелей, стили блоков в редакторе, превью шаблонов.

### `css/content-components.css`
**Назначение:** Повторяемые контентные компоненты и слой card/widget.
**Содержит:** Стили карточек (card), виджетов (widget), блоков контента, badge-элементов, списков, breadcrumbs.

### `css/form-controls.css`
**Назначение:** Формы и элементы ввода.
**Содержит:** Стили inputs, textarea, select, checkbox, radio, кнопок, служебных элементов форм (validation messages, field groups).

### `css/cf7-styles.css`
**Назначение:** Интеграционные стили для Contact Form 7.
**Содержит:** Кастомизация формы CF7, расположение полей, кнопки отправки, сообщения об ошибках/успехе.

### `css/off-canvas-menu.css`
**Назначение:** Стили мобильного off-canvas меню.
**Содержит:** Анимация выезда, затемнение фона, стили меню внутри панели, кнопку закрытия.

### `css/callback-widget.css`
**Назначение:** Стили виджета обратного звонка.
**Содержит:** Оформление кнопки звонка, поп-ап формы, анимации.

### `css/customizer-controls.css`
**Назначение:** Стили контролов в WordPress Customizer.
**Содержит:** Кастомизация панелей, полей ввода, цветовых пикеров в интерфейсе Customizer.

### `css/gallery-lightbox.css`
**Назначение:** Стили лайтбокса для галерей WordPress.
**Содержит:** Оформление модального окна лайтбокса, затемнения, кнопок навигации, подписей.

### `css/gallery-lightbox-overrides.css`
**Назначение:** Переопределения стилей лайтбокса (исправление конфликтов).
**Содержит:** Специфичные override-правила для совместимости с темой.

---

## 📁 CSS БЛОКОВ (`css/blocks/`)

### `css/blocks/hero.css`
**Назначение:** Hero-блок и hero-mainpage.
**Содержит:** Стили главного hero (фоновое изображение, оверлей, заголовок, подзаголовок, CTA), hero-секции для внутренних страниц.

### `css/blocks/trust.css`
**Назначение:** Блок метрик/доверия `pg-trust`.
**Содержит:** Сетку метрик (цифры + подписи), стили анимированных счётчиков, адаптив.

### `css/blocks/services.css`
**Назначение:** Карточки услуг `pg-services`.
**Содержит:** Сетку услуг, стили карточек (иконка, заголовок, описание), hover-эффекты.

### `css/blocks/media-text.css`
**Назначение:** Media-text секции (изображение + текст).
**Содержит:** Layout «изображение слева/справа», стили контента, адаптивное перестроение.

### `css/blocks/steps.css`
**Назначение:** Горизонтальные шаги `pg-steps`.
**Содержит:** Сетку шагов, стили номеров, соединительных линий, контента шага.

### `css/blocks/steps-list.css`
**Назначение:** Вертикальный список шагов `pg-steps-list` с автоматической нумерацией через CSS counter.
**Содержит:** Стили вертикального списка, counter-based нумерацию, разделители.

### `css/blocks/reviews.css`
**Назначение:** Отзывы `pg-reviews`.
**Содержит:** Сетку отзывов, карточку отзыва (фото, имя, текст, рейтинг), слайдер-режим.

### `css/blocks/faq.css`
**Назначение:** FAQ и аккордеон.
**Содержит:** Стили вопросов/ответов, анимацию раскрытия, индикаторы (плюс/минус), группировку.

### `css/blocks/details.css`
**Назначение:** Стилизованные HTML5 `<details>` / `<summary>` элементы.
**Содержит:** Кастомные маркеры, анимацию, стили контента.

### `css/blocks/tables.css`
**Назначение:** Стили таблиц.
**Содержит:** Оформление таблиц (границы, zebra-striping, адаптивность, заголовки).

---

## 📁 PHP INCLUDES (`inc/`)

### `inc/gutenberg.php`
**Назначение:** 🔑 **Ядро Gutenberg-интеграции.**
**Содержит:**
- `gbm-template_get_color_palette()` — палитра редактора (slug → CSS-переменная).
- `gbm-template_get_gradient_presets()` — пресеты градиентов.
- Регистрация editor assets (стили и скрипты для редактора блоков).
- Shared block styles (общие стили для фронта и редактора).
- Поддержка wide/full-width блоков.
- Регистрация кастомных блоков (если есть).
- Фильтры для разрешённых типов блоков.
- Генерация динамических стилей из Customizer-настроек.

### `inc/template-tags.php`
**Назначение:** Template tags — вспомогательные функции для шаблонов.
**Содержит:**
- Fallback hero image (если не задан featured image).
- Breadcrumbs / meta helpers (дата, автор, категории).
- `gbm-template_post_thumbnail()` — вывод featured image.
- `gbm-template_entry_meta()` — мета-информация поста.
- TOC payload — извлечение заголовков из контента и генерация Table of Contents.
- Pagination helpers.
- `gbm-template_posted_by()`, `gbm-template_posted_on()`.

### `inc/template-functions.php`
**Назначение:** Вспомогательные функции для шаблонов.
**Содержит:** Функции обработки классов body, классов постов, определение активного сайдбара, утилиты для layout.

### `inc/custom-header.php`
**Назначение:** Поддержка custom header (изображение шапки через Customizer).
**Содержит:** Регистрация default-изображения, размеры, гибкие параметры.

### `inc/customizer.php`
**Назначение:** Интеграция с WordPress Customizer.
**Содержит:**
- Панели и секции: цвета, типографика, layout.
- Настройки цветов (brand, accent, neutral, white, black, success, info, warning, danger).
- Выбор шрифтов (заголовки, основной текст) через список предустановленных пар.
- Настройки layout (ширина контента, отступы).
- Динамическая генерация CSS-переменных из настроек Customizer.
- Zen Colors Policy: выбор цвета только из палитры темы.

### `inc/seo.php`
**Назначение:** SEO-функции темы.
**Содержит:** Мета-теги, Open Graph, canonical URL, управление robots, schema.org разметка, breadcrumbs JSON-LD.

### `inc/jetpack.php`
**Назначение:** Совместимость с плагином Jetpack.
**Содержит:** Поддержка infinite scroll, photon (CDN для изображений), related posts, social sharing.

---

## 📁 JAVASCRIPT (`js/`)

### `js/gutenberg-scripts.js`
**Назначение:** 🔑 **Фронтовая логика Gutenberg-блоков.**
**Содержит:**
- Progress bar (анимированные индикаторы).
- Accordion (раскрывающиеся FAQ и контентные блоки).
- Native rails (горизонтальная прокрутка карточек/контента).
- Swiper slider режимы (инициализация, настройки, брейкпойнты).
- Intersection Observer для анимаций при скролле.

### `js/navigation.js`
**Назначение:** Общая навигация темы.
**Содержит:** Десктопное меню, выпадающие подменю, accessibility (клавиатурная навигация, ARIA-атрибуты).

### `js/off-canvas-menu.js`
**Назначение:** Логика мобильного off-canvas меню.
**Содержит:** Открытие/закрытие панели, анимация, блокировка скролла body, закрытие по Escape/клику вне.

### `js/customizer.js`
**Назначение:** Live-preview логика в WordPress Customizer.
**Содержит:** Обновление CSS-переменных в реальном времени при изменении настроек в Customizer.

### `js/callback-widget.js`
**Назначение:** Логика виджета обратного звонка.
**Содержит:** Открытие поп-апа, отправка формы через AJAX, валидация телефона, анимации.

### `js/gallery-lightbox.js`
**Назначение:** Логика лайтбокса для галерей.
**Содержит:** Открытие изображения в модальном окне, навигация между изображениями, закрытие, swipe на мобильных.

---

## 📁 TEMPLATE PARTS (`template-parts/`)

### `template-parts/content.php`
**Назначение:** Карточка поста в ленте блога + полный контент single article.
**Содержит:** Featured image, заголовок, excerpt (для ленты), полный контент (для single), мета-информацию.

### `template-parts/content-none.php`
**Назначение:** Fallback-сообщение, если контент не найден.
**Содержит:** «Ничего не найдено», форму поиска (если уместно).

### `template-parts/content-page.php`
**Назначение:** Partial контента обычной страницы.
**Содержит:** Заголовок страницы, featured image, полный контент.

### `template-parts/content-search.php`
**Назначение:** Карточка в результатах поиска.
**Содержит:** Заголовок, excerpt с подсветкой поискового запроса, ссылку на пост.

### `template-parts/content-wiki.php`
**Назначение:** Карточка wiki-материала.
**Содержит:** Заголовок wiki-статьи, excerpt, ссылку на полный материал.

---

## 📁 WIDGET (`widget/`)

### `widget/callback-widget.php`
**Назначение:** Виджет обратного звонка (кастомный WordPress Widget).
**Содержит:** Класс виджета (extends WP_Widget), форму в админке (заголовок, телефон, текст кнопки), вывод на фронте (кнопка + поп-ап форма).

---

## 📁 ИЗОБРАЖЕНИЯ (`images/`)

| Файл | Назначение |
|------|-----------|
| `images/hero.webp` | Единая hero-обложка темы (основной визуал). |
| `images/noimage.webp` | Fallback-изображение для карточек без featured image. |
| `images/blog.webp` | Изображение для hero-секции блога. |
| `images/petr_graf_avatar.webp` | Аватар автора для карточки автора в сайдбаре блога. |

---

## 📁 ИНСТРУМЕНТЫ (`tools/`)

### `tools/check-encoding.ps1`
**Назначение:** PowerShell-скрипт проверки кодировки всех текстовых файлов темы.
**Содержит:** Проверяет PHP, CSS, JS, MD файлы на наличие UTF-8 BOM и корректность кириллицы. Выводит список проблемных файлов.

---

## 📁 ЯЗЫКИ (`languages/`)

| Файл | Назначение |
|------|-----------|
| `languages/gbm-template.pot` | POT-файл переводов темы (шаблон для .po/.mo файлов). |
| `languages/readme.txt` | Описание структуры переводов и инструкция для переводчиков. |

---

## 📁 КОНФИГУРАЦИОННЫЕ ФАЙЛЫ

| Файл | Назначение |
|------|-----------|
| `.editorconfig` | Конфигурация отступов, кодировок, переносов строк для редакторов кода. |
| `.eslintrc` | Конфигурация ESLint для проверки JavaScript (правила, окружение). |
| `.stylelintrc.json` | Конфигурация Stylelint для проверки CSS (порядок свойств, единицы измерения, валидация). |
| `composer.json` | PHP-зависимости (PHPCS, WP Coding Standards). |
| `package.json` | Node.js-зависимости (`@wordpress/scripts`, `node-sass`, `rtlcss`, `dir-archiver`). |
| `phpcs.xml.dist` | Конфигурация PHP CodeSniffer (стандарты кодирования PHP для WordPress). |
| `readme.txt` | Стандартное описание темы для WordPress.org (название, описание, версия, лицензия, changelog). |
| `LICENSE` | Текст лицензии GPL-2.0-or-later. |
| `screenshot.png` | Скриншот темы (1200×900) для отображения в админке WordPress. |
| `before_files.txt` | Список файлов темы до внесения изменений (архивный/референсный). |

---

## 📁 СТОРОННИЙ ФАЙЛ

### `fedor2.html`
**Назначение:** **Отдельный лендинг** «ФЁДОР — Tennis · Power Coach».
**Не является частью WordPress-шаблона.** Полноценная HTML-страница (1449 строк) со встроенными стилями и скриптами.
**Содержит:** Hero, блоки услуг, отзывы, контакты, форму обратной связи. Использует собственные CSS-переменные и шрифты (Fraunces + Outfit).

---

## 🔌 ПЛАГИН РЕДАКТОРА (внешний, в `plugins/`)

### `plugins/gbm-template-block-modes/gbm-template-block-modes.php`
**Назначение:** WordPress-плагин для конфигурации режимов блоков в Gutenberg.
**Содержит:** Регистрация таблицы в БД, UI выбора режима блока, хранение режима в `className` блока.

### `plugins/gbm-template-block-modes/assets/editor.js`
**Назначение:** Редакторский UI плагина.
**Содержит:** Интерфейс выбора режимов, мягкую миграцию legacy `data-acet-mobile-mode` → новые классы.

---

## 📐 КАНОНИЧЕСКИЕ ПРИНЦИПЫ

1. Сначала используем глобальные токены из `tokens.css`.
2. Не плодим приватные `--quote-*`, `--accordion-*`, `--blog-*`, если это можно выразить существующим токеном.
3. Хардкоды цветов, радиусов и spacing в новых правках не допускаются.
4. Заголовки используют `var(--header-font-family)` и `font-weight: 400`.
5. Выбор режима блока хранится в `className`, а не в `data-*`.
6. Реальный slider engine (`Swiper`) живёт в теме `gbm-template`, а не в плагине.

---

## 📋 ТЕКУЩЕЕ СОСТОЯНИЕ БЛОГА

- **Single post:**
  - Один TOC без дубля HTML.
  - На десктопе TOC кладётся в правую колонку через grid.
  - На мобильном TOC идёт перед текстом статьи.
  - Sidebar sticky.
- **Archive/blog home:**
  - Отдельный dark hero.
  - Fallback-картинка через `images/noimage.webp`.
  - Карточки архива собраны на общих токенах.

---

## 📝 ИСТОРИЯ ИЗМЕНЕНИЙ

| Дата | Изменение | Автор |
|------|----------|-------|
| 25.05.2026 | Полная ревизия карты проекта: добавлены все файлы, поддиректории, обновлены описания | Cline |
| 25.05.2026 | Добавлены: `page-with-sidebar.php`, `archive-wiki.php`, `single-wiki.php`, `sidebar-page.php`, `sidebar-wiki.php`, `css/reset.css`, `css/callback-widget.css`, `css/customizer-controls.css`, `css/gallery-lightbox.css`, `css/gallery-lightbox-overrides.css`, `css/blocks/details.css`, `css/blocks/tables.css`, `js/callback-widget.js`, `js/gallery-lightbox.js`, `widget/callback-widget.php`, `tools/check-encoding.ps1`, `languages/`, `images/blog.webp`, `images/petr_graf_avatar.webp`, конфигурационные файлы, `fedor2.html` | Cline |