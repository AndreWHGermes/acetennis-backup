# Article Illustration Workflow

Полный процесс создания иллюстраций для статьи: от генерации до публикации.

## 1. Генерация изображений через Pollinations.ai

```bash
# Шаблон запроса
curl -s --max-time 90 -o /tmp/img_N.jpg \
  "https://image.pollinations.ai/prompt={описание}?model=flux&width=1024&height=768&nologo=true"
```

**Важно:**
- Генерировать СТРОГО последовательно (rate limit: 1 запрос/IP)
- Пауза 60-90 секунд между запросами
- Проверять размер файла: `< 1000 bytes` = ошибка (Queue full или другая проблема)
- Использовать ОДИНАКОВЫЙ суффикс стиля для всех картинок в одной статье

**Суффикс стиля (добавлять в конец каждого промпта):**
```
flat vector illustration soft pastel colors cream white background clean lines
```

## 2. Шапка с текстом через Pillow

Когда нужна шапка с русским текстом (инфографика):

```python
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
img = Image.new('RGB', (W, H), '#f8fafc')
draw = ImageDraw.Draw(img)

font_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
font_sub = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 32)

# Заголовок
draw.text((W//2, 290), 'ТЕЛЕФОН КРАДЁТ', font=font_title, fill='#1e40af', anchor='mm')
draw.text((W//2, 370), '3 ЧАСА ВАШЕЙ ЖИЗНИ', font=font_title, fill='#dc2626', anchor='mm')
draw.text((W//2, 440), 'Как забрать их обратно', font=font_sub, fill='#64748b', anchor='mt')

img.save('/tmp/featured.jpg', quality=90)
```

## 3. Загрузка в WordPress через XML-RPC

```python
import xmlrpc.client

wp = xmlrpc.client.ServerProxy("https://site.com/xmlrpc.php")

# Загрузка изображения
with open('/tmp/img.jpg', 'rb') as f:
    data = f.read()
result = wp.wp.uploadFile(1, "admin", "pass", {
    'name': 'image.jpg',
    'type': 'image/jpeg',
    'bits': xmlrpc.client.Binary(data),
    'overwrite': True
})
url = result['url']  # Готово для вставки в статью
```

## 4. Сборка статьи

```python
article = f"""
<p style="...">📝 Статья №N</p>
<p><em>Автор: ... | Время чтения: ... | Дата</em></p>

<h2>Заголовок раздела</h2>
<p>Текст...</p>

<figure><img src="{img_url}" alt="..." style="width:100%;border-radius:12px"/></figure>
"""

# Публикация
post_id = wp.wp.newPost(1, "admin", "pass", {
    'post_title': 'Яркий цепляющий заголовок',
    'post_content': article,
    'post_status': 'publish',
})

# Featured image
wp.wp.editPost(1, "admin", "pass", post_id, {'post_thumbnail': str(featured_image_id)})
```

## 5. Правила качества

- **Шапка ≠ первая картинка** — featured image и иллюстрация в начале статьи разные
- **Все 4 изображения уникальны** (шапка + 3 в статье)
- **Единый стиль** — одинаковый суффикс промпта
- **Светлая палитра** — избегать dark/cyberpunk/dramatic
- **Заголовок цепляющий** — цифры, интрига, обращение к читателю
