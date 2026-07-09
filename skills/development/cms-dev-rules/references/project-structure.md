# CMS Project Structure (`/var/www/html/start/`)

## 🔴 Критическое правило: корень DocumentRoot — ТОЛЬКО /start/

В контейнере `cms-php` DocumentRoot = `/var/www/html/`. **В нём не должно быть ничего, кроме папки `start/`.**

```
/var/www/html/          ← DocumentRoot Apache
  └── start/            ← весь проект здесь
```

Все файлы CMS — admin.php, editor.html, index.html, api/ (build.php, sections.php), js/, images/, data/, output/, templates/, video/ — живут **внутри /start/**.

**Что УДАЛЯЕТСЯ при обнаружении в корне:**
- `api/`, `data/`, `js/`, `images/`, `output/`, `templates/`, `video/` — всё должно быть в `/start/`
- `editor.html`, `index.html`, `index.php`, `admin.css` — дублирование контента
- `ace-demo.html`, `start_temp/`, любые .bak файлы

**Проверка:**
```bash
docker exec cms-php ls /var/www/html/ | wc -l
# Должно быть 2: . и start/
# Если больше — в корне мусор, нужно чистить
docker exec cms-php rm -rf /var/www/html/!(start)
```

```
start/
├── index.html               # Собранный сайт (статический HTML — результат build.php)
├── admin.php                 # Админка (PHP + HTML + JS)
├── admin.css                 # Стили админки (зелёная тема школы)
├── editor.html               # Редактор GrapesJS (для редактирования секций)
├── index.php.bak             # Был точкой входа — заменён прямым index.html
├── .htaccess                 # Запрет листинга директорий
│
├── api/
│   ├── sections.php          # CRUD секций (GET, POST, PUT, DELETE)
│   ├── categories.php        # CRUD категорий (GET, POST, PUT, DELETE)
│   ├── config.php            # Настройки сайта (GET, POST)
│   └── build.php             # Сборка сайта (GET → index.html в корень /start/)
│
├── data/
│   ├── sections.json         # Данные секций
│   ├── categories.json       # Данные категорий (id, name, color, order)
│   └── config.json           # Настройки сайта (header, footer, contacts, booking)
│
├── js/
│   ├── lucide.min.js         # Lucide иконки
│   ├── popper.min.js         # Всплывающие подсказки
│   └── tippy.min.js          # Tooltips
│
├── images/
│   ├── acetennis_logo.svg    # Логотип школы
│   ├── telegram-icon.svg     # Иконка Telegram
│   ├── max-icon.svg          # Иконка Макс
│   ├── shoes.jpg             # Фото кроссовок
│   └── scheme.webp           # Схема
│
├── templates/
│   ├── head.html             # Шаблон head (CSS, мета, шрифты)
│   └── site.css
│
└── output/                   # Ресурсы для GrapesJS редактора
    ├── site.css              # CSS для собранного сайта
    ├── js/                   # JS для редактора (grapesjs, grapesjs-blocks-basic)
    ├── images/
    └── video/
        └── booking.mp4       # Видеоинструкция по записи
```

> ⚠️ ВАЖНО: В корне `/var/www/html/` может лежать второй `api/build.php` (~8 KB, упрощённая версия) — это legacy. Актуальный — `/var/www/html/start/api/build.php` (~13 KB). См. Грабли 24 в SKILL.md.

## Пайплайн сборки (render pipeline)

```
Редактирование (editor.html / admin.php)
        │
        ▼ POST api/sections.php
  data/sections.json  (хранит HTML + CSS каждой секции)
        │
        ▼  GET api/build.php (читает sections.json + config.json + templates/head.html)
  index.html (корень /start/)  ← СТАТИЧЕСКИЙ HTML, БЕЗ PHP
        │
        ▼  Apache/Nginx отдаёт index.html напрямую
  http://91.132.57.16:8093/start/
```

**Ключевое:** `index.html` в корне НЕ обновляется автоматически при редактировании секции.
Нужно явно вызвать `rebuild()` или нажать «Собрать сайт» в админке.

**Проверка свежести сборки:**
```bash
docker exec cms-php sh -c 'ls -la /var/www/html/start/data/sections.json /var/www/html/start/index.html'
```
Если `index.html` старше `sections.json` — сайт нужно пересобрать.

## Почему index.html в корне /start/, а не output/index.html

Ранее build.php генерировал `output/index.html`, а `index.php` читал его и фиксил пути
(`src="js/" → src="output/js/"`). Пользователь (Фёдор) потребовал убрать `output/` из URL.

**Изменения (2026-07-07):**
1. `build.php`: `$outputFile = __DIR__ . '/../index.html';` (вместо `../output/index.html`)
2. `index.php` → `index.php.bak` (Apache сам отдаёт статический `index.html`)
3. JS/CSS/изображения остались на местах — из корня к ним пути `js/...`, `images/...` работают напрямую
4. `output/` остался только для файлов, нужных редактору GrapesJS (`output/site.css`, `output/js/grapesjs*`)

## Важные особенности

- **Все пути относительные** — `./api/sections.php`, `./admin.css`, `./images/...`
- **Нет .htpasswd** — пользователь отменил пароль на админку
- **5 цветов категорий:** `#94A3B8` (серый), `#3B82F6` (синий), `#0EA5E9` (голубой), `#82B343` (зелёный), `#A3E635` (салатовый)
- **CSS переменные:** зелёная тема школы (`--green`, `--green2`, `--green-light`, `--green-glow`, `--brand`, `--brand2`)
- **Иконки:** lucide (загружается из `./js/lucide.min.js`), вызов `lucide.createIcons()` после вставки новых иконок в DOM
- **Сборка:** `cd /var/www/html/start/api && php build.php`
- **Файл admin.css** — из бэкапа `cms-acetennis-20260702_000646.tar.gz` (оригинальный, с зелёной темой)

## Сервер

- **Хост:** root@172.17.0.1 (ключ: `/opt/data/home/.ssh/id_ed25519`)
- **Сайт:** http://91.132.57.16:8093/start/
- **Контейнер:** cms-php (php:8.2-apache)
- **Порт:** 8093
