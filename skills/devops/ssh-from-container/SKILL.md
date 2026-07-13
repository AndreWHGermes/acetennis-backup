---
name: ssh-from-container
description: "SSH-доступ к хосту acetennis.ru из Docker-контейнера Hermes через SSH_ASKPASS + setsid. Root-пароль @ceTenn1s, процедура подключения, типовые команды.

**Дополнительный метод — прямой SSH с ключом:** `~/.ssh/id_ed25519` работает для прямого доступа к `root@91.132.57.16` (публичный IP сервера) без setsid/askpass. Используется для SCP и docker exec без Docker gateway."
---

# SSH из контейнера на хост acetennis.ru

**ВАЖНО:** Все команды к хосту выполняются через key-based SSH (без пароля, без SSH_ASKPASS). Парольный метод — только для экстренных случаев, когда ключ перестал работать.

**Доступные ключи:** оба `~/.ssh/id_rsa` и `~/.ssh/id_ed25519` работают для аутентификации на хосте. Если один отвалился (`Permission denied`), попробуй другой ключ — они могут рассинхронизироваться независимо.

## Учётные данные

| Параметр | Значение |
|----------|----------|
| Хост (внешний) | `91.132.57.16` (acetennis.ru) |
| Docker host gateway | `172.17.0.1` (из контейнера hermes) |
| Пользователь | `root` |
| Пароль (резервный) | `@ceTenn1s` |
| **Основной метод** | **key-based SSH через id_rsa или id_ed25519** |
| Резервный метод | SSH_ASKPASS + setsid (пароль, когда ключ не работает) |

**Оба ключа работают:** `~/.ssh/id_rsa` и `~/.ssh/id_ed25519`. Подключаться можно как к `172.17.0.1` (Docker gateway — чуть быстрее), так и напрямую к `91.132.57.16` (внешний IP — работает, если gateway не отвечает).

## Процедура подключения

### ✅ Основной метод — key-based SSH (единственный используемый)

Оба ключа `id_rsa` и `id_ed25519` в `/opt/data/home/.ssh/` работают для аутентификации на хосте. Подключаться можно через `172.17.0.1` (Docker gateway — быстрее, не покидает локальную сеть) или через `91.132.57.16` (внешний IP — работает когда gateway недоступен):

```bash
# Через Docker gateway (быстрее)
ssh -i /opt/data/home/.ssh/id_rsa \
  -o StrictHostKeyChecking=accept-new \
  -o ConnectTimeout=10 \
  root@172.17.0.1 '<команда>'

# Через внешний IP (работает всегда)
ssh -i ~/.ssh/id_rsa \
  -o StrictHostKeyChecking=no \
  -o ConnectTimeout=10 \
  root@91.132.57.16 '<команда>'
```

**Если ключ не принимается (Permission denied/denied):**
1. Попробуй другой ключ (`id_ed25519` вместо `id_rsa` или наоборот) — они могут рассинхронизироваться независимо
2. Попробуй другой адрес (`172.17.0.1` vs `91.132.57.16`)
3. Переключиться на парольный метод (SSH_ASKPASS + setsid, см. ниже)

**Примечание:** Host-алиас `acetennis-host` из `~/.ssh/config` может не резолвиться (`Name or service not known`). Всегда используйте прямой IP.
- Не нужны `SSH_ASKPASS`, `setsid`, скрипты с паролем
- Работает в foreground-режиме `terminal()` (не требует background)
- Быстрее (нет задержки на ввод пароля)
- Не зависит от пароля в `/tmp/askpass.sh`

**Когда key-based не работает:** см. «Порядок действий при отказе key-based auth» ниже.

### 🔁 Резервный метод — SSH_ASKPASS + setsid (пароль)

Использовать ТОЛЬКО когда key-based не работает (ключ отозван, host key changed).

### Шаг 1 — создать скрипт с паролем

```bash
cat > /tmp/askpass.sh << 'SCRIPT'
#!/bin/sh
echo "@ceTenn1s"
SCRIPT
chmod +x /tmp/askpass.sh
```

### Шаг 2 — установить переменные

```bash
export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0
```

### Шаг 3 — выполнить команду

**ВАЖНО:** `setsid` не работает в foreground-режиме terminal(). Команды выполняются в **background** с `notify_on_complete=true`, результат читается через `process(action='wait')`.

