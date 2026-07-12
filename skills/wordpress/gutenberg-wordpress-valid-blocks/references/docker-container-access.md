# Docker WordPress Container Access

## Server topology (91.132.57.16)

WordPress сайт работает в Docker-контейнерах на хосте:

| Компонент | Контейнер | Образ | Порт |
|-----------|-----------|-------|------|
| WordPress | `wp-demo` | `wordpress:6.7` | 8095 → 80 |
| Database | `wp-db` | `mariadb:11` | internal |

Тема: `gbm-template` (Бизнес-Машина CMS) — кастомная дочерняя тема.

## SSH-доступ

Парольный SSH (без ключей) — используй `SSH_ASKPASS` + `setsid`:

```bash
#!/bin/bash
echo "PASSWORD"
# save as ~/tmp/pass.sh, chmod +x

# SSH
SSH_ASKPASS_REQUIRE=force SSH_ASKPASS=~/tmp/pass.sh \
  setsid -w ssh -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null \
    -o ConnectTimeout=10 root@HOST "command"
```

**Важно:** `setsid` блокирует foreground-режим terminal(). Используй `background=true` + `notify_on_complete=true` + `process(action='wait')`.

## Поиск WP credentials в контейнере

```bash
docker exec wp-demo env | grep -i WORDPRESS
# → WORDPRESS_DB_USER, WORDPRESS_DB_PASSWORD, WORDPRESS_DB_NAME
```

WordPress использует environment variables (не wp-config.php напрямую):

```php
define('DB_NAME', getenv_docker('WORDPRESS_DB_NAME', 'wordpress'));
define('DB_USER', getenv_docker('WORDPRESS_DB_USER', 'example username'));
define('DB_PASSWORD', getenv_docker('WORDPRESS_DB_PASSWORD', 'example password'));
```

## Сброс пароля админа

В контейнере `wp-demo` установлен **wp-cli**:

```bash
docker exec wp-demo wp user update admin --user_pass='NEWPASS' --allow-root
```

Проверка:
```bash
docker exec wp-demo wp user list --allow-root
```

## Доступ к БД

```bash
# Войти в SQL контейнер
docker exec wp-db mysql -u wpuser -p'wppass' wpdemo -e "SELECT * FROM wp_users;"
```

MariaDB без `mysql` клиента — используй утилиты из контейнера или `docker exec wp-demo wp db query`.

## Чтение/редактирование постов

```bash
# Получить post content как JSON
docker exec wp-demo wp post get 99 --format=json --allow-root

# Сохранить файл из контейнера на хост
docker exec wp-demo sh -c "wp post get 99 --format=json --allow-root > /tmp/post99.json"
docker cp wp-demo:/tmp/post99.json /tmp/post99.json

# Обновить пост (content из файла)
# Используй PHP или wp-cli с stdin pipe
cat new_content.html | docker exec -i wp-demo wp post update 99 --post_content=- --allow-root
```

## Docker compose для этого Wordpress

Контейнеры НЕ управляются docker-compose — запущены вручную через `docker run`.

Связанные контейнеры на том же хосте:
- `wp-demo` — WordPress 6.7, 0.0.0.0:8095→80
- `wp-db` — MariaDB 11, internal 3306
- `wp-demo` НЕ связан сетью с другими проектами (bormostats, stairs, cloude-test)

## Проверка валидности блоков

После правок через wp-cli или Docker — открыть редактор в браузере и запустить в консоли:

```js
wp.data.select('core/block-editor').getBlocks().flatMap(
  function walk(b, d=0) { return [{name: b.name, valid: b.isValid}].concat(
    ...b.innerBlocks.map(ib => walk(ib, d+1)));
  }
).filter(x => !x.valid);
```
