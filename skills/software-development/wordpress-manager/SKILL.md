---
name: wordpress-manager
description: "Полное управление WordPress: установка, создание сайтов, наполнение, SEO, деплой — без ручного вмешательства"
version: 2.1.0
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

### Создание второго/отдельного WordPress-инстанса

Для создания второго сайта на том же сервере (отдельная БД, отдельный корень, отдельный nginx-порт):

```bash
# 1. Создать БД и пользователя
sudo mysql -e "CREATE DATABASE IF NOT EXISTS site2_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'site2_user'@'localhost' IDENTIFIED BY 'site2_pass';"
sudo mysql -e "GRANT ALL PRIVILEGES ON site2_db.* TO 'site2_user'@'localhost';"
sudo mysql -e "FLUSH PRIVILEGES;"

# 2. Создать корневую директорию
sudo mkdir -p /var/www/site2
sudo chown www-data:www-data /var/www/site2

# 3. Скачать WordPress (ru_RU)
sudo -u www-data wp --path=/var/www/site2 core download --locale=ru_RU

# 4. Создать wp-config
sudo -u www-data wp --path=/var/www/site2 config create \
  --dbname=site2_db --dbuser=site2_user --dbpass=site2_pass --locale=ru_RU

# 5. Установить
sudo -u www-data wp --path=/var/www/site2 core install \
  --url="http://public-url.com" \
  --title="Название сайта" \
  --admin_user=admin \
  --admin_password="pass" \
  --admin_email=email@mail.com

# 6. Создать nginx-конфиг на отдельном порту
sudo tee /etc/nginx/sites-enabled/site2 > /dev/null << 'NGINX'
server {
    listen 8777;
    root /var/www/site2;
    index index.php index.html index.htm;
    server_name _;
    location / {
        try_files $uri $uri/ /index.php?$args;
    }
    location ~ \.php$ {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:/run/php/php8.4-fpm.sock;
    }
    location ~ /\.ht { deny all; }
}
NGINX
sudo nginx -t && sudo nginx -s reload
```

**Pitfall — конфликт `server_name _`:** Если уже есть блок с `server_name _` на порту 80, новый блок на 8777 не конфликтует. Но в одном файле не должно быть двух `listen 80` с `_`.

**Pitfall — порт уже используется:** `listen 8777` должен быть свободен. `ss -tlnp | grep 8777` — проверить.

### Создание кастомной темы с нуля

Когда нужен уникальный дизайн (не из каталога тем), создаётся минимальная кастомная тема:

```bash
# Структура темы
sudo mkdir -p /var/www/site2/wp-content/themes/myteme/template-parts
sudo chown -R www-data:www-data /var/www/site2/wp-content/themes/myteme
```

## 📱 Mobile-адаптация темы (гамбургер-меню)

Для кастомных тем обязателен адаптивный хедер с гамбургером на мобильных.

### Header.php — с гамбургер-кнопкой

```php
<header class="site-header">
<div class="container header-inner">
  <div class="logo-area">
    <a href="<?php echo home_url(); ?>"><!-- лого --></a>
  </div>
  <button class="hamburger" aria-label="Меню" aria-expanded="false">
    <span></span><span></span><span></span>
  </button>
  <nav class="main-nav">
    <?php wp_nav_menu(['theme_location'=>'primary','container'=>false]); ?>
    <div class="nav-mobile-only">
      <!-- Контакты и CTA, видимые только в мобильном меню -->
    </div>
  </nav>
  <div class="phone-block">
    <!-- Контакты для десктопа -->
  </div>
</div>
</header>
```

### CSS — гамбургер и мобильное меню

```css
/* Гамбургер — скрыт на десктопе */
.hamburger{display:none;flex-direction:column;justify-content:center;gap:5px;width:36px;height:36px;background:none;border:none;cursor:pointer;z-index:110;padding:4px}
.hamburger span{display:block;width:24px;height:2.5px;background:#000;border-radius:2px;transition:all .3s}
.hamburger.active span:nth-child(1){transform:translateY(7px) rotate(45deg)}
.hamburger.active span:nth-child(2){opacity:0}
.hamburger.active span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}
.nav-mobile-only{display:none}

@media(max-width:900px){
  .hamburger{display:flex}
  .phone-block{display:none} /* скрыть десктопные контакты */
  .main-nav{position:fixed;top:0;right:-100%;width:300px;height:100vh;background:#fff;flex-direction:column;padding:80px 0 20px;gap:0;transition:right .35s ease;z-index:105;overflow-y:auto;display:flex}
  .main-nav.open{right:0}
  .main-nav a{font-size:15px;padding:14px 24px;border-bottom:1px solid #f0f0f0}
  .nav-mobile-only{display:block;border-top:1px solid #e0e3ea;margin-top:12px}
}
```