```python
terminal(background=True, notify_on_complete=True, command="""cat > /tmp/askpass.sh << 'SCRIPT'
#!/bin/sh
echo "@ceTenn1s"
SCRIPT
chmod +x /tmp/askpass.sh

export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0

setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \\
  -o PreferredAuthentications=password \\
  root@91.132.57.16 '<команда>'
""")
# Затем: process(action='wait', session_id='...')
```

### Залить файл через base64 (безопасно для JS/PHP с кавычками, и когда pipe падает)

Когда нужно записать JS/PHP файл в Docker-контейнер на хосте, и SSH heredoc + cat обрезает кавычки, **или когда прямой pipe (`cat | ssh ... cat >`) падает с `Connection reset by peer`:**

**Base64 pipe надёжнее прямого pipe:** прямой pipe (`cat | ssh ... cat >`) может упасть на файлах >~100KB или при нестабильном соединении, т.к. бинарные данные или спецсимволы ломают SSH-канал. Base64 — чистый ASCII — проходит без ошибок.

```bash
# Одна команда: base64 локально → декодировать на хосте → записать
base64 /opt/data/path/to/file.html | ssh -i ~/.ssh/id_rsa root@172.17.0.1 "base64 -d > /opt/data/builder/file.html"
```

```bash
# Локально: закодировать файл в base64
base64 -w0 /path/to/local/file.js > /tmp/file.b64

# Через SSH: скопировать base64 на хост
export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0
setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password \
  root@91.132.57.16 'cat > /tmp/file.b64' < /tmp/file.b64

# Декодировать напрямую в контейнер
setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password \
  root@91.132.57.16 \
  'base64 -d /tmp/file.b64 | docker exec -i wp-demo sh -c "cat > /path/in/container/file.js"'
```

**Условия:** файл должен помещаться в RAM (не гигабайты). Альтернатива — `docker cp` через хост (скопировать на хост, потом скопировать в контейнер).

**🚨 Критический питфолл:** `cat > /var/www/file.php < /tmp/file.b64` копирует base64-строку, **НЕ декодированный контент**. Файл на хосте начинается с `PD9wa` (base64 от `<?ph`) вместо `<?php`. После копирования обязательно **декодировать**:

```bash
# Проверка
head -c 5 /var/www/target/file.php
# Если видите PD9wa — файл в base64, декодируйте:
base64 -d /var/www/target/file.php > /var/www/target/file.php.decoded
mv /var/www/target/file.php.decoded /var/www/target/file.php
```

Или копировать уже декодированным за один шаг:
```bash
base64 -d /tmp/file.b64 | setsid ssh ... 'cat > /var/www/target/file.php'
```

См. также таблицу ошибок ниже — строка «Файл на хосте остаётся в base64».

### Base64 pipe — запись файла в Docker-контейнер (key-based)

Самый простой и надёжный способ записать файл в контейнер — pipe base64 прямо в команду. Не требует SSH_ASKPASS, промежуточных файлов или docker cp:

```bash
# Локально: закодировать, передать по SSH, декодировать, записать в контейнер
echo "BASE64_ENCODED_CONTENT" | base64 -d | ssh -i ~/.ssh/id_ed25519 \
  -o StrictHostKeyChecking=accept-new root@172.17.0.1 \
  "docker exec -i cms-php bash -c 'cat > /var/www/html/start/editor.html'"
```

**Как использовать в execute_code (Python):**

```python
from hermes_tools import terminal
import base64

# Read or prepare the file content
file_content = open('/tmp/myfile.html').read()  # or construct as string

# Encode to base64
b64 = base64.b64encode(file_content.encode()).decode()

# Pipe via SSH into container
cmd = f'echo "{b64}" | base64 -d | ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new root@172.17.0.1 "docker exec -i cms-php bash -c \'cat > /var/www/html/start/file.html\'"'
r = terminal(cmd, timeout=30)
print(f"Exit: {r['exit_code']}, {r['output'][:100]}")
```

**Преимущества:**
- Работает с key-based auth (без SSH_ASKPASS)
- Файл создаётся с правами по умолчанию внутри контейнера (обычно www-data, не root)
- Нет проблем с экранированием кавычек (base64 — чистый ASCII)
- Одна команда, без промежуточных файлов
- Не требует `docker cp` (который создаёт root:root файлы)

**Лимит:** inline echo работает до размера командной строки (обычно ~2MB base64 ≈ ~1.5MB исходный файл). Для файлов больше 2MB — двухшаговый метод (записать base64 на хост, потом декодировать).

### SCP напрямую в bind mount на хосте (альтернатива docker exec pipe)

