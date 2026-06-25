# Image Tool — Free Stock Images for Websites

## Tool

`/opt/data/tools/image-tool.py` (also `image-tool` via symlink)

No API keys, no GPU, no registration required. Sources in fallback order:

1. **Wikimedia Commons** — real searchable photos, keyword-based
2. **picsum.photos** — random high-quality photos (fallback)
3. **placehold.co** — colored placeholder with text (always works)

## Commands

```bash
# Download an image matching a keyword
image-tool --find "wooden stairs modern house"

# Get a direct URL for HTML embedding
image-tool --find "modern kitchen interior" --url

# Placeholder for prototyping
image-tool --placeholder "Лестница из дуба" --width 800 --height 600

# List downloaded images
image-tool --list
```

## Integration into Website Pipeline

When Chief Programmer builds a landing page:

1. Determine image needs per section (hero, about, features, gallery)
2. For each section, run `image-tool --find "<keyword>" --url`
3. If hero/feature sections need real photos → Wikimedia (best quality)
4. If prototyping → placeholder with section title text
5. Inline the URLs directly in the HTML `<img src="...">`

## Unsplash CDN Direct URLs (No API Key Required)

When you need real, high-quality photos for a mockup and don't have API keys:

```bash
# Format:
# https://images.unsplash.com/photo-<PHOTO_ID>?w=<WIDTH>&q=<QUALITY>

# Verify the URL works first (some photo IDs are stale):
curl -sI "https://images.unsplash.com/photo-1555400038-63f5ba517a47?w=800"
# Expect: HTTP/2 200
```

### Working Unsplash Photo IDs (verified June 2026)

| Category | Photo ID | Description |
|---|---|---|
| Bali/rice terraces | `1555400038-63f5ba517a47` | Green tropical rice terraces |
| Bali/temple | `1537996194471-e657df975ab4` | Uluwatu temple at sunset |
| Bali/beach | `1504714146340-959ca07e1f38` | Tropical beach |
| Tropical nature | `1573790387438-4da905039392` | Dense tropical greenery |
| Surfing/ocean | `1559128010-7c1ad6e1b6a5` | Surfing on ocean wave |
| Balinese culture | `1518548419970-58e3b4079ab2` | Traditional Balinese dance |
| Tropical pool | `1582719508461-905c673771fd` | Villa pool in tropics |
| Kelingking cliff | `1596436889106-be35e843f974` | Kelingking Beach, Nusa Penida |

All images are from Unsplash, free to use (Unsplash license), work without API keys or referrers.

### HTML Integration

```html
<!-- Background image with overlay for readability -->
<section style="background: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)), 
            url('https://images.unsplash.com/photo-1555400038-63f5ba517a47?w=1600&q=80') center/cover fixed;">
  <h1>Your Title</h1>
</section>

<!-- Lazy-loaded image -->
<img loading="lazy" 
     src="https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800&q=80" 
     alt="Bali temple at sunset"
     style="width: 100%; height: auto; border-radius: 12px;">
```

Note: On mobile, use `background-attachment: scroll` instead of `fixed` for parallax effects — `fixed` is broken on iOS Safari.

## Adding Stock API Keys (Optional)

When the user registers for free API keys:
- Unsplash: unsplash.com/developers — 50 req/h, best quality
- Pexels: pexels.com/api — 200 req/h
- Pixabay: pixabay.com/api/docs — 5000 req/h