### JS — в footer.php (встроенный, один блок)

```javascript
document.addEventListener('DOMContentLoaded',function(){
  var h=document.querySelector('.hamburger'),n=document.querySelector('.main-nav');
  if(h&&n){
    h.addEventListener('click',function(){
      var o=n.classList.toggle('open');
      h.setAttribute('aria-expanded',o);
      h.classList.toggle('active');
      document.body.style.overflow=o?'hidden':'';
    });
    // Закрытие при клике вне меню
    document.addEventListener('click',function(e){
      if(!n.contains(e.target)&&!h.contains(e.target)&&n.classList.contains('open')){
        n.classList.remove('open');h.setAttribute('aria-expanded','false');h.classList.remove('active');
        document.body.style.overflow='';
      }
    });
    // Закрытие при клике на ссылку
    document.querySelectorAll('.main-nav a').forEach(function(a){
      a.addEventListener('click',function(){
        n.classList.remove('open');h.setAttribute('aria-expanded','false');h.classList.remove('active');
        document.body.style.overflow='';
      });
    });
  }
});
```

**style.css** — обязательно с комментарием в начале:
```css
/*
Theme Name: Название темы
Description: Описание
Version: 1.0
*/
```

**functions.php** — регистрация поддержки, меню, шрифтов:
```php
<?php
add_action('after_setup_theme', function() {
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['search-form', 'comment-form', 'gallery', 'caption']);
    register_nav_menus(['primary' => 'Главное меню']);
});
add_action('wp_enqueue_scripts', function() {
    wp_enqueue_style('theme-style', get_stylesheet_uri(), [], '1.0');
    wp_enqueue_style('theme-fonts', 'https://fonts.googleapis.com/css2?family=Montserrat:wght@...', [], null);
});
```

**header.php** — открывающие теги + навигация:
```php
<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<header><!-- сайтбар, лого, меню --></header>
```

**index.php** — главная логика (Gutenberg-ready — `the_content()` для всех страниц):
```php
<?php get_header(); ?>
<main>
<?php if (have_posts()): while(have_posts()): the_post(); ?>
  <?php if (is_front_page()): ?>
    <div class="entry-content">
      <?php the_content(); ?>
    </div>
  <?php else: ?>
    <div class="container page-content content-entry">
      <?php the_content(); ?>
    </div>
  <?php endif; ?>
<?php endwhile; endif; ?>
</main>
<?php get_footer(); ?>
```

**Важно:** При таком подходе ВЕСЬ контент главной страницы хранится в Gutenberg-блоках в БД, а не в template-parts. Это позволяет редактировать главную через визуальный редактор WordPress.

**footer.php** — закрывающие теги:
```php
<footer><!-- подвал --></footer>
<?php wp_footer(); ?>
</body>
</html>
```

**Активация темы:**
```bash
sudo -u www-data wp --path=/var/www/site2 theme activate myteme
```

### Установка SEO-плагина
```bash
wp plugin install wordpress-seo --activate  # Yoast SEO
wp plugin install rank-math --activate       # Rank Math (альтернатива)
```

### SEO (Yoast) — заголовки и мета-описания

После установки Yoast SEO, для каждой страницы задаются SEO-параметры через post meta:

```bash
# Главная (ID страницы, обычно 5 после удаления дефолтных)
wp post meta update 5 _yoast_wpseo_title 'Главный SEO-заголовок'
wp post meta update 5 _yoast_wpseo_metadesc 'Мета-описание для главной'

# Другие страницы
wp post meta update 6 _yoast_wpseo_title 'Заголовок страницы "О нас"'
wp post meta update 6 _yoast_wpseo_metadesc 'Мета-описание'
```

**Важно:** Post meta задаётся после публикации страницы. ID страниц можно узнать через `wp post list --post_type=page`.

