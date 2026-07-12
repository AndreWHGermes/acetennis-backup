---
name: wordpress-safe-editing
description: Жёсткий протокол безопасного редактирования WordPress. Никаких правок контента через wp-cli/PHP, обязательный бэкап перед любыми изменениями.
---

# WordPress Safe Editing Protocol

## Триггер — любое редактирование на wp-demo (или любом другом WP сайте):
- Изменение контента страниц/постов
- Изменение CSS/JS файлов темы или плагинов
- Изменение PHP файлов
- Изменение конфигов

## 🔑 Доступ к WP Docker-контейнеру

**Важно:** Hermes запущен в отдельном Docker-контейнере без Docker socket. Все команды `docker exec` выполняются **через SSH к хосту**:

```bash
# Базовый паттерн доступа
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 "docker exec wp-demo sh -c 'команда'"

# Пример: cat файла
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo sh -c 'cat /var/www/html/wp-content/themes/gbm-template/css/gutenberg-styles.css | head -5'"

# Запись файла в контейнер (pipe через SSH)
cat /tmp/local-file.php | ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec -i wp-demo sh -c 'cat > /tmp/remote-file.php'"

# Запуск PHP скрипта внутри контейнера
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php -r 'require \"/var/www/html/wp-load.php\"; echo get_option(\"page_on_front\");'"
```

**Контейнеры:**
- `wp-demo` — порт 8095→80, тема gbm-template
- `cloude-test-wp` — порт 8100→80

**Ключ SSH:** `~/.ssh/id_ed25519` на хосте Hermes.

### ⚠️ wp-cli доступен в wp-demo (с --allow-root)

Команды `wp post get`, `wp post update` работают с флагом `--allow-root`:

```bash
# wp-cli — сброс пароля
docker exec wp-demo wp --allow-root user update 1 --user_pass=newpass

# wp-cli — список пользователей
docker exec wp-demo wp --allow-root user list

# wp-cli — создание страницы (через stdin/pipe, см. ниже)
```

**Для получения post_content** — проще через PHP напрямую (не нужно экранировать JSON в shell):

```bash
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php -r '
    require \"/var/www/html/wp-load.php\";
    echo get_post(5)->post_content;
  '"
```

### 🔥 Простейший паттерн — pipe PHP скрипта напрямую в docker exec

**Не нужно двухшаговой записи файла.** Pipe содержимого скрипта сразу на stdin `docker exec -i`:

```bash
# Pipe напрямую — скрипт выполняется без записи на диск контейнера
cat /opt/data/script.php | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
  "docker exec -i wp-demo php"
```

Этот паттерн:
- Не требует `/tmp` на хосте или в контейнере
- Работает для `wp_insert_post()`, `wp_update_post()`, любой PHP-логики
- Избегает shell-экранирования кавычек и JSON

### 🔴 ЖЁСТКИЙ ЗАПРЕТ

### Категорически нельзя:
1. **НИКОГДА не редактировать контент WordPress через wp-cli PHP скрипты** — parse_blocks() / serialize_blocks() опасны. Любая ошибка в структуре innerBlocks/innerHTML/innerContent → полная потеря контента без возможности восстановления.
   
2. **НИКОГДА не оборачивать секции в Cover блоки через str_replace в post_content** — если секция содержит вложенные блоки (columns + h4), str_replace не видит иерархию и разрывает блоки, текст распадается на отдельные буквы. Cover блоки — ТОЛЬКО через Gutenberg редактор.

3. **НИКОГДА не удалять подстроки глобально** из post_content — `str_replace('-->', ...)`, `str_replace('/wp:', ...)` сломает сериализацию всех блоков.

4. **НИКОГДА не перезаписывать CSS/JS файлы целиком** — всегда точечное изменение через patch (старый_текст → новый_текст) или sed с проверкой.

4. **НИКОГДА не класть бэкапы в `/tmp` на удалённом хосте** — файл, созданный в одной SSH-сессии (`setsid ssh ... > /tmp/backup.txt`), НЕ СУЩЕСТВУЕТ в следующей сессии. `/tmp` на хосте живёт только в пределах одного SSH-соединения. Бэкапы хранить ТОЛЬКО внутри Docker-контейнера (в персистентной файловой системе) или локально в скиллах.

## ✅ ПРОТОКОЛ

### Шаг 0 — ⚠️ Куда сохранять бэкап

**Критично:** `/tmp` файлы, созданные через `setsid ssh`, НЕ сохраняются между SSH сессиями. Каждый `setsid` — новый процесс.

**Для бэкапа контента — сохранять ВНУТРИ Docker-контейнера:**
```bash
# ✅ Живёт, пока жив контейнер (переживает SSH сессии)
# Через PHP (wp-cli НЕ установлен в контейнере):
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php -r '
    require \"/var/www/html/wp-load.php\";
    \$id = 5;
    file_put_contents(\"/tmp/page_\${id}_bak.txt\", get_post(\$id)->post_content);
    echo \"Saved \" . strlen(get_post(\$id)->post_content) . \" chars\n\";
  '"
# Размер для верификации:
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo stat -c%s /tmp/page_5_bak.txt"
```

