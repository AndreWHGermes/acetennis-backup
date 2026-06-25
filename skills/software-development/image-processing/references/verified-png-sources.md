# Verified PNG Sources (Real Transparency + Real Photos)

## Проверенные источники PNG с настоящим альфа-каналом

### ✅ pngimg.com — НАДЁЖНЫЙ (RGBA, Color type 6)

Все PNG с этого сайта имеют Color type 6 (RGBA) — настоящий альфа-канал.

**URL-шаблон:** `https://pngimg.com/uploads/<category>/<name>_PNG<XXXX>.png`

**Проверенная категория: strawberry**
```bash
# Все URL от PNG2623 до PNG2637 — RGBA, реальная прозрачность
curl -sI "https://pngimg.com/uploads/strawberry/strawberry_PNG2623.png"
# → 200 OK, Content-Type: image/png
```

### ❌ pngwing.com — НЕНАДЁЖНЫЙ (Color type 2 или 3 без tRNS)

Большинство PNG с этого сайта:
- Color type 2 (RGB) — без альфа-канала вообще
- Color type 3 (Indexed) — без tRNS чанка, т.е. нет прозрачности
- Белый фон, не прозрачный

**Проверка перед использованием:**
```bash
curl -sL <URL> | python3 -c "
import sys; d=sys.stdin.buffer.read()
ct=d[25] if len(d)>25 else -1
trns = b'tRNS' in d
rgba = ct == 6 or ct == 4 or (ct == 3 and trns)
print(f'CT={ct}, tRNS={trns}, RGBA={rgba}')
if not rgba: print('SKIP - no real transparency')
"
```

## Источники реальных ФОТОГРАФИЙ (не клипарт)

| Источник | Тип | URL | Особенности |
|----------|-----|-----|-------------|
| Unsplash | Реальные фото | images.unsplash.com | Бесплатно, высокое качество, нет прозрачности |
| Pexels | Реальные фото | pexels.com | Бесплатно, хороший выбор еды |
| Pixabay | Реальные фото + PNG | pixabay.com | Фильтр PNG, но часто блокируется CF |

**Правило:** для продуктов питания — всегда реальные фото с Unsplash, не клипарт.
