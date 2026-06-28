---
name: ssh-from-container
description: "SSH-доступ к хосту acetennis.ru из Docker-контейнера Hermes через SSH_ASKPASS + setsid. Root-пароль @ceTenn1s, процедура подключения, типовые команды."
---

# SSH из контейнера на хост (91.132.57.16)

## Учётные данные

| Параметр | Значение |
|----------|----------|
| Хост | `91.132.57.16` (acetennis.ru) |
| Docker host gateway | `172.17.0.1` |
| Пользователь | `root` |
| Пароль | `@ceTenn1s` |
| Основной метод | SSH_ASKPASS + setsid (пароль) |
| Альтернативный метод | key-based через `~/.ssh/config` (Host acetennis-host) |
| Хранилище | vault: `regru_account.server_root_access` |

## Процедура подключения

Внутри Docker-контейнера нет `sudo`, `apt-get`, `sshpass`. Работает через `SSH_ASKPASS` + `setsid`.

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

### Залить файл через base64 (безопасно для JS/PHP с кавычками)

Когда нужно записать JS/PHP файл в Docker-контейнер на хосте, и SSH heredoc + cat обрезает кавычки:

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

### Быстрый inline — base64 через echo (для небольших файлов, <5KB)

Для коротких PHP скриптов (1-2KB) можно передавать base64 прямо в команде SSH:

```bash
export SSH_ASKPASS=/tmp/askpass.sh; export SSH_ASKPASS_REQUIRE=force; export DISPLAY=dummy:0
B64=$(cat script.php | base64 -w0)
setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -o PreferredAuthentications=password root@91.132.57.16 \
  "echo '${B64}' | base64 -d | docker exec -i wp-demo php"
```

**ВАЖНО:** этот метод НАДЁЖЕН только для файлов <5KB base64. Для больших файлов (>5KB) `echo '${B64}'` вызывает "Connection closed by remote host" — SSH обрывает соединение при передаче слишком длинной строки.

**Для файлов >5KB используйте двухшаговый метод:**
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

### Поднять Docker на хосте (если не запущен)
```bash
systemctl start docker
```

### Просмотр логов контейнера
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

### Порядок действий при отказе key-based auth

Если key-based SSH через `172.17.0.1` упал с `Permission denied (publickey,password)`:

1. Переключиться на парольный метод через `91.132.57.16`
2. Использовать SSH_ASKPASS + setsid (см. процедуру выше)
3. Убедиться что `PreferredAuthentications=password` — иначе SSH не предложит ввод пароля