**Для бэкапа на хосте — НЕ в /tmp:**
```bash
cp /path/to/file /root/backups/file.bak.$(date +%s)
```

### Шаг 1 — Бэкап БД (через PHP, если нет mysqldump)

В контейнере wp-demo нет mysql/mysqldump/wp-cli бинарников. Бэкап через PHP (через SSH к хосту):

```bash
# Сначала пишем PHP-скрипт бэкапа локально
cat > /tmp/wp-db-backup.php << 'DBEOF'
<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$backup_file = '/tmp/wp-demo-backup-' . date('Ymd_His') . '.sql';
$tables = $wpdb->get_col('SHOW TABLES');
$output = "-- WordPress DB Backup: " . date('Y-m-d H:i:s') . "\n-- Tables: " . count($tables) . "\n\n";
foreach ($tables as $table) {
    $create = $wpdb->get_row("SHOW CREATE TABLE `{$table}`", ARRAY_N);
    $output .= $create[1] . ";\n\n";
    $rows = $wpdb->get_results("SELECT * FROM `{$table}`", ARRAY_A);
    if (!empty($rows)) {
        $cols = array_keys($rows[0]);
        foreach ($rows as $row) {
            $vals = array_map(function($v) { return $v === null ? 'NULL' : "'" . str_replace("'", "\\'", $v) . "'"; }, array_values($row));
            $output .= "INSERT INTO `{$table}` (`" . implode('`, `', $cols) . "`) VALUES (" . implode(', ', $vals) . ");\n";
        }
    }
}
file_put_contents($backup_file, $output);
echo "Backup saved: " . filesize($backup_file) . " bytes\n";
DBEOF

# Копируем в контейнер и выполняем
cat /tmp/wp-db-backup.php | ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec -i wp-demo sh -c 'cat > /tmp/wp-db-backup.php'"
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php /tmp/wp-db-backup.php"
```
### Шаг 2 — Бэкап файлов
Перед любым изменением CSS/JS/PHP файла:
```bash
cp /path/to/file /path/to/file.bak.$(date +%Y%m%d_%H%M%S)
```
Проверить: `diff /path/to/file /path/to/file.bak.* | head -3` — должен быть пустой.

### Шаг 3 — Бэкап контента (post_content)
Перед любым изменением контента страницы:

**✅ Правильно — через PHP внутри Docker-контейнера:**
```bash
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php -r '
    require \"/var/www/html/wp-load.php\";
    file_put_contents(\"/tmp/page_5_bak.txt\", get_post(5)->post_content);
    echo \"Backup: \" . filesize(\"/tmp/page_5_bak.txt\") . \" bytes\n\";
  '"
```

**❌ НЕПРАВИЛЬНО — через SSH setsid (файл умрёт с сессией):**
```bash
ssh host "wp post get {ID} --field=post_content > /tmp/page_{ID}_backup.txt"
# Файл не переживёт следующую SSH сессию!
```

### ✅ ИСКЛЮЧЕНИЕ: создание НОВОЙ страницы через PHP

Создание **новой** (не редактирование существующей) страницы с Gutenberg-валидным контентом через `wp_insert_post()` **допустимо** при соблюдении условий:

1. Убедиться, что страница с таким slug не существует (`get_page_by_path()`) — если есть, удалить
2. Сгенерировать корректный Gutenberg block markup (см. `wordpress-gutenberg-blocks` skill — раздел "Creating Gutenberg-valid page content via PHP")
3. Вызвать `wp_insert_post()` БЕЗ `wp_slash()` — встроенное экранирование достаточно
4. Сделать бэкап БД перед созданием
5. Проверить `parse_blocks()` — named-блоки должны преобладать над freeform
6. Проверить страницу в Gutenberg-редакторе на "invalid block" предупреждения

**Когда использовать:** Gutenberg через headless-браузер недоступен, а пользователь просит создать контент.

### Шаг 4 — Редактирование

**Исключение — файл испорчен (битая структура, дубликаты, отсутствует backup).** Если точечные правки невозможны — можно перезаписать файл из известного рабочего шаблона (из backup или из эталонной версии в skill). После перезаписи проверить diff с оригиналом и работоспособность страницы.

**Для контента страниц:** ТОЛЬКО через Gutenberg редактор в браузере. Никаких PHP скриптов.

**Для Cover блоков, слайдеров и layout:** через админку → Gutenberg. Если не получается через браузер — пропустить, попросить Фёдора сделать руками.

**Headless browser + Gutenberg — РАБОТАЕТ (проверено).** Gutenberg редактор успешно загружается через headless Chromium. Редактирование контента возможно через `wp.data` API в консоли браузера — это **единственный надёжный способ** избежать invalid-блоков. Workflow:

