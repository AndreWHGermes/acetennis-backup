---
name: acetennis-server
description: 'Сервер Фёдора (acetennis.ru) — Docker-хост с проектами. SSH доступ, архитектура, правила развёртывания и директивы.'
---

# Сервер Фёдора — acetennis.ru

## Доступ
- **Хост:** acetennis.ru (Ubuntu 22.04, Docker)
- **SSH:** `ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1`
- **SSH config:** хост `acetennis-host` в `~/.ssh/config`
- **Ключ:** `/opt/data/home/.ssh/id_ed25519`

## Архитектура
Docker контейнеры, каждый проект = свой контейнер + свой порт.

## Проекты

### 1. Hermes Agent (текущий контейнер)
- **Контейнер:** `hermes`, IP **172.17.0.3**
- Внутри: все сервера (Python/FastAPI), запускаемые агентами (builder server.py и т.д.)
- Порт **8110** — "Тело в балансе" (Body in Balance) booking system
- Доступ к хосту и другим контейнерам: `ssh -i ~/.ssh/id_ed25519 root@172.17.0.1`

### 2. CMS школы тенниса «Эйс» (основной)
- **Контейнер:** `cms-php` (php:8.2-apache), порт **8093**
- **Админка:** http://91.132.57.16:8093/
- **Файлы:** `/var/www/html/` внутри контейнера
- **Данные:** `/var/www/html/data/sections.json`, `categories.json`
- **API:** `/api/sections.php`, `/api/categories.php`, `/api/build.php`

### 3. Custom Page Builder (editor port 8094)
- **Контейнер:** `builder` (php:8.2-apache), порт **8094**
- **Bind mount:** `/opt/data/builder/` на хосте → `/var/www/html/` в контейнере
- **Редактор:** http://91.132.57.16:8094/editor?page=home
- **Админка:** http://91.132.57.16:8094/admin
- **API:** http://91.132.57.16:8094/api/page/list
- **Деплой:** SCP в `/opt/data/builder/` на хосте, затем `docker exec builder apache2ctl graceful`
- **Особенности:** Контейнер может держать stale snapshot после изменений. Обязательно проверять через curl после деплоя.

### 4. WordPress cloude-test — порт 8100
### 4. WordPress wp-demo — порт 8095
### 5. Лестницы (stairs) — порт 8760
### 6. Acetennis (hasura + frontend)  
### 7. Bormostats (ClickHouse + Metabase + nginx)
### 8. "Тело в балансе" — Booking System
- Работает внутри контейнера `hermes` (172.17.0.3) на порту **8110**
- FastAPI + SQLite + статика
- Ссылка: http://91.132.57.16:8110/login.html
- **Мастер-пароль:** `SuperSecret999!` (любой номер + пароль → вход как директор)
- **Код первого запуска:** `7777` (чистая БД → директор)
- Файлы: `/opt/data/builder/server.py` + `/opt/data/builder/tele-v-balance/`
- Запуск: `/opt/data/builder/.venv/bin/python3 server.py` (port 8110, переменная PORT)

## Обновление файлов в контейнерах

### 🚨 НЕ ИСПОЛЬЗОВАТЬ `docker cp /dev/stdin`

`docker cp /dev/stdin cms-php:/path` создаёт **битую симлинку** `/proc/self/fd/0` вместо копирования содержимого. Файл будет 0 байт.

**Если симлинка уже создана и даже `rm` не работает (`Stale file handle`):**

```bash
# 1. Остановить контейнер (освобождает overlay2 дескрипторы)
ssh acetennis-host "docker stop cms-php"

# 2. Получить путь к верхнему слою overlay2
OVRL=$(ssh acetennis-host "docker container inspect cms-php --format '{{.GraphDriver.Data.UpperDir}}'")

# 3. Удалить симлинку из diff-слоя и скопировать новый файл
ssh acetennis-host "rm -f $OVRL/var/www/html/editor.html && cp /tmp/editor_new.html $OVRL/var/www/html/editor.html && chmod 644 $OVRL/var/www/html/editor.html"

# 4. Запустить контейнер
ssh acetennis-host "docker start cms-php"

# 5. Проверить
sleep 1
docker exec cms-php ls -la /var/www/html/editor.html
```

**Правильный способ — SSH pipe с `docker exec -i` и `tee`:**

```bash
cat /path/to/new_file.html | docker exec -i cms-php tee /var/www/html/editor.html > /dev/null
docker exec cms-php chown www-data:www-data /var/www/html/editor.html
docker exec cms-php chmod 644 /var/www/html/editor.html
```

