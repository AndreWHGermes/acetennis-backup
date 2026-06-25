#!/usr/bin/env python3
"""Generate an Excalidraw wireframe for the staircase website main page."""

import json, uuid, math

def uid():
    return str(uuid.uuid4())

def rect(x, y, w, h, **kw):
    el = {
        "type": "rectangle",
        "version": 1,
        "id": uid(),
        "x": x, "y": y,
        "width": w, "height": h,
        "angle": 0,
        "strokeColor": kw.get("stroke", "#3182CE"),
        "backgroundColor": kw.get("fill", "#FFFFFF"),
        "fillStyle": kw.get("fill_style", "solid"),
        "strokeWidth": kw.get("stroke_w", 1),
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "roundness": {"type": 3 if kw.get("rounded", True) else 1},
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
    }
    if "group" in kw:
        el["groupIds"] = [kw["group"]]
    return el

def text(x, y, content, **kw):
    w = kw.get("w", 200)
    h = kw.get("h", 20)
    el = {
        "type": "text",
        "version": 1,
        "id": uid(),
        "x": x, "y": y,
        "width": w, "height": h,
        "angle": 0,
        "strokeColor": kw.get("color", "#2D3748"),
        "backgroundColor": "transparent",
        "fillStyle": "hachure",
        "strokeWidth": 1,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "roundness": None,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
        "text": content,
        "fontSize": kw.get("size", 16),
        "fontFamily": 1,
        "textAlign": kw.get("align", "left"),
        "verticalAlign": "top",
        "containerId": None,
        "originalText": content,
    }
    if "group" in kw:
        el["groupIds"] = [kw["group"]]
    return el

def button(x, y, w, h, label, **kw):
    els = []
    gid = uid()
    btn = rect(x, y, w, h, fill="#3182CE", stroke="#3182CE", group=gid, **kw)
    btn["roundness"] = {"type": 3}
    btn["strokeWidth"] = 0
    els.append(btn)
    els.append(text(x + w/2, y + h/2 - 10, label, color="#FFFFFF", size=16, align="center", w=w, h=20, group=gid))
    return els

def icon_box(x, y, w, h, icon_text, label, **kw):
    els = []
    gid = uid()
    card = rect(x, y, w, h, fill="#FFFFFF", stroke="#E2E8F0", stroke_w=1, group=gid)
    card["roundness"] = {"type": 3}
    els.append(card)
    # icon placeholder (circle or rounded square)
    ic = rect(x + w/2 - 15, y + 20, 30, 30, fill="#EBF4FF", stroke="#3182CE", stroke_w=1, group=gid)
    ic["roundness"] = {"type": 3}
    els.append(ic)
    els.append(text(x + w/2 - 5, y + 58, icon_text, color="#3182CE", size=12, align="center", w=10, h=15, group=gid))
    els.append(text(x + 5, y + 78, label, color="#2D3748", size=10, align="center", w=w-10, h=30, group=gid))
    return els

def section_label(x, y, w, label):
    els = []
    gid = uid()
    els.append(text(x+20, y, label, color="#2D3748", size=18, w=300, h=25, group=gid))
    # accent line
    line_el = {
        "type": "line",
        "version": 1,
        "id": uid(),
        "x": x+20, "y": y + 30,
        "width": 40, "height": 0,
        "angle": 0,
        "strokeColor": "#4FD1C5",
        "backgroundColor": "transparent",
        "fillStyle": "solid",
        "strokeWidth": 3,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "roundness": {"type": 2},
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
        "points": [[0, 0], [40, 0]],
        "groupIds": [gid],
    }
    els.append(line_el)
    return els

# ============ BUILD PAGE ============
elements = []
page_w = 420  # mobile viewport in excalidraw
offset_x = 30
content_w = 360

# Colors
BG = "#F5F7FA"
WHITE = "#FFFFFF"
BLUE = "#3182CE"
TEAL = "#4FD1C5"
DARK = "#2D3748"
GRAY = "#718096"
BORDER = "#E2E8F0"
WOOD = "#C05621"

# Background page
elements.append(rect(-20, -20, 460, 3400, fill=BG, stroke=BG, stroke_w=0, rounded=False))

