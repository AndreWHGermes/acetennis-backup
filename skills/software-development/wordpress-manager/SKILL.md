---
name: wordpress-manager
description: "Полное управление WordPress: установка, создание сайтов, наполнение, SEO, деплой — без ручного вмешательства"
version: 1.0.0
author: Hermes
platforms: [linux]
requires_sudo: true
---

# WordPress Manager

## 📋 Конфигурация сервера

**Сервер:** root@91.132.57.16 (Ubuntu 22.04, Docker-хост + LXC-контейнер Hermes)
**Контейнер Hermes:** LXC без Docker, но с полным LEMP-стеком (Nginx 1.26.3 + PHP 8.4.21 + MariaDB 11.8.6 + WordPress 7.0)
**Корень WP:** /var/www/html/
**WP-CLI:** sudo -u www-data wp --path=/var/www/html
**WP-CLI доступен:** `/usr/local/bin/wp`

### ⚠️ Два nginx (важная архитектурная деталь)

На сервере **два** nginx:

| Nginx | Где | Версия | Что обслуживает |
|---|---|---|---|
| Хостовый | Docker-контейнер stairs-frontend | 1.31.1 | spbstairs.info, app.spbstairs.info |
| Контейнерный | LXC-контейнер Hermes | 1.26.3 | локально (localhost:80), WordPress |

Caddy на хосте проксирует spbstairs.info → хостовый nginx (stairs-frontend), **не** в контейнер Hermes. WordPress в контейнере доступен только локально.

**Чтобы WordPress был виден снаружи**, нужно:
1. Либо добавить домен/поддомен в Caddy на хосте → прокси на порт контейнера
2. Либо использовать внешний WordPress (например, gptconnect.tw1.ru на Timeweb)

**Pitfall:** `curl https://spbstairs.info` показывает лендинг (хостовый nginx), а не WordPress (контейнерный nginx). Не путать.

### Запуск сервисов (контейнер Hermes — s6-overlay, не systemd)

В контейнере Hermes **нет systemd**. Все сервисы запускаются вручную. `systemctl` не работает.

**Порядок запуска (важен!):** MariaDB → PHP-FPM → Nginx

```bash
# 1. MariaDB — запускать ТОЛЬКО через sudo + полный путь
#    mariadbd лежит в /usr/sbin/ (не в PATH)
#    Init-скрипт /etc/init.d/mariadb start — зависает, НЕ использовать
sudo /usr/sbin/mariadbd --user=mysql --datadir=/var/lib/mysql &

# 2. PHP-FPM (версия 8.4)
sudo /etc/init.d/php8.4-fpm start

# 3. Nginx
sudo nginx
```

**Проверка что всё работает:**
```bash
# MariaDB
ps aux | grep mariadbd | grep -v grep

# PHP-FPM + Nginx
ps aux | grep -E 'php-fpm|nginx' | grep -v grep

# WordPress
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost
# Должен вернуть 200 или 302
```

**Pitfall — mariadbd не в PATH:** бинарник `/usr/sbin/mariadbd`. `which mariadbd` не найдёт. Всегда использовать полный путь.
**Pitfall — init-скрипт зависает:** `/etc/init.d/mariadb start` запускает фоновый процесс и не завершается (висит бесконечно). Использовать прямой запуск демона.
**Pitfall — нужен sudo:** `mariadbd --user=mysql` работает только из-под root. Без sudo — «One can only use the --user switch if running as root».

## 🚀 Установка

### 1. Установка стека (MariaDB + Nginx + PHP)
```bash
apt update -y
apt install -y nginx php-fpm php-mysql php-curl php-gd php-mbstring php-xml php-zip php-intl mariadb-server
```

### 2. Настройка MariaDB
```bash
mysql -e "CREATE DATABASE IF NOT EXISTS wordpress DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -e "CREATE USER IF NOT EXISTS 'wpuser'@'localhost' IDENTIFIED BY 'strong-password';"
mysql -e "GRANT ALL PRIVILEGES ON wordpress.* TO 'wpuser'@'localhost';"
mysql -e "FLUSH PRIVILEGES;"
```

### 3. Установка WordPress
```bash
cd /tmp
wget https://wordpress.org/latest.tar.gz
tar -xzf latest.tar.gz
mv wordpress/* /var/www/html/
cp /var/www/html/wp-config-sample.php /var/www/html/wp-config.php
chown -R www-data:www-data /var/www/html/
chmod -R 755 /var/www/html/
```

