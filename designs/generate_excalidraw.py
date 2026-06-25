#!/usr/bin/env python3
"""Generate Excalidraw JSON mockup for Unitree Go2 rental landing page."""
import json
import uuid
import sys

CANVAS_W = 800
CANVAS_H = 5500
MOBILE_W = 375

# Colors
BG = "#F5F7FA"
WHITE = "#FFFFFF"
BLUE = "#3182CE"
TEAL = "#4FD1C5"
DARK = "#2D3748"
GRAY = "#718096"
LIGHT_GRAY = "#E2E8F0"
SHADOW = "rgba(0,0,0,0.08)"
GREEN = "#48BB78"
ORANGE = "#ED8936"
PURPLE = "#9F7AEA"
YELLOW = "#ECC94B"
RED = "#FC8181"

elements = []
element_id_counter = [0]

def eid():
    element_id_counter[0] += 1
    return f"elem-{element_id_counter[0]:04d}"

def rect(x, y, w, h, fill=WHITE, stroke=SHADOW, stroke_w=1, roughness=1, opacity=100, roundness=None, group_ids=None):
    el = {
        "id": eid(),
        "type": "rectangle",
        "x": x, "y": y,
        "width": w, "height": h,
        "angle": 0,
        "strokeColor": stroke,
        "backgroundColor": fill,
        "fillStyle": "solid",
        "strokeWidth": stroke_w,
        "strokeStyle": "solid",
        "roughness": roughness,
        "opacity": opacity,
        "groupIds": group_ids or [],
        "frameId": None,
        "roundness": {"type": 3} if roundness is None else roundness,
        "seed": int(uuid.uuid4().int % 2**31),
        "version": 1,
        "isDeleted": False,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False
    }
    elements.append(el)
    return el

def text(x, y, content, font_size=16, color=DARK, font_family=1, text_align="left", w=None, h=None, bold=False, container_id=None):
    _w = w or len(content) * font_size * 0.55
    _h = h or font_size * 1.3
    el = {
        "id": eid(),
        "type": "text",
        "x": x, "y": y,
        "width": _w,
        "height": _h,
        "angle": 0,
        "strokeColor": color,
        "backgroundColor": "transparent",
        "fillStyle": "solid",
        "strokeWidth": 1,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": None,
        "seed": int(uuid.uuid4().int % 2**31),
        "version": 1,
        "isDeleted": False,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
        "text": content,
        "fontSize": font_size,
        "fontFamily": font_family,
        "textAlign": text_align,
        "verticalAlign": "top",
        "baseline": font_size + 2,
        "containerId": container_id,
        "originalText": content,
        "autoResize": True,
        "lineHeight": 1.25
    }
    elements.append(el)
    return el

def group(ids):
    gid = str(uuid.uuid4())
    for el in elements:
        if el["id"] in ids:
            el["groupIds"].append(gid)
    return gid

def btn(x, y, w, h, label, fill=BLUE, text_color=WHITE):
    r = rect(x, y, w, h, fill=fill, stroke=fill)
    cx = x + w/2
    cy = y + h/2
    t = text(cx - len(label)*4, cy - 8, label, font_size=14, color=text_color, text_align="center", w=w, bold=True)
    return r, t

def icon_placeholder(x, y, label, fill=TEAL):
    """Small emoji/icon square"""
    s = 36
    r = rect(x, y, s, s, fill=fill, stroke=fill, roughness=0, roundness={"type": 3})
    txt = text(x + 8, y + 8, label, font_size=16, color=WHITE, w=s-16, h=s-16)
    return r, txt

def card(x, y, w, h, icon_emoji, title, desc, icon_fill=BLUE):
    r = rect(x, y, w, h)
    i, _ = icon_placeholder(x + 14, y + 14, icon_emoji, icon_fill)
    t = text(x + 14, y + 58, title, font_size=15, color=DARK, bold=True)
    d = text(x + 14, y + 80, desc, font_size=12, color=GRAY, w=w-28)
    return r, i, t, d

def section_label(x, y, label):
    return text(x, y, label, font_size=13, color=GRAY, bold=False)

def section_title(x, y, label):
    return text(x, y, label, font_size=22, color=DARK, bold=True)

# ============================================================
# LAYOUT
# ============================================================
CX = (CANVAS_W - MOBILE_W) / 2  # center the phone