1. Залогиниться в админке через `browser_navigate` + `browser_type`
2. Открыть страницу в редакторе: `/wp-admin/post.php?post=ID&action=edit`
3. Использовать `browser_console` для вызова `wp.data` API:
   - `wp.data.select('core/block-editor').getBlocks()` — проверить валидность
   - `wp.blocks.createBlock(...)` — создать блоки
   - `wp.data.dispatch('core/block-editor').insertBlock(...)` — вставить
   - `wp.data.dispatch('core/block-editor').removeBlock(...)` — удалить
   - `wp.data.dispatch('core/editor').savePost()` — сохранить

**Когда использовать этот подход:** исправление невалидных блоков, создание новой структуры, миграция контента. НЕ использовать для массового создания страниц (10+) — для этого PHP `wp_insert_post`.

**Когда не работает (fallback):**
- Если требуется загрузка медиафайлов — через UI редактора
- Если `wp.data` API не даёт нужного результата — попросить Фёдора сделать руками

### Шаг 5 — Проверка
После каждого единичного изменения:
1. `browser_navigate` на страницу
2. Проверить что страница загружается (нет 404, нет пустого article)
3. `browser_console` — нет JS ошибок
4. **Для JS-файлов** — проверить сбалансированность скобок:
   ```bash
   FILE="/var/www/html/wp-content/themes/gbm-template/js/gutenberg-scripts.js"
   CONTENT=$(ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
     "docker exec wp-demo sh -c 'cat $FILE'")
   OPEN_B=$(echo "$CONTENT" | grep -o "{" | wc -l)
   CLOSE_B=$(echo "$CONTENT" | grep -o "}" | wc -l)
   [ "$OPEN_B" = "$CLOSE_B" ] && echo "Braces OK" || echo "BRACES MISMATCH: {$OPEN_B vs }{$CLOSE_B}"
   OPEN_P=$(echo "$CONTENT" | grep -o "(" | wc -l)
   CLOSE_P=$(echo "$CONTENT" | grep -o ")" | wc -l)
   [ "$OPEN_P" = "$CLOSE_P" ] && echo "Parens OK" || echo "PARENS MISMATCH: ($OPEN_P vs )$CLOSE_P"
   ```
5. Показать Фёдору скриншот или результат

### Шаг 6 — Откат при проблеме
Если страница сломалась — восстановить из бэкапа через PHP:
```bash
ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  "docker exec wp-demo php -r '
    require \"/var/www/html/wp-load.php\";
    \$content = file_get_contents(\"/tmp/page_5_bak.txt\");
    wp_update_post([\"ID\" => 5, \"post_content\" => wp_slash(\$content)]);
    echo \"Restored \" . strlen(\$content) . \" chars\n\";
  '"
# Или через REST API (если есть Application Password):
curl -X PATCH http://91.132.57.16:8095/wp-json/wp/v2/pages/5 \
  -H "Content-Type: application/json" \
  -H "Authorization: Basic $(echo -n 'admin:app-password' | base64)" \
  -d "{\"content\": \"$(cat /tmp/page_5_bak.txt | sed 's/\"/\\\\"/g')\"}"
```

Если файл сломался:
```bash
cp /path/to/file.bak.* /path/to/file
```

## ⚠️ Известные pitfalls

| Ситуация | Проблема | Решение |
|---|---|---|
| serialize_blocks() с пустым innerHTML | WP блок не рендерится, контент теряется | НЕ ИСПОЛЬЗОВАТЬ serialize_blocks() |
| Subagent отчитался «готово» — файл мог не измениться | Subagent может врать или не заметить ошибку | Всегда проверять file mtime, размер, diff с оригиналом |
| JS сбалансирован по {}, но содержит ошибку | Скобки ок, а логика неверна | browser_console проверить ошибки + browser_vision скриншот |
| Параллельные subagents на один файл | Второй перетирает изменения первого | Один subagent = один файл |
| Добавление CSS селекторов | Легко забыть существующие правила | patch(), не перезапись файла |
| Изменение layout блоков | constrained→flex может сломать отступы | Только через редактор |
| Cover блок с overlayColor без dimRatio | Чёрный оверлей | dimRatio=20 для полупрозрачности |
| Ревизии WP хранят только ~5 последних | Старые ревизии теряются | Свой бэкап перед редактированием |
| **wp-cli работает с флагом `--allow-root`** | `wp ...` падает с ошибкой про root | Добавить `--allow-root`: `docker exec wp-demo wp --allow-root user list` |
| **Docker socket не подключён к Hermes** | `docker exec` локально не работает | Все команды через `ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 "docker exec wp-demo ..."` |

## 📦 Что должно быть на сервере
- CSS/JS файлы: всегда `.bak` актуальной версии
- `/tmp/` — бэкапы post_content по ID страницы