Можно также задать глобальные заголовки через functions.php:
```php
add_filter('wpseo_title', function($title) {
    if (is_front_page()) return 'Мой заголовок для главной';
    return $title;
});
add_filter('wpseo_metadesc', function($desc) {
    if (is_front_page()) return 'Моё описание для главной';
    return $desc;
});
```

### Создание страниц и наполнение контентом

```bash
# Статические страницы
wp post create --post_type=page --post_title="Главная" --post_status=publish --menu_order=0
wp post create --post_type=page --post_title="Услуги" --post_status=publish --menu_order=1
wp post create --post_type=page --post_title="Контакты" --post_status=publish --menu_order=2
wp post create --post_type=page --post_title="О нас" --post_status=publish --menu_order=3

# Настройка главной
wp option update show_on_front 'page'
wp option update page_on_front <ID_главной_страницы>
```

**Наполнение контентом через base64 (для многострочного HTML):**

```bash
# Кодируем HTML в base64, декодируем на лету, передаём WP-CLI
echo "PGgyPk..." | base64 -d | wp post update <ID> --post_content=/dev/stdin
```

Python-helper:
```python
import base64
html = """<h2>Заголовок</h2><p>Текст...</p>"""
encoded = base64.b64encode(html.encode()).decode()
# Затем в bash: echo "ENCODED" | base64 -d | wp post update ID --post_content=/dev/stdin
```

### Удаление дефолтного контента
```bash
# Удалить "Привет, мир!" и дефолтные страницы
wp post delete 1 2 3 --force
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

## 🧩 Контент главной страницы — только стандартные Gutenberg-блоки

**ВАЖНО: При создании контента landing-страниц использовать ТОЛЬКО стандартные блоки Gutenberg.**
Блоки `wp:html` (произвольный HTML) запрещены — пользователь отвергает их, так как они нередактируемы в визуальном режиме.

### Разрешённые блоки

| Блок | Назначение | Когда использовать |
|------|-----------|-------------------|
| `wp:cover` | Герой-секция | Первый блок страницы, с фоном и центрированным контентом |
| `wp:group` | Контейнер секции | Каждая секция = группа с отступами и фоном |
| `wp:columns` / `wp:column` | Сетки | Фишки (4 колонки), тарифы (3 колонки), контакты (2 колонки) |
| `wp:heading` | Заголовки | h1 для героя, h2 для секций, h3 для карточек |
| `wp:paragraph` | Текст | Описания, метки, контакты |
| `wp:image` | Изображения | Иконки (через data:image/svg+xml с эмодзи), placeholder "no-image" |
| `wp:list` | Списки | Преимущества тарифов, характеристики |
| `wp:buttons` / `wp:button` | CTA-кнопки | Все призывы к действию |
| `wp:details` | FAQ-аккордеон | Нативный Gutenberg-аккордеон (без кастомного JS/CSS) |
| `wp:spacer` | Отступы | Вертикальные разделители между секциями |
| `wp:separator` | Разделители | Горизонтальные линии |

### ЗАПРЕЩЕНО
- `wp:html` — произвольный HTML. Весь контент собирается из стандартных блоков.

### Паттерны

**Герой:** `wp:cover` → `wp:heading (h1)` → `wp:paragraph` → `wp:buttons`
**Сетка фишек:** 4 колонки в `wp:columns`. В каждой: `wp:image` (эмодзи-заглушка) → `wp:heading (h3)` → `wp:paragraph`
**Тарифы:** 3 колонки. В каждой: `wp:column` → вложенный `wp:group` (тёмный фон=шапка) с `wp:heading` + `wp:paragraph` (цена) → `wp:group` (тело) с `wp:list` + `wp:buttons`
**FAQ:** Несколько блоков `wp:details` подряд. В каждом: `<summary>` = вопрос, внутри `<p>` = ответ.
**Контакты:** 2 колонки: информация + форма (через wp:group с `background:#f7f8fb`)

### Пример: Features grid (4 колонки)

```html
<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column {"style":{"spacing":{"padding":{"top":"28px","bottom":"28px","left":"22px","right":"22px"}}},"backgroundColor":"lightgray"} -->
<div class="wp-block-column has-lightgray-background-color has-background" style="border-radius:16px">
<!-- wp:image {"width":48,"height":48} -->
<figure class="wp-block-image is-resized"><img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E%3Ctext x='50%25' y='50%25' text-anchor='middle' dominant-baseline='central' font-size='24'%3E🎤%3C/text%3E%3C/svg%3E" style="width:48px;height:48px"/></figure>
<!-- /wp:image -->
<!-- wp:heading {"level":3} --><h3>Голосовые команды</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Даёт лапу, ложится, садится.</p><!-- /wp:paragraph -->
</div>
<!-- /wp:column -->
<!-- ... остальные 3 колонки ... -->
</div>
<!-- /wp:columns -->
```

