# Image Generation Workflow — Copy-Paste Template

Use this EXACT workflow for every article. DO NOT skip image generation.

## Step 1: Choose ONE style for the article

Pick a style that matches the article mood. All images in the article use this same suffix.

```python
# Examples — pick ONE per article:
style_fantasy = "bright airy semi-flat vector illustration soft pastel colors white background magical fantasy warm atmosphere"
style_business = "bright airy semi-flat vector illustration soft pastel colors white background modern office professional clean lines"
style_boardgame = "bright airy semi-flat vector illustration soft pastel colors white background board game tabletop cozy playful"
style_tech = "bright airy semi-flat vector illustration soft pastel colors white background technology digital minimal clean"
```

## Step 2: Generate 4 images sequentially

```python
from hermes_tools import terminal
import urllib.parse, time, os

style = "YOUR CHOSEN STYLE HERE"

prompts = [
    # (filename_key, scene_description)
    ("img1", "Main subject in dramatic scene emotional connection"),
    ("img2", "Characters interacting warm friendly atmosphere"),
    ("img3", "Action moment dynamic composition"),
    ("img4", "Quiet emotional moment reflective nostalgic"),
]

for key, prompt in prompts:
    full = f"{prompt} {style}"
    encoded = urllib.parse.quote(full)
    url = f"https://image.pollinations.ai/prompt/{encoded}?model=flux&width=1024&height=768&nologo=true"
    path = f"/tmp/{key}.jpg"
    
    cmd = f"curl -s -o {path} '{url}' -w '%{{http_code}}'"
    r = terminal(cmd, timeout=120)
    
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        print(f"{key}: {os.path.getsize(path)} bytes OK")
    else:
        print(f"{key}: FAILED, retrying...")
        time.sleep(60)
        r = terminal(cmd, timeout=120)
    
    if key != "img4":
        time.sleep(30)
```

**Rate limit:** 1 request per 30 seconds. If queue full → wait 60-90s.

## Step 3: Verify images with vision_analyze

```python
# Check all images are consistently styled
vision_analyze(image_url="/tmp/img1.jpg", question="Brief description. Are colors bright/airy/pastel?")
vision_analyze(image_url="/tmp/img2.jpg", question="Does this match img1's style? Same color palette?")
```

If images are dark, moody, or inconsistent → regenerate with stronger style keywords.

## Step 4: Create header with Pillow overlay

```python
from PIL import Image, ImageDraw, ImageFont

bg = Image.open('/tmp/img1.jpg').resize((1200, 630), Image.LANCZOS)
if bg.mode != 'RGBA':
    bg = bg.convert('RGBA')

overlay = Image.new('RGBA', bg.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

# Plaque
draw.rounded_rectangle([(30, 20), (220, 52)], radius=12, fill=(241, 245, 249, 230))
fn = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
draw.text((44, 26), "📝 Статья №N · Категория", fill=(100, 116, 139, 255), font=fn)

# Title background
draw.rounded_rectangle([(40, 310), (1160, 510)], radius=16, fill=(15, 23, 42, 190))

# Title
fn_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44)
draw.text((80, 330), "Заголовок статьи", fill=(255, 255, 255, 255), font=fn_title)
draw.text((80, 386), "вторая строка если нужно", fill=(255, 255, 255, 255), font=fn_title)

# Subtitle
fn_sub = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
draw.text((80, 452), "Подзаголовок · Дата · Время чтения", fill=(148, 163, 184, 255), font=fn_sub)

# USP bar
draw.rounded_rectangle([(40, 540), (1160, 600)], radius=12, fill=(37, 99, 235, 220))
fn_usp = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
draw.text((80, 554), "УТП статьи · ключевые факты · цифры", fill=(255, 255, 255, 255), font=fn_usp)

# Composite
result = Image.alpha_composite(bg, overlay).convert('RGB')
result.save('/tmp/header.jpg', 'JPEG', quality=92)
```

## Step 5: Upload to WordPress

```python
import xmlrpc.client
server = xmlrpc.client.ServerProxy("https://gptconnect.tw1.ru/xmlrpc.php")
user = 'admin'
pwd = 'a6b7q3lk'

images = {
    '/tmp/header.jpg': 'article-header.jpg',
    '/tmp/img2.jpg': 'article-scene1.jpg',
    '/tmp/img3.jpg': 'article-scene2.jpg',
    '/tmp/img4.jpg': 'article-scene3.jpg',
}

urls = {}
for path, fname in images.items():
    with open(path, 'rb') as f:
        data = f.read()
    result = server.wp.uploadFile(1, user, pwd, {
        'name': fname, 'type': 'image/jpeg',
        'bits': xmlrpc.client.Binary(data), 'overwrite': True,
    })
    urls[fname] = {'url': result['url'], 'id': result['id']}
```

## Step 6: Insert into post content

- **Header** → first element after plaque, wrapped in `<img style="width:100%;height:auto;display:block;border-radius:12px">`
- **Image 2** → before a section transition (e.g. before "Визуальный ряд")
- **Image 3** → before the verdict block
- **Image 4** → before FAQ

## Pitfalls

1. **Don't skip vision_analyze** — Pollinations sometimes produces dark/moody images even with "bright airy" in prompt. Always check.
2. **Style consistency** — if img2 looks different from img1, regenerate img2 with the same suffix.
3. **Header text sizing** — if title is long, reduce font size. Max 2 lines.
4. **Pillow fonts** — DejaVu fonts are at `/usr/share/fonts/truetype/dejavu/`. Don't use other paths.
