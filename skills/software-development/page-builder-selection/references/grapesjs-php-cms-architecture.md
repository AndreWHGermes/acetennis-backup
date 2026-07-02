# GrapesJS + PHP CMS — архитектура мини-CMS (01.07.2026)

## Когда применять

- Нужна минимальная админка для редактирования разделов сайта
- Клиент не хочет WordPress (слишком тяжёлый) или CMS-бэкенд
- Сайт — одна страница с разделами (fullscreen overlay)
- Нужно сохранять изменения на сервер, а не только в localStorage

## Архитектура

```
┌────────────────────────────────────────────────────┐
│  PHP Docker (php:8.2-cli-alpine, порт 8093)        │
│                                                     │
│  /var/www/cms-admin/                                │
│  ├── index.html           ← Админка (список, сортировка, CRUD)   │
│  ├── editor/                                          │
│  │   ├── editor.html      ← GrapesJS редактор          │
│  │   ├── grapesjs-plugin-toolbox.min.js               │
│  │   └── grapesjs-plugin-toolbox.min.css              │
│  ├── api/                                             │
│  │   ├── sections.php     ← CRUD API                  │
│  │   └── build.php        ← Сборщик index.html         │
│  ├── data/                                            │
│  │   ├── sections.json    ← Хранилище разделов         │
│  │   ├── site.css         ← Общий CSS сайта            │
│  │   └── template.json    ← Шаблон (head/header/footer)│
│  └── output/                                          │
│       └── index.html      ← Собранный сайт (кеш)       │
└────────────────────────────────────────────────────┘
```

## API: sections.php

Единый эндпоинт, RESTful через `$_SERVER['REQUEST_METHOD']`:

### GET /api/sections.php
Список всех разделов в порядке `order`.

### GET /api/sections.php?id=fs-first
Один раздел по ID.

### POST /api/sections.php
Создать раздел. Body JSON:
```json
{
  "id": "fs-my-section",
  "title": "Новый раздел",
  "category": "main",
  "icon": "target",
  "menuLabel": "Метка в меню",
  "menuDesc": "Подпись в меню",
  "html": "<div>...</div>",
  "css": ""
}
```

### PUT /api/sections.php?id=fs-first
Обновить раздел. Body: те же поля.

### PUT /api/sections.php?reorder=1
Пересортировка. Body: `{"order": ["fs-first", "fs-levels", ...]}`.

### DELETE /api/sections.php?id=fs-first
Удалить раздел.

## Схема раздела (sections.json)

```json
{
  "id": "fs-first",
  "title": "Первое занятие",
  "category": "main|info|promo|other",
  "order": 0,
  "icon": "target",
  "menuLabel": "Запись на пробное",
  "menuDesc": "Пошаговая инструкция",
  "html": "<h2>...</h2><div class=\"section-block\">...</div>",
  "css": "",
  "created": "2026-07-01 15:00:00",
  "updated": "2026-07-01 15:30:00"
}
```

## Сборка сайта (build.php)

POST /api/build.php?save=1 — собирает `output/index.html`:

1. Загружает все разделы из `sections.json` (отсортированные по order)
2. Для каждого раздела генерирует:
   - Элемент меню: `<li onclick="openFullscreen('{id}')">`
   - Полноэкранный блок: `<div class="fullscreen-overlay" id="{id}">`
3. Вставляет общий CSS (`data/site.css`)
4. Оборачивает в head/header/footer из `template.json`
5. Сохраняет в `output/index.html`

## Запуск PHP через Docker

```bash
# Alpine — компактный образ (~80MB вместо 500MB php:8.2-apache)
docker run -d \
  --name cms-php \
  -p 8093:80 \
  -v /var/www/cms-admin:/var/www/html \
  php:8.2-cli-alpine \
  php -S 0.0.0.0:80 -t /var/www/html
```

## Импорт существующего сайта

Из одностраничного `index.html` с fullscreen-разделами:

1. Распарсить `<div class="fullscreen-overlay" id="fs-...">` — каждый становится разделом
2. Извлечь `<span class="fullscreen-bar-title">` → title
3. Извлечь меню-маппинг по `onclick="openFullscreen('...')"`
4. Извлечь `<style>` → `site.css`
5. Сохранить всё в `sections.json` через `POST /api/sections.php`