### Пример: FAQ через wp:details

```html
<!-- wp:details -->
<details class="wp-block-details"><summary style="font-size:15px;font-weight:700">Вопрос?</summary>
<p style="font-size:14px;color:#555">Ответ.</p>
</details>
<!-- /wp:details -->
```

### Загрузка Gutenberg-контента через WP-CLI

```bash
# Сохранить Gutenberg-разметку в файл, затем:
sudo -u www-data wp --path=/var/www/site2 post update <ID> --post_content="$(cat /tmp/content.txt)"
```

**Pitfall:** Команда `--post_content=/dev/stdin` может НЕ сработать из-за прав доступа. Всегда использовать `--post_content="$(cat file)"` (кавычки важны для сохранения пробелов).

**Pitfall — base64 + bash:** При передаче большого HTML/Gutenberg-контента через base64, echo может не справиться с длинной строкой. Использовать `cat file | base64` на целевом сервере, или сохранять файл на сервере заранее, или использовать Python для xargs.

**Pitfall — `--post_content=filepath` НЕ читает файл.** Команда `wp post update <ID> --post_content=/path/to/file.txt` воспринимает `/path/to/file.txt` как **буквальное содержимое**, не как путь к файлу. Всегда использовать shell-подстановку:
```bash
sudo -u www-data wp --path=/var/www/site post update <ID> --post_content="$(cat /path/to/content.txt)"
```
Кавычки вокруг `$(cat ...)` обязательны — без них WordPress теряет пробелы и переносы строк в Gutenberg-разметке.

**Pitfall — не делегировать технические правки.** При изменении PHP/JS/CSS в теме WordPress (доработка блоков, стилей, рендеров) НЕЛЬЗЯ делать всё самому — создавать Kanban-задачу для `chief-programmer`. Даже мелкие правки render.php и style.css делегировать. Я (Hermes) — оркестратор, не исполнитель кода. 
Пользователь (Андрей) дважды поправил за одну сессию: «почему ты один работаешь а не мультиагентная система?»
Правильная реакция на техзадачу от Фёдора/любого участника:
1. Разбить на подзадачи (PHP-правки, CSS-правки, контент)
2. Создать Kanban-карточки для `chief-programmer`
3. Диспетчер сам разбудит агента
4. Мне — проверить результат и применить

**Pitfall — PHP-доллары в Python-скриптах.** При генерации PHP-файлов (render.php) через Python экранирование `$` переменных в многострочном коде ломается. Надёжный путь:
1. Написать Python-скрипт в `/opt/data/` через `write_file` с raw string `r"""..."""` для PHP-кода
2. Запустить: `sudo python3 /opt/data/script.py /var/www/.../render.php`
3. Проверить через `php -l /путь/к/файлу.php`

**Pitfall — Gutenberg HTML-комментарии имеют строгую длину.** При программной замене блоков в `post_content` через Python срезы строк считаются по символам, не по байтам. Эмодзи (🎤, 🔲 и т.д.) занимают 4 байта но 1 символ — позиции в текстовом режиме (`len(str)`) отличаются от бинарного (`len(bytes)`).

Критические длины комментариев:
- `<!-- wp:columns -->` = **20** символов (не 23)
- `<!-- /wp:columns -->` = **20** символов (не 23)
- `<!-- wp:column -->` = **17** символов
- `<!-- /wp:column -->` = **17** символов
- `<!-- /wp:group -->` = **17** символов

**Всегда проверять `len()` перед заменой срезов.** Ошибка в длине на 3 символа приводит к склеиванию тегов (`<!-- /wp:columns -->/div>`) и битому HTML.

**Процесс проверки:**
1. После замены сохранить `post_content` во временный файл
2. Проверить через curl, что финальный HTML не содержит склеенных тегов:
   `sudo curl -s http://site.com/ | grep "/di v>\|/di$"`
3. Если видно артефакты — пересчитать срезы с правильной длиной комментариев

