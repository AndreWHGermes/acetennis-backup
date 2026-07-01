# 🔧 GBlocks: Регламент работы с шаблоном

> **Обязательный документ.** Перед любым изменением шаблона:
> 1. Открыть `template_map.md` — понять структуру проекта.
> 2. Внести изменения.
> 3. Обновить `template_map.md` в разделе «История изменений».

---

## 1. Кодировка и кириллица (ОБЯЗАТЕЛЬНО)

- Все текстовые файлы темы сохраняем только в **UTF-8 без BOM**.
- После каждого изменения проверяем, что кириллица отображается корректно (без кракозябр).
- Любой файл с битой кодировкой сразу пересохраняем в UTF-8 без BOM и исправляем текст.
- В Markdown-файлах (`.md`) все строки должны быть читаемы — без последовательностей типа `Р–РёРІР°СЏ`.

### Команда проверки кодировки:
```powershell
powershell -ExecutionPolicy Bypass -File tools/check-encoding.ps1
```

---

## 2. Анти-BOM и `headers already sent`

- В PHP-файлах не должно быть никаких символов до `<?php`.
- В начале/конце файла не допускаются лишние пробелы и вывод вне PHP.
- Закрывающий тег `?>` в конце PHP-файлов не ставим (стандарт WordPress).
- После правок PHP проверяем фронт и админку на отсутствие предупреждений по headers.

---

## 3. Цвета только через токены

- **Не хардкодим** `#hex`, `rgb()`, `rgba()`, `hsl()` в компонентах и шаблонах.
- Все роли и ключевые цвета храним централизованно в `css/tokens.css`.
- Используем только новую схему: `brand`, `accent`, `neutral`, `white`, `black`, `success`, `info`, `warning`, `danger` + оттенки.
- **Запрещены** старые токены: `primary`, `secondary`, `light`, `dark`, `muted`.

### Семантические роли (из tokens.css):
| Роль | Пример использования |
|------|---------------------|
| `--bg-base` | Фоновый цвет страницы |
| `--bg-surface` | Фон карточек, модальных окон |
| `--bg-inverse` | Тёмные секции |
| `--text-primary` | Основной текст |
| `--text-secondary` | Второстепенный текст |
| `--text-muted` | Приглушённый текст |
| `--text-inverse` | Текст на тёмном фоне |
| `--text-on-primary` | Текст на акцентном фоне |
| `--accent-soft` | Мягкий акцент |
| `--accent-border` | Акцентная граница |
| `--accent-bg-soft` | Мягкий акцентный фон |
| `--accent-bg-muted` | Приглушённый акцентный фон |

---

## 4. Типографика централизованно

- Заголовки и основной текст управляются только через переменные из `tokens.css` и Customizer.
- **Не допускаются** локальные переопределения для `h1-h6` и body-текста в блоковых стилях.
- Подключения шрифтов держим централизованно, без дублей.
- Заголовки всегда используют: `font-family: var(--header-font-family)` и `font-weight: 400`.

---

## 5. Минимизация переменных

- Не создаём новую переменную, если подходит существующий токен.
- Новые токены добавляем только при повторяемом использовании и отдельной роли в системе.
- Не дублируем сущности и названия.
- Перед созданием токена проверяем `css/tokens.css` на наличие подходящего.

---

## 6. Добавление новых CSS-правил

### Для стилей блоков Gutenberg (`pg-*`):
- Создаём отдельный файл в `css/blocks/`.
- Называем по имени блока: `pg-services` → `css/blocks/services.css`.
- Все цвета — только через токены из `tokens.css`.
- Подключаем файл в `functions.php` через `wp_enqueue_style()`.

### Для общих стилей:
- Стили layout страниц → `css/page-layout.css` или `css/blog-layout.css` или `css/wiki-layout.css`.
- Стили контентных компонентов → `css/content-components.css`.
- Стили форм → `css/form-controls.css`.
- Стили Gutenberg-фронта → `css/gutenberg-styles.css`.
- Стили редактора → `css/gutenberg-editor.css`.

### Правила оформления CSS:
- Используем 2 пробела для отступов.
- Порядок свойств — согласно `.stylelintrc.json`.
- Медиа-запросы — внутри селектора, а не снаружи.
- Избегаем `!important`, кроме случаев переопределения inline-стилей или внешних библиотек.

---

## 7. Добавление нового JavaScript

- Файлы размещаем в `js/`.
- Подключаем в `functions.php` через `wp_enqueue_script()`.
- Для фронтовой логики блоков Gutenberg → `js/gutenberg-scripts.js`.
- Для навигации → `js/navigation.js`.
- Для мобильного меню → `js/off-canvas-menu.js`.
- Для Customizer preview → `js/customizer.js`.
- Указываем зависимости (jQuery, swiper, etc.) в `wp_enqueue_script()`.

---

## 8. Добавление новых PHP-функций