# ======== BLOCK 1: HEADER + HERO ========
y = 0
# Header bar
header = rect(offset_x, y + 10, content_w, 50, fill=WHITE, stroke=BORDER, stroke_w=1)
header["roundness"] = {"type": 3}
elements.append(header)
# Burger icon
burger = rect(offset_x + 12, y + 22, 26, 26, fill="#EBF4FF", stroke=BLUE, stroke_w=1)
burger["roundness"] = {"type": 3}
elements.append(burger)
elements.append(text(offset_x + 18, y + 26, "☰", color=BLUE, size=14, w=20, h=18))
# Logo
elements.append(text(offset_x + 50, y + 24, "ЛЕСТНИЦЫ СПБ", color=DARK, size=14, w=160, h=18))
# Phone icon
phone_i = rect(offset_x + content_w - 48, y + 22, 26, 26, fill="#EBF4FF", stroke=TEAL, stroke_w=1)
phone_i["roundness"] = {"type": 3}
elements.append(phone_i)
elements.append(text(offset_x + content_w - 43, y + 26, "📞", color=TEAL, size=12, w=20, h=18))

y = 70
# Hero block
hero_bg = rect(offset_x, y, content_w, 260, fill="#1A365D", stroke="#1A365D", stroke_w=0)
hero_bg["roundness"] = {"type": 3}
elements.append(hero_bg)

elements.append(text(offset_x + 20, y + 35, "Деревянные лестницы", color=WHITE, size=24, w=320, h=30))
elements.append(text(offset_x + 20, y + 70, "в СПб и Ленинградской области", color="#BEE3F8", size=16, w=320, h=22))
elements.append(text(offset_x + 20, y + 100, "Индивидуальное проектирование,", color="#BEE3F8", size=14, w=320, h=20))
elements.append(text(offset_x + 20, y + 122, "изготовление и монтаж", color="#BEE3F8", size=14, w=320, h=20))

# CTA Button
btn_els = button(offset_x + 30, y + 160, content_w - 60, 54, "🔥 Заказать бесплатный замер")
elements.extend(btn_els)

y = 340
# Badge line
elements.append(text(offset_x + content_w/2 - 100, y, "★ 15 лет опыта  •  Своё производство  •  Гарантия 5 лет", color=GRAY, size=10, align="center", w=320, h=16))

# ======== BLOCK 2: ПРЕИМУЩЕСТВА ========
y = 370
els = section_label(offset_x, y, content_w, "Почему выбирают нас")
elements.extend(els)
y += 50

box_w = (content_w - 20) / 2
box_h = 80
gap = 12

icons_data = [
    ("🏆", "15 лет опыта\nв сфере лестниц"),
    ("📐", "Точный замер\nлазером"),
    ("🛠️", "Собственное\nпроизводство"),
    ("⏱", "Срок от 7 дней\nдо монтажа"),
]

for i, (ic, lbl) in enumerate(icons_data):
    col = i % 2
    row = i // 2
    bx = offset_x + col * (box_w + gap)
    by = y + row * (box_h + gap)
    els = icon_box(bx, by, box_w, box_h, ic, lbl)
    elements.extend(els)

y = y + 2 * (box_h + gap) + 10

# ======== BLOCK 3: КАТЕГОРИИ ЛЕСТНИЦ ========
els = section_label(offset_x, y, content_w, "Категории лестниц")
elements.extend(els)
y += 50

cat_w = (content_w - 30) / 4
cat_h = 70
cat_gap = 10

categories = ["Дуб", "Ясень", "Бук", "Сосна", "На больцах", "Стекло+дерево", "Винтовые", "Модульные"]
cat_colors = [BLUE, TEAL, BLUE, TEAL, BLUE, TEAL, BLUE, TEAL]

for i, (name, clr) in enumerate(zip(categories, cat_colors)):
    col = i % 4
    row = i // 4
    cx = offset_x + col * (cat_w + cat_gap)
    cy = y + row * (cat_h + cat_gap)
    card = rect(cx, cy, cat_w, cat_h, fill=WHITE, stroke=BORDER, stroke_w=1)
    card["roundness"] = {"type": 3}
    elements.append(card)
    # small accent top
    accent = rect(cx, cy, cat_w, 4, fill=clr, stroke=clr, stroke_w=0)
    accent["roundness"] = {"type": 3}
    elements.append(accent)
    # wood icon placeholder
    wd = rect(cx + cat_w/2 - 10, cy + 15, 20, 20, fill="#FEFCBF", stroke=WOOD, stroke_w=1)
    wd["roundness"] = {"type": 3}
    elements.append(wd)
    elements.append(text(cx + cat_w/2 - 20, cy + 42, name, color=DARK, size=9, align="center", w=cat_w, h=14))

y = y + 2 * (cat_h + cat_gap) + 10