### 4. Настройка wp-config.php
```bash
# Редактировать wp-config.php:
sed -i "s/database_name_here/wordpress/" /var/www/html/wp-config.php
sed -i "s/username_here/wpuser/" /var/www/html/wp-config.php
sed -i "s/password_here/strong-password/" /var/www/html/wp-config.php

# Salt keys (генерируются автоматически):
curl -s https://api.wordpress.org/secret-key/1.1/salt/ >> /var/www/html/wp-config.php
```

### 5. Установка WP-CLI
```bash
curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar
chmod +x wp-cli.phar
mv wp-cli.phar /usr/local/bin/wp
```

## 🏗️ Создание сайта (команды WP-CLI)

### Первичная настройка
```bash
cd /var/www/html
wp core install --url="http://domain.com" --title="Название сайта" --admin_user="admin" --admin_password="pass" --admin_email="email@mail.com"
```

### Установка темы
```bash
wp theme install generatepress --activate
wp theme install astra --activate
```

### Установка SEO-плагина
```bash
wp plugin install wordpress-seo --activate  # Yoast SEO
wp plugin install rank-math --activate       # Rank Math (альтернатива)
```

### Создание страниц
```bash
# Статические страницы
wp post create --post_type=page --post_title="Главная" --post_status=publish
wp post create --post_type=page --post_title="Услуги" --post_status=publish
wp post create --post_type=page --post_title="Контакты" --post_status=publish
wp post create --post_type=page --post_title="О нас" --post_status=publish

# Настройка главной
wp option update show_on_front 'page'
wp option update page_on_front $(wp post list --post_type=page --name=glavnaya --format=ids)
```

### Создание статей (блог)
```bash
# Создать SEO-статью с контентом
cat > /tmp/post-1.html << 'EOF'
<h2>Заголовок</h2>
<p>Текст статьи...</p>
EOF
wp post create --post_type=post --post_title="Название статьи" --post_content="$(cat /tmp/post-1.html)" --post_status=publish
```

### Нумерация статей

Все статьи нумеруются по порядку публикации. Плашка в начале каждой статьи:

```html
<p style="display:inline-block;background:#f1f5f9;color:#64748b;padding:4px 12px;border-radius:20px;font-size:13px;margin:0 0 10px 0">📝 Статья №3</p>
```

**Порядок:** получить все посты через XML-RPC (`orderby: date, order: ASC`), отсортировать, присвоить номера. Статья «Привет, мир!» (ID=1) — №0.

**Заголовок:** яркий, цепляющий, с цифрами и интригой. Примеры:
- ❌ «Как перестать играть в телефонные игры» — скучно
- ✅ «Телефон крадёт 3 часа вашей жизни. Как забрать их обратно» — цепляет

**Инлайн-стили таблиц** — обязательны. Многие темы WP не дают стилей для `<table>`. Добавлять при публикации через XML-RPC:

```python
def table_css(html):
    html = html.replace('<table>', '<table style="border-collapse:collapse;width:100%;margin:20px 0;font-size:14px">')
    html = html.replace('<thead>', '<thead style="background:#f0f4f8">')
    html = html.replace('<th>', '<th style="border:1px solid #cbd5e1;padding:8px 12px;text-align:left;font-weight:600">')
    html = html.replace('<td>', '<td style="border:1px solid #e2e8f0;padding:8px 12px">')
    return html
```

**Featured image** всегда должна отличаться от первого изображения внутри статьи. Дублирование шапки и первой картинки недопустимо. Для шапки рекомендуется инфографика с текстом (через Pillow).

### Создание меню
```bash
wp menu create "Главное меню"
wp menu location assign main-menu primary
wp menu item add-post main-menu $(wp post list --post_type=page --name=glavnaya --format=ids)
wp menu item add-post main-menu $(wp post list --post_type=page --name=uslugi --format=ids)
wp menu item add-post main-menu $(wp post list --post_type=page --name=o-nas --format=ids)
wp menu item add-post main-menu $(wp post list --post_type=page --name=kontakty --format=ids)
```

### Медиафайлы (картинки)
```bash
curl -o /tmp/image.jpg "https://images.unsplash.com/photo-...?w=1200"
wp media import /tmp/image.jpg --post_id=123 --title="Название"
```

### Загрузка больших бинарных файлов (ZIP, APK) через XML-RPC

