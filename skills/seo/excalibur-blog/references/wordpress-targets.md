# WordPress Targets

## gptconnect.tw1.ru (Timeweb) — основной для публикации

- URL: https://gptconnect.tw1.ru
- XML-RPC: `https://gptconnect.tw1.ru/xmlrpc.php`
- WP-CLI: недоступен (внешний хостинг)
- Тема: Twenty Twenty-Five
- Плагины: Akismet, Classic Editor, Yoast SEO
- Категории: Uncategorized (id=1)
- Пользователь: admin / a6b7q3lk
- БД (Timeweb): fedorkap_gptconnect / U2cBtmam

**Особенности:**
- ✅ Доступен снаружи — статьи сразу live
- ❌ Тема не стилизует `<table>` — нужны инлайн-стили
- ❌ Вырезает inline `<svg>` — нужна конвертация в PNG
- ✅ Custom CSS работает через `post_type='custom_css'`
- ✅ Featured images через XML-RPC `wp.uploadFile`

**Быстрая публикация:**
```bash
python3 /opt/data/excalibur/scripts/excalibur_publish_xmlrpc.py \
  --article-dir memory/blog/articles/BXX-slug \
  --wp-url 'https://gptconnect.tw1.ru/xmlrpc.php' \
  --wp-user admin --wp-pass 'a6b7q3lk' --status publish
```

## Локальный WordPress (контейнер) — dev/test

- URL: http://localhost
- XML-RPC: `http://localhost/xmlrpc.php`
- WP-CLI: `sudo -u www-data wp --path=/var/www/html`
- Тема: Twenty Twenty-Five
- Пользователи: admin / excalibur2026! (сброшен 16.06.2026)
- Категории: Uncategorized (id=1), Лестницы (id=2)

**Стек:** nginx 1.26.3 + PHP 8.4 FPM + MariaDB 11.8.6

**Запуск после перезагрузки контейнера:**
```bash
sudo /usr/sbin/mariadbd --user=mysql --datadir=/var/lib/mysql &
sleep 3
sudo /etc/init.d/php8.4-fpm start
sudo nginx
```

**Публикация:**
```bash
python3 /opt/data/excalibur/scripts/excalibur_publish_xmlrpc.py \
  --article-dir memory/blog/articles/BXX-slug --status publish
```

## blog.spbstairs.info (планируется)

- Caddy: добавлен в конфиг (`spbstairs.info, blog.spbstairs.info → 172.17.0.4:80`)
- DNS: A-запись не добавлена (Reg.ru add_alias NO_PARAM)
- Нужно: добавить blog A-запись через веб-интерфейс Reg.ru