Если Docker-контейнер использует bind mount (директория с хоста монтируется в контейнер), можно копировать файл **напрямую в bind mount path на хосте** — файл автоматически станет доступен внутри контейнера:

```bash
scp -i ~/.ssh/id_ed25519 /opt/data/builder/editor.html root@172.17.0.1:/opt/data/builder/editor.html
```

**Проверка bind mount контейнера:**
```bash
docker inspect <container-name> --format "{{json .Mounts}}" | python3 -m json.tool
```

**Когда использовать SCP вместо docker exec pipe:**
- ✅ Файл до ~2MB (лимит SCP)
- ✅ Нужно просто обновить файл, без chown/permissions
- ✅ Bind mount RW, а не read-only
- ✅ Контейнер использует ту же директорию, что и bind mount (не snapshot)

**Когда НЕ использовать:** файлы из Hermes-контейнера могут не синхронизироваться с хостом. Если `docker exec <container> wc -c /path` показывает другой размер, чем на хосте — контейнер имеет stale snapshot. Решение: `docker cp` + `apache2ctl graceful`.

После SCP — всегда перезагрузить сервис внутри контейнера (для PHP/OPcache):
```bash
ssh root@172.17.0.1 'docker exec <container> apache2ctl graceful'
```

Перед изменением любого файла на сервере — сделать бэкап:

```bash
ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new root@172.17.0.1 \
  "docker exec cms-php bash -c 'cp /var/www/html/start/editor.html /var/www/html/start/editor.html.bak && echo BACKUP_DONE'"
```

### Быстрый inline — base64 через echo (до ~130KB base64)

PHP скрипты можно передавать inline через base64 прямо в команде SSH:

```bash
export SSH_ASKPASS=/tmp/askpass.sh; export SSH_ASKPASS_REQUIRE=force; export DISPLAY=dummy:0
B64=$(cat script.php | base64 -w0)
setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password root@91.132.57.16 \
  "echo '${B64}' | base64 -d | docker exec -i wp-demo php"
```

**Проверенный лимит (тест 28.06.2026):** inline base64 работает **до ~130KB** (~97KB исходный PHP-файл). При 135KB+ SSH падает с "Argument list too long".

**Для файлов >130KB используйте двухшаговый метод:**
```bash
# Шаг 1: скопировать base64 на хост
setsid ssh ... root@91.132.57.16 'cat > /tmp/file.b64' < /tmp/file.b64

# Шаг 2: декодировать и выполнить
setsid ssh ... root@91.132.57.16 'base64 -d /tmp/file.b64 | docker exec -i wp-demo php'
```

**Признак переполнения SSH:** команда возвращает "Connection closed by ... port 22" сразу после отправки, без вывода PHP. Решение — перейти на двухшаговый метод.

## Типовые команды с хоста

### Выполнить команду внутри контейнера от root
```bash
docker exec -u root hermes bash -c "<команда>"
```

### Записать файл в контейнер через pipe (без docker cp /dev/stdin)

Лучший способ обновить файл внутри контейнера — напрямую через `docker exec -i` с pipe, а не через `docker cp`:

```bash
cat /local/path/file.php | ssh root@172.17.0.1 \
  "docker exec -i cms-php sh -c 'cat > /var/www/html/path/file.php'"
```

**Преимущества перед `docker cp`:**
- Не создаёт симлинк `/proc/self/fd/0` (см. pitfall ниже)
- Файл создаётся правами www-data (не root:root), не требует chown
- Работает напрямую, без промежуточного копирования на хост

**Для больших файлов (>130KB) — двухшаговый метод:**
```bash
# Шаг 1: SCP на хост
scp -i /opt/data/home/.ssh/id_ed25519 /local/file root@172.17.0.1:/tmp/

# Шаг 2: docker exec с cat из /tmp на хосте в контейнер
ssh root@172.17.0.1 "docker exec -i cms-php sh -c 'cat > /var/www/html/file.html'" < /tmp/local_file
```

### 🚨 Stale symlink в overlay2 после `docker cp /dev/stdin`

Если по ошибке был использован `docker cp /dev/stdin` — внутри контейнера появится битая симлинка `editor.html -> /proc/self/fd/0`, которую нельзя удалить через `rm` или `mv` (Stale file handle). Apache отдаёт 0 байт.

**Фикс — остановить контейнер и править diff-слой:**