# ======== BLOCK 4: КАЛЬКУЛЯТОР ========
els = section_label(offset_x, y, content_w, "Калькулятор стоимости")
elements.extend(els)
y += 50

calc_bg = rect(offset_x, y, content_w, 220, fill=WHITE, stroke=BORDER, stroke_w=1)
calc_bg["roundness"] = {"type": 3}
elements.append(calc_bg)

# Form fields
fields = [("Тип лестницы:", "▼ Маршевая"), ("Материал:", "▼ Дуб"), ("Этажность:", "  1    2    3   ")]
for i, (lbl, val) in enumerate(fields):
    fy = y + 15 + i * 50
    elements.append(text(offset_x + 20, fy, lbl, color=DARK, size=12, w=150, h=16))
    inp = rect(offset_x + 16, fy + 18, content_w - 32, 28, fill=BG, stroke=BORDER, stroke_w=1)
    inp["roundness"] = {"type": 3}
    elements.append(inp)
    elements.append(text(offset_x + 24, fy + 22, val, color=GRAY, size=11, w=200, h=16))

# Price + button
elements.append(text(offset_x + 20, y + 175, "Цена от:  120 000 ₽", color=BLUE, size=16, w=200, h=20))
calc_btn = button(offset_x + content_w - 160, y + 170, 140, 38, "Рассчитать")
elements.extend(calc_btn)

y = y + 240

# ======== BLOCK 5: ПОРТФОЛИО ========
els = section_label(offset_x, y, content_w, "Наши работы")
elements.extend(els)
y += 50

# Grid 2x2
pf_w = (content_w - 15) / 2
pf_h = 110
for row in range(2):
    for col in range(2):
        px = offset_x + col * (pf_w + 10)
        py = y + row * (pf_h + 10)
        card = rect(px, py, pf_w, pf_h, fill="#FEFCBF", stroke=BORDER, stroke_w=1)
        card["roundness"] = {"type": 3}
        elements.append(card)
        elements.append(text(px + 5, py + pf_h/2 - 8, "📷", color=GRAY, size=16, align="center", w=pf_w-10, h=20))

y = y + 2 * (pf_h + 10) + 10

# ======== BLOCK 6: ПРОЦЕСС РАБОТЫ ========
els = section_label(offset_x, y, content_w, "Как мы работаем")
elements.extend(els)
y += 50

steps = [("1", "Замер"), ("2", "Проект"), ("3", "Изготовление"), ("4", "Монтаж")]
step_w = (content_w - 30) / 4
step_h = 90

for i, (num, lbl) in enumerate(steps):
    sx = offset_x + i * (step_w + 10)
    sy = y
    card = rect(sx, sy, step_w, step_h, fill=WHITE, stroke=BORDER, stroke_w=1)
    card["roundness"] = {"type": 3}
    elements.append(card)
    # Step number circle
    circle_el = {
        "type": "ellipse",
        "version": 1,
        "id": uid(),
        "x": sx + step_w/2 - 12, "y": sy + 10,
        "width": 24, "height": 24,
        "angle": 0,
        "strokeColor": WHITE,
        "backgroundColor": BLUE,
        "fillStyle": "solid",
        "strokeWidth": 0,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "roundness": None,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
    }
    elements.append(circle_el)
    elements.append(text(sx + step_w/2 - 4, sy + 13, num, color=WHITE, size=12, align="center", w=8, h=16))
    elements.append(text(sx + 3, sy + 42, lbl, color=DARK, size=10, align="center", w=step_w-6, h=14))
    if i < 3:
        # arrow
        arr = {
            "type": "arrow",
            "version": 1,
            "id": uid(),
            "x": sx + step_w + 2, "y": sy + 45,
            "width": 6, "height": 0,
            "angle": 0,
            "strokeColor": TEAL,
            "backgroundColor": "transparent",
            "fillStyle": "solid",
            "strokeWidth": 2,
            "strokeStyle": "solid",
            "roughness": 1,
            "opacity": 100,
            "roundness": {"type": 2},
            "boundElements": [],
            "updated": 1,
            "link": None,
            "locked": False,
            "points": [[0, 0], [6, 0]],
            "endArrowhead": "triangle",
        }
        elements.append(arr)

y = y + step_h + 20

# ======== BLOCK 7: ОТЗЫВЫ ========
els = section_label(offset_x, y, content_w, "Отзывы клиентов")
elements.extend(els)
y += 50

review_bg = rect(offset_x, y, content_w, 120, fill=WHITE, stroke=BORDER, stroke_w=1)
review_bg["roundness"] = {"type": 3}
elements.append(review_bg)

