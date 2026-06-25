# HTML Line Number Sanitization

## Проблема

Agent (Designer, Chief Programmer) иногда генерирует HTML с номерами строк в начале каждой строки:

```
1|<!DOCTYPE html>
2|<html lang="ru">
```

В браузере это отображается как видимый текст `1|1|<html lang="ru">`, что делает сайт нечитаемым.

## Коренная причина

Делегированные агенты (subagents) иногда выводят результат с нумерацией строк (как read_file), и при write_file эти номера становятся частью контента. При повторных read/write циклах номера утраиваются: `248|248|248|`.

## Как очистить

### Очистка через SSH на сервере (рекомендуется):

```bash
ssh user@host "cd /var/www/project && python3 << 'PYEOF'
import re
with open('index.html') as f:
    content = f.read()
lines = content.split('\n')
fixed = []
for l in lines:
    # Удаляем пока есть N| в начале строки
    while re.match(r'^\d+\|', l):
        l = re.sub(r'^\d+\|', '', l, count=1)
    fixed.append(l)
with open('index.html', 'w') as f:
    f.write('\n'.join(fixed))
PYEOF"
```

### Проверка что чисто:

```bash
ssh host "grep -cE '^[0-9]+\|' /var/www/project/index.html || echo 'CLEAN'"
```

## Профилактика

1. **Никогда не используй `read_file() + write_file()` в execute_code для HTML** — read_file возвращает с номерами строк!
2. Для редактирования HTML всегда используй `patch()` (находит строку и заменяет) или SSH + python
3. После деплоя — всегда проверять browser_navigate извне, не только curl