```bash
# 1. Остановить контейнер
docker stop cms-php

# 2. Найти upperdir (diff-слой) контейнера
UPPER=$(docker container inspect cms-php --format '{{.GraphDriver.Data.UpperDir}}')

# 3. Удалить битую симлинку
rm -f "$UPPER/var/www/html/editor.html"

# 4. Скопировать новый файл
cp /tmp/editor_new.html "$UPPER/var/www/html/editor.html"
chmod 644 "$UPPER/var/www/html/editor.html"

# 5. Запустить контейнер
docker start cms-php

# 6. Проверить
docker exec cms-php ls -la /var/www/html/editor.html
# → -rw-r--r-- ... (НЕ симлинка)
```

### Заменить текст в файле внутри контейнера
```bash
docker exec -u root hermes bash -c "sed -i 's/old text/new text/g' /opt/hermes/gateway/run.py"
```

### Перезагрузить gateway
```bash
docker restart hermes
```

### Проверить что Docker работает и найти контейнеры
```bash
docker ps --format '{{.Names}}'
```

### Настроить nginx как reverse proxy (внешний доступ к внутреннему сервису)

Когда нужно открыть сервис, запущенный на нестандартном порту (7777, 8765 и т.д.), через стандартный порт 80:

```bash
# 1. Посмотреть текущую конфигурацию
ssh root@172.17.0.1 'cat /etc/nginx/sites-enabled/default'

# 2. Добавить location reverse proxy (на хосте через heredoc)
ssh root@172.17.0.1 \
  'cat > /etc/nginx/sites-enabled/default << "NGINX"
server {
    listen 80 default_server;
    server_name _;
    
    location /lifeos/ {
        proxy_pass http://127.0.0.1:7777/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_buffering off;
    }
    
    # остальные location...
}
NGINX'

# 3. Проверить и перезагрузить
ssh root@172.17.0.1 'nginx -t && nginx -s reload'

# 4. Проверить
curl http://91.132.57.16/lifeos/
```

**Важно:** заменить `127.0.0.1:PORT` на актуальный порт внутреннего сервиса. Убедиться, что сервис слушает на `0.0.0.0` (не только localhost).
```bash
systemctl start docker
```

### Пробросить порт из контейнера наружу через Docker прокси (когда нет -p mapping)

Когда нужно, чтобы порт из нашего контейнера был доступен снаружи, а Docker-порт не проброшен (нет `-p` при запуске контейнера):

```bash
# 1. Зайти на хост
ssh acetennis-host

# 2. Остановить/удалить старый контейнер, если он занимает порт
docker stop cms-php && docker rm cms-php

# 3. Запустить новый прокси-контейнер с socat
#    Сопоставляет host:8093 → container_ip:8093
docker run -d --name cms-proxy --restart unless-stopped \
  -p 8093:80 nginx:alpine sh -c \
  "apk add socat && socat TCP-LISTEN:80,fork,reuseaddr TCP:172.17.0.3:8093"

# 4. Проверить
curl -s -o /dev/null -w "%{http_code}" http://localhost:8093/api/sections
# → 200
```

**Как это работает:**
- `nginx:alpine` — минимальный образ для запуска `socat`
- `socat TCP-LISTEN:80,fork,reuseaddr` — слушает порт 80 внутри контейнера
- `TCP:172.17.0.3:8093` — перенаправляет на наш контейнер (Hermes)
- Docker mapping `-p 8093:80` делает порт доступным на хосте

**Примечание:** `172.17.0.3` — это IP контейнера Hermes внутри Docker bridge сети. Если Hermes получил другой IP, заменить адрес (проверить через `hostname -I` внутри контейнера).

### 🚨 Zombie-сокет: порт занят, но процесса нет

**Симптом:** `OSError: [Errno 98] Address already in use` при запуске, а `kill` говорит "No such process". Порт висит в LISTEN, процесса нет.

**Быстрый способ — lsof loop (предпочтительнее fuser):**
`lsof -ti :PORT` возвращает PID процесса (или пустую строку), что позволяет убивать в цикле:
```bash
for i in 1 2 3 4 5; do
  pid=$(lsof -ti :7777 2>/dev/null)
  [ -z "$pid" ] && break
  kill -9 $pid 2>/dev/null
  sleep 1
done
```

**Ещё проще — ss -tlnp (нет lsof? используй ss):**
```bash
# Найти PID процесса на порту
ss -tlnp | grep :7777
# → LISTEN 0 2048 127.0.0.1:7777 0.0.0.0:* users:(("python3",pid=318489,fd=13))
# Убить:
kill -9 318489
```

**Решение — найти реального держателя сокета через /proc:**

