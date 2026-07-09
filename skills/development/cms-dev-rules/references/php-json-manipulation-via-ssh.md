# PHP JSON Manipulation via SSH

Надёжный способ массового редактирования JSON-данных (`sections.json`, `config.json`) на удалённом Docker-хосте через PHP-скрипты.

## Проблема

- `sed`/`perl` ломают escaping при сложных заменах в JSON/HMTL
- Python + subprocess через SSH имеет проблемы с кавычками
- curl + API медленный для массовых операций (N запросов на N секций)

## Решение: PHP-скрипт → base64 → SSH → docker exec

PHP идеально подходит для этой задачи, потому что:
- `json_decode`/`json_encode` — нативный, не нужно устанавливать модули
- `str_replace` и `preg_replace` — чистая работа с HTML-строками
- `file_get_contents`/`file_put_contents` —读写 файлов

### Шаблон

```python
from hermes_tools import terminal
import base64

# 1. PHP-скрипт
script = '''<?php
// Читаем JSON
$data = json_decode(file_get_contents('/var/www/html/start/data/sections.json'), true);

foreach ($data as &$s) {
    $html = $s['html'] ?? '';
    $before = $html;
    
    // Замены (можно str_replace, preg_replace, любые)
    $html = str_replace('old text', 'new text', $html);
    $html = preg_replace('/pattern/', 'replacement', $html);
    
    if ($html !== $before) {
        $s['html'] = $html;
    }
}

// Записываем JSON (с Unicode и форматированием)
file_put_contents(
    '/var/www/html/start/data/sections.json',
    json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)
);

echo "Done\\n";
'''

# 2. Записываем на сервер через base64 (безопасно — нет спецсимволов в shell)
b64 = base64.b64encode(script.encode()).decode()
terminal(
    f'echo "{b64}" | base64 -d | '
    'ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new root@172.17.0.1 '
    '"docker exec -i cms-php bash -c \'cat > /tmp/my-script.php\'"'
)

# 3. Выполняем
r = terminal(
    'ssh -i ~/.ssh/id_ed25519 -o StrictHostKeyChecking=accept-new root@172.17.0.1 '
    '"docker exec cms-php php /tmp/my-script.php"'
)
print(r['output'])
```

## Типовые операции

### Массовая замена в HTML всех секций

```php
$html = str_replace(
    'class="booking-link" href="#" onclick="openBookingPanel(); return false;"',
    'class="open-fs-booking-panel" href="#"',
    $html
);
```

### Regex-замена u-* классов

```php
// Удалить u-XXXXX классы
$html = preg_replace('/\\bu-[a-zA-Z0-9-]+\\s*/', ' ', $html);
// Удалить u-* CSS-правила (с учётом цепочек .btn.u-XXX)
$css = preg_replace('/[^}]*\\.u-[a-zA-Z0-9-]+[^}]*\\}/', '', $css);
```

### Чистка config.json после тестового POST

```php
unlink('/var/www/html/start/data/config.json');
// При следующем GET запросе config.php пересоздаст с дефолтами
```

### Замена только в конкретной секции

```php
foreach ($data as &$s) {
    if ($s['id'] !== 'fs-first') continue;
    // замена только в fs-first
}
```

## Важные детали

- `&$s` — передача по ссылке (чтобы изменения сохранились в массиве)
- `JSON_UNESCAPED_UNICODE` — сохраняет кириллицу, не превращает в `\\uXXXX`
- `JSON_PRETTY_PRINT` — читаемый формат, человеко-понятный diff
- После записи — пересобрать сайт: `curl -s http://host/api/build.php`
- Для путей всегда используй абсолютные: `/var/www/html/start/data/sections.json`

## Сравнение с другими подходами

| Подход | Сложность | Надёжность | Скорость |
|--------|-----------|------------|----------|
| PHP-скрипт via base64 | Низкая | Высокая | ⚡ Быстро (1 запрос) |
| Python subprocess via SSH | Средняя | Средняя | ⚡ Быстро |
| sed/awk | Низкая | Низкая 🚫 | ⚡ Быстро |
| curl + API поштучно | Низкая | Высокая | 🐢 Медленно (N запросов) |
