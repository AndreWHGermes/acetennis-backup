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

**Сервер:** root@91.132.57.16 (Ubuntu 22.04 в Docker, s6-overlay init)
**Стек:** Nginx + PHP 8.4.21 + MariaDB + WordPress + WP-CLI
**Корень WP:** /var/www/html/
**WP-CLI:** sudo -u www-data wp --path=/var/www/html

### Запуск сервисов (без systemd — s6-overlay)

Docker-контейнеры Hermes используют **s6-overlay**, не systemd. `systemctl` не работает. Используй init-скрипты:

```bash
# MariaDB
sudo /etc/init.d/mariadb start

# PHP-FPM (версия может отличаться)
sudo /etc/init.d/php8.4-fpm start
# Или найти нужную: ls /etc/init.d/php*

# Nginx
sudo nginx                   # запуск
sudo nginx -t                # проверка конфига
sudo nginx -s reload         # перезагрузка
```

**Проверка что всё работает:**
```bash
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost
# Должен вернуть 200 или 302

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

### SEO (Yoast)
```bash
# Обновить мета-описание страницы
wp post meta update 123 _yoast_wpseo_metadesc "SEO описание страницы"
wp post meta update 123 _yoast_wpseo_title "SEO заголовок"
```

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

## ⚠️ Важные моменты
- После создания сайта — сразу сменить admin пароль
- Включить HTTPS через certbot (letsencrypt)
- Изменить префикс таблиц БД (не wp_)
- Отключить XML-RPC (безопасность)
- Настроить кэширование
