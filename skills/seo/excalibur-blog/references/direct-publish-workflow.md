# Прямая публикация через XML-RPC (execute_code)

## WordPress-инстансы

### gptconnect.tw1.ru (Timeweb, продакшен)
- XML-RPC: `https://gptconnect.tw1.ru/xmlrpc.php`
- User: `admin`, Pass: `a6b7q3lk`
- Blog ID: 1
- Доступен снаружи, статьи живые сразу

### Локальный
- XML-RPC: `http://localhost/xmlrpc.php`
- User: `admin`, Pass: `excalibur2026!`
- НЕ виден снаружи

## Шаблон execute_code для публикации

```python
import xmlrpc.client

server = xmlrpc.client.ServerProxy("https://gptconnect.tw1.ru/xmlrpc.php")
USER = 'admin'
PASS = 'a6b7q3lk'

# 1. Загрузить картинки
for path, fname in [('/tmp/img1.jpg', 'article-img1.jpg')]:
    with open(path, 'rb') as f:
        data = f.read()
    result = server.wp.uploadFile(1, USER, PASS, {
        'name': fname, 'type': 'image/jpeg',
        'bits': xmlrpc.client.Binary(data), 'overwrite': True,
    })
    url = result['url']  # вставить в контент

# 2. Загрузить аудио (аналогично, type='audio/mpeg')
# 3. Создать пост (post_thumbnail='', т.к. шапка в контенте)
# 4. wp.editPost для вставки картинок — или собрать контент сразу с URL
```

## Ключевые правила

- **f-strings + Gutenberg:** фигурные скобки в WP-блоках → `ValueError`. Паттерн: `parts.append(f'...{url}...')` → `'\n'.join(parts)`
- **post_thumbnail=''** — шапка вставляется в `post_content` первым элементом, не как featured image
- **Аудио-плеер инлайн** — HTML5 `<audio>` с кнопками скорости (1×, 1.25×, 1.5×, 2×), JS on-click, без внешних файлов
- **После wp.newPost проверить noindex:** `curl -s URL | grep noindex` должен быть пуст
- **Неверные креды → 500 Internal Server Error**

## Pre-publish checklist (execute_code порядок)

1. Собрать контент (parts = [])
2. Сгенерировать картинки (Pollinations + Pillow header)
3. Загрузить картинки в WP → получить URL
4. Вставить URL картинок в контент
5. Сгенерировать аудио (edge-tts SSML)
6. Загрузить аудио в WP → получить URL
7. Вставить плеер в контент
8. wp.newPost
9. Проверить URL, noindex
