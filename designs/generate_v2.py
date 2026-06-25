#!/usr/bin/env python3
"""Generate v2 Excalidraw: TRUE 4-column asymmetric bento grid for Unitree Go2."""
import json, uuid

# ── Colors ──
BG      = "#F5F7FA"
WHITE   = "#FFFFFF"
BLUE    = "#3182CE"
TEAL    = "#4FD1C5"
DARK    = "#1A202C"
GRAY    = "#718096"
L_GRAY  = "#E2E8F0"
GREEN   = "#48BB78"
ORANGE  = "#ED8936"
PURPLE  = "#9F7AEA"
YELLOW  = "#ECC94B"
RED     = "#FC8181"
SHADOW  = "rgba(0,0,0,0.05)"

elements = []
cid = [0]
def eid():
    cid[0] += 1
    return f"elem-{cid[0]:04d}"

def rect(x, y, w, h, fill=WHITE, stroke=SHADOW, sw=1, rgh=0, op=100, rval=None):
    el = {
        "id": eid(), "type": "rectangle",
        "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": rgh, "opacity": op, "groupIds": [], "frameId": None,
        "roundness": {"type": 3} if rval is None else {"type": 3, "value": rval},
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False
    }
    elements.append(el)
    return el

def txt(x, y, content, fs=16, color=DARK, ff=1, align="left", w=None, h=None, bold=False):
    _w = w or len(content) * fs * 0.55
    _h = h or fs * 1.4
    el = {
        "id": eid(), "type": "text",
        "x": x, "y": y, "width": _w, "height": _h,
        "angle": 0, "strokeColor": color, "backgroundColor": "transparent",
        "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid",
        "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
        "roundness": None,
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False,
        "text": content, "fontSize": fs, "fontFamily": ff,
        "textAlign": align, "verticalAlign": "top", "baseline": fs + 2,
        "containerId": None, "originalText": content, "autoResize": True, "lineHeight": 1.25
    }
    elements.append(el)
    return el

def section_label(x, y, label, color=GRAY):
    return txt(x, y, label, fs=11, color=color, bold=False)

def section_title(x, y, label, color=DARK):
    return txt(x, y, label, fs=18, color=color, bold=True)

# ── Desktop Layout Constants ──
CW = 278  # col width
GAP = 16
COLS = [20, 314, 608, 902]  # col start x positions
DESKTOP_X = 0
MOBILE_X = 1250

def desktop_bg():
    rect(0, 0, 1200, 2900, fill=BG, stroke=BG, rgh=0)

def mobile_bg():
    # Phone frame
    ph = rect(MOBILE_X, 10, 375, 2880, fill=BG, stroke=L_GRAY, sw=2, rgh=0, rval=16)
    # Section label for mobile
    txt(MOBILE_X + 16, 0, "📱 MOBILE 375px", fs=11, color=GRAY)
    return ph

# =====================================================================
# DESKTOP LAYOUT
# =====================================================================
desktop_bg()
mobile_bg()

# ── Row 1-2: HERO (2×2) + STAT (1×1) + PHOTO (1×2) ──
dy = 20
hero_w = CW * 2 + GAP  # 572
hero_h = 340
# Hero card
hero = rect(COLS[0], dy, hero_w, hero_h, fill=BLUE, stroke=BLUE, rval=16)
txt(COLS[0]+24, dy+30, "Аренда робота-собаки", fs=13, color="rgba(255,255,255,0.75)")
txt(COLS[0]+24, dy+50, "Unitree Go2", fs=32, color=WHITE, bold=True, w=300)
txt(COLS[0]+24, dy+100, "Технологии будущего для ваших\nпроектов. Скорость, стиль, ИИ.", fs=15, color="rgba(255,255,255,0.85)", w=280)

# Features in hero
hero_feats = [
    ("⚡", "5 м/с", "Макс. скорость"),
    ("🔋", "2-3 ч", "Автономность"),
    ("🏋️", "8 кг", "Грузоподъёмность"),
    ("📡", "4G/WiFi", "Управление"),
]
for i, (emoji, val, lbl) in enumerate(hero_feats):
    fx = COLS[0] + 24 + i * 65
    fy = dy + 175
    rect(fx, fy, 58, 65, fill="rgba(255,255,255,0.15)", stroke="transparent", rval=10)
    txt(fx+12, fy+6, emoji, fs=18, color=WHITE, w=30)
    txt(fx+4, fy+30, val, fs=13, color=WHITE, bold=True, w=50, align="center")
    txt(fx+2, fy+46, lbl, fs=8, color="rgba(255,255,255,0.7)", w=54, align="center")