### SCP (альтернатива pipe — надёжнее для больших файлов)

Когда SSH pipe с `docker exec -i ... cat >` не срабатывает (таймауты на больших файлах >10KB), использовать SCP на хост + docker cp из /tmp:

```bash
# 1. SCP файл на хост (работает с id_ed25519 ключом)
scp -o StrictHostKeyChecking=accept-new -i /opt/data/home/.ssh/id_ed25519 \
  /opt/data/cms-php/editor.html root@172.17.0.1:/tmp/editor_new.html

# 2. Из /tmp на хосте — скопировать в контейнер
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker cp /tmp/editor_new.html cms-php:/var/www/html/editor.html"

# 3. Поправить права
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php chown www-data:www-data /var/www/html/editor.html && \
   docker exec cms-php chmod 644 /var/www/html/editor.html"
```

**Когда SCP недоступен** (нет scp binary) — использовать SSH pipe с `cat < local_file | ssh ... "docker exec -i ... tee ..."`.

### SSH pipe (из контейнера hermes)
```bash
# Скопировать файл из hermes в другой контейнер
cat /opt/data/cms-php/index.php | ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i cms-php sh -c 'cat > /var/www/html/index.html'"

# Или через временный файл на хосте
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker cp /root/temp-file cms-php:/var/www/html/target"
```

### Забрать файл из контейнера
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec cms-php cat /var/www/html/api/sections.php" > /tmp/local_copy.php
```

## Особенности работы с CMS (основной проект)

### Деплоймент — две версии

Проект имеет две версии на сервере:
...
При обновлении файлов — синхронизировать обе версии.

🚨 **index.html vs index.php в подпапке start/:** `.htaccess` содержит `DirectoryIndex index.html index.php`. Если в `start/` лежит старый `index.html`, Apache отдаёт его вместо `index.php` (пользовательский вьювер). **Фикс:** удалить `index.html` из `start/`.

**Структура `start/`:**
- `index.php` — пользовательский сайт (читает `output/index.html`, добавляет `<base href="/start/">`)
- `admin.php` — админка (копия корневого `index.php`)
- Остальные файлы — общие (api/, data/, templates/, js/, images/input/)
|------|----------|---------|
| `/var/www/html/` (корень) | Основная версия, прямой доступ | `http://91.132.57.16:8093/` |
| `/var/www/html/start/` (подпапка) | Относительная версия для подпапки | `http://91.132.57.16:8093/start/admin.php` |

При обновлении файлов — синхронизировать обе версии. **Важно: корневой index.php → start/admin.php** (не start/index.php — тот показывает пользовательский сайт из output/index.html):

```bash
# Обновить корневую версию
cat file | ssh ... "docker exec -i cms-php sh -c 'cat > /var/www/html/target'"

# Скопировать в start/
ssh ... "docker exec cms-php sh -c 'cp /var/www/html/source /var/www/html/start/target'"
```

**Пример синхронизации для административных файлов:**
```bash
# Корневой index.php → start/admin.php (не index.php!)
ssh ... "docker exec cms-php sh -c 'cp /var/www/html/index.php /var/www/html/start/admin.php'"

# admin.css → start/admin.css
ssh ... "docker exec cms-php sh -c 'cp /var/www/html/admin.css /var/www/html/start/admin.css'"

# API и темплейты — просто cp
ssh ... "docker exec cms-php sh -c 'cp /var/www/html/api/build.php /var/www/html/start/api/build.php'"
```

**Важно:** `start/` — независимая копия, требует ручной синхронизации. `start/index.php` — это пользовательский сайт (читает output/index.html), НЕ админка.

### Админка (index.php / admin.php)
- **Drag-handle** — ⠿ шесть точек слева от карточки (класс `.drag-handle`)
- **Drag-and-drop** — перетаскивание секций, последовательные PUT запросы
- **Удаление с подтверждением** — модальное окно, DELETE /api/sections.php?id=xxx
- **Переименование** — клик на название ✏️ → PUT с полем title
- **Смена ID** — клик на ⚙️ возле ID → PUT /api/sections.php?rename=NEW_ID
- **Создание** — сначала ID (можно изменить), потом название
- **Категории** — модальное окно ⚙️

