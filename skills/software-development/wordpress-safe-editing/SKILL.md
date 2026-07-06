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
docker exec wp-demo sh -c "wp post get {ID} --field=post_content > /tmp/page_{ID}_bak.txt"
docker exec wp-demo sh -c "wc -c /tmp/page_{ID}_bak.txt"
```

**Для бэкапа на хосте — НЕ в /tmp:**
```bash
cp /path/to/file /root/backups/file.bak.$(date +%s)
```

### Шаг 1 — Бэкап БД (через PHP, если нет mysqldump)

В контейнере wp-demo нет mysql/mysqldump бинарников. `wp db export` и `wp db query` падают. Бэкап через PHP:

```bash
docker exec -i wp-demo php << 'EOF'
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
            $vals = array_map(function($v) {
                return $v === null ? 'NULL' : "'" . str_replace("'", "\\'", $v) . "'";
            }, array_values($row));
            $output .= "INSERT INTO `{$table}` (`" . implode('`, `', $cols) . "`) VALUES (" . implode(', ', $vals) . ");\n";
        }
    }
}
file_put_contents($backup_file, $output);
echo "Backup saved: " . filesize($backup_file) . " bytes\n";
EOF
### Шаг 2 — Бэкап файлов
Перед любым изменением CSS/JS/PHP файла:
```bash
cp /path/to/file /path/to/file.bak.$(date +%Y%m%d_%H%M%S)
```
Проверить: `diff /path/to/file /path/to/file.bak.* | head -3` — должен быть пустой.

### Шаг 3 — Бэкап контента (post_content)
Перед любым изменением контента страницы:

**✅ Правильно — внутри Docker-контейнера (persistent):**
```bash
docker exec CONTAINER wp post get {ID} --field=post_content > /tmp/page_{ID}_bak.txt
```
Или через PHP внутри контейнера:
```php
file_put_contents('/tmp/page_111_bak.txt', get_post(111)->post_content);
```

**❌ НЕПРАВИЛЬНО — через SSH setsid (файл умрёт с сессией):**
```bash
ssh host "wp post get {ID} --field=post_content > /tmp/page_{ID}_backup.txt"
# Файл не переживёт следующую SSH сессию!
```

### Шаг 4 — Редактирование

**Для CSS/JS:** только точечная замена через `patch()` инструмент (old_string → new_string). Не перезаписывать файл целиком.

**Исключение — файл испорчен (битая структура, дубликаты, отсутствует backup).** Если точечные правки невозможны — можно перезаписать файл из известного рабочего шаблона (из backup или из эталонной версии в skill). После перезаписи проверить diff с оригиналом и работоспособность страницы.

**Для контента страниц:** ТОЛЬКО через Gutenberg редактор в браузере. Никаких PHP скриптов.

**Для Cover блоков, слайдеров и layout:** через админку → Gutenberg. Если не получается через браузер — пропустить, попросить Фёдора сделать руками.

**⚠️ Headless browser + Gutenberg несовместимы.** Gutenberg редактор — тяжелое SPA, headless Chromium (browser_navigate/browser_click) стабильно виснет при попытке его загрузить (timeout 30+ секунд). Редактирование контента через браузер Hermes НЕ РАБОТАЕТ. Альтернативы:
- **Делегировать программисту** через `delegate_task` — программист-субагент может работать через SSH + PHP внутри контейнера
- Только если программист не справился или задача срочная — попросить Фёдора сделать руками (дать логин/пароль)
- Только если Фёдор НАСТАИВАЕТ — использовать PHP с обязательным бэкапом (Шаг 2) и минимальными str_replace (не parse_blocks)

### Шаг 5 — Проверка
После каждого единичного изменения:
1. `browser_navigate` на страницу
2. Проверить что страница загружается (нет 404, нет пустого article)
3. `browser_console` — нет JS ошибок
4. **Для JS-файлов** — проверить сбалансированность скобок:
   ```bash
   CONTENT=$(docker exec wp-demo sh -c "cat /path/to/file.js")
   OPEN_B=$(echo "$CONTENT" | grep -o "{" | wc -l)
   CLOSE_B=$(echo "$CONTENT" | grep -o "}" | wc -l)
   [ "$OPEN_B" = "$CLOSE_B" ] && echo "Braces OK" || echo "BRAVES MISMATCH: {$OPEN_B vs }{$CLOSE_B}"
   OPEN_P=$(echo "$CONTENT" | grep -o "(" | wc -l)
   CLOSE_P=$(echo "$CONTENT" | grep -o ")" | wc -l)
   [ "$OPEN_P" = "$CLOSE_P" ] && echo "Parens OK" || echo "PARENS MISMATCH: ({$OPEN_P vs ){$CLOSE_P}"
   ```
5. Показать Фёдору скриншот или результат

### Шаг 6 — Откат при проблеме
Если страница сломалась:
```bash
wp post update {ID} --post_content="$(cat /tmp/page_{ID}_backup.txt)"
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

## 📦 Что должно быть на сервере
- CSS/JS файлы: всегда `.bak` актуальной версии
- `/tmp/` — бэкапы post_content по ID страницы