# CTA button
cta_w = 180
cta = rect(COLS[0]+24, dy+hero_h-58, cta_w, 42, fill=WHITE, stroke=WHITE, rval=21)
txt(COLS[0]+24, dy+hero_h-50, "Забронировать →", fs=14, color=BLUE, bold=True, w=cta_w, align="center")

# Small badge under CTA
txt(COLS[0]+24+cta_w+12, dy+hero_h-48, "от 2 500 ₽/час", fs=12, color="rgba(255,255,255,0.8)", w=120)
txt(COLS[0]+24+cta_w+12, dy+hero_h-30, "с оператором и страховкой", fs=10, color="rgba(255,255,255,0.6)", w=140)

# ── Key Stat Card (1×1) col 3 ──
stat = rect(COLS[2], dy, CW, 162, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
# Big number
txt(COLS[2]+20, dy+18, "5", fs=56, color=BLUE, bold=True, w=80)
txt(COLS[2]+20, dy+82, "м/с", fs=24, color=DARK, bold=True, w=50)
txt(COLS[2]+20, dy+110, "Максимальная\nскорость", fs=12, color=GRAY, w=100)
# Status dot
rect(COLS[2]+CW-50, dy+14, 36, 14, fill=GREEN, stroke=GREEN, rval=7)
txt(COLS[2]+CW-46, dy+15, "Go2", fs=8, color=WHITE, bold=True, w=28, align="center")

# ── Photo Card (1×2) col 4 ──
photo = rect(COLS[3], dy, CW, hero_h, fill=DARK, stroke=DARK, rval=14)
# Robot silhouette
rect(COLS[3]+20, dy+40, CW-40, 180, fill=TEAL, stroke=TEAL, rval=70)
txt(COLS[3]+CW//2-30, dy+90, "🐕", fs=80, color=WHITE, w=60, h=80)
txt(COLS[3]+CW//2-50, dy+240, "[Фото: robot.jpg]", fs=10, color="rgba(255,255,255,0.5)", w=100, align="center")
txt(COLS[3]+15, dy+270, "Quadruped robot\nс искусственным\nинтеллектом", fs=12, color="rgba(255,255,255,0.75)", w=CW-30)

# ── Spec Card (1×1) below stat ──
spec = rect(COLS[2], dy+178, CW, 162, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[2]+18, dy+190, "ХАРАКТЕРИСТИКИ")
specs_list = [
    ("🔋", "Батарея", "15V 4.5Ah", "Li-ion"),
    ("📏", "Размеры", "70×31×40 см", "в сложенном виде"),
    ("📶", "Связь", "4G / WiFi 6", "до 1 км"),
    ("🦿", "Двигатели", "12× 24N·m", "высокий крутящий"),
]
for i, (emoji, lbl, val, sub) in enumerate(specs_list):
    sy = dy + 215 + i * 30
    txt(COLS[2]+18, sy, emoji, fs=14, color=BLUE, w=22)
    txt(COLS[2]+44, sy, lbl, fs=11, color=GRAY, w=70)
    txt(COLS[2]+110, sy, val, fs=11, color=DARK, bold=True, w=80)
    txt(COLS[2]+190, sy, sub, fs=10, color=GRAY, w=80)

# ── Row 3: Benefits (1×1, 2×1, 1×1) ──
dy2 = dy + hero_h + GAP  # 376

# Benefit 1 (1×1) col 1
b1 = rect(COLS[0], dy2, CW, 170, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
rect(COLS[0]+18, dy2+16, 40, 40, fill=TEAL, stroke=TEAL, rval=10)
txt(COLS[0]+26, dy2+22, "🚀", fs=20, color=WHITE, w=24)
txt(COLS[0]+18, dy2+72, "Быстрая\nдоставка", fs=15, color=DARK, bold=True, w=CW-36)
txt(COLS[0]+18, dy2+115, "В любой город\nза 24 часа", fs=12, color=GRAY, w=CW-36)

# Benefit 2 (2×1) cols 2-3
b2 = rect(COLS[1], dy2, CW*2+GAP, 170, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[1]+20, dy2+14, "ПРЕИМУЩЕСТВА")
b2_title = txt(COLS[1]+20, dy2+32, "Полный сервис — всё включено", fs=18, color=DARK, bold=True, w=400)
b2_sub = txt(COLS[1]+20, dy2+68, "Робот + зарядка + пульт + оператор + страховка + доставка.\nНикаких скрытых платежей. Просто пользуйтесь.", fs=13, color=GRAY, w=500)

# 3 mini USPs inside benefit 2
usps = [
    ("🛡️", "Страховка", "Полное покрытие"),
    ("💰", "Лучшая цена", "От 2 500 ₽/час"),
    ("👍", "Простота", "Всё готово к работе"),
]
for i, (emoji, lbl, desc) in enumerate(usps):
    ux = COLS[1] + 20 + i * 185
    uy = dy2 + 105
    rect(ux, uy, 175, 50, fill=BG, stroke=BG, rval=8)
    txt(ux+12, uy+8, emoji, fs=16, color=BLUE, w=24)
    txt(ux+40, uy+8, lbl, fs=12, color=DARK, bold=True, w=80)
    txt(ux+40, uy+26, desc, fs=10, color=GRAY, w=120)

# Benefit 3 (1×1) col 4
b3 = rect(COLS[3], dy2, CW, 170, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
rect(COLS[3]+18, dy2+16, 40, 40, fill=PURPLE, stroke=PURPLE, rval=10)
txt(COLS[3]+26, dy2+22, "🎯", fs=20, color=WHITE, w=24)
txt(COLS[3]+18, dy2+72, "Для любых\nзадач", fs=15, color=DARK, bold=True, w=CW-36)
txt(COLS[3]+18, dy2+115, "Ивенты, съёмки,\nпромо, образование", fs=12, color=GRAY, w=CW-36)

# ── Row 4: 4 Use Cases (4×1) ──
dy3 = dy2 + 170 + GAP  # 562
usecases = [
    ("🎪", "Ивенты и\nмероприятия", "Привлечение внимания\nгостей, фото-зона\nс роботом", BLUE),
    ("🎬", "Кино и\nсъёмки", "Динамичные кадры,\nэкшн-сцены,\nреклама", TEAL),
    ("📣", "Промо и\nмаркетинг", "Вирусный контент,\nзапуск продуктов,\nпрезентации", PURPLE),
    ("🎓", "Образование\nи наука", "Изучение робото-\nтехники, STEM,\nлаборатории", ORANGE),
]
for i, (emoji, title, desc, clr) in enumerate(usecases):
    ucx = COLS[i]
    ucard = rect(ucx, dy3, CW, 180, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
    # Color accent top
    rect(ucx, dy3, CW, 4, fill=clr, stroke=clr, rval=0)
    rect(ucx+16, dy3+18, 38, 38, fill=clr, stroke=clr, rval=10)
    txt(ucx+23, dy3+24, emoji, fs=20, color=WHITE, w=24)
    txt(ucx+16, dy3+68, title, fs=14, color=DARK, bold=True, w=CW-32)
    txt(ucx+16, dy3+105, desc, fs=11, color=GRAY, w=CW-32)

# ── Row 5-6: Pricing (2×2) + How it Works (2×1) + Calculator (2×1) ──
dy4 = dy3 + 180 + GAP  # 758

# Pricing (2×2) — cols 1-2
pricing = rect(COLS[0], dy4, CW*2+GAP, 340, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[0]+22, dy4+14, "ТАРИФЫ")
section_title(COLS[0]+22, dy4+32, "Цены и тарифы")

plans = [
    ("1 час", "2 500 ₽", "Быстрая демонстрация\nи тест-драйв", BLUE, False),
    ("½ дня", "8 000 ₽", "Мероприятие до 4 ч\nполный комплект", TEAL, True),
    ("Сутки", "14 000 ₽", "Полный день съёмок\n24 ч", GREEN, False),
    ("Неделя", "45 000 ₽", "7 дней макс. экономия\nVIP-поддержка", PURPLE, False),
]
for i, (name, price, desc, clr, popular) in enumerate(plans):
    pw = (CW*2+GAP - 56) / 2  # (572-56)/2 = 258
    px = COLS[0] + 20 + (i % 2) * (pw + 16)
    py = dy4 + 62 + (i // 2) * (pw *0.65 + 10)
    ph = int(pw * 0.65)
    # Plan card
    pc = rect(px, py, pw, ph, fill=WHITE, stroke=clr if popular else L_GRAY, sw=2 if popular else 1, rval=12)
    # Popular badge
    if popular:
        rect(px+10, py-8, 70, 18, fill=TEAL, stroke=TEAL, rval=9)
        txt(px+14, py-7, "🔥 Популярный", fs=8, color=WHITE, bold=True, w=62, align="center")
    # Price header
    rect(px, py, pw, 52, fill=clr, stroke=clr, rval=12)
    txt(px+12, py+6, name, fs=13, color=WHITE, bold=True, w=pw-24, align="center")
    txt(px+12, py+27, price, fs=18, color=WHITE, bold=True, w=pw-24, align="center")
    # Desc
    txt(px+12, py+60, desc, fs=11, color=GRAY, w=pw-24)
    # Choose button
    btn_rect = rect(px+12, py+ph-32, pw-24, 24, fill=clr, stroke=clr, rval=12)
    txt(px+12, py+ph-30, "Выбрать →", fs=10, color=WHITE, bold=True, w=pw-24, align="center")

# How It Works (2×1) — cols 3-4, row 5
hiw = rect(COLS[2], dy4, CW*2+GAP, 162, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[2]+20, dy4+14, "ПРОЦЕСС")
section_title(COLS[2]+20, dy4+32, "Как это работает")

steps_data = [
    ("1", "Выберите", "Тариф и дату\nна сайте"),
    ("2", "Оплатите", "100% онлайн\nбезопасно"),
    ("3", "Получите", "Робота с курьером\nв любой город"),
    ("4", "Верните", "Курьер заберёт\nв удобное время"),
]
step_w = (CW*2+GAP - 56) / 4  # ~134
for i, (num, lbl, desc) in enumerate(steps_data):
    sx = COLS[2] + 20 + i * (step_w + 8)
    sy = dy4 + 70
    # Circle
    circ = rect(sx + step_w/2 - 14, sy, 28, 28, fill=BLUE, stroke=BLUE, rval=14)
    txt(sx + step_w/2 - 5, sy+5, num, fs=14, color=WHITE, bold=True, w=10, h=18, align="center")
    txt(sx+2, sy+36, lbl, fs=13, color=DARK, bold=True, w=step_w-4, align="center")
    txt(sx+2, sy+54, desc, fs=10, color=GRAY, w=step_w-4, align="center")
    # Arrow
    if i < 3:
        txt(sx+step_w+4, sy+4, "→", fs=14, color=L_GRAY, w=12)

# Calculator (2×1) — cols 3-4, row 6
calc = rect(COLS[2], dy4+178, CW*2+GAP, 162, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[2]+20, dy4+190, "КАЛЬКУЛЯТОР")
section_title(COLS[2]+20, dy4+208, "Рассчитайте стоимость")

# Form fields
field_w = 220
txt(COLS[2]+20, dy4+240, "Срок аренды", fs=11, color=GRAY)
f1 = rect(COLS[2]+20, dy4+258, field_w, 34, fill=BG, stroke=L_GRAY, rval=8)
txt(COLS[2]+28, dy4+266, "📅 Выберите срок", fs=11, color=GRAY, w=150)
txt(COLS[2]+field_w-20, dy4+266, "▼", fs=9, color=GRAY, w=12)

txt(COLS[3]+8, dy4+240, "Доп. услуги", fs=11, color=GRAY)
f2 = rect(COLS[3]+8, dy4+258, field_w, 34, fill=BG, stroke=L_GRAY, rval=8)
txt(COLS[3]+16, dy4+266, "➕ Нет доп. опций", fs=11, color=GRAY, w=160)

# Result box
result = rect(COLS[2]+20, dy4+300, CW*2+GAP-40, 30, fill=BG, stroke=BG, rval=8)
txt(COLS[2]+30, dy4+306, "Итого: 2 500 ₽", fs=13, color=DARK, bold=True, w=150)
calc_btn = rect(COLS[3]+8+field_w-70, dy4+256, 65, 36, fill=BLUE, stroke=BLUE, rval=18)
txt(COLS[3]+8+field_w-68, dy4+263, "Рассчитать", fs=11, color=WHITE, bold=True, w=61, align="center")

# ── Row 7: FAQ (1×1) + Reviews (2×1) + Contacts (1×1) ──
dy5 = dy4 + 340 + GAP  # 1114

# FAQ (1×1) col 1
faq = rect(COLS[0], dy5, CW, 220, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[0]+18, dy5+14, "FAQ")
section_title(COLS[0]+18, dy5+32, "Частые вопросы")

faqs = [
    "Нужно ли обучение?",
    "Что при поломке?",
    "Можно ли продлить?",
    "Есть ли скидки?",
]
for i, q in enumerate(faqs):
    fy = dy5 + 62 + i * 38
    fq = rect(COLS[0]+14, fy, CW-28, 32, fill=BG, stroke=BG, rval=8)
    txt(COLS[0]+26, fy+8, q, fs=12, color=DARK, w=CW-62)
    txt(COLS[0]+CW-40, fy+6, "▶" if i > 0 else "▼", fs=9, color=GRAY, w=12)
# Expanded first answer
ans = rect(COLS[0]+14, dy5+62+38, CW-28, 28, fill=TEAL+"15", stroke=TEAL+"15", rval=6)
txt(COLS[0]+26, dy5+62+38+5, "Нет. Даём инструкцию + онлайн-поддержку 24/7.", fs=10, color=DARK, w=CW-56)

# Reviews (2×1) cols 2-3
reviews = rect(COLS[1], dy5, CW*2+GAP, 220, fill=WHITE, stroke=L_GRAY, sw=1, rval=14)
section_label(COLS[1]+20, dy5+14, "ОТЗЫВЫ")
section_title(COLS[1]+20, dy5+32, "Кейсы и отзывы")

# Review 1
rv1 = rect(COLS[1]+18, dy5+62, (CW*2+GAP-48)/2, 68, fill=BG, stroke=BG, rval=10)
rect(COLS[1]+28, dy5+70, 32, 32, fill=TEAL, stroke=TEAL, rval=16)
txt(COLS[1]+33, dy5+74, "👤", fs=16, color=WHITE, w=20)
txt(COLS[1]+68, dy5+72, "Алексей К.", fs=12, color=DARK, bold=True, w=100)
txt(COLS[1]+68, dy5+90, "Продакшн-студия «Кадр»", fs=10, color=GRAY, w=140)
txt(COLS[1]+CW*2+GAP-130, dy5+72, "★★★★★", fs=10, color=YELLOW, w=50)
txt(COLS[1]+28, dy5+108, "«Go2 отработал 6 часов без подзарядки. Зрители в восторге!»", fs=11, color=DARK, w=(CW*2+GAP-60))

# Review 2
rv2 = rect(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2, dy5+62, (CW*2+GAP-48)/2, 68, fill=BG, stroke=BG, rval=10)
rect(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2+10, dy5+70, 32, 32, fill=PURPLE, stroke=PURPLE, rval=16)
txt(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2+15, dy5+74, "👤", fs=16, color=WHITE, w=20)
txt(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2+50, dy5+72, "Мария Л.", fs=12, color=DARK, bold=True, w=100)
txt(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2+50, dy5+90, "Event-агентство", fs=10, color=GRAY, w=140)
txt(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2+100, dy5+72, "★★★★★", fs=10, color=YELLOW, w=50)
txt(COLS[1]+18+(CW*2+GAP-48)/2+GAP//2+10, dy5+108, "«Хит мероприятия! Все хотели фото с роботом. Обязательно возьмём ещё.»", fs=11, color=DARK, w=(CW*2+GAP-70))

# Stats bar at bottom of reviews
total_clients = rect(COLS[1]+18, dy5+142, (CW*2+GAP-48)/3, 48, fill=WHITE, stroke=L_GRAY, rval=8)
txt(COLS[1]+18+(CW*2+GAP-48)/6-20, dy5+148, "50+", fs=18, color=BLUE, bold=True, w=50, align="center")
txt(COLS[1]+18+(CW*2+GAP-48)/6-25, dy5+170, "клиентов", fs=10, color=GRAY, w=50, align="center")

total_events = rect(COLS[1]+18+(CW*2+GAP-48)/3+GAP//2, dy5+142, (CW*2+GAP-48)/3, 48, fill=WHITE, stroke=L_GRAY, rval=8)
txt(COLS[1]+18+(CW*2+GAP-48)/3+GAP//2+(CW*2+GAP-48)/6-20, dy5+148, "120+", fs=18, color=TEAL, bold=True, w=50, align="center")
txt(COLS[1]+18+(CW*2+GAP-48)/3+GAP//2+(CW*2+GAP-48)/6-25, dy5+170, "мероприятий", fs=10, color=GRAY, w=50, align="center")

rating = rect(COLS[1]+18+2*(CW*2+GAP-48)/3+GAP, dy5+142, (CW*2+GAP-48)/3, 48, fill=WHITE, stroke=L_GRAY, rval=8)
txt(COLS[1]+18+2*(CW*2+GAP-48)/3+GAP+(CW*2+GAP-48)/6-20, dy5+148, "4.9", fs=18, color=ORANGE, bold=True, w=50, align="center")
txt(COLS[1]+18+2*(CW*2+GAP-48)/3+GAP+(CW*2+GAP-48)/6-25, dy5+170, "средний рейтинг", fs=10, color=GRAY, w=50, align="center")

# Contacts (1×1) col 4
contacts = rect(COLS[3], dy5, CW, 220, fill=BLUE, stroke=BLUE, rval=14)
txt(COLS[3]+18, dy5+22, "📞 Контакты", fs=18, color=WHITE, bold=True, w=CW-36)
txt(COLS[3]+18, dy5+55, "+7 (999) 123-45-67", fs=14, color=WHITE, bold=True, w=CW-36)
txt(COLS[3]+18, dy5+80, "hello@gorobot.ru", fs=13, color="rgba(255,255,255,0.85)", w=CW-36)
txt(COLS[3]+18, dy5+105, "@gorobot", fs=13, color="rgba(255,255,255,0.85)", w=CW-36)

# Contact CTA
cta_contact = rect(COLS[3]+18, dy5+140, CW-36, 42, fill=WHITE, stroke=WHITE, rval=21)
txt(COLS[3]+18, dy5+150, "Заказать звонок", fs=13, color=BLUE, bold=True, w=CW-36, align="center")

txt(COLS[3]+15, dy5+196, "Ответим за 15 минут", fs=10, color="rgba(255,255,255,0.7)", w=CW-30, align="center")

# ── Row 8: Footer CTA (4×1) ──
dy6 = dy5 + 220 + GAP  # 1350
footer = rect(COLS[0], dy6, CW*4+GAP*3, 90, fill=DARK, stroke=DARK, rval=14)
txt(COLS[0]+30, dy6+20, "Готовы попробовать robot dog на вашем мероприятии?", fs=18, color=WHITE, bold=True, w=600)
txt(COLS[0]+30, dy6+48, "Оставьте заявку — получите консультацию и индивидуальный расчёт за 15 минут", fs=12, color="rgba(255,255,255,0.7)", w=600)
cta_footer = rect(COLS[0]+CW*4+GAP*3-180, dy6+20, 160, 50, fill=TEAL, stroke=TEAL, rval=25)
txt(COLS[0]+CW*4+GAP*3-180, dy6+33, "Забронировать", fs=14, color=WHITE, bold=True, w=160, align="center")

# =====================================================================
# MOBILE LAYOUT (375px single column)
# =====================================================================
mx = MOBILE_X + 16  # content starts at 16px inside phone frame
my = 30
mw = 343  # 375 - 32

# Mobile Hero
mh = rect(mx, my, mw, 260, fill=BLUE, stroke=BLUE, rval=12)
txt(mx+16, my+20, "Аренда робота-собаки", fs=11, color="rgba(255,255,255,0.7)")
txt(mx+16, my+38, "Unitree Go2", fs=26, color=WHITE, bold=True, w=200)
txt(mx+16, my+72, "Технологии будущего\nдля ваших проектов", fs=13, color="rgba(255,255,255,0.85)", w=200)

# Mobile hero dog image
rect(mx+mw-140, my+20, 120, 120, fill=TEAL, stroke=TEAL, rval=60)
txt(mx+mw-110, my+40, "🐕", fs=60, color=WHITE, w=60, h=70)

# Mobile hero features
for i, (emoji, val, lbl) in enumerate(hero_feats):
    fx = mx+16 + i*78
    fy = my+140
    rect(fx, fy, 72, 48, fill="rgba(255,255,255,0.15)", stroke="transparent", rval=8)
    txt(fx+26, fy+4, emoji, fs=14, color=WHITE, w=20)
    txt(fx+4, fy+24, val, fs=12, color=WHITE, bold=True, w=64, align="center")
    txt(fx+2, fy+38, lbl, fs=7, color="rgba(255,255,255,0.7)", w=68, align="center")

# Mobile CTA
m_cta = rect(mx+16, my+218, mw-32, 36, fill=WHITE, stroke=WHITE, rval=18)
txt(mx+16, my+226, "Забронировать →", fs=13, color=BLUE, bold=True, w=mw-32, align="center")

my += 260 + 12

# Mobile Specs card
ms = rect(mx, my, mw, 140, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "ХАРАКТЕРИСТИКИ")
for i, (emoji, lbl, val, sub) in enumerate(specs_list):
    fy = my + 34 + i * 26
    txt(mx+16, fy, emoji, fs=12, color=BLUE, w=18)
    txt(mx+38, fy, lbl, fs=10, color=GRAY, w=60)
    txt(mx+95, fy, val, fs=10, color=DARK, bold=True, w=75)
    txt(mx+170, fy, sub, fs=9, color=GRAY, w=80)

my += 140 + 12

# Mobile Benefits
mb = rect(mx, my, mw, 200, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "ПРЕИМУЩЕСТВА")
section_title(mx+16, my+28, "Почему мы")
for i, (emoji, title, desc) in enumerate(usps):
    ux = mx+16 + (i % 2) * ((mw-40)/2 + 8)
    uy = my + 56 + (i // 2) * 62
    rect(ux, uy, (mw-40)/2, 56, fill=BG, stroke=BG, rval=8)
    txt(ux+8, uy+6, emoji, fs=16, color=BLUE, w=20)
    txt(ux+32, uy+6, title, fs=11, color=DARK, bold=True, w=(mw-40)/2-36)
    txt(ux+32, uy+24, desc, fs=9, color=GRAY, w=(mw-40)/2-36)

my += 200 + 12

# Mobile Use Cases
mu = rect(mx, my, mw, 200, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "ПРИМЕНЕНИЕ")
section_title(mx+16, my+28, "Для чего подходит")
for i, (emoji, title, desc, clr) in enumerate(usecases):
    ux = mx+16 + (i % 2) * ((mw-40)/2 + 8)
    uy = my + 56 + (i // 2) * 62
    rect(ux, uy, (mw-40)/2, 56, fill=WHITE, stroke=L_GRAY, rval=8)
    rect(ux, uy, 4, 56, fill=clr, stroke=clr, rval=2)
    txt(ux+12, uy+8, emoji, fs=16, color=clr, w=22)
    txt(ux+12, uy+30, title, fs=11, color=DARK, bold=True, w=(mw-40)/2-18)

my += 200 + 12

# Mobile Pricing
mp = rect(mx, my, mw, 250, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "ТАРИФЫ")
section_title(mx+16, my+28, "Цены")
for i, (name, price, desc, clr, popular) in enumerate(plans):
    pw = (mw-40)/2
    px = mx+16 + (i % 2) * (pw + 8)
    py = my + 60 + (i // 2) * 72
    rect(px, py, pw, 66, fill=WHITE, stroke=clr if popular else L_GRAY, sw=2 if popular else 1, rval=8)
    rect(px, py, pw, 24, fill=clr, stroke=clr, rval=8)
    txt(px+6, py+4, f"{name} — {price}", fs=10, color=WHITE, bold=True, w=pw-12, align="center")
    txt(px+8, py+30, desc.split('\n')[0], fs=9, color=GRAY, w=pw-16)
    if popular:
        rect(px+pw/2-28, py-7, 56, 14, fill=TEAL, stroke=TEAL, rval=7)
        txt(px+pw/2-26, py-6, "🔥 ХИТ", fs=7, color=WHITE, bold=True, w=52, align="center")

my += 250 + 12

# Mobile How it Works
mhw = rect(mx, my, mw, 160, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "ПРОЦЕСС")
section_title(mx+16, my+28, "Как это работает")
step_w_m = (mw-48) / 4
for i, (num, lbl, desc) in enumerate(steps_data):
    sx = mx+16 + i * (step_w_m + 5)
    sy = my + 70
    rect(sx+step_w_m/2-12, sy, 24, 24, fill=BLUE, stroke=BLUE, rval=12)
    txt(sx+step_w_m/2-4, sy+4, num, fs=12, color=WHITE, bold=True, w=10, align="center")
    txt(sx+1, sy+30, lbl, fs=10, color=DARK, bold=True, w=step_w_m-2, align="center")
    txt(sx+1, sy+44, desc.split('\n')[0], fs=8, color=GRAY, w=step_w_m-2, align="center")

my += 160 + 12

# Mobile Reviews
mrev = rect(mx, my, mw, 180, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "ОТЗЫВЫ")
section_title(mx+16, my+28, "Кейсы")
# Single review
rect(mx+14, my+56, mw-28, 56, fill=BG, stroke=BG, rval=8)
rect(mx+22, my+62, 28, 28, fill=TEAL, stroke=TEAL, rval=14)
txt(mx+27, my+66, "👤", fs=14, color=WHITE, w=16)
txt(mx+56, my+64, "Алексей К.", fs=11, color=DARK, bold=True, w=120)
txt(mx+56, my+80, "Продакшн-студия «Кадр»", fs=9, color=GRAY, w=140)
txt(mx+mw-65, my+64, "★★★★★", fs=9, color=YELLOW, w=50)
txt(mx+22, my+92, "«Go2 отработал 6 часов без подзарядки. Все в восторге!»", fs=10, color=DARK, w=mw-50)

# Mini stats
for j, (label, val) in enumerate([("50+", "клиентов"), ("120+", "мероприятий"), ("4.9", "рейтинг")]):
    sx = mx+14 + j * ((mw-40)/3 + 6)
    sy = my + 124
    rect(sx, sy, (mw-40)/3, 40, fill=WHITE, stroke=L_GRAY, rval=6)
    txt(sx+((mw-40)/3)/2-12, sy+4, label, fs=14, color=BLUE, bold=True, w=30, align="center")
    txt(sx+((mw-40)/3)/2-20, sy+24, val, fs=8, color=GRAY, w=40, align="center")

my += 180 + 12

# Mobile FAQ
mfaq = rect(mx, my, mw, 160, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "FAQ")
section_title(mx+16, my+28, "Частые вопросы")
for i, q in enumerate(faqs[:3]):
    fy = my + 56 + i * 34
    rect(mx+14, fy, mw-28, 28, fill=BG, stroke=BG, rval=6)
    txt(mx+24, fy+6, q, fs=11, color=DARK, w=mw-56)

my += 160 + 12

# Mobile Calculator
mcalc = rect(mx, my, mw, 140, fill=WHITE, stroke=L_GRAY, sw=1, rval=12)
section_label(mx+16, my+12, "КАЛЬКУЛЯТОР")
section_title(mx+16, my+28, "Рассчитайте")
rect(mx+16, my+60, mw-32, 30, fill=BG, stroke=L_GRAY, rval=6)
txt(mx+24, my+67, "📅 Выберите срок аренды", fs=10, color=GRAY, w=200)
result_m = rect(mx+16, my+98, mw-32, 28, fill=BLUE, stroke=BLUE, rval=8)
txt(mx+20, my+104, "Итого: 2 500 ₽", fs=12, color=WHITE, bold=True, w=120)

my += 140 + 12

# Mobile Contacts
mcont = rect(mx, my, mw, 140, fill=BLUE, stroke=BLUE, rval=12)
txt(mx+20, my+20, "📞 Готовы попробовать?", fs=16, color=WHITE, bold=True, w=mw-40)
txt(mx+20, my+50, "+7 (999) 123-45-67", fs=14, color=WHITE, bold=True, w=mw-40)
txt(mx+20, my+72, "hello@gorobot.ru", fs=12, color="rgba(255,255,255,0.8)", w=mw-40)
m_cta2 = rect(mx+20, my+100, mw-40, 30, fill=WHITE, stroke=WHITE, rval=15)
txt(mx+20, my+106, "Забронировать сейчас", fs=11, color=BLUE, bold=True, w=mw-40, align="center")

my += 140 + 20

# =====================================================================
# LEGEND / LABEL
# =====================================================================
txt(20, dy6+110, "▎DESKTOP 1200px — 4-колоночная асимметричная bento сетка", fs=11, color=GRAY)
txt(20, dy6+128, "▎HERO: 2×2 | Спецификации: 2×1 | Преимущества: 1+2+1 | Применения: 4×1 | Тарифы: 2×2 | Как работает: 2×1", fs=9, color=L_GRAY)
txt(20, dy6+142, "▎Калькулятор: 2×1 | FAQ: 1×1 | Отзывы: 2×1 | Контакты: 1×1 | Footer: 4×1", fs=9, color=L_GRAY)

# Color swatch legend
txt(20, dy6+160, "🎨 Цвета:", fs=10, color=GRAY)
swatches = [("Синий #3182CE", BLUE), ("Бирюза #4FD1C5", TEAL), ("Фон #F5F7FA", BG), ("Белый #FFFFFF", WHITE), ("Тёмный #1A202C", DARK)]
for i, (lbl, clr) in enumerate(swatches):
    rect(20+i*200, dy6+178, 18, 12, fill=clr, stroke="transparent")
    txt(40+i*200, dy6+176, lbl, fs=9, color=GRAY, w=180)

# =====================================================================
# UNITREE GO2 IMAGE REFERENCE URLs
# =====================================================================
txt(20, dy6+198, "📸 Ссылки на фото Unitree Go2:", fs=10, color=GRAY)
img_urls = [
    "unitree.com/go2 — официальный сайт",
    "https://www.unitree.com/images/ea2d2b637df84e3bacd508cd1f2711e5_2744x1596.jpg",
]
for i, url in enumerate(img_urls):
    txt(20, dy6+216+i*14, f"  • {url}", fs=8, color=GRAY, w=800)

# =====================================================================
# SAVE
# =====================================================================
canvas_h = dy6 + 260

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
        "currentItemRoughness": 0,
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
        "zoom": {"value": 0.8},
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
        "name": "Unitree Go2 — Bento Grid v2 (Desktop 1200px + Mobile 375px)",
    },
    "canvas": {
        "width": 1700,
        "height": canvas_h
    }
}

with open("/opt/data/designs/robot-dog-bento-excalidraw-v2.json", "w", encoding="utf-8") as f:
    json.dump(excalidraw_data, f, ensure_ascii=False, indent=2)

print(f"✅ v2 Excalidraw JSON created!")
print(f"   Elements: {len(elements)}")
print(f"   Canvas: 1700 × {canvas_h}")
print(f"   Desktop: 1200px (4 cols × 8 rows)")
print(f"   Mobile: 375px (single column)")