## Важные питфоллы

### Пути в PHP внутри Docker

`__DIR__` в `php -S` может резолвиться в `/`. **Использовать абсолютные пути:**
```php
$dataFile = '/var/www/html/data/sections.json';  // ✅
$dataFile = __DIR__ . '/../data/sections.json';  // ❌
```

### PHP built-in server однопоточный — использовать Apache

`php -S` (built-in server) обрабатывает **один запрос за раз**. Когда браузер загружает страницу и JS делает `fetch` к API, запрос может висеть в очереди.

**Решение:** использовать `php:8.2-apache` (многопоточный) вместо `php:8.2-cli-alpine`:
```bash
# ❌ Однопоточный — страница может не догружаться
docker run -d --name cms-php -p 8093:80 -v /var/www/cms-admin:/var/www/html php:8.2-cli-alpine php -S 0.0.0.0:80 -t /var/www/html

# ✅ Многопоточный Apache — работает стабильно
docker run -d --name cms-php -p 8093:80 -v /var/www/cms-admin:/var/www/html php:8.2-apache
```

Apache образ тяжелее (~500MB vs ~80MB alpine), но для production обязателен.

### base64 при передаче файлов через SSH

**Критическое открытие (01.07.2026):** при передаче файлов через SSH методом `cat > /path/file.b64` с перенаправлением stdin, файлы на хосте остаются в base64. PHP не может их прочитать.

**Причина:** `cat > /remote/path` < `/local/file.b64` копирует base64 как есть. Нужен отдельный шаг декодирования на хосте.

**Правильный порядок:**
```bash
# 1. Закодировать локально
base64 -w0 file.php > /tmp/file.b64

# 2. Скопировать на хост (через SSH)
setsid ssh root@host 'cat > /remote/path/file.b64' < /tmp/file.b64

# 3. Декодировать на хосте (обязательно!)
setsid ssh root@host 'base64 -d /remote/path/file.b64 > /remote/path/file.php'
```

**Автоматическая проверка** — перед запуском проверять, что файл не base64:
```bash
if [ "$(head -c 5 file.php)" != "<?php" ]; then
  mv file.php file.b64 && base64 -d file.b64 > file.php
fi
```

### Генерация HTML из HTML

Build.php вставляет HTML разделов напрямую в шаблон — это потенциально небезопасно (XSS). В данном случае контент редактирует только админ (Фёдор), так что риск минимален.

### Меню и fullscreen блоки

Каждый раздел генерирует две части: элемент меню + fullscreen overlay. Иконки из Lucide (`data-lucide="{icon}"`). Скрипты Lucide подключаются в template.

### Drag-n-drop сортировка через HTML5 DnD

Админка использует нативные HTML5 Drag & Drop API. Порядок разделов отправляется на сервер как массив ID:
```js
// После drop: sections пересортированы в JS
const order = sections.map(s => s.id);
await fetch('/api/sections.php?reorder=1', {
  method: 'PUT',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ order })
});
```

## Админка: index.html

Одностраничное приложение (SPA). Никаких фреймворков — чистый JS + fetch API.

### Элементы интерфейса

| Элемент | Действие |
|---------|----------|
| 🖌 Редакт. | Открыть GrapesJS редактор (`editor/editor.html?id=fs-xxx`) |
| ✏️ | Модальное окно: изменить название, категорию, иконку |
| 🗑 | Удалить раздел (с подтверждением) |
| 🔨 Собрать сайт | POST на build.php?save=1 → генерирует index.html |
| ➕ Новый раздел | Модальное окно создания |
| ⠿ Drag handle | HTML5 drag-n-drop перестановка |

### Категории разделов

| Категория | Цвет бейджа | CSS класс |
|-----------|-------------|-----------|
| `main` | Синий | `badge-main` |
| `info` | Зелёный | `badge-info` |
| `promo` | Красный | `badge-promo` |
| `other` | Серый | `badge-other` |

### Lucide иконки

Иконки берутся из библиотеки Lucide (`https://unpkg.com/lucide@latest`). После подгрузки HTML вызывается `lucide.createIcons()`. Используемые иконки: `target`, `ruler`, `shirt`, `percent`, `message-circle`, `file-text`, `info`, `credit-card`, `gift`, `calendar`, `help-circle`, `phone`.