WordPress REST API `/wp/v2/media` не загружает .apk (500 error) и требует админ-права. **XML-RPC `wp.uploadFile` — единственный способ загрузить бинарные файлы >2 MB (ZIP, APK) без плагинов.**

**Python 3 — универсальная загрузка:**
```python
import base64, urllib.request

with open('/path/to/file.zip', 'rb') as f:
    data = f.read()
file_b64 = base64.b64encode(data).decode()

xml_body = f'''<?xml version="1.0"?>
<methodCall>
  <methodName>wp.uploadFile</methodName>
  <params>
    <param><value><int>1</int></value></param>
    <param><value><string>admin</string></value></param>
    <param><value><string>{PASSWORD}</string></value></param>
    <param><value><struct>
      <member><name>name</name><value><string>filename.zip</string></value></member>
      <member><name>type</name><value><string>application/zip</string></value></member>
      <member><name>bits</name><value><base64>{file_b64}</base64></value></member>
      <member><name>overwrite</name><value><boolean>1</boolean></value></member>
    </struct></value></param>
  </params>
</methodCall>'''

req = urllib.request.Request('https://example.com/xmlrpc.php',
    data=xml_body.encode(), headers={'Content-Type': 'text/xml'})
resp = urllib.request.urlopen(req, timeout=60)
print(resp.read().decode())
```

**Важно про .apk файлы:**
- WordPress БЛОКИРУЕТ .apk по MIME-типу (500 ошибка). **Попытки обойти это бесполезны** — WP проверяет и расширение, и содержимое файла.
- **Единственный способ:** загружать APK с именем `something.zip` и типом `application/zip`
- Пользователь на телефоне: скачивает .zip → переименовывает в .apk → устанавливает
- **Что НЕ работает:**
  - `sudo cp .apk` в `wp-content/uploads/` → WP RewriteEngine даёт 404 (нет записи в БД)
  - `application/octet-stream` с `.apk` расширением → 500
  - `.data` или `.bin` → 500 (WP определяет по содержимому, что это APK)
  - Прямое расположение в nginx `/apk/` → Caddy внешний прокси блокирует (HTTP→HTTPS с самоподписанным сертификатом)
- **APK > 50 MB:** XML-RPC base64 работает до ~57 MB (проверено). При большем размере — смотреть `upload_max_filesize` в php.ini
- WP добавляет суффикс `-1` при дубликате имени файла
- **Тег `<base64>` обязателен** для поля `bits` (не `<string>`) — иначе WP не загрузит файл
- Если передать `bits` без `<base64>` — WP создаст пустую запись (size=0)
- **Проверяй ответ:** поле `<filesize>` должно быть ненулевым
- **Удаляй битые записи** через `wp.deletePost` перед повторной загрузкой
- WP создаёт папку по дате: `/wp-content/uploads/2026/06/filename.zip`
- Ограничение upload_max_filesize в php.ini (обычно 32 MB)
- Первый параметр `int(1)` — blog_id (не user ID)

## 🔄 Полный цикл создания сайта

```
1. Анализ конкурентов → сохранить в Yonote
2. Wordstat → семантика (ключевые слова)
3. SEO-структура (мета-теги, заголовки, URL)
4. Создание WP сайта (команды выше)
5. Создание страниц + наполнение
6. Создание статей (блог)
7. Настройка SEO (Yoast/RankMath)
8. Установка темы + кастомизация
9. Деплой (настройка домена, SSL)
```

## 🧹 Создание чистой лендинг-страницы (без шаблона темы)

Когда нужна минимальная страница (только кнопка скачать, без шапки/футера/навигации WP):

**1. Создай чистый HTML-файл**
- Только icon, h1, subtitle (1 строка), кнопка, версия
- Никаких блоков "возможности", "инструкции", "FAQ" — пользователь хочет **минимум**
- Без CSS-кода в body (не выводить <style> блоки как текст)
- Тёмная тема, единственная кнопка

**2. Залей HTML на WordPress через XML-RPC**
```python
import xmlrpc.client
wp = xmlrpc.client.ServerProxy('https://example.com/xmlrpc.php')
with open('page.html', 'rb') as f:
    data = {
        'name': 'page-name.html',
        'type': 'text/html',
        'bits': xmlrpc.client.Binary(f.read()),
        'overwrite': True
    }
r = wp.wp.uploadFile(1, 'admin', 'password', data)
print(r['url'])  # https://example.com/wp-content/uploads/2026/06/page-name.html
```

