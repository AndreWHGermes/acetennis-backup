# Стартовая страница Теннисной школы «Эйс»
## Развёртывание

### 1. Закинуть папку на сервер
Загрузите папку `start` на ваш сервер, например в `/var/www/html/start/`

```
site.ru/
├── ... (ваш основной сайт)
└── start/
    ├── index.php      ← Пользовательский сайт
    ├── admin.php      ← Админ-панель (под паролем)
    ├── .htaccess      ← Защита
    ├── output/        ← Сгенерированный сайт
    ├── data/          ← Данные (закрыто)
    ├── api/           ← API (закрыто)
    └── ...
```

### 2. Ссылки
- **Пользователь:** `site.ru/start/` — сразу видит сайт школы
- **Админка:** `site.ru/start/admin.php` — вход по паролю

### 3. Пароль
Пароль от админки: `admin|@ceTenn1s`

Чтобы сменить — отредактируйте `data/auth.php`:
```bash
echo -n "новый_пароль" | sha256sum
```
И вставьте полученный хеш в `$admin_password_hash`.

### 4. Права на папки
```bash
chmod -R 755 /var/www/html/start/
chmod 644 /var/www/html/start/data/auth.php
```

### 5. Apache (если .htaccess не работает)
Убедитесь, что в конфиге Apache включено:
```apache
<Directory /var/www/html/start>
    AllowOverride All
</Directory>
```

### 6. Сборка сайта
После изменений в админке нажмите «Собрать сайт».
Либо выполните: `curl -s http://site.ru/start/api/build.php`
