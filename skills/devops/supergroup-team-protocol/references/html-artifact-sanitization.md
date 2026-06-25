# Очистка HTML от артефактов генерации

## Проблема

Designer-агент (LLM) при генерации HTML может вставить номера строк в начало каждой строки:
```
1|<!DOCTYPE html>
2|<html lang="ru">
3|<head>
```

При открытии в браузере это выглядит как мусор в начале каждой строки — страница не читается.

## Причина

LLM-модели при выводе длинного кода иногда добавляют line-number префиксы (формат `N|content`), особенно когда генерируют код с подсветкой строк или из IDE-like контекста.

## Диагностика

```bash
# Быстрая проверка — первые 200 символов
head -c 200 index.html
# Если видишь "1|<!DOCTYPE" — есть проблема

# Проверка через browser_navigate
browser_navigate("file:///path/to/index.html")
# Смотри snapshot — если текст выглядит как "1|1|<!DOCTYPE>" — артефакт
```

## Исправление

```python
import re
with open('index.html', 'r') as f:
    html = f.read()

lines = html.split('\n')
fixed = []
for line in lines:
    # Remove double number prefix "N|N|"
    l = re.sub(r'^\d+\|\d+\|', '', line)
    # Remove single number prefix "N|"
    l = re.sub(r'^\d+\|', '', l, count=1)
    fixed.append(l)

result = '\n'.join(fixed)

with open('index.html', 'w') as f:
    f.write(result)
```

## Профилактика

В контекст делегирования Designer добавить:
```
8. В конце ответа проверь свой код — в нём не должно быть номеров строк, line-number префиксов или любого другого мусора. Открой файл в браузере и убедись что он выглядит как нормальная веб-страница.
```

## Связанные проблемы

- `user-link-verification-mandate.md` — обязательный протокол проверки ссылок перед отправкой