**3. Создай WP-страницу с iframe**
```python
html = f'<iframe src="/wp-content/uploads/2026/06/page-name.html" style="width:100%;height:100vh;border:none;"></iframe>'
result = wp.wp.editPost(1, 'admin', 'password', PAGE_ID, {
    'post_content': html,
    'post_title': 'Page Title'
})
```

**4. Спрятать шапку/футер WP**
- CSS в body через `display:none` НЕ работает — WP оборачивает контент в свои теги
- Через `wp.newPost` с `post_type=custom_css` НЕ работает для Twenty Twenty-Five
- Использовать `<style>html,body{margin:0;padding:0;overflow:hidden;background:#0d1117}</style>` внутри контента перед iframe
- Самый надёжный способ: **поместить HTML выше iframe** и сделать позиционирование через CSS

### 5. APK на WordPress
- WordPress блокирует `.apk` как тип файла (даже через text/html или application/octet-stream)
- **Единственный способ:** загружать как `.zip` с типом `application/zip`
- Пользователь скачивает .zip → переименовывает в .apk
- Для версии обновления: файл `hermes-voice-update.js` на WP, приложение парсит JSON

## 🧼 Создание чистой лендинг-страницы (без шаблона темы)

Когда нужна минимальная страница (только кнопка скачать, без шапки/футера/навигации WP):

**1. Создай чистый HTML-файл**
- Только icon, h1, subtitle (1 строка), кнопка, версия
- Никаких блоков "возможности", "инструкции", "FAQ" — пользователь хочет **минимум**
- Без CSS-кода в body (не выводить `<style>` блоки как текст)
- Тёмная тема, единственная кнопка

**2. Залей HTML на WordPress через XML-RPC**
```python
import xmlrpc.client
wp = xmlrpc.client.ServerProxy('https://example.com/xmlrpc.php')
with open('page.html', 'rb') as f:
    data = {
        'name': 'page-name.html',
        'type': 'text/html',
        'bits': xmlrpc.client.Binary(f.read()),
        'overwrite': True
    }
r = wp.wp.uploadFile(1, 'admin', 'password', data)
print(r['url'])  # https://example.com/wp-content/uploads/2026/06/page-name.html
```

**3. Создай WP-страницу с iframe**
```python
html = f'<iframe src="/wp-content/uploads/2026/06/page-name.html" style="width:100%;height:100vh;border:none;"></iframe>'
result = wp.wp.editPost(1, 'admin', 'password', PAGE_ID, {
    'post_content': html,
    'post_title': 'Page Title'
})
```

**4. Спрятать шапку/футер WP**
- CSS в body через `display:none` НЕ работает — WP оборачивает контент в свои теги
- Через `wp.newPost` с `post_type=custom_css` НЕ работает для Twenty Twenty-Five
- Использовать `<style>html,body{margin:0;padding:0;overflow:hidden;background:#0d1117}</style>` внутри контента перед iframe
- Самый надёжный способ: **поместить HTML выше iframe** и сделать позиционирование через CSS

## 🛠️ Полезные WP-CLI команды

### Обновление
```bash
wp core update
wp plugin update --all
wp theme update --all
```

### Резервное копирование
```bash
# База
wp db export /backup/wordpress-$(date +%Y%m%d).sql
# Файлы
tar -czf /backup/wordpress-$(date +%Y%m%d).tar.gz /var/www/html/
```

### Управление пользователями
```bash
wp user create editor email@mail.com --role=editor
wp user list
wp user delete 2 --reassign=1
```

### Custom CSS через XML-RPC (для тем без кастомайзера)
Если тема не даёт стили для таблиц или других элементов, можно создать custom_css пост:
```python
import xmlrpc.client
wp = xmlrpc.client.ServerProxy('https://site.com/xmlrpc.php')
css = '''table {border-collapse:collapse;width:100%;margin:1em 0}
th,td {border:1px solid #ddd;padding:10px 12px}
th {background:#f5f5f5;font-weight:bold}
tr:nth-child(even) {background:#fafafa}'''
wp.wp.newPost(1, 'admin', 'pass', {
    'post_title': 'Excalibur Tables',
    'post_content': css,
    'post_type': 'custom_css',
    'post_status': 'publish'
})
```
Проверено на gptconnect.tw1.ru (Twentytwentyfive) — работает без плагинов.