```bash
# 1. Найти inode сокета из /proc/net/tcp
#    8093 = 1F9D hex
grep '00000000:1F9D' /proc/net/tcp
# → 0: 00000000:1F9D ... 0A ... 0 114485 ...
#    inode = 114485 (десятичное число в колонке inode)

# 2. Просканировать все /proc/*/fd на наличие этого inode
python3 -c "
import os
inode = '114485'  # подставить нужный inode
for pid in os.listdir('/proc'):
    if not pid.isdigit(): continue
    try:
        for fd in os.listdir(f'/proc/{pid}/fd'):
            try:
                link = os.readlink(f'/proc/{pid}/fd/{fd}')
                if f'socket:[{inode}]' in link:
                    print(f'PID {pid} FD {fd} -> {link}')
            except: pass
    except: pass
"
# → PID 1273 FD 18 -> socket:[114485]

# 3. Узнать что за процесс
cat /proc/1273/cmdline | tr '\0' ' '
# → node -e const h=require('http')...  ← скрытый процесс!

# 4. Убить
kill -9 1273
```

**Причина:** Тот же самый процесс (например, старый Node.js сервер или Python CMS) был запущен в фоне, его сессия завершилась, но процесс остался висеть. `lsof` и `fuser` могут быть не установлены — `/proc` всегда доступен.

После убийства процесса порт освобождается мгновенно.
```bash
docker logs hermes --tail 50
```

## Известные ошибки и решения

| Ошибка | Причина | Решение |
|--------|---------|---------|
| Permission denied (key-based) | `Host acetennis-host` в `~/.ssh/config` (172.17.0.1) — ключ `id_ed25519` не синхронизирован с хостом | Переключиться на парольный метод через `91.132.57.16` с `PreferredAuthentications=password` |
| Permission denied (password) | Неверный пароль или не тот метод аутентификации | Убедиться что `PreferredAuthentications=password` и пароль `@ceTenn1s` |
| Timeout | Хост недоступен | Проверить IP, таймаут ConnectTimeout |
| sed: unterminated `s' command | Сломанное экранирование кавычек | Использовать одинарные кавычки снаружи, двойные внутри |
| JS/PHP файл залит с SyntaxError (кавычки обрезаны) | SSH heredoc + ssh setsid + docker exec — кавычки `'` и `"` обрезаются, JS становится невалидным | Использовать **base64-кодирование**: закодировать файл локально, скопировать base64 на хост, декодировать внутри контейнера |
| **Файл на хосте остаётся в base64** | `cat > /var/www/file.php < /tmp/file.b64` копирует base64-строку, а не декодированный контент. Файл начинается с `PD9wa` (base64 от `<?ph`) вместо `<?php`. | После копирования base64 на хост, выполнить отдельную команду декодирования: `base64 -d /tmp/file.b64 > /var/www/target/file.php`. Или копировать сразу декодированным: `base64 -d /tmp/file.b64 \| ssh ... 'cat > /var/www/target/file.php'`. Проверка: `head -c 5 /var/www/target/file.php` должен показать `<?php`, не `PD9wa`. |
| **PHP built-in server не видит относительные пути** | Docker-контейнер с `php -S` внутри Alpine — `__DIR__` может резолвиться в `/`, а не в директорию скрипта. | Использовать **абсолютные пути** в PHP-скриптах: `$dataFile = '/var/www/html/data/file.json'` вместо `__DIR__ . '/../data/file.json'`. |

### Подстановка команд ($()) может не работать

В некоторых окружениях `$(cat file)` вызывает `syntax error near unexpected token ')'`. **Используйте обратные кавычки** `` `cat file` `` или запись в промежуточный файл:

```bash
# ✅ Работает — запись в файл, потом чтение
python3 -c "open('/tmp/btok','w').write(open('/opt/data/lifeos/bot_token.txt').read().strip())"
TOKEN=*** /tmp/btok)

# ✅ Работает — обратные кавычки
TOKEN=*** /tmp/btok)

# ❌ НЕ работает — $(cat ...)
TOKEN=*** ...)"  # syntax error
```

**Причина:** оболочка внутри Hermes `terminal()` может быть настроена иначе, чем стандартный bash. Обратные кавычки и файловый способ универсальны.

### Порядок действий при отказе key-based auth

Если key-based SSH через `172.17.0.1` упал с `Permission denied (publickey,password)`:

1. Переключиться на парольный метод через `91.132.57.16`
2. Использовать SSH_ASKPASS + setsid (см. процедуру выше)
3. Убедиться что `PreferredAuthentications=password` — иначе SSH не предложит ввод пароля
