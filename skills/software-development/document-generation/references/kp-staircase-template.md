# КП Металлокаркас лестницы — шаблон

This reference captures the exact structure of the commercial proposal created on 10.06.2026 for Андрей's stair-building business. Use as a template for future КП documents.

## Structure (one A4 page)

1. **Left decorative bar**: 1.2cm wide, `2C3E50` dark slate
2. **Header**: КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ (22pt bold) / подзаголовок (10pt italic grey) / ID комплектации (8pt light grey)
3. **Accent separator**: `━` repeated 50x, 6pt light grey
4. **Top row (2-col table)**:
   - Left: client info (Расчёт, Адрес, Клиент) + contact block (name in 11pt bold dark, phone in 14pt bold amber `E67E22`, label in 8pt grey)
   - Right: main photo (8.5cm wide)
5. **Photo strip** (2-col table): two smaller photos, 8.3cm each
6. **Section**: "Вариант №1 — Металл" — 11pt bold amber
7. **Items table** (3 columns: № / Наименование / Сумма):
   - Header: dark slate bg, white text
   - Data rows: zebra striping (FAFAF5/FFFFFF), price col amber-tinted (FEF5E7)
   - Subtotal row: dark slate bg, merged first 2 cols, "Общая стоимость каркаса"
   - Extra rows (окраска, монтаж, расходники, доставка): F5F5F0 bg
   - Total row: 1A252F bg, "Итого: все элементы и работа"
8. **Discounts section**: "Скидки" heading + italic note + discounts table (green-tinted price col E8F8E8, dark green total 1A3A1A)
9. **Grand total**: dark navy 1A1A3A bg, gold FFC832 text, 12pt label + 14pt price
10. **Bottom bar**: dark slate 2C3E50 bg, contact text in C8C8C8, "Андрей | 8 921 408-99-90 | Изготовление и монтаж металлокаркасов лестниц"

## Font sizes
- Title: 22pt → 18pt (if tight)
- Section heading: 11pt
- Tables: 8-9pt
- Phone: 14pt
- Contact bar footer: 8pt

## Margins (for sidebar layout)
- Wrapper cells: top 170, left 180, bottom 170, right 140 (in dxa, ~0.3cm each)

## Production script location
- `/opt/data/stairs-miniapp/docs/make_kp4.py` — last working version