### SEO (Yoast)
```bash
# Обновить мета-описание страницы
wp post meta update 123 _yoast_wpseo_metadesc "SEO описание страницы"
wp post meta update 123 _yoast_wpseo_title "SEO заголовок"
```

## 🔌 SSH доступ к хосту (для правки Caddy)

Хост: `root@91.132.57.16`. В контейнере **есть `sshpass`**. Подключение одной командой:

```bash
sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16 "команда"
```

**Pitfall:** `SSH_ASKPASS + setsid` ненадёжен. `sshpass` — единственный стабильный способ из контейнера. Если пароль не подходит — хост перезагружался (cron reboot каждые 4ч), дай ему пару минут.

## ⚠️ Публикация: XML-RPC vs REST API

**Для создания постов всегда использовать XML-RPC (`wp.newPost`), НЕ REST API.**

REST API с Application Passwords **не работает для POST** — возвращает 401 `rest_cannot_create` даже для администратора. Application Passwords в WordPress корректно работают только для GET-запросов.

XML-RPC надёжен для всех операций:
- `wp.newPost` — создать пост
- `wp.editPost` — обновить пост  
- `wp.uploadFile` — загрузить файл/изображение
- `wp.setPostThumbnail` — установить featured image (через editPost с post_thumbnail)

Аутентификация: логин + пароль (не email, не application password).

```python
import xmlrpc.client
wp = xmlrpc.client.ServerProxy("http://localhost/xmlrpc.php")
post_id = wp.wp.newPost(1, "admin", "password", {
    "post_title": "Заголовок",
    "post_content": "<h2>Текст</h2>",
    "post_status": "publish",
    "terms_names": {"category": ["Лестницы"]},
})
```

**Pitfall:** `xmlrpc.client.Binary()` принимает `bytes`, не `str`. Для изображений: `Binary(open("file.png","rb").read())`.

## ⚠️ Caddy / Nginx Reverse Proxy (Host-Level)

**Если WP работает через внешний Caddy (на хосте, не в контейнере):**

- **`.htaccess` НЕ работает.** Caddy не читает .htaccess — это Apache/Nginx фича. Rewrite rules в корне WP не влияют на то, как Caddy обрабатывает запросы.
- **PHP-файлы вне WordPress недоступны.** Если положить `apk.php` в `/var/www/html/` — Caddy не знает про PHP-FPM и отдаст 404. Только WordPress через свой index.php умеет обрабатывать PHP.
- **`/voice/api/*` endpoints не работают** через Caddy — WP перехватывает все запросы, которых нет в его таблице маршрутизации, и отдаёт 404.
- **Обход:** Запустить PHP встроенный сервер на `127.0.0.1:PORT`:
  
  ```bash
  cd /opt/data/voice-api && php -S 127.0.0.1:8899 index.php
  ```
  
  Затем Python-прокси на другом порту, который перенаправляет запросы на PHP-сервер:
  
  ```python
  import http.server, urllib.request
  class Proxy(http.server.BaseHTTPRequestHandler):
      def do_GET(self):
          resp = urllib.request.urlopen(f"http://127.0.0.1:8899{self.path}")
          self.send_response(resp.status)
          self.end_headers()
          self.wfile.write(resp.read())
  http.server.HTTPServer(("127.0.0.1", 8765), Proxy).serve_forever()
  ```

- **Единственный путь наружу:** через WordPress (XML-RPC для файлов, страницы WP для контента). Никакой прямого PHP или статики минуя WP не будет видно снаружи.

## ⚠️ SVG blocked — security
- WordPress вырезает inline `<svg>` из контента постов (фильтр `wp_kses_post`)
- WordPress блокирует загрузку `.svg` файлов через медиа-библиотеку
- **Решение:** конвертировать SVG → PNG через `cairosvg` перед публикацией. См. `excalibur-blog/references/diagrams-and-images.md`
- Таблицы без CSS: темы могут не давать стили `<table>`. Инлайн-стили (`border-collapse`, `border:1px solid #ddd`) работают всегда. Или custom_css пост через XML-RPC.

## ⚠️ Важные моменты
- После создания сайта — сразу сменить admin пароль
- Включить HTTPS через certbot (letsencrypt)
- Изменить префикс таблиц БД (не wp_)
- Отключить XML-RPC (безопасность)
- Настроить кэширование

## 📎 Связанные референсы

- `references/excalibur-blog-pipeline.md` — анализ EXCALIBUR: автономный контент-завод, пайплайн из 8 агентов, адаптация под Hermes