# ---- Background ----
bg = rect(0, 0, CANVAS_W, CANVAS_H, fill=BG, stroke=BG, roughness=0)

# ---- Phone frame ----
phone_bg = rect(CX - 8, 10, MOBILE_W + 16, CANVAS_H - 20, fill=BG, stroke=LIGHT_GRAY, stroke_w=2, roughness=0)
phone_bg["roundness"] = {"type": 3, "value": 16}

# Inner content area
ix = CX
iy = 30
content_w = MOBILE_W

# =====================================================================
# 1. HERO SECTION (y: 30-260)
# =====================================================================
y = iy
hero_h = 250

# Hero card
hero_card = rect(ix, y, content_w, hero_h, fill=BLUE, stroke=BLUE)
hero_card["roundness"] = {"type": 3, "value": 12}

# Robot dog image placeholder (large circle/rounded rect)
dog_img = rect(ix + content_w - 160, y + 20, 140, 140, fill=TEAL, stroke=TEAL, roughness=1)
dog_img["roundness"] = {"type": 3, "value": 70}

# Dog emoji in placeholder
dog_emoji = text(ix + content_w - 120, y + 55, "🐕", font_size=60, color=WHITE, w=80, h=80)

# Title
hero_title = text(ix + 20, y + 30, "Аренда\nробота-собаки\nUnitree Go2", font_size=22, color=WHITE, bold=True, w=180)

# Subtitle
hero_sub = text(ix + 20, y + 120, "Технологии будущего\nдля ваших проектов", font_size=13, color="rgba(255,255,255,0.85)", w=160)

# CTA button
cta_y = y + hero_h - 55
btn_bg = rect(ix + 20, cta_y, content_w - 40, 40, fill=WHITE, stroke=WHITE)
btn_bg["roundness"] = {"type": 3, "value": 20}
btn_text = text(ix + content_w/2 - 70, cta_y + 10, "Забронировать →", font_size=15, color=BLUE, bold=True, w=content_w-40)

y += hero_h + 14

# =====================================================================
# 2. WHAT IS GO2 (y: ~294)
# =====================================================================
sec_h = 260
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Что такое Go2")
section_title(ix + 16, y + 28, "Unitree Go2 — робот-компаньон")

desc = text(ix + 16, y + 60, "Четырёхногий робот с ИИ. Развивает скорость до 5 м/с, переносит до 8 кг груза, работает 2-3 часа. Управляется с пульта или приложения.", font_size=13, color=GRAY, w=content_w - 32)

# Specs as 3 mini cards
spec_w = (content_w - 48) / 3
spec_y = y + 140
specs = [
    ("⚡", "Скорость", "5 м/с"),
    ("🏋️", "Нагрузка", "8 кг"),
    ("🔋", "Батарея", "2-3 ч"),
]
for i, (emoji, lbl, val) in enumerate(specs):
    sx = ix + 16 + i * (spec_w + 8)
    s = rect(sx, spec_y, spec_w, 90, fill=BG, stroke=BG)
    s["roundness"] = {"type": 3, "value": 8}
    text(sx + spec_w/2 - 10, spec_y + 8, emoji, font_size=22, color=DARK, w=20, h=28)
    text(sx + 6, spec_y + 40, lbl, font_size=11, color=GRAY, w=spec_w-12, h=16, text_align="center")
    text(sx + 6, spec_y + 58, val, font_size=14, color=DARK, bold=True, w=spec_w-12, h=20, text_align="center")

y += sec_h + 14

# =====================================================================
# 3. USE CASES (y: ~568)
# =====================================================================
sec_h = 300
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Применение")
section_title(ix + 16, y + 28, "Для чего подходит")