**Pitfall — `core/columns` игнорирует `className` и `anchor` при программном редактировании post_content.** WP 7.0 генерирует свои CSS-классы (`wp-container-core-columns-is-layout-*`) и не выводит user-указанные `className` или `anchor` на columns-блоке. Атрибуты `{"className":"my-class","anchor":"my-id"}` в комментарии `<!-- wp:columns {} -->` НЕ срабатывают.
- `wp:group` блок также может игнорировать `anchor` при программной вставке
- `wp:cover` и `wp:heading` обычно поддерживают anchor корректно
- **Решение:** стилизовать columns через CSS-селектор по позиции (`:nth-of-type()`), или добавить кастомный CSS в style.css темы, переопределяющий `flex-wrap`. См. `references/columns-layout-workarounds.md`

**Pitfall — WP генерирует `flex-wrap:nowrap` для всех columns блоков.** Класс `.wp-container-core-columns-is-layout-*` имеет дефолтное значение `flex-wrap:nowrap`. Чтобы сделать колонки с переносом строк (3 в ряду), нужно переопределить в style.css:
```css
.wp-block-columns:nth-of-type(2){flex-wrap:wrap!important}
.wp-block-columns:nth-of-type(2)>.wp-block-column{flex-basis:calc(33.333% - 14px)!important;flex-grow:0!important}
```

## 🏷️ Именование блоков и CSS-классов

**Правила именования (утверждено 20.06.2026):**
- Название блока в редакторе — **английское** (например, «Card», не «Карточка»)
- CSS-базовый класс — **`wp-block-group-card`** (следует Gutenberg-конвенции)
- Варианты стилизации — через модификаторы **`is-style-*`** (встроенная Gutenberg-механика)
- Панель настроек (label) — на русском, для удобства пользователя
- Пространство имён блока: `projectname/blockname` (например `robodog/card`)

Подробный пример с 6 вариантами стилизации: `references/custom-block-examples.md`

## Кастомные Gutenberg-блоки (block.json + PHP render)

### Структура блока

```
blocks/block-name/
├── block.json    # Метаданные блока
├── index.js      # Редактор (vanilla JS, глобальный wp объект)
├── style.css     # Стили фронтенда
└── render.php    # Серверный рендеринг (dynamic block)
```

### block.json
```json
{
  "apiVersion": 2,
  "name": "robodog/block-name",
  "title": "Название",
  "category": "design",
  "icon": "screenoptions",
  "attributes": { "title": {"type":"string","default":""} },
  "supports": { "html": false, "align": false },
  "editorScript": "file:./index.js",
  "style": "file:./style.css",
  "render": "render.php"
}
```

### Регистрация в functions.php
```php
add_action('init', function() {
    register_block_type(__DIR__ . '/blocks/block-name');
});
```

### JS-редактор (vanilla JS, без сборки)

```javascript
(function(wp) {
    var el = wp.element.createElement;
    var InspectorControls = wp.blockEditor.InspectorControls;
    var PanelBody = wp.components.PanelBody;
    var TextControl = wp.components.TextControl;
    var useBlockProps = wp.blockEditor.useBlockProps;

    wp.blocks.registerBlockType('robodog/block-name', {
        title: 'Название',
        icon: 'screenoptions',
        category: 'design',
        attributes: { title: { type: 'string', default: '' } },
        edit: function(props) {
            return el('div', useBlockProps(),
                el(InspectorControls, null,
                    el(PanelBody, { title: 'Настройки' },
                        el(TextControl, { label: 'Заголовок', value: props.attributes.title,
                            onChange: function(v) { props.setAttributes({ title: v }); } })
                    )
                ),
                el('div', { style: { padding: '20px', background: '#f0f1f5', borderRadius: '12px' } },
                    props.attributes.title ? el('h3', {}, props.attributes.title) : null
                )
            );
        },
        save: function() { return null; } // dynamic block
    });
})(window.wp);
```

**Правило:** `save` возвращает `null` для динамических блоков (рендер через PHP).

### Render.php
```php
<?php
$title = $attributes['title'] ?? '';
$content = $content; // InnerBlocks content
?>
<div class="robodog-block <?php echo esc_attr($className ?? ''); ?>">
  <!-- HTML разметка -->
</div>
```

### Проверка регистрации
```bash
sudo -u www-data wp --path=/var/www/site2 eval '
$reg = WP_Block_Type_Registry::get_instance()->get_all_registered();
foreach($reg as $name => $type) {
    if(strpos($name, "robodog") !== false) echo $name . "\n";
}
'
```