# Stars
elements.append(text(offset_x + 20, y + 15, "★★★★★", color="#ECC94B", size=18, w=120, h=22))
elements.append(text(offset_x + 20, y + 40, '"Отличная лестница! Качество на высоте,\nвсё сделали в срок. Рекомендую!"', color=DARK, size=11, w=content_w-40, h=35))
elements.append(text(offset_x + 20, y + 82, "— Анна, г. Санкт-Петербург", color=GRAY, size=10, w=200, h=16))

# Dots
dots_x = offset_x + content_w/2 - 30
for i in range(5):
    dot = {
        "type": "ellipse",
        "version": 1,
        "id": uid(),
        "x": dots_x + i * 16, "y": y + 107,
        "width": 8, "height": 8,
        "angle": 0,
        "strokeColor": BORDER,
        "backgroundColor": BLUE if i == 2 else BORDER,
        "fillStyle": "solid",
        "strokeWidth": 0,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "roundness": None,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
    }
    elements.append(dot)

y = y + 140

# ======== BLOCK 8: FAQ ========
els = section_label(offset_x, y, content_w, "Частые вопросы")
elements.extend(els)
y += 50

faqs = ["Сколько стоит замер?", "Какие сроки изготовления?", "Даёте гарантию на работу?"]
for i, q in enumerate(faqs):
    faq_bg = rect(offset_x, y + i * 44, content_w, 40, fill=WHITE, stroke=BORDER, stroke_w=1)
    faq_bg["roundness"] = {"type": 3}
    elements.append(faq_bg)
    elements.append(text(offset_x + 15, y + i * 44 + 10, "▼  " + q, color=DARK, size=12, w=content_w-40, h=18))

y = y + len(faqs) * 44 + 10

# ======== BLOCK 9: ФОРМА ЗАЯВКИ ========
els = section_label(offset_x, y, content_w, "Оставьте заявку")
elements.extend(els)
y += 50

form_bg = rect(offset_x, y, content_w, 200, fill=WHITE, stroke=BORDER, stroke_w=1)
form_bg["roundness"] = {"type": 3}
elements.append(form_bg)

form_fields = [("Имя:", "Введите имя"), ("Телефон:", "+7 (___) ___-__-__"), ("Комментарий:", "Ваш вопрос...")]
for i, (lbl, val) in enumerate(form_fields):
    fy = y + 12 + i * 50
    elements.append(text(offset_x + 20, fy, lbl, color=DARK, size=12, w=150, h=16))
    inp = rect(offset_x + 16, fy + 18, content_w - 32, 28, fill=BG, stroke=BORDER, stroke_w=1)
    inp["roundness"] = {"type": 3}
    elements.append(inp)
    elements.append(text(offset_x + 22, fy + 23, val, color=GRAY, size=10, w=200, h=16))

# Submit button
sb = button(offset_x + 30, y + 160, content_w - 60, 34, "📩  Отправить")
elements.extend(sb)

y = y + 215

# ======== BLOCK 10: КОНТАКТЫ ========
els = section_label(offset_x, y, content_w, "Контакты")
elements.extend(els)
y += 50

contact_bg = rect(offset_x, y, content_w, 120, fill=WHITE, stroke=BORDER, stroke_w=1)
contact_bg["roundness"] = {"type": 3}
elements.append(contact_bg)

contacts_info = [
    "📍  ул. Лесная, д. 15, Санкт-Петербург",
    "📞  +7 (812) 123-45-67",
    "🚗  Выезд: СПб + ЛО до 50 км",
    "🕐  Пн–Сб: 9:00–20:00"
]
for i, info in enumerate(contacts_info):
    elements.append(text(offset_x + 20, y + 10 + i * 26, info, color=DARK, size=12, w=content_w-40, h=18))

y = y + 140

# ======== BLOCK 11: FOOTER ========
footer_bg = rect(offset_x, y, content_w, 100, fill=DARK, stroke=DARK, stroke_w=0)
footer_bg["roundness"] = {"type": 3}
elements.append(footer_bg)

elements.append(text(offset_x + 20, y + 15, "© Лестницы СПб, 2025", color="#A0AEC0", size=11, w=200, h=16))
elements.append(text(offset_x + 20, y + 38, "Политика конфиденциальности", color=TEAL, size=10, w=220, h=16))
elements.append(text(offset_x + 20, y + 58, "Telegram  •  VK  •  WhatsApp", color=WHITE, size=12, w=220, h=16))

