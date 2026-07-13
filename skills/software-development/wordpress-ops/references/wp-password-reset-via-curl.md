# Смена пароля админа WordPress через curl

Когда **SSH, Docker, wp-cli недоступны**, но есть рабочий сеанс администратора (или старый пароль).

## Воркфлоу

```bash
# 1. Логин со старым паролем → сохраняем cookies
curl -s -c /tmp/wp-cookies.txt \
  -L 'http://site/wp-login.php' \
  -d 'log=admin&pwd=OLDPASS&wp-submit=Log+In&redirect_to=%2Fwp-admin%2F&testcookie=1'

# 2. Получаем свежий _wpnonce со страницы профиля
FRESH=$(curl -s -b /tmp/wp-cookies.txt 'http://site/wp-admin/profile.php')
NONCE=$(echo "$FRESH" | grep -oP 'id="_wpnonce"[^>]*value="\K[^"]+')

# 3. POST на profile.php со всеми обязательными полями
curl -s -L -b /tmp/wp-cookies.txt -c /tmp/wp-cookies.txt \
  'http://site/wp-admin/profile.php' \
  --data-urlencode "_wpnonce=$NONCE" \
  --data-urlencode '_wp_http_referer=/wp-admin/profile.php' \
  --data-urlencode 'from=profile' \
  --data-urlencode 'checkuser_id=1' \
  --data-urlencode 'action=update' \
  --data-urlencode 'user_id=1' \
  --data-urlencode 'nickname=admin' \
  --data-urlencode 'email=admin@example.com' \
  --data-urlencode 'pass1=NEWPASS' \
  --data-urlencode 'pass2=NEWPASS' \
  --data-urlencode 'pw_weak=on' \
  --data-urlencode 'admin_color=modern' \
  --data-urlencode 'admin_bar_front=1' \
  --data-urlencode 'syntax_highlighting=true' \
  --data-urlencode 'submit=Update Profile'
```

## Обязательные поля

| Поле | Значение | Зачем |
|---|---|---|
| `_wpnonce` | из `id="_wpnonce"` на странице | CSRF-защита |
| `action` | `update` | hidden field, не URL param |
| `user_id` | `1` (или ID админа) | hidden field |
| `nickname` | `admin` | обязательное поле, без него ошибка |
| `email` | `admin@example.com` | обязательное поле |
| `pass1` + `pass2` | новый пароль | одинаковые значения |
| `pw_weak` | `on` | разрешает слабый пароль (если нужно) |
| `admin_color` | `modern` (любой) | radio button, обязан быть |
| `admin_bar_front` | `1` | checkbox |
| `syntax_highlighting` | `true` | checkbox |

## Проверка

```bash
# Логин с новым паролем → ожидаем cookie с logged_in
curl -s -c /tmp/wp-check.txt \
  -L 'http://site/wp-login.php' \
  -d 'log=admin&pwd=NEWPASS&wp-submit=Log+In&redirect_to=%2Fwp-admin%2F&testcookie=1'
grep -c 'wordpress_logged_in' /tmp/wp-check.txt  # → 1 OK, 0 fail

# Старый пароль должен вернуть 0
```

## Питфоллы

- **302 redirect без `-L`** → curl не следует редиректу, ответ пустой. Всегда `-L`.
- **Nonce устаревает** после каждого POST. Бери свежий перед каждым запросом.
- **Ошибка «Please enter a nickname»** → забыл передать `nickname` и `email`.
- **Не все поля переданы** → WordPress молча перезагружает страницу без сохранения. Ищи `Profile updated` в ответе.
