# Visual Content Sourcing for Landing Pages

How to populate a landing page with real photos when the user has media in Telegram + you need supplementary imagery from official sources.

## 1. Download User Media from Telegram Channel

When the user creates a Telegram channel and posts photos/videos for the site:

```python
from telethon import TelegramClient

client = TelegramClient(session_path, api_id, api_hash)
await client.start(password='2fa_password')

channel = await client.get_entity('https://t.me/+INVITE_LINK')
gallery_dir = '/opt/data/project_gallery/'
os.makedirs(gallery_dir, exist_ok=True)

async for msg in client.iter_messages(channel, limit=50):
    if msg.photo:
        path = await msg.download_media(file=gallery_dir)
    elif msg.video:
        path = await msg.download_media(file=gallery_dir)
```

**Strategy:**
1. First, list ALL messages to find which have photos vs videos vs app screenshots
2. Download photos separately from videos (videos are large and cause timeout)
3. Use `vision_analyze()` on each photo to pick the best ones for hero, gallery, and about sections
4. Copy files to the server hosting the site

**Pitfall: Large video files timeout Telethon downloads.** Run messages listing first, then download photos in one batch and videos in another. Photos from Telegram are small (50-250 KB) and fast; videos can be 10-20 MB each.

## 2. Find Product Images from Official Websites

For supplementary high-quality product shots:

### Step 1 — Navigate to official product page
Use `browser_navigate` to reach the manufacturer's product page (e.g. `unitree.com/go2`).

### Step 2 — Extract image URLs via browser console
```javascript
(() => {
  const imgs = document.querySelectorAll('img');
  return Array.from(imgs)
    .filter(i => i.naturalWidth > 200)
    .map((i, idx) => ({
      idx: idx,
      src: i.src || i.currentSrc,
      alt: i.alt,
      w: i.naturalWidth,
      h: i.naturalHeight
    }))
    .slice(0, 15);
})();
```

### Step 3 — Download the best ones
```bash
cd /opt/data/project_gallery/
curl -sL -o "product_hero.jpg" "https://www.example.com/images/hero_3840x2146.jpg"
curl -sL -o "product_action.jpg" "https://cdn.example.com/static/action_2944x1540.jpg"
```

**Filter for hero-worthy images:** Look for 3840px+ width / 2146px+ height for the hero section. Action shots (robot moving, product in use) work best for gallery.

**Pitfall: Don't use `/thumb/` URLs.** Wikimedia Commons thumb URLs (`/thumb/.../1280px-FILENAME.jpg`) return 404 ~60% of the time. Use direct file URLs.

## 3. Photo Selection Criteria for Service Landing Pages

| Section | Photo type | Source preference |
|---------|-----------|------------------|
| Hero | Product hero shot, wide aspect ratio, professional lighting | Official website (manufacturer) |
| Gallery | Mix of product shots + user's event photos | Official + Telegram channel |
| About/Operator | Photo of the person operating the product | Telegram/user-provided |
| Gallery filler | Control interface screenshots, behind-the-scenes | Telegram/user-provided |

**For hero section:** Professional product photos from the official website — never amateur snapshots.
**For "about" section:** User's own photo with the product — adds authenticity and trust.
**For gallery:** Mix of professional (hero repeat) and authentic (user's event photos).

## 4. Deploying Images

Copy to the HTTP server's root directory so relative URLs in HTML work:

```bash
sshpass -p 'PASS' scp image.jpg root@HOST:/root/
```

Then reference in HTML as `<img src="image.jpg">` (same directory as the HTML file).

## 5. Image Size Targets

- **Hero image:** 100-300 KB (3840×2146 scaled by HTML to 480px)
- **Gallery images:** 50-200 KB each (Telegram-compressed JPEGs are fine)
- **Operator photo:** 100-200 KB