## Редактор: editor/editor.html (GrapesJS)

Модифицированная версия GrapesJS демки, которая вместо localStorage читает и пишет через API.

### Отличия от standalone версии

| Аспект | Standalone (первая демка) | Версия для CMS |
|--------|--------------------------|----------------|
| Хранение | localStorage | API (fetch к sections.php) |
| Загрузка | editor.getProjectData() | fetch(API + ?id=X) + editor.setComponents(html) |
| Сохранение | localStorage.setItem | fetch(API, {method:'PUT', body: JSON.stringify({html, css})}) |
| URL | / | /editor/editor.html?id=fs-xxx |
| Кнопки | Сохранить, Загрузить, Экспорт HTML | Сохранить, ← Назад |
| После сохранения | — | статус "✅ Сохранено" + время |

### Поток работы редактора

1. `editor.html?id=fs-first` → JS парсит URL
2. `fetch('/api/sections.php?id=fs-first')` → получает `{html, css, title}`
3. `editor.setComponents(html)` → загружает контент в GrapesJS
4. Пользователь редактирует (drag-n-drop блоков, стили, текст)
5. `Ctrl+S` или кнопка «💾 Сохранить»
6. `editor.getHtml()` + `editor.getCss()` → отправка через `PUT /api/sections.php`
7. Статус "✅ Сохранено"
8. Кнопка «← Назад» → возврат в админку

### Горячие клавиши

```js
document.addEventListener('keydown', function(e) {
  if ((e.ctrlKey || e.metaKey) && e.key === 's') {
    e.preventDefault();
    saveSection();
  }
});
```

## Сборка: build.php

POST /api/build.php?save=1 — собирает `output/index.html`:

1. Загружает все разделы из `sections.json` (отсортированные по order)
2. Для каждого раздела генерирует:
   - Элемент меню: `<li onclick="openFullscreen('{id}')">`
   - Полноэкранный блок: `<div class="fullscreen-overlay" id="{id}">`
3. Вставляет общий CSS (`data/site.css`)
4. Оборачивает в head/header/footer из `template.json`
5. Сохраняет в `output/index.html`

## Анализ существующего одностраничного сайта

Для импорта сайта как в этой сессии (теннисная школа «Эйс», ~2300 строк index.html):

### Структура для поиска

```python
import re
with open('index.html') as f:
    content = f.read()

# Разделы: <div class="fullscreen-overlay" id="fs-...">
sections = re.findall(r'<div class="fullscreen-overlay" id="([^"]+)".*?<span class="fullscreen-bar-title">([^<]+)</span>', content, re.DOTALL)

# Меню: onclick="openFullscreen('...')"
menu = re.findall(r"onclick=\"openFullscreen\('fs-([^']+)'\)\">.*?<span class=\"menu-label\">([^<]+)", content, re.DOTALL)

# Иконки: data-lucide="..."
icons = re.findall(r'data-lucide="([^"]+)"', content)

# CSS: <style>...</style>
css = re.search(r'<style>(.*?)</style>', content, re.DOTALL).group(1)
```

### Типичные разделы (из сайта школы)

1. `fs-first` — Первое занятие (запись, видеоинструкция)
2. `fs-levels` — Уровни игры (NTRP шкала)
3. `fs-groups` — Групповые занятия (цены, форматы)
4. `fs-personal` — Персональные занятия
5. `fs-promo` — Акции и скидки
6. `fs-payment` — Оплата
7. `fs-before` — Важно знать перед тренировкой
8. `fs-abonement` — Абонементы и форматы посещений
9. `fs-certificates` — Подарочные сертификаты
10. `fs-transfer` — Перенос занятий
11. `fs-faq` — Часто задаваемые вопросы (аккордеон)
12. `fs-contacts` — Контакты (Telegram, телефон)

### Категоризация разделов

```python
cat = 'main'
if any(w in title.lower() for w in ['важно', 'знать', 'правила', 'вопрос', 'информация']):
    cat = 'info'
elif any(w in title.lower() for w in ['акци', 'скидк', 'подар', 'сертификат']):
    cat = 'promo'
```