### В зависимости от назначения:
- **Gutenberg-интеграция** → `inc/gutenberg.php`.
- **Template tags (вывод в шаблонах)** → `inc/template-tags.php`.
- **Вспомогательные функции** → `inc/template-functions.php`.
- **Customizer-настройки** → `inc/customizer.php`.
- **SEO** → `inc/seo.php`.
- **Интеграция с плагинами** → `inc/jetpack.php` (или отдельный файл).
- **Bootstrap/хуки/регистрации** → `functions.php`.

### Правила оформления PHP:
- Все функции темы имеют префикс `gbm-template_`.
- Используем WordPress Coding Standards (см. `phpcs.xml.dist`).
- Документируем функции через DocBlocks.
- Экранируем вывод: `esc_html()`, `esc_attr()`, `esc_url()`, `wp_kses_post()`.
- Санитизируем ввод: `sanitize_text_field()`, `sanitize_key()`, `sanitize_hex_color()`.

---

## 9. Zen Colors Policy

- Для меню и кнопок в Customizer используем только цвета из палитры темы (Zen Colors).
- Произвольный выбор цвета (hex/rgb) для этих настроек запрещён.
- Разрешено менять только прозрачность выбранного цвета через отдельный opacity control.
- Все значения применяются только через CSS-переменные (токены), без хардкода.

### Процесс выбора цвета:
1. Пользователь выбирает цвет из предустановленной палитры (slug).
2. Система применяет выбранный цвет как CSS-переменную.
3. Пользователь может настроить прозрачность (opacity: 0–100%).
4. На выходе: `color: rgba(var(--selected-color), opacity)`.

---

## 10. Обязательные техпроверки после правок

После каждого изменения шаблона выполняем следующие проверки:

### 10.1 Проверка кодировки:
```powershell
powershell -ExecutionPolicy Bypass -File tools/check-encoding.ps1
```
**Ожидаемый результат:** все файлы UTF-8 без BOM, кириллица читаема.

### 10.2 Поиск остатков старых цветовых переменных:
```bash
grep -r "primary\|secondary\|muted" gbm-template/css/ --include="*.css"
```
**Ожидаемый результат:** пусто (или только в комментариях).

### 10.3 Поиск хардкода цветов:
```bash
grep -rP "#[0-9a-fA-F]{3,6}(?!\w)|rgb\s*\(|rgba\s*\(|hsl\s*\(" gbm-template/css/ --include="*.css"
```
**Ожидаемый результат:** только в `tokens.css` (определения переменных) и `reset.css`.

### 10.4 Проверка PHP на syntax errors:
```bash
php -l gbm-template/*.php
php -l gbm-template/inc/*.php
php -l gbm-template/template-parts/*.php
php -l gbm-template/widget/*.php
```
**Ожидаемый результат:** «No syntax errors detected» для всех файлов.

### 10.5 Проверка WordPress Coding Standards (если установлен PHPCS):
```bash
vendor/bin/phpcs --standard=phpcs.xml.dist gbm-template/
```

---

## 11. Финальный проход (перед деплоем)

1. **Фронт:** проверяем все типы страниц (главная, блог, single, page, landing, wiki, search, 404).
2. **Редактор блоков:** открываем редактор, проверяем палитру цветов, стили блоков, режимы блоков.
3. **Customizer:** заходим в Customizer, проверяем работу цветовых настроек, шрифтов, layout.
4. **Мобильное меню:** проверяем off-canvas меню на реальном мобильном устройстве или эмуляции.
5. **Формы:** проверяем Contact Form 7 (отправка, валидация, стили).
6. **Виджеты:** проверяем виджет обратного звонка.
7. **Галереи:** проверяем лайтбокс на десктопе и мобильном.
8. **Консоль браузера:** убеждаемся, что нет JS-ошибок.
9. **PHP-логи:** убеждаемся, что нет warnings/notices в `debug.log`.

---

## 12. Порядок действий при внесении изменений

```
┌─────────────────────────────────────────────┐
│  1. Открыть template_map.md                  │
│     └─ Понять, в каком файле что лежит      │
├─────────────────────────────────────────────┤
│  2. Внести изменения                         │
│     ├─ CSS: цвета только через токены        │
│     ├─ JS:  в соответствующий файл           │
│     └─ PHP: в соответствующий inc-файл       │
├─────────────────────────────────────────────┤
│  3. Прогнать техпроверки (п. 10)             │
├─────────────────────────────────────────────┤
│  4. Проверить фронт и редактор               │
├─────────────────────────────────────────────┤
│  5. Обновить template_map.md                  │
│     └─ Добавить запись в «Историю изменений» │
└─────────────────────────────────────────────┘
```

---

## 13. Категорический запрет

❌ **Категорически запрещено:**
- Менять файлы в `gbm-template_backup/`.
- Хардкодить цвета в компонентах и шаблонах.
- Создавать новые CSS-переменные без крайней необходимости.
- Дублировать существующие токены под другими именами.
- Использовать старые названия цветов (`primary`, `secondary`, `light`, `dark`, `muted`).
- Оставлять `?>` в конце PHP-файлов.
- Использовать кодировку отличную от UTF-8 без BOM.
- Вносить изменения без обновления `template_map.md`.

