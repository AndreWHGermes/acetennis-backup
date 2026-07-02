# Icon Rendering Troubleshooting — GrapesJS CMS

Диагностика и исправление проблем с Lucide-иконками в админке с GrapesJS.

## Диагностические шаги

### 1. Проверить sections.json на сырые SVG

```bash
# Есть ли в sections.json готовые SVG с lucide-классами?
docker exec cms-php grep -c 'class="lucide"' /var/www/html/data/sections.json
# Exit 1 / output 0 = чистый файл, нет SVGs

# Есть ли <svg теги в sections.json?
docker exec cms-php grep -c '<svg ' /var/www/html/data/sections.json

# Какие data-lucide иконки используются и сколько раз?
docker exec cms-php grep -o 'data-lucide="[^"]*"' /var/www/html/data/sections.json | sort | uniq -c | sort -rn
```

### 2. Проверить editor.html на Lucide в canvas

```bash
docker exec cms-php grep 'canvas:' /var/www/html/editor.html
```

Должно быть: `canvas: { styles: ['/output/site.css'] }`
НЕ должно быть: `canvas: { styles: ['/output/site.css'], scripts: ['/js/lucide.min.js'] }`

### 3. Проверить, что `<i>` теги корректно закрыты

```bash
# PHP проверка баланса <i data-lucide> vs </i>
docker exec cms-php php -r "
\$d = json_decode(file_get_contents('/var/www/html/data/sections.json'), true);
foreach (\$d as \$s) {
    \$h = \$s['html'] ?? '';
    preg_match_all('/<i\\s+data-lucide/i', \$h, \$opens);
    preg_match_all('/<\\/i>/i', \$h, \$closes);
    \$oc = count(\$opens[0]); \$cc = count(\$closes[0]);
    if (\$oc !== \$cc) echo 'UNCLOSED: ' . (\$s['title'] ?? '?') . \" - open:\$oc close:\$cc\\n\";
}
echo 'Done\\n';
"
```

### 4. Проверить в браузере editor.html

Открыть редактор → кнопка `</> HTML` → проверить, что иконки выглядят как `<i data-lucide="info">`, а не как `<svg class="lucide lucide-info">`.

## Типовые проблемы

### Проблема A: В sections.json есть готовые SVGs вместо `<i>` тегов

**Причина:** Lucide JS был в canvas редактора → `editor.getHtml()` вернул SVGs → сохранились в sections.json.

**Исправление (PHP):**
```php
$data = json_decode(file_get_contents('sections.json'), true);
foreach ($data as &$s) {
    $s['html'] = preg_replace(
        '/<svg[^>]*data-lucide="([^"]*)"[^>]*>.*?<\/svg>/s',
        '<i data-lucide="$1"></i>',
        $s['html'] ?? ''
    );
}
file_put_contents('sections.json', json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

### Проблема B: Незакрытый `<i>` — контент пропадает

**Симптом:** Иконка «размножается», контент исчезает в некоторых местах.

**Исправление (PHP):** (см. основную SKILL.md — pitfall про unclosed `<i>`)

**One-liner проверка баланса всех `<i data-lucide>` / `</i>` в секциях:**
```bash
docker exec cms-php php -r "
\$d = json_decode(file_get_contents('/var/www/html/data/sections.json'), true);
foreach (\$d as \$s) {
    \$h = \$s['html'] ?? '';
    preg_match_all('/<i\\\\s+data-lucide/i', \$h, \$opens);
    preg_match_all('/<\\\\/i>/i', \$h, \$closes);
    \$oc = count(\$opens[0]); \$cc = count(\$closes[0]);
    if (\$oc !== \$cc) echo 'UNCLOSED: ' . (\$s['title'] ?? '?') . \" - open:\$oc close:\$cc\\n\";
}
echo 'Done\\n';
"
```

### Проблема C: Иконки не видны в редакторе (но это нормально)

В редакторе GrapesJS `<i data-lucide="...">` не рендерятся как иконки — Lucide JS не загружен в canvas. Это нормально и ПРАВИЛЬНО. Иконки видны только:
- В собранном сайте (build.php → index.html)
- В админке (index.php — там lucide.createIcons() вызывается)

## Правило: Lucide.js — только в финальной сборке

| Где | Нужен Lucide? | Почему |
|-----|---------------|--------|
| Админка (index.php) | ДА | Для отображения иконок в меню, кнопках, карточках |
| Редактор (editor.html canvas) | **НЕТ** | Сломает сохранение — editor.getHtml() вернёт SVGs |
| Сборка (output/index.html) | ДА | lucide.createIcons() рендерит иконки пользователям |
