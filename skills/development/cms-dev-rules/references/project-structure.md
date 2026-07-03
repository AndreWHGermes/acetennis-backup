# CMS Project Structure (`/var/www/html/start/`)

```
start/
├── admin.php              # Админка (PHP + HTML + JS)
├── admin.css               # Стили админки (зелёная тема школы)
├── index.php               # Пользовательский сайт (точка входа)
├── editor.html             # Редактор GrapesJS (для редактирования секций)
├── .htaccess               # Запрет листинга директорий
│
├── api/
│   ├── sections.php        # CRUD секций (GET, POST, PUT, DELETE)
│   ├── categories.php      # CRUD категорий (GET, POST, PUT, DELETE)
│   ├── config.php          # Настройки сайта (GET, POST)
│   └── build.php           # Сборка сайта (GET → output/index.html)
│
├── data/
│   ├── sections.json       # Данные секций
│   ├── categories.json     # Данные категорий (id, name, color, order)
│   └── config.json         # Настройки сайта (header, footer, contacts, booking)
│
├── js/
│   ├── lucide.min.js       # Lucide иконки
│   ├── popper.min.js       # Всплывающие подсказки
│   └── tippy.min.js        # Tooltips
│
├── images/
│   ├── acetennis_logo.svg  # Логотип школы
│   ├── telegram-icon.svg   # Иконка Telegram
│   ├── max-icon.svg        # Иконка Макс
│   ├── shoes.jpg           # Фото кроссовок
│   └── scheme.webp         # Схема
│
├── templates/
│   ├── head.html           # Шаблон head (CSS, мета, шрифты)
│   └── site.css            # Стили пользовательского сайта
│
└── output/
    ├── index.html          # Собранный сайт (результат build.php)
    ├── site.css            # CSS для собранного сайта
    ├── js/                 # Копия js/ для сайта
    └── images/             # Копия images/ для сайта
```

## Важные особенности

- **Все пути относительные** — `./api/sections.php`, `./admin.css`, `./images/...`
- **Нет .htpasswd** — пользователь отменил пароль на админку
- **5 цветов категорий:** `#94A3B8` (серый), `#3B82F6` (синий), `#0EA5E9` (голубой), `#82B343` (зелёный), `#A3E635` (салатовый)
- **CSS переменные:** зелёная тема школы (`--green`, `--green2`, `--green-light`, `--green-glow`, `--brand`, `--brand2`)
- **Иконки:** lucide (загружается из `./js/lucide.min.js`), вызов `lucide.createIcons()` после вставки новых иконок в DOM
- **Файл admin.css** — из бэкапа `cms-acetennis-20260702_000646.tar.gz` (оригинальный, с зелёной темой)

## Сервер

- **Хост:** root@172.17.0.1 (ключ: `/opt/data/home/.ssh/id_ed25519`)
- **Сайт:** http://91.132.57.16:8093/start/
- **Контейнер:** cms-php (php:8.2-apache)
- **Порт:** 8093