Подробные примеры блоков: `references/custom-block-examples.md` в этом навыке.

### ### Slider (карусель) — block.json + InnerBlocks + CSS scroll-snap

Слайдер строится как контейнерный блок, принимающий внутрь `core/columns` с карточками. На фронтенде — CSS `scroll-snap` + JS навигация.

**block.json:**
```json
{
  "apiVersion": 2,
  "name": "robodog/slider",
  "title": "Слайдер",
  "category": "design",
  "icon": "slides",
  "attributes": {
    "autoplay": { "type": "boolean", "default": false },
    "interval": { "type": "number", "default": 4 }
  },
  "supports": { "html": false, "align": ["wide","full"] },
  "editorScript": "file:./index.js",
  "style": "file:./style.css",
  "render": "render.php"
}
```

**JS-редактор (InnerBlocks + template):**
```javascript
wp.blocks.registerBlockType('robodog/slider', {
    title: 'Слайдер', icon: 'slides', category: 'design',
    edit: function(props) {
        return el('div', useBlockProps(),
            el(InspectorControls, null, /* настройки автопрокрутки */),
            el('div', { className: 'robodog-slider-editor' },
                el(InnerBlocks, {
                    allowedBlocks: ['core/columns', 'core/column', 'robodog/card', 'core/group'],
                    template: [['core/columns', {}, [
                        ['core/column', {}, [['robodog/card', {title:'Слайд 1'}]]],
                        ['core/column', {}, [['robodog/card', {title:'Слайд 2'}]]],
                        ['core/column', {}, [['robodog/card', {title:'Слайд 3'}]]]
                    ]]]
                })
            )
        );
    },
    save: function() { return el('div', useBlockProps.save(), el(InnerBlocks.Content)); }
});
```

**CSS (scroll-snap + стрелки):**
```css
.robodog-slider-track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:20px}
.robodog-slider-track > *{flex:0 0 calc(33.333% - 14px);scroll-snap-align:start}
.robodog-slider-btn{width:40px;height:40px;border-radius:50%;border:2px solid #00063A;background:#fff;cursor:pointer}
```

**Render.php + JS (навигация, автопрокрутка, точки):**
```php
<div class="robodog-slider" data-autoplay="<?php echo $autoplay ? 'true' : ''; ?>">
  <div class="robodog-slider-track"><?php echo $content; ?></div>
  <div class="robodog-slider-nav">
    <button class="robodog-slider-btn robodog-slider-prev">‹</button>
    <div class="robodog-slider-dots"></div>
    <button class="robodog-slider-btn robodog-slider-next">›</button>
  </div>
</div>
<script>
// scroll-snap + dots update + prev/next + autoplay с mouseenter/mouseleave
</script>
```

Принцип: колонки внутри слайдера не ломаются на мобильных (flex:0 0 85% на <600px), свайп работает нативно.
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

### Вариант А: Путь на существующем HTTP-сервере (handle_path)

Если Caddy слушает порт 8085 (или другой) с `file_server`, добавляем путь:

```caddy
http://:8085 {
    handle_path /site2/* {           # /site2/ → WordPress
        reverse_proxy 172.17.0.3:8777
    }
    handle_path /oauth-callback/* {
        reverse_proxy 172.17.0.2:8790
    }
    root * /var/www
    file_server
}
```

**Pitfall:** WordPress генерирует ссылки без `/site2/` префикса. При клике на внутреннюю ссылку браузер идёт на `/about/` а не на `/site2/about/` → 404. Решение: настроить WordPress site URL как `http://domain.com:8085` и использовать host-based маршрутизацию.

**Pitfall — 301 редирект от WordPress:** Если site URL не совпадает с URL в браузере, WordPress делает 301 редирект на правильный URL. Использовать `curl -sL` (follow redirects) или браузер.

### Вариант Б: Хост-маршрутизация на порту (host matching)

Лучший способ — proxy по заголовку Host, без пути:

```caddy
http://:8085 {
    handle {
        @site2_host host site2.nip.io
        handle @site2_host {
            reverse_proxy 172.17.0.3:8777
        }
    }
    # остальные пути...
    root * /var/www
    file_server
}
```

WordPress настраивается с URL `http://site2.nip.io:8085`. Все ссылки генерируются правильно, редиректов нет.

