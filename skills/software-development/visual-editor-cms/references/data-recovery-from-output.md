# Восстановление sections.json из output/index.html

## Когда применять

`sections.json` был повреждён (например, race condition при параллельных записях или partial API update затер поля), но `output/index.html` ещё содержит все секции с полным контентом.

## Процедура

```python
import re, json, html

with open('output.html') as f:  # или http response body
    content = f.read()

parts = re.split(r'<div class="fullscreen-overlay" id="([^"]+)"', content)
# parts: [before, id1, body1, id2, body2, ...]

sections = []
for i in range(1, len(parts), 2):
    section_id = parts[i]
    body = parts[i+1]
    
    # Извлечь заголовок
    title_match = re.search(r'fullscreen-bar-title">(.*?)</span>', body)
    title = html.unescape(re.sub(r'<[^>]+>', '', title_match.group(1))).strip() if title_match else section_id
    
    # Извлечь контент — от fullscreen-content"> до последнего </div></div>
    ci = body.find('fullscreen-content">')
    if ci >= 0:
        ci += len('fullscreen-content">')
        di = body.rfind('</div></div>')
        section_html = body[ci:di].strip() if di >= ci else body[ci:].strip()
    else:
        section_html = ''
    
    # Категория по порядковому номеру (настраивается под проект)
    if i < 18:  # первые 9 секций → main
        cat = 'main'
    elif i < 22:  # следующие 2 → promo
        cat = 'promo'
    else:  # остальные → info
        cat = 'info'
    
    sections.append({
        "id": section_id,
        "title": title,
        "category": cat,
        "order": i,
        "icon": "file-text",
        "menuLabel": "",
        "menuDesc": "",
        "html": section_html,
        "css": ""
    })

# Сохранить
with open('sections.json', 'w', encoding='utf-8') as f:
    json.dump(sections, f, ensure_ascii=False, indent=4)

print(f"Recovered {len(sections)} sections")
```

## После восстановления

1. Проверить что все секции восстановлены с правильным контентом
2. Исправить категории (если раскладка по порядку не совпала)
3. Исправить права: `chown www-data:www-data sections.json && chmod 664 sections.json`
4. Пересобрать сайт через API или build.php
