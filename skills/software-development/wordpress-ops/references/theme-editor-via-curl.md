# Редактирование файлов темы/плагина через Theme Editor (curl)

Когда **SSH, Docker, wp-cli, SFTP недоступны**, но есть рабочий сеанс администратора WP.

## Воркфлоу

```bash
# 1. Логин
curl -s -c /tmp/wp-cookies.txt \
  -L 'http://site/wp-login.php' \
  -d 'log=admin&pwd=PASS&wp-submit=Log+In&redirect_to=%2Fwp-admin%2F&testcookie=1'

# 2. Прочитать файл (получить содержимое + nonce)
PAGE=$(curl -s -b /tmp/wp-cookies.txt \
  'http://site/wp-admin/theme-editor.php?file=functions.php&theme=THEME-SLUG')

# Nonce — ВНИМАНИЕ: name="nonce" а НЕ _wpnonce!
NONCE=$(echo "$PAGE" | python3 -c "
import sys, re, html
content = sys.stdin.read()
m = re.search(r'id=\"nonce\"[^>]*value=\"([^\"]+)\"', content)
print(m.group(1) if m else '')

# Текущее содержимое файла (из textarea)
# m = re.search(r'id=\"newcontent\"[^>]*>(.*?)</textarea>', content, re.DOTALL)
# val = html.unescape(m.group(1))
")

# 3. Сохранить через POST
curl -s -b /tmp/wp-cookies.txt \
  -L 'http://site/wp-admin/theme-editor.php' \
  --data-urlencode "nonce=$NONCE" \
  --data-urlencode '_wp_http_referer=/wp-admin/theme-editor.php?file=functions.php&theme=THEME-SLUG' \
  --data-urlencode 'action=update' \
  --data-urlencode 'file=functions.php' \
  --data-urlencode 'theme=THEME-SLUG' \
  --data-urlencode 'scrollto=0' \
  --data-urlencode 'newcontent=<?php // ...'
```

## Ключевые отличия от profile.php

| Параметр | profile.php | theme-editor.php |
|---|---|---|
| Nonce field name | `_wpnonce` | **`nonce`** (без префикса) |
| Nonce input id | `_wpnonce` | `nonce` |
| File param | нет | `file=functions.php` (относительный путь) |
| Theme param | нет | `theme=gbm-template` (slug темы) |

## Проверка после сохранения

```bash
# Перечитать страницу редактора — найти строку в textarea
PAGE2=$(curl -s -b /tmp/wp-cookies.txt \
  'http://site/wp-admin/theme-editor.php?file=functions.php&theme=THEME-SLUG')
echo "$PAGE2" | python3 -c "
import sys, re, html
content = sys.stdin.read()
m = re.search(r'id=\"newcontent\"[^>]*>(.*?)</textarea>', content, re.DOTALL)
if m:
    val = html.unescape(m.group(1))
    print('align-wide' in val and 'FOUND' or 'NOT FOUND')
"
```

## Ограничения

- Только если `DISALLOW_FILE_EDIT` не включён в wp-config.php
- Nonce живёт одну сессию — брать свежий перед каждым POST
- При 302 redirect нужно `-L` чтобы проверить, что нет ошибки
- Не подходит для бинарных файлов
- Не подходит для файлов > 50KB (лимит textarea)