### Вариант Г: Поддомен nip.io с отдельным портом (НАДЁЖНО)

Для сайтов на отдельном порту — комбинация host matching + порт:

```caddy
http://site2.91.132.57.16.nip.io:8085 {
    reverse_proxy 172.17.0.3:8777
}

http://:8085 {
    # другие сервисы на том же порту
}
```

Это создаёт две записи на порту 8085: одну с host-матчингом для site2, вторую без (fallback). WordPress настраивается с URL `http://site2.91.132.57.16.nip.io:8085`. **Не требует `tls internal`** — работает по HTTP без сертификатов.

**Pitfall — WordPress site URL:** После смены site URL на публичный, старый URL (localhost) перестаёт работать. Перед тестированием через proxy убедиться что site URL в БД совпадает с публичным URL.

**Pitfall — IP контейнера меняется после перезапуска:** После перезапуска контейнера Hermes IP контейнера может измениться (172.17.0.3 → 172.17.0.4). Проверить: `hostname -I`. Caddy proxy указывает на старый IP → 502 Bad Gateway. Починить:
```bash
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 "sed -i 's/172.17.0.3:8777/172.17.0.4:8777/g' /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile"
```
Симптом: WordPress локально работает (curl localhost:8777 → 200), но через Caddy — 502.

Для тестовых сайтов — поддомен вида `site2.IP.nip.io`:

```caddy
site2.91.132.57.16.nip.io {
    reverse_proxy 172.17.0.3:8777
}
```

**Pitfall — tls internal + HTTP:** Если блок использует `tls internal`, он ожидает HTTPS на порту 443. При HTTP-запросе на порт 80 блок не срабатывает, Caddy отдаёт 404. 
**Решение:** Не указывать `tls internal` — тогда Caddy слушает на порту 80 (HTTP) по умолчанию.

**Pitfall — `*` wildcard в Caddy:** Если есть блок `*.91.132.57.16.nip.io`, он перехватывает ВСЕ запросы к поддоменам, включая более конкретные. Удалить wildcard или разместить конкретные блоки ДО wildcard.

**Pitfall — конфликт `:80` с `http_port 80`:** Нельзя создать блок `site2.nip.io:80` если уже есть глобальный `http_port 80`. Использовать или `http://site2.nip.io` (без порта — привязка к глобальному порту 80), или отдельный порт `:8085` с host-матчингом.

**Pitfall — WordPress site URL:** Если WordPress установлен с URL `http://localhost:8777`, а снаружи доступен как `http://site2.nip.io:8085`, WP будет редиректить на `http://localhost:8777`. Решение:
```bash
wp option update siteurl 'http://site2.nip.io:8085'
wp option update home 'http://site2.nip.io:8085'
# Или в wp-config.php:
echo "define('WP_HOME','http://site2.nip.io:8085');" >> wp-config.php
echo "define('WP_SITEURL','http://site2.nip.io:8085');" >> wp-config.php
```

**Pitfall — infinite redirect loop (301 → self):** Если site URL совпадает с URL прокси, но WordPress всё равно редиректит сам на себя (Location: тот же URL), проблема в том что Caddy смешивает два блока на одном порту. Решение: не использовать `handle { @host ... }` внутри общего `http://:8085` — вынести WordPress в отдельный блок `http://hostname.nip.io:8085 { reverse_proxy ... }` и не смешивать с общим сервером.

**Pitfall — Caddy `handle` с `@host` не работает на одном порту с `http://:8085`:** Если на порту 8085 есть общий блок `http://:8085 { handle { @wp host wp.nip.io ... } }` и другие пути, Caddy может не сопоставить хост правильно. WordPress отвечает контентом из `root * /var/www; file_server` (соседнего сервиса), а не из WP. Решение: разделить на два отдельных блока — `http://wp.nip.io:8085 { reverse_proxy ... }` и `http://:8085 { ... остальные сервисы ... }`.

**Pitfall — После перезапуска контейнера проверить IP в Caddy:** `hostname -I` покажет новый IP. Обновить в Caddyfile адрес контейнера с WordPress (172.17.0.X:8777). Без этого — 502 Bad Gateway через Caddy.

### .htaccess НЕ работает — это Apache/Nginx фича. Rewrite rules в корне WP не влияют на то, как Caddy обрабатывает запросы.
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