---

## 14. Структура записи в истории изменений

При обновлении `template_map.md` используем следующий формат:

```markdown
| Дата | Изменение | Автор |
|------|----------|-------|
| ДД.ММ.ГГГГ | Краткое описание: какие файлы изменены и зачем | Имя |
```

### Пример:
```markdown
| 25.05.2026 | Исправлен TOC в single.php: убран дубль HTML, добавлен sticky sidebar | Cline |
| 25.05.2026 | Добавлен файл css/blocks/tables.css для стилизации таблиц | Cline |
```

---

## 15. Плановая архитектура (справочно)

```
gbm-template/
├── css/
│   ├── tokens.css          ← 🔑 Единый источник токенов
│   ├── reset.css           ← Нормализация
│   ├── style.css           ← Базовый слой + WordPress-комментарий
│   ├── blog-layout.css     ← Layout блога
│   ├── page-layout.css     ← Layout страниц
│   ├── wiki-layout.css     ← Layout wiki
│   ├── gutenberg-styles.css ← Gutenberg на фронте
│   ├── gutenberg-editor.css ← Gutenberg в редакторе
│   ├── content-components.css ← Карточки, виджеты, бейджи
│   ├── form-controls.css   ← Формы
│   ├── cf7-styles.css      ← Contact Form 7
│   ├── off-canvas-menu.css ← Мобильное меню
│   ├── callback-widget.css ← Виджет обратного звонка
│   ├── customizer-controls.css ← Контролы Customizer
│   ├── gallery-lightbox.css ← Лайтбокс
│   ├── gallery-lightbox-overrides.css ← Override лайтбокса
│   └── blocks/
│       ├── hero.css        ← Hero-блок
│       ├── trust.css       ← Метрики доверия
│       ├── services.css    ← Услуги
│       ├── media-text.css  ← Media-text
│       ├── steps.css       ← Горизонтальные шаги
│       ├── steps-list.css  ← Вертикальные шаги
│       ├── reviews.css     ← Отзывы
│       ├── faq.css         ← FAQ/Аккордеон
│       ├── details.css     ← <details>/<summary>
│       └── tables.css      ← Таблицы
├── js/
│   ├── gutenberg-scripts.js ← Фронтовая логика Gutenberg
│   ├── navigation.js       ← Навигация
│   ├── off-canvas-menu.js  ← Мобильное меню
│   ├── customizer.js       ← Customizer preview
│   ├── callback-widget.js  ← Виджет звонка
│   └── gallery-lightbox.js ← Лайтбокс
├── inc/
│   ├── gutenberg.php       ← Gutenberg-интеграция
│   ├── template-tags.php   ← Template tags
│   ├── template-functions.php ← Вспомогательные функции
│   ├── custom-header.php   ← Custom header
│   ├── customizer.php      ← Customizer
│   ├── seo.php             ← SEO
│   └── jetpack.php         ← Jetpack
├── template-parts/
│   ├── content.php         ← Пост блога
│   ├── content-page.php    ← Страница
│   ├── content-search.php  ← Результаты поиска
│   ├── content-wiki.php    ← Wiki
│   └── content-none.php    ← Ничего не найдено
├── widget/
│   └── callback-widget.php ← Виджет обратного звонка
├── images/
│   ├── hero.webp
│   ├── blog.webp
│   ├── noimage.webp
│   └── petr_graf_avatar.webp
├── tools/
│   └── check-encoding.ps1  ← Проверка кодировки
├── languages/
│   ├── gbm-template.pot
│   └── readme.txt
├── template_map.md         ← 🗺️ Карта проекта
├── TEMPLATE_WORKFLOW.md    ← 📋 Этот регламент
├── functions.php           ← Bootstrap
├── header.php              ← Шапка
├── footer.php              ← Футер
├── index.php               ← Главная блога
├── archive.php             ← Архивы
├── archive-wiki.php        ← Wiki-архив
├── single.php              ← Пост
├── single-wiki.php         ← Wiki-материал
├── page.php                ← Страница
├── page-landing.php        ← Landing
├── page-with-sidebar.php   ← Страница с сайдбаром
├── search.php              ← Поиск
├── 404.php                 ← 404
├── comments.php            ← Комментарии
├── sidebar.php             ← Сайдбар (общий)
├── sidebar-blog.php        ← Сайдбар блога
├── sidebar-page.php        ← Сайдбар страниц
├── sidebar-wiki.php        ← Сайдбар wiki
├── style.css               ← Базовые стили
├── style-rtl.css           ← RTL стили
└── ... конфигурационные файлы
```

---

## 📝 ИСТОРИЯ ИЗМЕНЕНИЙ РЕГЛАМЕНТА

| Дата | Изменение | Автор |
|------|----------|-------|
| 25.05.2026 | Полное пересоздание регламента: структурированы все правила, добавлен порядок действий, техпроверки, архитектурная схема | Cline |