cases = [
    ("🎪", "Ивенты", "Привлечение\nвнимания гостей", BLUE),
    ("🎬", "Съёмки", "Динамичные\nкино-кадры", TEAL),
    ("📣", "Промо", "Вирусный\nмаркетинг", PURPLE),
    ("🎓", "Образование", "Изучение\nробототехники", ORANGE),
]
card_w = (content_w - 44) / 2
card_h = 90
for i, (emoji, title, desc, clr) in enumerate(cases):
    cx_card = ix + 16 + (i % 2) * (card_w + 12)
    cy_card = y + 56 + (i // 2) * (card_h + 10)
    r = rect(cx_card, cy_card, card_w, card_h)
    r["roundness"] = {"type": 3, "value": 10}
    i_el, _ = icon_placeholder(cx_card + 10, cy_card + 10, emoji, clr)
    text(cx_card + 54, cy_card + 12, title, font_size=14, color=DARK, bold=True)
    text(cx_card + 54, cy_card + 32, desc, font_size=11, color=GRAY, w=card_w-64)

y += sec_h + 14

# =====================================================================
# 4. HOW IT WORKS (y: ~882)
# =====================================================================
sec_h = 230
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Процесс")
section_title(ix + 16, y + 28, "Как это работает")

steps = [
    ("1", "Выберите", "Тариф и дату"),
    ("2", "Закажите", "Оставьте заявку"),
    ("3", "Используйте", "Получите робота"),
    ("4", "Верните", "В удобное время"),
]
step_w = (content_w - 48) / 4
step_y = y + 75
for i, (num, lbl, desc) in enumerate(steps):
    sx = ix + 16 + i * (step_w + 6)
    # Step circle
    circ = rect(sx + step_w/2 - 16, step_y, 32, 32, fill=BLUE, stroke=BLUE)
    circ["roundness"] = {"type": 3, "value": 16}
    text(sx + step_w/2 - 5, step_y + 6, num, font_size=15, color=WHITE, bold=True, w=12, h=20)
    text(sx + 2, step_y + 40, lbl, font_size=13, color=DARK, bold=True, w=step_w-4, h=18, text_align="center")
    text(sx + 2, step_y + 58, desc, font_size=11, color=GRAY, w=step_w-4, h=16, text_align="center")
    if i < 3:
        # Arrow between steps
        ax = sx + step_w + 1
        text(ax, step_y + 6, "→", font_size=14, color=LIGHT_GRAY, w=10, h=18)

y += sec_h + 14

# =====================================================================
# 5. PRICING (y: ~1126)
# =====================================================================
sec_h = 310
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Тарифы")
section_title(ix + 16, y + 28, "Цены и тарифы")

plans = [
    ("1 час", "2 500 ₽", "Быстрая\nдемонстрация", BLUE),
    ("½ дня", "8 000 ₽", "Мероприятие\nдо 4 часов", TEAL),
    ("Сутки", "14 000 ₽", "Полный день\nсъёмок", GREEN),
    ("Выходные", "22 000 ₽", "Пт-Вс\n3 дня", PURPLE),
    ("Неделя", "45 000 ₽", "7 дней\nмаксимум", ORANGE),
]
plan_w = (content_w - 56) / 3
plan_h = 170
for i, (name, price, desc_pl, clr) in enumerate(plans):
    px = ix + 16 + (i % 3) * (plan_w + 12)
    py = y + 60 + (i // 3) * (plan_h + 10)
    r = rect(px, py, plan_w, plan_h, fill=WHITE, stroke=LIGHT_GRAY)
    r["roundness"] = {"type": 3, "value": 10}
    # Price tag top
    tag = rect(px, py, plan_w, 50, fill=clr, stroke=clr)
    tag["roundness"] = {"type": 3, "value": 10}
    tag["groupIds"] = [r["id"]]
    text(px + 6, py + 6, name, font_size=11, color=WHITE, bold=True, w=plan_w-12, text_align="center")
    text(px + 6, py + 24, price, font_size=16, color=WHITE, bold=True, w=plan_w-12, text_align="center")
    text(px + 8, py + 60, desc_pl, font_size=11, color=GRAY, w=plan_w-16, h=40)
    # Small CTA button per plan
    btn_sm = rect(px + 8, py + plan_h - 32, plan_w - 16, 24, fill=BG, stroke=BG)
    btn_sm["roundness"] = {"type": 3, "value": 12}
    text(px + 8, py + plan_h - 28, "Выбрать", font_size=10, color=BLUE, bold=True, w=plan_w-16, h=16, text_align="center")

y += sec_h + 14

# =====================================================================
# 6. WHY US (y: ~1450)
# =====================================================================
sec_h = 240
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Преимущества")
section_title(ix + 16, y + 28, "Почему мы")

usps = [
    ("🚀", "Быстрая доставка", "В любой город\nза 24 часа"),
    ("💰", "Лучшая цена", "От 2 500 ₽/час\nбез скрытых платежей"),
    ("🛡️", "Страховка", "Полное покрытие\nв случае поломки"),
    ("👍", "Простота", "Всё включено:\nробот + зарядка + пульт"),
]
usp_w = (content_w - 44) / 2
usp_h = 75
for i, (emoji, title, desc) in enumerate(usps):
    ux = ix + 16 + (i % 2) * (usp_w + 12)
    uy = y + 60 + (i // 2) * (usp_h + 10)
    r = rect(ux, uy, usp_w, usp_h)
    r["roundness"] = {"type": 3, "value": 10}
    i_el, _ = icon_placeholder(ux + 10, uy + 8, emoji, TEAL if "Достав" in title or "Цен" in title else BLUE if "Страх" in title else PURPLE)
    text(ux + 52, uy + 10, title, font_size=13, color=DARK, bold=True)
    text(ux + 52, uy + 30, desc, font_size=11, color=GRAY, w=usp_w-60)

y += sec_h + 14

# =====================================================================
# 7. REVIEWS (y: ~1704)
# =====================================================================
sec_h = 230
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Отзывы")
section_title(ix + 16, y + 28, "Кейсы и отзывы")

review = rect(ix + 16, y + 60, content_w - 32, 140, fill=BG, stroke=BG)
review["roundness"] = {"type": 3, "value": 10}

# Avatar placeholder
avatar = rect(ix + 30, y + 72, 40, 40, fill=TEAL, stroke=TEAL)
avatar["roundness"] = {"type": 3, "value": 20}
text(ix + 38, y + 78, "👤", font_size=20, color=WHITE, w=24, h=28)

text(ix + 80, y + 74, "Алексей К.", font_size=14, color=DARK, bold=True)
text(ix + 80, y + 93, "Продакшн-студия «Кадр»", font_size=11, color=GRAY)

review_text = text(ix + 30, y + 120, "«Взяли Go2 на съёмки рекламы — зрители в восторге!\nРобот отработал 6 часов без подзарядки. Обязательно\nвозьмём ещё.»", font_size=12, color=DARK, w=content_w-60)

# Star rating
text(ix + content_w - 80, y + 75, "★★★★★", font_size=12, color=YELLOW, w=60, h=16)

y += sec_h + 14

# =====================================================================
# 8. FAQ (y: ~1948)
# =====================================================================
sec_h = 280
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "FAQ")
section_title(ix + 16, y + 28, "Частые вопросы")

faqs = [
    "Нужно ли обучение?",
    "Кто оплачивает доставку?",
    "Что если робот сломается?",
    "Можно ли продлить аренду?",
    "Есть ли скидки на долгий срок?",
]
faq_y = y + 60
for i, q in enumerate(faqs):
    fq = rect(ix + 16, faq_y + i * 38, content_w - 32, 34, fill=BG, stroke=BG)
    fq["roundness"] = {"type": 3, "value": 8}
    text(ix + 28, faq_y + i * 38 + 8, q, font_size=13, color=DARK, w=content_w-70)
    text(ix + content_w - 40, faq_y + i * 38 + 6, "▼" if i < 1 else "▶", font_size=10, color=GRAY, w=14, h=16)

# Expanded first FAQ answer
ans_bg = rect(ix + 16, faq_y + 38 + 4, content_w - 32, 30, fill=TEAL + "15", stroke=TEAL + "15")
ans_bg["roundness"] = {"type": 3, "value": 6}
text(ix + 28, faq_y + 44, "Всё просто — пульт и приложение. Мы даём инструкцию.", font_size=11, color=DARK, w=content_w-60)

y += sec_h + 14

# =====================================================================
# 9. CALCULATOR (y: ~2242)
# =====================================================================
sec_h = 260
sec_bg = rect(ix, y, content_w, sec_h)
sec_bg["roundness"] = {"type": 3, "value": 12}

section_label(ix + 16, y + 10, "Калькулятор")
section_title(ix + 16, y + 28, "Рассчитайте стоимость")

# Form-like fields
field_y = y + 65
text(ix + 20, field_y, "Срок аренды", font_size=12, color=GRAY)
field1 = rect(ix + 20, field_y + 18, content_w - 40, 36, fill=BG, stroke=LIGHT_GRAY)
field1["roundness"] = {"type": 3, "value": 8}
text(ix + 30, field_y + 26, "  Выберите срок", font_size=12, color=GRAY, w=150)
text(ix + content_w - 50, field_y + 26, "▼", font_size=10, color=GRAY, w=14, h=16)

field_y2 = field_y + 65
text(ix + 20, field_y2, "Дополнительно", font_size=12, color=GRAY)
field2 = rect(ix + 20, field_y2 + 18, content_w - 40, 36, fill=BG, stroke=LIGHT_GRAY)
field2["roundness"] = {"type": 3, "value": 8}
text(ix + 30, field_y2 + 26, "  Нет доп. опций", font_size=12, color=GRAY, w=150)
text(ix + content_w - 50, field_y2 + 26, "▼", font_size=10, color=GRAY, w=14, h=16)

# Price result
price_box = rect(ix + 20, y + sec_h - 52, content_w - 40, 38, fill=BLUE, stroke=BLUE)
price_box["roundness"] = {"type": 3, "value": 10}
text(ix + 30, y + sec_h - 44, "Итого: 2 500 ₽", font_size=15, color=WHITE, bold=True, w=200)
btn_calc = rect(ix + content_w - 120, y + sec_h - 48, 85, 30, fill=WHITE, stroke=WHITE)
btn_calc["roundness"] = {"type": 3, "value": 15}
text(ix + content_w - 118, y + sec_h - 42, "Рассчитать", font_size=11, color=BLUE, bold=True, w=85, h=16, text_align="center")

y += sec_h + 14

# =====================================================================
# 10. CONTACTS / CTA (y: ~2516)
# =====================================================================
sec_h = 200
sec_bg = rect(ix, y, content_w, sec_h, fill=BLUE, stroke=BLUE)
sec_bg["roundness"] = {"type": 3, "value": 12}

text(ix + 20, y + 30, "Готовы попробовать?", font_size=20, color=WHITE, bold=True, w=content_w-40)
text(ix + 20, y + 62, "Оставьте заявку прямо сейчас\nи получите консультацию", font_size=13, color="rgba(255,255,255,0.85)", w=content_w-40)

# Contact CTA button
cta2 = rect(ix + 20, y + sec_h - 60, content_w - 40, 40, fill=WHITE, stroke=WHITE)
cta2["roundness"] = {"type": 3, "value": 20}
text(ix + content_w/2 - 65, y + sec_h - 52, "Забронировать сейчас", font_size=14, color=BLUE, bold=True, w=content_w-40)

# Phone
text(ix + 20, y + 130, "+7 (999) 123-45-67", font_size=12, color="rgba(255,255,255,0.8)", w=180)
text(ix + content_w - 100, y + 130, "hello@gorobot.ru", font_size=12, color="rgba(255,255,255,0.8)", w=120)

y += sec_h + 20

# =====================================================================
# SAVE
# =====================================================================
canvas_h = y + 50

excalidraw_data = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": elements,
    "appState": {
        "viewBackgroundColor": BG,
        "gridSize": None,
        "currentItemStrokeColor": DARK,
        "currentItemBackgroundColor": WHITE,
        "currentItemFillStyle": "solid",
        "currentItemStrokeWidth": 1,
        "currentItemRoughness": 1,
        "currentItemOpacity": 100,
        "currentItemFontFamily": 1,
        "currentItemFontSize": 16,
        "currentItemTextAlign": "left",
        "currentItemRoundness": "round",
        "currentItemStrokeStyle": "solid",
        "currentItemLinearStrokeSharpness": "round",
        "currentItemStartArrowhead": None,
        "currentItemEndArrowhead": "arrow",
        "scrollX": 0,
        "scrollY": 0,
        "zoom": {"value": 1.2},
        "penMode": False,
        "penDetected": False,
        "selectedElementIds": {},
        "selectedGroupIds": {},
        "selectedElementsCount": 0,
        "disabledAbsoluteBounds": False,
        "zenModeEnabled": False,
        "viewModeEnabled": False,
        "editingLinearElement": None,
        "showWelcomeScreen": False,
        "isLibraryOpen": False,
        "showThemePanel": False,
        "name": "Unitree Go2 — Bento Landing Page",
        "theme": "light"
    },
    "files": {},
    "uiAdopted": True
}

with open("/opt/data/designs/robot-dog-bento-excalidraw.json", "w", encoding="utf-8") as f:
    json.dump(excalidraw_data, f, ensure_ascii=False, indent=2)

print(f"✅ Excalidraw file created: /opt/data/designs/robot-dog-bento-excalidraw.json")
print(f"   Elements: {len(elements)}")
print(f"   Canvas: {CANVAS_W}x{int(canvas_h)}")
