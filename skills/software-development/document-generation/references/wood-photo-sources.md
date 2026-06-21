# Wood Texture Photo Sources

Real, high-resolution photos of wood species for commercial proposals and product catalogs.

## Wikimedia Commons (free licenses, verified June 2026)

All URLs confirmed via Wikimedia API (`imageinfo`). Files exist, are JPEG, and are freely licensed.

### Pine (Сосна)
- `Knotty_Pine_Texture.jpg` — 3120×4160, macro texture
  `https://upload.wikimedia.org/wikipedia/commons/4/4b/Knotty_Pine_Texture.jpg`
- `Pressed_pine_wood_grain_and_texture_close_up.jpg` — 4608×3456, close-up grain
  `https://upload.wikimedia.org/wikipedia/commons/8/82/Pressed_pine_wood_grain_and_texture_close_up.jpg`

### Larch (Лиственница)
- `Wood_Larix_decidua.jpg` — 1159×2277, clean grain ✅ DOWNLOADED
  `https://upload.wikimedia.org/wikipedia/commons/a/a3/Wood_Larix_decidua.jpg`
- `Wood_cross-section_Larix_decidua_6cm.jpg` — 4928×3264, cross-section
  `https://upload.wikimedia.org/wikipedia/commons/c/c1/Wood_cross-section_Larix_decidua_6cm.jpg`

### Beech (Бук)
- `Clemens-August-Buche_Holz.jpg` — 2592×1944, fine grain
  `https://upload.wikimedia.org/wikipedia/commons/a/a0/Clemens-August-Buche_Holz.jpg`

### Ash (Ясень)
- `Wood_Fraxinus_excelsior.jpg` — 1140×1635, bold grain
  `https://upload.wikimedia.org/wikipedia/commons/5/57/Wood_Fraxinus_excelsior.jpg`
- `Fraxinus_excelsior_Holz_Querschnitt.jpg` — 887×1117, cross-section
  `https://upload.wikimedia.org/wikipedia/commons/4/46/Fraxinus_excelsior_Holz_Querschnitt.jpg`

### Oak (Дуб)
- `DUB_2021_21.jpg` — 2056×3072, premium grain
  `https://upload.wikimedia.org/wikipedia/commons/b/b7/DUB_2021_21.jpg`
- `Fumed_oak.jpg` — 1698×1083, dark fumed
  `https://upload.wikimedia.org/wikipedia/commons/6/69/Fumed_oak.jpg`

## ⚠️ Rate Limiting

Wikimedia aggressively rate-limits bulk downloads. Symptoms:
- 2.2KB files = HTML error page, not an image
- HTTP 429 after 2-3 consecutive requests

**Workaround:**
- Download ONE image per 5-10 seconds (sleep between curl calls)
- Use `-H "User-Agent: Mozilla/5.0"` header
- Or download manually via browser when only a few images needed

## Image Resizing for PDF

Wikimedia images are 2-12MB — too large for PDF embedding. Resize:
```bash
uv run --with Pillow python3 -c "
from PIL import Image
img = Image.open('wood.jpg')
img = img.resize((300, 300), Image.LANCZOS)
img.save('wood_sm.jpg', 'JPEG', quality=85)
"
```
Target: 15-25KB for round thumbnails, 50-80KB for hero images.

## AI-Generated Textures (Pollinations.ai fallback)

When Wikimedia is rate-limited, Pollinations can generate wood-like textures:
```bash
curl -o oak.jpg "https://image.pollinations.ai/prompt/close-up+macro+photography+of+oak+wood+texture+medullary+rays+deep+brown?model=flux&width=512&height=512&nologo=true"
```

⚠️ Pollinations images are NOT real wood — they look like wood but are AI-generated. Use only as temporary placeholder until real photos are available. Sequential requests only (30s gap between calls).
