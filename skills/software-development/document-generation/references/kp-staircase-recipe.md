# КП Металлокаркас Лестницы — Recipe for Андрей

This reference captures the exact construction recipe for a commercial proposal for metal staircases, as refined over 5+ iterations with the user.

## Structure (top-to-bottom on A4)

1. **Title block** — centered, 20pt bold, "КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ"
2. **Subtitle** — 10pt grey italic, "Металлокаркас лестницы по индивидуальному проекту"
3. **ID** — 8pt grey, "ID комплектации: 137.32.20"
4. **Client + Photo row** — 2-col table:
   - Left: Расчёт / Адрес / Клиент (9pt), contact name (11pt bold), phone (14pt amber `E67E22`), small grey label
   - Right: main staircase photo at ~6.8-7.5cm width
5. **Photo strip** — 2-col table, two more photos at ~6.8cm each
6. **Option label** — "Вариант №1 — Металл", 11pt amber bold
7. **Items table** — 3-col, header `2C3E50`, alternating rows, prices on `FEF5E7`
   - Remove zero-cost items (like "Поворот / Забежные…  — ₽")
8. **Subtotal + Additional** — dark rows for totals, grey for add-ons
9. **Discounts section** — small note "* Действуют в рамках проведения замера", 3-col table
10. **Grand total** — single row, `1A1A3A` bg, gold text `FFC832`, 13-14pt
11. **Footer** — single-cell table, `2C3E50` bg, contacts in `C8C8C8`

## Python Generation Pattern

Save the script as `make_kpN.py` in the project docs folder. Script is a single flat file with:
- `uv run python3 script.py` to execute
- All helper functions (shade, noborder, txt, add_p) defined at top
- Hardcoded items data in Python lists
- Patch + rerun for iteration (not rewrite from scratch)

## Key Constants

```python
DARK = (44, 62, 80)     # 2C3E50
AMBER = (230, 126, 34)  # E67E22
WHITE = (255, 255, 255)
LIGHT = (245, 245, 240)
TEXT = (50, 50, 50)
```

## Photo paths

Main photo (construction site): `/opt/data/stairs-miniapp/docs/photo_3.jpg`
Close-up stringer: `/opt/data/stairs-miniapp/docs/photo_2.jpg`
3D/frame section: `/opt/data/stairs-miniapp/docs/photo_1.jpg`

## Phone contact

Андрей: 8 921 408-99-90 (store in Vault as `andrey_phone`)