### GrapesJS редактор (editor.html)
- **Файл:** `/var/www/html/editor.html` (~11 KB)
- **Библиотеки:** grapesjs.min.js, grapesjs-blocks-basic.min.js, grapes.min.css (в /output/js/)
- **Стили:** canvas загружает /output/site.css
- **Блоки (категории):** Текст, Списки (марк./нумер./галочки/шаги), Подсказки (5 цветов: синяя/зелёная/оранж./серая/красная), Карточки, Сетка (2/3 колонки), Аккордеон, Медиа, Кнопки
- **Кнопка &lt;/&gt; HTML** — модальное окно с textarea для прямого редактирования HTML-кода секции
- **Сохранение:** POST /api/sections.php {id, html, css}
- **Обновление editor.html:** cat /tmp/new_editor.html | ssh ... "docker exec -i cms-php sh -c 'cat > /var/www/html/editor.html'"

**ВАЖНО — GrapesJS совместимость:**
- **НЕ использовать `Object.assign` с `prototype.defaults`** для создания кастомных DOM-компонентов. В современных версиях GrapesJS (>v30) `defaults` — getter-only свойство, и Object.assign выдаёт ошибку `Cannot set property defaults`.
- **Правильный способ** (если кастомные типы нужны):
  ```js
  dc.addType('my-type', {
    model: defaultModel.extend({
      defaults: function() { return { name: 'Тип', draggable: true }; }
    }, { isComponent: function(el) { if (el.classList.contains('my-class')) return {type: 'my-type'}; } }),
    view: defaultView
  });
  ```
- Если кастомные типы не критичны — **лучше их не добавлять**. Блоки из blockManager работают и без них.

### Контент секций
- Данные в `/var/www/html/data/sections.json`
- При чистке контента: убрать `\r\n`, лишние пробелы, пустые `style=""`
- После обновления контента запустить сборку: `GET /api/build.php`
- **⚠️ Ghost-секции в output/index.html:** После удаления секции через админку (DELETE /api/sections.php?id=xxx) она исчезает из sections.json, НО `output/index.html` продолжает показывать старую версию, пока не запущен `build.php`. **Всегда пересобирать сайт после любого изменения данных** (удаление, создание, редактирование). Это не баг API — это архитектура static-rebuild: сайт — статический слепок данных на момент сборки.
- **Внимание:** при парсинге sections.json через SSH stdout, delegation_watcher может засорить вывод. Всегда сохраняй в файл сначала: `ssh ... "docker exec cms-php cat ..." > /tmp/file.json && python3 -c "json.load(open('/tmp/file.json'))"`

### API sections.php
- `GET /api/sections.php` — список всех секций
- `POST /api/sections.php` — создать новую секцию
- `PUT /api/sections.php` — обновить поля секции (частичное)
- `PUT /api/sections.php?rename=NEW_ID` — изменить ID секции
- `DELETE /api/sections.php?id=xxx` — удалить секцию (переиндексирует order)

### API categories.php
- `GET /api/categories.php` — список категорий
- `POST /api/categories.php` — создать/переименовать {id, name}
- `PUT /api/categories.php` — обновить весь список [array]
- `DELETE /api/categories.php?id=xxx` — удалить категорию

### API build.php
- `GET /api/build.php` — собрать сайт в /output/index.html

### Данные
- **Секции:** `/var/www/html/data/sections.json` (массив объектов)
- **Категории:** `/var/www/html/data/categories.json` (массив объектов)
- Каждая секция: id, title, category, order, html, css, icon, menuLabel, menuDesc

## Бэкапы
- **CMS:** `/root/backups/cms-acetennis-YYYYMMDD_HHMMSS.tar.gz` (на хосте)
- Размер: ~1.6 MB (вся CMS с контентом)
- Восстановление:
  ```bash
  tar xzf /root/backups/cms-acetennis-*.tar.gz -C /tmp/
  docker cp /tmp/cms-backup-tmp/html/. cms-php:/var/www/html/
  ```