# Arrow annotation pointing at CTA
note = {
    "type": "arrow",
    "version": 1,
    "id": uid(),
    "x": offset_x + content_w + 15, "y": 195,
    "width": 40, "height": 30,
    "angle": 0,
    "strokeColor": "#E53E3E",
    "backgroundColor": "transparent",
    "fillStyle": "solid",
    "strokeWidth": 2,
    "strokeStyle": "solid",
    "roughness": 1,
    "opacity": 100,
    "roundness": {"type": 2},
    "boundElements": [],
    "updated": 1,
    "link": None,
    "locked": False,
    "points": [[0, 0], [40, -30]],
    "endArrowhead": "triangle",
}
elements.append(note)
elements.append(text(offset_x + content_w + 50, 148, "🔥 Главный CTA", color="#E53E3E", size=12, w=130, h=16))
elements.append(text(offset_x + content_w + 50, 165, "самая крупная кнопка", color="#E53E3E", size=10, w=130, h=14))

# Top annotation
note2 = {
    "type": "arrow",
    "version": 1,
    "id": uid(),
    "x": offset_x - 30, "y": 30,
    "width": 30, "height": 10,
    "angle": 0,
    "strokeColor": "#E53E3E",
    "backgroundColor": "transparent",
    "fillStyle": "solid",
    "strokeWidth": 2,
    "strokeStyle": "solid",
    "roughness": 1,
    "opacity": 100,
    "roundness": {"type": 2},
    "boundElements": [],
    "updated": 1,
    "link": None,
    "locked": False,
    "points": [[0, 0], [-30, 0]],
    "endArrowhead": "triangle",
}
elements.append(note2)
elements.append(text(offset_x - 150, 20, "☰ Burger menu", color="#E53E3E", size=11, w=120, h=16))

# Scroll indicator annotation
scroll_arrow = {
    "type": "arrow",
    "version": 1,
    "id": uid(),
    "x": offset_x + content_w + 15, "y": 500,
    "width": 20, "height": 40,
    "angle": 0,
    "strokeColor": "#E53E3E",
    "backgroundColor": "transparent",
    "fillStyle": "solid",
    "strokeWidth": 2,
    "strokeStyle": "dashed",
    "roughness": 1,
    "opacity": 100,
    "roundness": {"type": 2},
    "boundElements": [],
    "updated": 1,
    "link": None,
    "locked": False,
    "points": [[0, 0], [20, 40]],
    "endArrowhead": "triangle",
}
elements.append(scroll_arrow)
elements.append(text(offset_x + content_w + 40, 480, "Скролл ⬇", color="#E53E3E", size=12, w=100, h=16))

# Side annotation for blocks
annotations = [
    (70, 10, "1. HERO + CTA"),
    (370, 250, "2. Преимущества"),
    (470, 160, "3. Категории"),
    (720, 160, "4. Калькулятор"),
    (960, 160, "5. Портфолио"),
    (1140, 100, "6. Процесс"),
    (1300, 120, "7. Отзывы"),
    (1450, 120, "8. FAQ"),
    (1600, 120, "9. Форма"),
    (1840, 120, "10. Контакты"),
    (1990, 80, "11. Футер"),
]

for ay, aoff, alabel in annotations:
    arr = {
        "type": "arrow",
        "version": 1,
        "id": uid(),
        "x": offset_x + content_w + 10, "y": ay + 20,
        "width": 30, "height": 0,
        "angle": 0,
        "strokeColor": "#805AD5",
        "backgroundColor": "transparent",
        "fillStyle": "solid",
        "strokeWidth": 1.5,
        "strokeStyle": "dashed",
        "roughness": 1,
        "opacity": 60,
        "roundness": {"type": 2},
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
        "points": [[0, 0], [30, 0]],
        "endArrowhead": "triangle",
    }
    elements.append(arr)
    elements.append(text(offset_x + content_w + 45, ay + 10, alabel, color="#805AD5", size=10, w=150, h=16))

# Assemble the file
excalidraw_data = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": elements,
    "appState": {
        "viewBackgroundColor": BG,
        "gridSize": None,
        "zoom": {"value": 1},
    },
    "files": {},
}

with open("/opt/data/design-mockup/wireframe.excalidraw", "w", encoding="utf-8") as f:
    json.dump(excalidraw_data, f, ensure_ascii=False, indent=1)

print("✅ Excalidraw wireframe generated: /opt/data/design-mockup/wireframe.excalidraw")
print(f"   Elements: {len(elements)}")
print(f"   Page height: ~{y + 120}px (mobile 420px wide)")