## Директивы (обязательно читать перед работой!)
1. **BACKUP BEFORE EDIT.** Перед любым изменением admin.php, index.php, admin.css, editor.html — сделать бэкап ИМЕННО ЭТОГО файла ДО правок. Дата + версия в имени: `admin_20260702_before.php`. Бэкап после изменений бесполезен для отката.
2. **Новый проект = новый Docker контейнер + новый порт.** FrankenPHP/Python сервера не использовать.
3. **Файлы обновлять только через SSH pipe** (см. ниже). Файлы Apache НЕ в /opt/data/ — они в контейнере cms-php.
4. **Не запускать FrankenPHP** — конфликтует с Apache. Если случайно запущен: `kill $(pgrep -f frankenphp)`
5. **Первым делом проверить кто отвечает.** При любой жалобе пользователя: `curl -s -I http://.../ | grep -i 'server:'`. Apache = cms-php контейнер ✅. Caddy = FrankenPHP ❌ (убить). Python = cms_server ❌ (убить).
6. **Проверка админки:** `curl -s http://91.132.57.16:8093/start/admin.php | grep -c confirmDelete` (должно быть >= 1)
7. **WordPress:** образы `wordpress:6.7` + `mariadb:11`, новый порт для каждого контейнера.
8. **Если пользователь говорит "не сохраняется порядок"**: сначала проверить что ответ от Apache (директива 4), затем попросить Ctrl+F5.
9. **Не переспрашивать лишнего.** Фёдор ценит краткие практичные решения без лишних объяснений. Если нужно сделать — сделай и скажи кратко что получилось.
10. **Не менять UI админки без явной просьбы.** Фёдор: «был хороший дизайн, ты всё переиначил». Любые изменения внешнего вида admin.php согласовывать словами, не накатывать молча. Если изменения были — сделать бэкап старой версии (см. п.1).

## Глобальный подход к развёртыванию (для всех серверов)
1. Узнай архитектуру прежде чем что-то менять (Docker? Apache? nginx? Какие порты?).
2. Используй существующую инфраструктуру — не создавай новые сервисы (FrankenPHP, Python сервера) там где уже есть Apache/nginx.
3. Новый проект = новый Docker контейнер + новый порт на хосте.
4. Проверяй заголовки `Server:` в ответе — они говорят какой сервис отвечает.
5. Если сервис в Docker контейнере — файлы не на хосте, а внутри контейнера. Используй `docker cp` или SSH pipe для обновления.

## Открытие порта для контейнера (iptables)

Внешние порты (80, 8093-8095, 8100, 8760) открыты инфраструктурой хостинга. Новые порты (свыше 1024) тоже доступны — нужно лишь добавить iptables-правила на Docker-хосте.

⚠️ **Docker сам управляет цепочкой DOCKER. Правила сбрасываются при рестарте контейнера или Docker daemon.** Для постоянного проброса — publish port при создании контейнера, либо `iptables-persistent`.

### Проброс порта к контейнеру hermes (IP 172.17.0.3)

```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "
  PORT=\$1

  # DNAT: трафик на хост:PORT → контейнер:PORT
  iptables -t nat -A DOCKER -p tcp --dport \$PORT -j DNAT --to-destination 172.17.0.3:\$PORT

  # FORWARD ACCEPT — вставить ПЕРЕД первым DROP-правилом в цепочке DOCKER
  # (номера правил могут меняться при рестартах Docker)
  DROP_LINE=\$(iptables -L DOCKER -n --line-numbers | awk '/DROP/{print \$1; exit}')
  iptables -I DOCKER \$DROP_LINE -p tcp -d 172.17.0.3 --dport \$PORT -j ACCEPT

  echo \"Port \$PORT opened → hermes:172.17.0.3\"
" 8110
```

Проверить:
```bash
curl -s --connect-timeout 5 http://91.132.57.16:8110/login.html | head -5
```

### Все контейнеры и их IP (для проброса портов к другим)

```bash
ssh root@172.17.0.1 "docker ps --format 'table {{.Names}}\t{{.Ports}}'"
```

### Диагностика, почему порт недоступен

```bash
# 1. Слушает ли что-то внутри контейнера?
curl -s localhost:PORT

# 2. Есть ли DNAT правило?
ssh root@172.17.0.1 "iptables -t nat -L DOCKER -n | grep 172.17.0.3"

# 3. Есть ли FORWARD ACCEPT?
ssh root@172.17.0.1 "iptables -L DOCKER -n | grep 172.17.0.3"

# 4. Проверка с хоста (обходит DNAT, проверяет FORWARD)
ssh root@172.17.0.1 "curl -s http://172.17.0.3:PORT/ | head -3"

# 5. Проверка извне
curl -s --connect-timeout 5 http://91.132.57.16:PORT/ | head -3

## Восстановление после падения Docker-контейнеров
1. Проверить `/opt/data/registry/ports.md` — что было на каких портах/доменах
2. Проверить бэкапы `/opt/data/backups/state.db.*` — в них могут быть сессии с контекстом
3. Если код был только в Docker контейнере — он потерян, восстанавливать по памяти/плану

## Связанные файлы
- `references/ssh-commands.md` — шпаргалка SSH команд для обновления файлов, бэкапов, проверки, чистки контента
