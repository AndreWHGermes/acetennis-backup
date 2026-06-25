#!/usr/bin/env python3
"""Generate v4 Excalidraw: ULTRA-BRIGHT creative bento grid for Unitree Go2 rental site.
   4-column asymmetric layout, bold gradients, large emoji, creative shapes."""
import json, uuid

# ── Color Palette ──
BG      = "#F5F7FA"
WHITE   = "#FFFFFF"
BLUE    = "#3182CE"
TEAL    = "#4FD1C5"
DARK    = "#1A202C"
GRAY    = "#718096"
L_GRAY  = "#E2E8F0"
GREEN   = "#48BB78"
ORANGE  = "#F6AD55"
PINK    = "#FC8181"
PURPLE  = "#9F7AEA"
YELLOW  = "#ECC94B"
SHADOW  = "rgba(0,0,0,0.05)"
SHADOW2 = "rgba(0,0,0,0.10)"

# Gradient colors (used as backgrounds — Excalidraw doesn't do true gradients,
# so we simulate with layered semi-transparent overlaps or color names)
GOLD    = "#D69E2E"
ROSE    = "#FBB6CE"
LIME    = "#B2F5EA"
CORAL   = "#FEB2B2"
LAVENDER= "#D6BCFA"
PEACH   = "#FED7D7"
MINT    = "#C6F6D5"
SKY     = "#BEE3F8"

elements = []
cid = [0]
def eid():
    cid[0] += 1
    return f"elem-{cid[0]:04d}"

def rect(x, y, w, h, fill=WHITE, stroke=SHADOW, sw=1, rgh=0, op=100, rval=None):
    el = {
        "id": eid(), "type": "rectangle",
        "x": round(x,1), "y": round(y,1), "width": round(w,1), "height": round(h,1),
        "angle": 0, "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": rgh, "opacity": op, "groupIds": [], "frameId": None,
        "roundness": {"type": 3} if rval is None else {"type": 3, "value": rval},
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False
    }
    elements.append(el)
    return el

def diamond(x, y, w, h, fill=WHITE, stroke=SHADOW, sw=1, op=100):
    """Create a diamond/rotated-square shape by drawing a polygon-like element.
       Excalidraw doesn't do true polygons, so we approximate with a rotated rect."""
    el = {
        "id": eid(), "type": "rectangle",
        "x": round(x,1), "y": round(y,1), "width": round(w,1), "height": round(h,1),
        "angle": 0.7854,  # 45 degrees
        "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": 0, "opacity": op, "groupIds": [], "frameId": None,
        "roundness": {"type": 3, "value": 4},
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False
    }
    elements.append(el)
    return el

def ellipse(x, y, w, h, fill=WHITE, stroke=SHADOW, sw=1, op=100):
    el = {
        "id": eid(), "type": "ellipse",
        "x": round(x,1), "y": round(y,1), "width": round(w,1), "height": round(h,1),
        "angle": 0, "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": 0, "opacity": op, "groupIds": [], "frameId": None,
        "roundness": None,
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False
    }
    elements.append(el)
    return el

def arrow_line(x1, y1, x2, y2, color=GRAY, sw=2, stroke_style="solid"):
    el = {
        "id": eid(), "type": "arrow",
        "x": round(x1,1), "y": round(y1,1),
        "width": round(x2-x1,1), "height": round(y2-y1,1),
        "angle": 0,
        "strokeColor": color, "backgroundColor": "transparent",
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": stroke_style,
        "roughness": 0, "opacity": 70, "groupIds": [], "frameId": None,
        "roundness": None,
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False,
        "points": [[0,0],[round(x2-x1,1),round(y2-y1,1)]],
        "lastCommittedPoint": None,
        "startBinding": None, "endBinding": None,
        "startArrowhead": None, "endArrowhead": "arrow"
    }
    elements.append(el)
    return el

def txt(x, y, content, fs=16, color=DARK, ff=1, align="left", w=None, h=None, bold=False):
    _w = w or len(content) * fs * 0.55
    _h = h or fs * 1.4
    el = {
        "id": eid(), "type": "text",
        "x": round(x,1), "y": round(y,1), "width": round(_w,1), "height": round(_h,1),
        "angle": 0, "strokeColor": color, "backgroundColor": "transparent",
        "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid",
        "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
        "roundness": None,
        "seed": int(uuid.uuid4().int % 2**31), "version": 1, "isDeleted": False,
        "boundElements": [], "updated": 1, "link": None, "locked": False,
        "text": str(content), "fontSize": fs, "fontFamily": ff,
        "textAlign": align, "verticalAlign": "top", "baseline": fs + 2,
        "containerId": None, "originalText": str(content), "autoResize": True, "lineHeight": 1.25
    }
    elements.append(el)
    return el

# ── Layout Constants (4-column asymmetric bento) ──
COL_W  = 270
GAP    = 16
GAP_B  = 20  # big gap between row groups

# Column start positions (4 cols, asymmetric offsets)
C = [20, 306, 592, 878]  # C[0]..C[3]
W = COL_W  # 270
WW = COL_W * 2 + GAP  # 2-col wide: 556
WWW = COL_W * 3 + GAP * 2  # 3-col wide: 842
FULL = COL_W * 4 + GAP * 3  # full width: 1128

DW = 1200  # desktop canvas width

def bg():
    rect(0, 0, DW, 5800, fill=BG, stroke=BG, rgh=0)

bg()

# ── SECTION: NAV (full width, transparent float) ──
ny = 12
nav_bg = rect(C[0], ny, FULL, 52, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
# Logo
txt(C[0]+18, ny+15, "🤖 Go2Rent", fs=18, color=DARK, bold=True, w=160)
# Nav links
nav_items = ["Модели", "Преимущества", "Тарифы", "Калькулятор", "Отзывы", "FAQ"]
for i, item in enumerate(nav_items):
    nx = C[0] + 200 + i * 105
    txt(nx, ny+17, item, fs=12, color=GRAY, w=90, align="center")
# CTA in nav
nav_cta = rect(C[3]+W-160, ny+8, 148, 36, fill=BLUE, stroke=BLUE, rval=18)
txt(C[3]+W-156, ny+15, "🚀 Забронировать", fs=11, color=WHITE, bold=True, w=144, align="center")

# ════════════════════════════════════════════════════════════════════
# SECTION 1: HERO (full-width, gradient-effect, cols 1-4, tall)
# ════════════════════════════════════════════════════════════════════
hy = 84
hero_h = 440
# Main hero background with gradient simulation (multiple layered rects)
hero_main = rect(C[0], hy, FULL, hero_h, fill=BLUE, stroke=BLUE, rval=24)
# Gradient overlay layers
hero_overlay1 = rect(C[0], hy, FULL, hero_h, fill=TEAL, sw=0, op=30, rval=24)
hero_overlay2 = rect(C[0]+120, hy+60, 400, hero_h-120, fill=ORANGE, sw=0, op=15, rval=100)
# Robot illustration area (large circle placeholder)
robot_circle = ellipse(C[2]+80, hy+30, 280, 280, fill=WHITE, sw=0, op=20)
# Big robot emoji
txt(C[2]+140, hy+90, "🐕", fs=120, color=WHITE, bold=False, w=160, h=140)
txt(C[2]+155, hy+230, "Unitree Go2 Pro", fs=14, color="rgba(255,255,255,0.7)", w=140, align="center")
# Badge on robot
badge_ribbon = rect(C[3]-30, hy+30, 100, 28, fill=ORANGE, stroke=ORANGE, rval=14)
txt(C[3]-28, hy+34, "⭐ NEW 2025", fs=10, color=WHITE, bold=True, w=96, align="center")

# Hero title area
txt(C[0]+30, hy+40, "🔥 АРЕНДА РОБОТА-СОБАКИ", fs=14, color="rgba(255,255,255,0.8)", bold=True, w=400)
txt(C[0]+30, hy+72, "Unitree Go2", fs=44, color=WHITE, bold=True, w=500)
txt(C[0]+30, hy+130, "Самая быстрая в мире — до 5 м/с 🚀", fs=20, color="rgba(255,255,255,0.9)", bold=False, w=500)
txt(C[0]+30, hy+165, "4G/WiFi • ИИ-управление • 8 кг грузоподъёмность", fs=14, color="rgba(255,255,255,0.7)", w=500)

# CTA Buttons
cta1 = rect(C[0]+30, hy+210, 200, 50, fill=WHITE, stroke=WHITE, rval=25)
txt(C[0]+40, hy+225, "🎯 Забронировать", fs=15, color=BLUE, bold=True, w=180)
cta2 = rect(C[0]+250, hy+210, 180, 50, fill="rgba(255,255,255,0.2)", stroke="rgba(255,255,255,0.4)", sw=2, rval=25)
txt(C[0]+255, hy+225, "📞 Консультация", fs=15, color=WHITE, bold=True, w=170)

# Hero stats badges
stats_data = [
    ("⚡", "5 м/с", "Макс. скорость"),
    ("🔋", "2-3 ч", "Автономность"),
    ("🏋️", "8 кг", "Грузоподъёмность"),
    ("📡", "4G/WiFi", "Управление"),
]
for i, (em, val, lbl) in enumerate(stats_data):
    sx = C[0] + 30 + i * 125
    sy = hy + 280
    stat_bg = rect(sx, sy, 115, 60, fill="rgba(255,255,255,0.12)", sw=0, rval=12)
    ellipse(sx+12, sy+12, 36, 36, fill="rgba(255,255,255,0.2)", sw=0)
    txt(sx+20, sy+18, em, fs=16, color=WHITE, w=24)
    txt(sx+54, sy+14, val, fs=14, color=WHITE, bold=True, w=50)
    txt(sx+54, sy+34, lbl, fs=9, color="rgba(255,255,255,0.7)", w=50)

# Trust bar below hero stats
trust_str = "🏆 50+ мероприятий  •  ⭐ 4.9 рейтинг  •  ✅ Свадьбы, съёмки, ивенты"
txt(C[0]+30, hy+360, trust_str, fs=12, color="rgba(255,255,255,0.8)", bold=True, w=700)

# Motion/animation lines around hero
arrow_line(C[0]+FULL-40, hy+120, C[0]+FULL-10, hy+120, color=WHITE, sw=2)
arrow_line(C[0]+FULL-40, hy+160, C[0]+FULL-10, hy+160, color=WHITE, sw=2)
arrow_line(C[0]+FULL-40, hy+200, C[0]+FULL-10, hy+200, color=WHITE, sw=2)
# Wave motion indicator
txt(C[0]+FULL-80, hy+80, "〰️", fs=24, color=WHITE, w=40)
txt(C[0]+FULL-80, hy+240, "⬆️ движение", fs=9, color="rgba(255,255,255,0.6)", w=60, align="center")

# ════════════════════════════════════════════════════════════════════
# SECTION 2: ЦИФРЫ (Numbers/Stats) — 4 blocks across
# ════════════════════════════════════════════════════════════════════
s2y = hy + hero_h + GAP_B  # 544
numbers_data = [
    ("🏆", "50+", "Проведённых\nмероприятий", BLUE, TEAL),
    ("⭐", "4.9", "Рейтинг на\nAvito / Яндекс", GREEN, ORANGE),
    ("🏙️", "15", "Городов\nдоставки", PURPLE, PINK),
    ("😊", "1000+", "Довольных\nклиентов", ORANGE, YELLOW),
]
for i, (em, val, lbl, clr1, clr2) in enumerate(numbers_data):
    nx = C[0] + i * (W + GAP)
    # Card with creative clipped corner shape (use diamond overlay)
    n_card = rect(nx, s2y, W, 130, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
    # Color accent bar at top (gradient effect - two bars)
    rect(nx, s2y, W, 5, fill=clr1, stroke=clr1, rval=0)
    rect(nx+W//2, s2y, W//2, 5, fill=clr2, stroke=clr2, rval=0)
    # Emoji circle
    ellipse(nx+14, s2y+18, 44, 44, fill=clr1, sw=0, op=20)
    txt(nx+24, s2y+26, em, fs=22, color=DARK, w=28)
    # Big number
    txt(nx+70, s2y+18, val, fs=32, color=DARK, bold=True, w=100)
    # Label
    txt(nx+14, s2y+78, lbl, fs=12, color=GRAY, w=W-28)

# ════════════════════════════════════════════════════════════════════
# SECTION 3: ВИДЕО (Video section - 3×1 wide)
# ════════════════════════════════════════════════════════════════════
s3y = s2y + 130 + GAP  # 690
video_card = rect(C[0], s3y, WW+W+GAP, 260, fill=DARK, stroke=DARK, rval=20)
# Video placeholder
video_rect = rect(C[0]+20, s3y+20, 360, 220, fill=TEAL, stroke=TEAL, rval=12, op=30)
# Play button
play_btn = ellipse(C[0]+180, s3y+100, 60, 60, fill=WHITE, sw=0, op=90)
txt(C[0]+200, s3y+120, "▶", fs=24, color=DARK, w=24, h=24)
txt(C[0]+20, s3y+20, "🎬", fs=40, color="rgba(255,255,255,0.3)", w=50)
# Video info
txt(C[0]+400, s3y+30, "Видеообзор Unitree Go2 Pro", fs=20, color=WHITE, bold=True, w=400)
txt(C[0]+400, s3y+65, "Смотрите, как робот-собака танцует, бегает и выполняет команды.", fs=14, color="rgba(255,255,255,0.7)", w=380)
# Duration badge
rect(C[0]+400, s3y+95, 80, 24, fill="rgba(255,255,255,0.15)", sw=0, rval=12)
txt(C[0]+408, s3y+98, "⏱ 2:34", fs=11, color="rgba(255,255,255,0.8)", w=64, align="center")
# Social proof mini
txt(C[0]+400, s3y+140, "👍 1 245 просмотров  •  📱 89 репостов", fs=11, color="rgba(255,255,255,0.5)", w=300)
# Motion arrows around video
arrow_line(C[0]+390, s3y+60, C[0]+400, s3y+60, color="rgba(255,255,255,0.4)", sw=1)
txt(C[0]+400, s3y+180, "⬅️ Свайп для галереи", fs=10, color="rgba(255,255,255,0.4)", w=150)

# Side stat cards (1×1 + 1×1) right of video
stat_right1 = rect(C[0]+WW+W+GAP+GAP, s3y, W, 124, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
rect(C[0]+WW+W+GAP+GAP, s3y, W, 5, fill=GREEN, stroke=GREEN, rval=0)
txt(C[0]+WW+W+GAP+GAP+16, s3y+18, "📹", fs=28, color=DARK, w=40)
txt(C[0]+WW+W+GAP+GAP+16, s3y+52, "4K-съёмка", fs=16, color=DARK, bold=True, w=200)
txt(C[0]+WW+W+GAP+GAP+16, s3y+78, "Пилот GoPro на\nкорпусе робота", fs=12, color=GRAY, w=200)

stat_right2 = rect(C[0]+WW+W+GAP+GAP, s3y+140, W, 104, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
rect(C[0]+WW+W+GAP+GAP, s3y+140, W, 5, fill=PURPLE, stroke=PURPLE, rval=0)
txt(C[0]+WW+W+GAP+GAP+16, s3y+158, "🎵", fs=28, color=DARK, w=40)
txt(C[0]+WW+W+GAP+GAP+16, s3y+192, "Звуковое сопровождение", fs=13, color=DARK, bold=True, w=200)
txt(C[0]+WW+W+GAP+GAP+16, s3y+212, "Динамик, треки, голос", fs=10, color=GRAY, w=200)

# ════════════════════════════════════════════════════════════════════
# SECTION 4: ПРЕИМУЩЕСТВА (Benefits) — asymmetric 2×1 + 1×1 + 1×1
# ════════════════════════════════════════════════════════════════════
s4y = s3y + 260 + GAP_B  # 970

# Large benefit card (2 cols wide)
ben_large = rect(C[0], s4y, WW, 240, fill=WHITE, stroke=L_GRAY, sw=1, rval=20)
# Gradient accent
rect(C[0], s4y, WW, 6, fill=TEAL, stroke=TEAL, rval=0)
rect(C[0]+WW-100, s4y, 100, 6, fill=ORANGE, stroke=ORANGE, rval=0)

section_label = txt(C[0]+24, s4y+18, "✨ ПРЕИМУЩЕСТВА", fs=11, color=TEAL, bold=True, w=200)
section_title = txt(C[0]+24, s4y+36, "Почему выбирают нас", fs=22, color=DARK, bold=True, w=400)

# Feature list with emoji bullets
feats = [
    ("🚀", "Скорость 5 м/с", "Самая быстрая робот-собака в мире"),
    ("🤖", "Управление с ИИ", "Автономное следование, жесты, голос"),
    ("🔒", "Полная страховка", "Каждая аренда застрахована"),
    ("📦", "Доставка за 24ч", "В любой город РФ, бесплатно"),
]
for i, (em, title, desc) in enumerate(feats):
    fx = C[0] + 24 + (i % 2) * 270
    fy = s4y + 72 + (i // 2) * 72
    ellipse(fx, fy, 40, 40, fill=BLUE if i % 2 == 0 else TEAL, sw=0, op=15)
    txt(fx+8, fy+8, em, fs=18, color=DARK, w=28)
    txt(fx+48, fy+6, title, fs=14, color=DARK, bold=True, w=200)
    txt(fx+48, fy+28, desc, fs=11, color=GRAY, w=200)

# Guarantee badge (creative diamond shape)
diamond(C[0]+WW-80, s4y+70, 60, 60, fill=YELLOW, stroke=YELLOW, sw=0, op=30)
txt(C[0]+WW-72, s4y+82, "✅", fs=20, color=DARK, w=28)
txt(C[0]+WW-82, s4y+100, "Гарантия\nкачества", fs=9, color=DARK, bold=True, w=70, align="center")

# Right side: 2 benefit cards stacked
ben_right1 = rect(C[0]+WW+GAP, s4y, W, 114, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
rect(C[0]+WW+GAP, s4y, W, 5, fill=GREEN, stroke=GREEN, rval=0)
ellipse(C[0]+WW+GAP+16, s4y+22, 46, 46, fill=GREEN, sw=0, op=15)
txt(C[0]+WW+GAP+26, s4y+30, "🛡️", fs=22, color=DARK, w=28)
txt(C[0]+WW+GAP+74, s4y+24, "Страховка", fs=16, color=DARK, bold=True, w=140)
txt(C[0]+WW+GAP+74, s4y+48, "Полное покрытие\nна всё время аренды", fs=11, color=GRAY, w=140)
txt(C[0]+WW+GAP+74, s4y+80, "✅ Включено", fs=11, color=GREEN, bold=True, w=80)

ben_right2 = rect(C[0]+WW+GAP, s4y+130, W, 110, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
rect(C[0]+WW+GAP, s4y+130, W, 5, fill=PURPLE, stroke=PURPLE, rval=0)
ellipse(C[0]+WW+GAP+16, s4y+148, 46, 46, fill=PURPLE, sw=0, op=15)
txt(C[0]+WW+GAP+26, s4y+156, "💰", fs=22, color=DARK, w=28)
txt(C[0]+WW+GAP+74, s4y+150, "Лучшая цена", fs=16, color=DARK, bold=True, w=140)
txt(C[0]+WW+GAP+74, s4y+174, "от 2 500 ₽/час\nбез скрытых платежей", fs=11, color=GRAY, w=140)
txt(C[0]+WW+GAP+74, s4y+206, "🔥 Акция", fs=11, color=ORANGE, bold=True, w=80)

# ════════════════════════════════════════════════════════════════════
# SECTION 5: МОДЕЛИ (Models) — 4 cards across
# ════════════════════════════════════════════════════════════════════
s5y = s4y + 240 + GAP_B  # 1230

models_section = rect(C[0], s5y-32, FULL, 34, fill="transparent", stroke="transparent", sw=0)
section_label = txt(C[0], s5y-30, "🤖 МОДЕЛИ РОБОТОВ", fs=11, color=BLUE, bold=True, w=200)
section_title = txt(C[0], s5y-12, "Выберите своего робота", fs=22, color=DARK, bold=True, w=400)

models_data = [
    ("🐕", "Go2 Pro", "Флагман", "5 м/с • 8 кг\nИИ • 4G • Камера", "🔥 Хит", BLUE, "от 2 500 ₽/ч"),
    ("🐩", "Go2 Edu", "Образование", "3 м/с • 5 кг\nSTEM • Python API", "🎓 Для школ", GREEN, "от 1 800 ₽/ч"),
    ("🦾", "Go2 Air", "Скорость", "7 м/с • 6 кг\nГоночный режим", "⚡ Быстрее", ORANGE, "от 3 500 ₽/ч"),
    ("🎁", "VIP Робот", "Свадьбы/Шоу", "Кастомный дизайн\nЗвук • Свет • Дым", "💍 Премиум", PINK, "от 8 000 ₽/ч"),
]
for i, (em, name, subtitle, specs, badge, clr, price) in enumerate(models_data):
    mx = C[0] + i * (W + GAP)
    m_card = rect(mx, s5y+4, W, 260, fill=WHITE, stroke=L_GRAY, sw=1, rval=20)
    # Top color band with gradient effect
    rect(mx, s5y+4, W, 60, fill=clr, stroke=clr, rval=20)
    # Overlapping robot image area
    ellipse(mx+W//2-30, s5y+34, 60, 60, fill=WHITE, sw=0, op=30)
    txt(mx+W//2-20, s5y+44, em, fs=28, color=WHITE, w=40, h=40)
    # Badge
    badge_el = rect(mx+W-70, s5y+14, 60, 20, fill=YELLOW, stroke=YELLOW, rval=10)
    txt(mx+W-68, s5y+16, badge, fs=8, color=DARK, bold=True, w=56, align="center")
    # Name
    txt(mx+16, s5y+74, name, fs=18, color=DARK, bold=True, w=W-32)
    txt(mx+16, s5y+96, subtitle, fs=11, color=clr, bold=True, w=W-32)
    # Specs
    txt(mx+16, s5y+120, specs, fs=11, color=GRAY, w=W-32)
    # Divider
    rect(mx+16, s5y+170, W-32, 1, fill=L_GRAY, stroke=L_GRAY, sw=0)
    # Price
    txt(mx+16, s5y+182, price, fs=15, color=DARK, bold=True, w=W-32)
    # Small CTA
    mini_cta = rect(mx+16, s5y+218, W-32, 32, fill=clr, stroke=clr, rval=16)
    txt(mx+16, s5y+225, "Выбрать →", fs=11, color=WHITE, bold=True, w=W-32, align="center")

# ════════════════════════════════════════════════════════════════════
# SECTION 6: ВИРУС (Viral / Social Media section) — 2×1 + 2×1
# ════════════════════════════════════════════════════════════════════
s6y = s5y + 264 + GAP_B  # 1514

viral_card = rect(C[0], s6y, WW, 200, fill=DARK, stroke=DARK, rval=20)
# Viral pattern overlay
rect(C[0]+20, s6y+20, 60, 60, fill=PINK, sw=0, op=20, rval=12)
rect(C[0]+90, s6y+60, 50, 50, fill=ORANGE, sw=0, op=15, rval=10)
rect(C[0]+40, s6y+90, 40, 40, fill=TEAL, sw=0, op=15, rval=8)
# Large text
txt(C[0]+170, s6y+30, "📱 ВИРУСНЫЙ КОНТЕНТ", fs=12, color="rgba(255,255,255,0.6)", bold=True, w=200)
txt(C[0]+170, s6y+52, "Ваше мероприятие\nстанет хитом TikTok!", fs=24, color=WHITE, bold=True, w=350)
txt(C[0]+170, s6y+110, "Робот-собака идеально подходит для:\nReels, TikTok, YouTube Shorts и фотосессий", fs=13, color="rgba(255,255,255,0.7)", w=350)
# Hashtags
hashtags = "#роботсобака #unitree #go2 #технологии #мероприятие #свадьба"
txt(C[0]+170, s6y+155, hashtags, fs=11, color=ORANGE, bold=True, w=400)
# Social icons
for i, em in enumerate(["📸", "🎥", "📱", "💻"]):
    ellipse(C[0]+24+i*52, s6y+150, 42, 42, fill="rgba(255,255,255,0.1)", sw=0)
    txt(C[0]+34+i*52, s6y+158, em, fs=18, color=WHITE, w=28)

# Right side: extra services 2×1
s6_right = rect(C[0]+WW+GAP, s6y, W, 200, fill=WHITE, stroke=L_GRAY, sw=1, rval=20)
rect(C[0]+WW+GAP, s6y, W, 5, fill=ORANGE, stroke=ORANGE, rval=0)
txt(C[0]+WW+GAP+16, s6y+18, "📸 Фото и видео", fs=15, color=DARK, bold=True, w=200)
txt(C[0]+WW+GAP+16, s6y+46, "Пакетные предложения\nс профессиональной\nсъёмкой вашего робота", fs=12, color=GRAY, w=W-32)
txt(C[0]+WW+GAP+16, s6y+110, "✅ Монтаж Reels", fs=11, color=DARK, w=200)
txt(C[0]+WW+GAP+16, s6y+132, "✅ Фото 4K", fs=11, color=DARK, w=200)
txt(C[0]+WW+GAP+16, s6y+154, "✅ Готовый контент", fs=11, color=DARK, w=200)

# ════════════════════════════════════════════════════════════════════
# SECTION 7: ПРИМЕНЕНИЕ (Use Cases) — 4 cards across
# ════════════════════════════════════════════════════════════════════
s7y = s6y + 200 + GAP_B  # 1734

section_label = txt(C[0], s7y-30, "🎯 ПРИМЕНЕНИЕ", fs=11, color=TEAL, bold=True, w=200)
section_title = txt(C[0], s7y-12, "Где использовать робота", fs=22, color=DARK, bold=True, w=400)

usecases_data = [
    ("🎪", "Ивенты и\nмероприятия", "Привлечение гостей,\nфото-зона, танцы\nробота под музыку", BLUE),
    ("🎬", "Кино и\nсъёмки", "Динамичные кадры,\nэкшн-сцены, реклама\nс GoPro на корпусе", TEAL),
    ("💍", "Свадьбы и\nсюрпризы", "Кольцо, цветы, гости\nв восторге — робот-\nофициант и звезда шоу", PINK),
    ("🎓", "Образование\nи наука", "Изучение робото-\nтехники, STEM,\nPython-программирование", PURPLE),
]
for i, (em, title, desc, clr) in enumerate(usecases_data):
    ux = C[0] + i * (W + GAP)
    # Card with creative angle (use diagonal accent)
    u_card = rect(ux, s7y+4, W, 210, fill=WHITE, stroke=L_GRAY, sw=1, rval=20)
    # Diagonal colored corner cut
    rect(ux, s7y+4, W, 5, fill=clr, stroke=clr, rval=0)
    # Emoji in large circle
    ellipse(ux+W//2-28, s7y+20, 56, 56, fill=clr, sw=0, op=15)
    txt(ux+W//2-18, s7y+30, em, fs=26, color=clr, w=36, h=36)
    # Title
    txt(ux+16, s7y+88, title, fs=16, color=DARK, bold=True, w=W-32)
    # Description
    txt(ux+16, s7y+125, desc, fs=11, color=GRAY, w=W-32)
    # Mini CTA
    rect(ux+16, s7y+180, W-32, 22, fill=clr, stroke=clr, rval=11, op=20)
    txt(ux+16, s7y+182, "Подробнее →", fs=10, color=clr, bold=True, w=W-32, align="center")

# ════════════════════════════════════════════════════════════════════
# SECTION 8: VIP CALLOUT 💍 — bright pink-gold, 2×1
# ════════════════════════════════════════════════════════════════════
s8y = s7y + 214 + GAP_B  # 1968

vip_card = rect(C[0], s8y, WW, 180, fill=PINK, stroke=PINK, rval=24)
# Gold overlay for gradient effect
rect(C[0], s8y, WW, 180, fill=GOLD, sw=0, op=15, rval=24)
# Diamond sparkle elements
diamond(C[0]+40, s8y+25, 30, 30, fill=WHITE, stroke=WHITE, sw=0, op=40)
diamond(C[0]+60, s8y+50, 20, 20, fill=YELLOW, stroke=YELLOW, sw=0, op=50)
diamond(C[0]+50, s8y+75, 25, 25, fill=WHITE, stroke=WHITE, sw=0, op=35)
# Content
txt(C[0]+100, s8y+20, "💍 VIP-ПРЕДЛОЖЕНИЕ", fs=14, color=WHITE, bold=True, w=200)
txt(C[0]+100, s8y+46, "Свадьба, сюрприз или\nэксклюзивное мероприятие?", fs=24, color=WHITE, bold=True, w=400)
txt(C[0]+100, s8y+96, "Кастомный дизайн • Свет • Музыка • Дым-машина\nПерсонализированная программа и ведущий робот!", fs=13, color="rgba(255,255,255,0.85)", w=450)
# VIP CTA
vip_cta = rect(C[0]+100, s8y+132, 220, 38, fill=WHITE, stroke=WHITE, rval=19)
txt(C[0]+108, s8y+140, "✨ Заказать VIP", fs=14, color=PINK, bold=True, w=200)
# Crown emoji
txt(C[0]+WW-80, s8y+30, "👑", fs=48, color=WHITE, w=60)
txt(C[0]+WW-80, s8y+90, "⭐", fs=32, color=GOLD, w=40)
txt(C[0]+WW-70, s8y+125, "💎", fs=28, color=WHITE, w=40)

# Right side: trust badges 1×1
trust_card = rect(C[0]+WW+GAP, s8y, W, 180, fill=WHITE, stroke=L_GRAY, sw=1, rval=20)
rect(C[0]+WW+GAP, s8y, W, 5, fill=GOLD, stroke=GOLD, rval=0)
txt(C[0]+WW+GAP+16, s8y+18, "🏆 Нам доверяют", fs=15, color=DARK, bold=True, w=200)
trust_items = [
    ("✅", "Гос. учреждения"),
    ("✅", "Крупные бренды"),
    ("✅", "ТВ-каналы"),
    ("✅", "Event-агентства"),
    ("✅", "IT-компании"),
]
for i, (em, name) in enumerate(trust_items):
    tx = C[0]+WW+GAP+16
    ty = s8y + 48 + i * 24
    txt(tx, ty, f"{em} {name}", fs=12, color=DARK, w=200)

# ════════════════════════════════════════════════════════════════════
# SECTION 9: ТАРИФЫ (Pricing) — 2×2 with highlighted
# ════════════════════════════════════════════════════════════════════
s9y = s8y + 180 + GAP_B  # 2168

pricing_section = rect(C[0], s9y, FULL, 380, fill=WHITE, stroke=L_GRAY, sw=1, rval=24)
section_label = txt(C[0]+24, s9y+18, "💰 ТАРИФЫ", fs=11, color=BLUE, bold=True, w=200)
section_title = txt(C[0]+24, s9y+36, "Выберите свой план аренды", fs=22, color=DARK, bold=True, w=400)

# 4 plans in 2x2 grid inside the section
plans_data = [
    ("1 час", "2 500 ₽", "Быстрая демонстрация\nи тест-драйв", BLUE, False),
    ("½ дня", "8 000 ₽", "Мероприятие до 4 ч\nполный комплект", TEAL, True),
    ("Сутки", "14 000 ₽", "Полный день съёмок\n24 ч безлимит", GREEN, False),
    ("Неделя", "45 000 ₽", "7 дней макс. экономия\nVIP-поддержка 24/7", PURPLE, False),
]
plan_w = (FULL - 80) / 2  # ~524
plan_h = 130

for i, (name, price, desc, clr, popular) in enumerate(plans_data):
    px = C[0] + 24 + (i % 2) * (plan_w + 16)
    py = s9y + 68 + (i // 2) * (plan_h + 12)
    # Card
    pc = rect(px, py, plan_w, plan_h, fill=WHITE, stroke=clr if popular else L_GRAY, sw=2 if popular else 1, rval=16)
    # Popular badge
    if popular:
        badge_pop = rect(px+16, py-10, 120, 22, fill=TEAL, stroke=TEAL, rval=11)
        txt(px+20, py-9, "🔥 Популярный", fs=9, color=WHITE, bold=True, w=112, align="center")
        # Shadow effect
        rect(px, py+plan_h+4, plan_w, 4, fill=TEAL, stroke=TEAL, rval=0, op=30)
    # Price tag left
    rect(px, py, 120, plan_h, fill=clr, stroke=clr, rval=16)
    txt(px+10, py+10, name, fs=16, color=WHITE, bold=True, w=100, align="center")
    txt(px+6, py+36, price, fs=24, color=WHITE, bold=True, w=108, align="center")
    txt(px+10, py+68, "за период", fs=10, color="rgba(255,255,255,0.7)", w=100, align="center")
    # Description
    txt(px+135, py+14, desc, fs=13, color=GRAY, w=plan_w-150)
    # CTA
    cta_small = rect(px+135, py+plan_h-32, 120, 24, fill=clr, stroke=clr, rval=12)
    txt(px+135, py+plan_h-30, "Выбрать →", fs=11, color=WHITE, bold=True, w=120, align="center")

# ════════════════════════════════════════════════════════════════════
# SECTION 10: КАК РАБОТАЕТ (How It Works) — full width 4 steps
# ════════════════════════════════════════════════════════════════════
s10y = s9y + 380 + GAP_B  # 2568

steps_section = rect(C[0], s10y, FULL, 170, fill=WHITE, stroke=L_GRAY, sw=1, rval=24)
section_label = txt(C[0]+24, s10y+16, "📋 КАК РАБОТАЕТ", fs=11, color=TEAL, bold=True, w=200)
section_title = txt(C[0]+24, s10y+34, "Всего 4 шага", fs=22, color=DARK, bold=True, w=400)

steps_data = [
    ("1️⃣", "Выберите", "Тариф, дату и\nдоп. услуги онлайн"),
    ("2️⃣", "Оплатите", "100% безопасно\nкартой или наличными"),
    ("3️⃣", "Получите", "Курьер привезёт\nробота к вам"),
    ("4️⃣", "Верните", "Курьер заберёт\nв удобное время"),
]
step_w = (FULL - 80) / 4
for i, (em, lbl, desc) in enumerate(steps_data):
    sx = C[0] + 24 + i * (step_w + 12)
    sy = s10y + 72
    # Step circle
    ellipse(sx+step_w/2-24, sy, 48, 48, fill=BLUE, sw=0, op=12)
    txt(sx+step_w/2-14, sy+6, em, fs=20, color=DARK, w=32)
    # Label
    txt(sx+4, sy+58, lbl, fs=15, color=DARK, bold=True, w=step_w-8, align="center")
    # Description
    txt(sx+4, sy+80, desc, fs=11, color=GRAY, w=step_w-8, align="center")
    # Arrow between steps
    if i < 3:
        arrow_line(sx+step_w+2, sy+24, sx+step_w+10, sy+24, color=L_GRAY, sw=2)
        txt(sx+step_w+2, sy+14, "→", fs=16, color=L_GRAY, w=12)

# ════════════════════════════════════════════════════════════════════
# SECTION 11: КАЛЬКУЛЯТОР (Calculator) — 2×1 wide
# ════════════════════════════════════════════════════════════════════
s11y = s10y + 170 + GAP_B  # 2758

calc_card = rect(C[0], s11y, FULL, 200, fill=WHITE, stroke=L_GRAY, sw=1, rval=24)
# Gradient header bar
rect(C[0], s11y, FULL, 6, fill=TEAL, stroke=TEAL, rval=0)
rect(C[0]+FULL-200, s11y, 200, 6, fill=BLUE, stroke=BLUE, rval=0)

section_label = txt(C[0]+24, s11y+18, "🧮 КАЛЬКУЛЯТОР СТОИМОСТИ", fs=11, color=TEAL, bold=True, w=250)
section_title = txt(C[0]+24, s11y+36, "Рассчитайте аренду", fs=22, color=DARK, bold=True, w=400)

# Form fields
field_w = 200
txt(C[0]+24, s11y+70, "Срок аренды", fs=12, color=GRAY, bold=True, w=150)
f1 = rect(C[0]+24, s11y+88, field_w, 38, fill=BG, stroke=L_GRAY, sw=1, rval=10)
txt(C[0]+32, s11y+98, "📅 Выберите срок", fs=12, color=GRAY, w=150)
rect(C[0]+field_w-30, s11y+88, 24, 38, fill=L_GRAY, sw=0, rval=10)
txt(C[0]+field_w-24, s11y+100, "▼", fs=10, color=DARK, w=16)

txt(C[0]+250, s11y+70, "Модель робота", fs=12, color=GRAY, bold=True, w=150)
f2 = rect(C[0]+250, s11y+88, field_w, 38, fill=BG, stroke=L_GRAY, sw=1, rval=10)
txt(C[0]+258, s11y+98, "🤖 Go2 Pro", fs=12, color=DARK, bold=True, w=150)
rect(C[0]+250+field_w-30, s11y+88, 24, 38, fill=L_GRAY, sw=0, rval=10)
txt(C[0]+250+field_w-24, s11y+100, "▼", fs=10, color=DARK, w=16)

txt(C[0]+476, s11y+70, "Доп. услуги", fs=12, color=GRAY, bold=True, w=150)
f3 = rect(C[0]+476, s11y+88, field_w, 38, fill=BG, stroke=L_GRAY, sw=1, rval=10)
txt(C[0]+484, s11y+98, "➕ Нет доп. опций", fs=12, color=GRAY, w=150)
rect(C[0]+476+field_w-30, s11y+88, 24, 38, fill=L_GRAY, sw=0, rval=10)
txt(C[0]+476+field_w-24, s11y+100, "▼", fs=10, color=DARK, w=16)

# Calc button
calc_btn = rect(C[0]+702, s11y+84, 160, 44, fill=TEAL, stroke=TEAL, rval=22)
txt(C[0]+710, s11y+96, "🧮 Рассчитать", fs=14, color=WHITE, bold=True, w=144, align="center")

# Bottom total row
rect(C[0]+24, s11y+145, FULL-48, 38, fill=BG, stroke=BG, rval=12)
txt(C[0]+36, s11y+155, "💰 Итого:", fs=14, color=GRAY, bold=True, w=80)
txt(C[0]+120, s11y+152, "2 500 ₽/час", fs=18, color=DARK, bold=True, w=200)
rect(C[0]+320, s11y+150, 120, 28, fill=GREEN, stroke=GREEN, rval=14)
txt(C[0]+322, s11y+155, "✅ Экономия 15%", fs=10, color=WHITE, bold=True, w=116, align="center")
txt(C[0]+FULL-200, s11y+155, "💳 Онлайн оплата", fs=12, color=GRAY, w=150)

# ════════════════════════════════════════════════════════════════════
# SECTION 12: ДОП. УСЛУГИ (Extra Services) — 4 mini cards
# ════════════════════════════════════════════════════════════════════
s12y = s11y + 200 + GAP_B  # 2978

section_label = txt(C[0], s12y-30, "➕ ДОПОЛНИТЕЛЬНЫЕ УСЛУГИ", fs=11, color=ORANGE, bold=True, w=300)
section_title = txt(C[0], s12y-12, "Расширьте возможности аренды", fs=22, color=DARK, bold=True, w=500)

extra_data = [
    ("🎬", "Видеооператор", "Профессиональная\nсъёмка и монтаж", "от 3 000 ₽", BLUE),
    ("📸", "Фотограф", "Фотосессия с роботом\nв студии / на локации", "от 2 500 ₽", TEAL),
    ("🎵", "DJ / Музыка", "Звуковое сопровождение\nсаунд-дизайн", "от 1 500 ₽", PURPLE),
    ("✨", "Кастом. дизайн", "Свет, грим, декор\nпод ваш бренд/мероприятие", "от 5 000 ₽", ORANGE),
]
for i, (em, name, desc, price, clr) in enumerate(extra_data):
    ex = C[0] + i * (W + GAP)
    e_card = rect(ex, s12y+4, W, 170, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
    ellipse(ex+16, s12y+16, 44, 44, fill=clr, sw=0, op=15)
    txt(ex+26, s12y+24, em, fs=22, color=clr, w=28)
    txt(ex+72, s12y+18, name, fs=15, color=DARK, bold=True, w=170)
    txt(ex+16, s12y+68, desc, fs=11, color=GRAY, w=W-32)
    rect(ex+16, s12y+120, W-32, 1, fill=L_GRAY, stroke=L_GRAY, sw=0)
    txt(ex+16, s12y+130, price, fs=14, color=clr, bold=True, w=W-32)

# ════════════════════════════════════════════════════════════════════
# SECTION 13: ОТЗЫВЫ (Reviews) — 2×1 + 1×1 + 1×1
# ════════════════════════════════════════════════════════════════════
s13y = s12y + 174 + GAP_B  # 3172

review_section = rect(C[0], s13y-32, FULL, 34, fill="transparent", stroke="transparent", sw=0)
section_label = txt(C[0], s13y-30, "⭐ ОТЗЫВЫ КЛИЕНТОВ", fs=11, color=ORANGE, bold=True, w=250)
section_title = txt(C[0], s13y-12, "Что говорят о нас", fs=22, color=DARK, bold=True, w=400)

# Main review card (2 cols)
review_main = rect(C[0], s13y+4, WW, 200, fill=WHITE, stroke=L_GRAY, sw=1, rval=24)
# Avatar
ellipse(C[0]+32, s13y+24, 60, 60, fill=TEAL, sw=0, op=20)
txt(C[0]+44, s13y+36, "👨‍💼", fs=28, color=DARK, w=36)
# Name and rating
txt(C[0]+104, s13y+26, "Александр Петров", fs=16, color=DARK, bold=True, w=200)
txt(C[0]+104, s13y+48, "CEO, EventPro Agency", fs=12, color=GRAY, w=200)
# Stars
stars = "⭐" * 5
txt(C[0]+104, s13y+66, stars, fs=16, color=YELLOW, w=200)
# Quote
rect(C[0]+32, s13y+96, 36, 24, fill=BLUE, sw=0, op=10, rval=6)
txt(C[0]+36, s13y+98, "💬", fs=14, color=DARK, w=20)
txt(C[0]+76, s13y+96, '"Робот произвёл фурор на нашем мероприятии!', fs=13, color=DARK, w=450)
txt(C[0]+76, s13y+118, 'Гости были в восторге, а видео набрало 500К просмотров.', fs=13, color=DARK, w=450)
txt(C[0]+76, s13y+140, 'Обязательно закажем ещё!"', fs=13, color=DARK, w=450)
# Date
txt(C[0]+FULL-160, s13y+170, "📅 12 марта 2025", fs=11, color=GRAY, w=150)

# Review stats cards right side
rev_stat1 = rect(C[0]+WW+GAP, s13y+4, W, 94, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
rect(C[0]+WW+GAP, s13y+4, W, 5, fill=GREEN, stroke=GREEN, rval=0)
txt(C[0]+WW+GAP+16, s13y+18, "⭐ 4.9", fs=28, color=DARK, bold=True, w=100)
txt(C[0]+WW+GAP+16, s13y+52, "Средний рейтинг", fs=12, color=GRAY, w=150)
txt(C[0]+WW+GAP+16, s13y+70, "на основе 50+ отзывов", fs=10, color=GRAY, w=200)

rev_stat2 = rect(C[0]+WW+GAP, s13y+110, W, 94, fill=WHITE, stroke=L_GRAY, sw=1, rval=16)
rect(C[0]+WW+GAP, s13y+110, W, 5, fill=BLUE, stroke=BLUE, rval=0)
txt(C[0]+WW+GAP+16, s13y+124, "👍 98%", fs=28, color=DARK, bold=True, w=100)
txt(C[0]+WW+GAP+16, s13y+158, "Рекомендуют нас", fs=12, color=GRAY, w=150)
txt(C[0]+WW+GAP+16, s13y+176, "вернулись бы снова", fs=10, color=GRAY, w=200)

# Second review below main (1×1)
review2 = rect(C[0], s13y+216, WW, 120, fill=WHITE, stroke=L_GRAY, sw=1, rval=24)
ellipse(C[0]+32, s13y+232, 48, 48, fill=PINK, sw=0, op=20)
txt(C[0]+42, s13y+242, "👩‍💼", fs=22, color=DARK, w=28)
txt(C[0]+92, s13y+232, "Елена Смирнова", fs=15, color=DARK, bold=True, w=200)
txt(C[0]+92, s13y+254, "Организатор свадеб", fs=11, color=GRAY, w=200)
stars2 = "⭐" * 5
txt(C[0]+92, s13y+272, stars2, fs=14, color=YELLOW, w=200)
txt(C[0]+32, s13y+296, '"Робот-официант на свадьбе — это было нечто! Все гости снимали."', fs=12, color=GRAY, w=500)
arrow_line(C[0]+WW-60, s13y+240, C[0]+WW-30, s13y+240, color=L_GRAY, sw=2)
txt(C[0]+WW-60, s13y+250, "→ Все\nотзывы", fs=10, color=GRAY, w=40, align="center")

# ════════════════════════════════════════════════════════════════════
# SECTION 14: FAQ — 2×1 accordion style
# ════════════════════════════════════════════════════════════════════
s14y = review2["y"] + 120 + GAP_B  # ~3528

faq_section = rect(C[0], s14y-32, FULL, 34, fill="transparent", stroke="transparent")
section_label = txt(C[0], s14y-30, "❓ FAQ", fs=11, color=PURPLE, bold=True, w=100)
section_title = txt(C[0], s14y-12, "Часто задаваемые вопросы", fs=22, color=DARK, bold=True, w=500)

faq_data = [
    ("Сложно ли управлять роботом?", "Нет! Управление интуитивное — пульт или приложение. Мы проводим обучение за 15 минут."),
    ("Как происходит доставка?", "Курьер привозит робота за 24 часа в любой город РФ. Всё настроено и готово к работе."),
    ("Что включено в стоимость?", "Робот, зарядка, пульт, обучение, страховка. Дополнительно: оператор, съёмка, кастом."),
    ("Можно ли продлить аренду?", "Да, за 24 часа до окончания. Продление возможно без штрафов."),
    ("Какая страховка действует?", "Полное покрытие: ущерб, кража, поломка. Вы ничего не теряете."),
]
faq_card = rect(C[0], s14y+4, FULL, 240, fill=WHITE, stroke=L_GRAY, sw=1, rval=24)
rect(C[0], s14y+4, FULL, 6, fill=PURPLE, stroke=PURPLE, rval=0)
for i, (q, a) in enumerate(faq_data):
    qy = s14y + 18 + i * 46
    # Question row
    q_bg = rect(C[0]+16, qy, FULL-32, 38, fill=BG, stroke=BG, rval=10)
    txt(C[0]+28, qy+10, q, fs=13, color=DARK, bold=True, w=FULL-100)
    txt(C[0]+FULL-50, qy+10, "▼", fs=12, color=BLUE, w=16)
    # Answer (only show first one expanded)
    if i == 0:
        txt(C[0]+28, qy+36, a, fs=11, color=GRAY, w=FULL-120)

# ════════════════════════════════════════════════════════════════════
# SECTION 15: ФОРМА (Form / CTA) — full-width gradient
# ════════════════════════════════════════════════════════════════════
s15y = s14y + 244 + GAP_B  # 3792

form_card = rect(C[0], s15y, FULL, 280, fill=BLUE, stroke=BLUE, rval=28)
# Gradient overlay
rect(C[0], s15y, FULL, 280, fill=TEAL, sw=0, op=15, rval=28)
rect(C[0]+FULL-300, s15y, 300, 280, fill=PURPLE, sw=0, op=12, rval=28)

txt(C[0]+50, s15y+30, "📩 ГОТОВЫ ПОПРОБОВАТЬ?", fs=14, color="rgba(255,255,255,0.8)", bold=True, w=400)
txt(C[0]+50, s15y+56, "Забронируйте робота-собаку\nпрямо сейчас!", fs=32, color=WHITE, bold=True, w=500)
txt(C[0]+50, s15y+116, "Оставьте заявку и мы свяжемся с вами в течение 30 минут", fs=14, color="rgba(255,255,255,0.8)", w=500)

# Form fields
form_y = s15y + 150
form_inputs = [
    ("👤", "Ваше имя"),
    ("📞", "+7 (___) ___-__-__"),
    ("📅", "Дата мероприятия"),
]
for i, (icon, placeholder) in enumerate(form_inputs):
    fx = C[0] + 50 + i * 220
    rect(fx, form_y, 200, 44, fill="rgba(255,255,255,0.15)", stroke="rgba(255,255,255,0.3)", sw=1, rval=12)
    txt(fx+12, form_y+12, icon, fs=16, color="rgba(255,255,255,0.8)", w=24)
    txt(fx+40, form_y+14, placeholder, fs=12, color="rgba(255,255,255,0.55)", w=150)

# Submit button
submit_btn = rect(C[0]+700, form_y-2, 200, 48, fill=WHITE, stroke=WHITE, rval=24)
txt(C[0]+715, form_y+12, "🚀 Отправить", fs=16, color=BLUE, bold=True, w=170, align="center")

# Trust note
txt(C[0]+50, s15y+220, "🔒 Ваши данные в безопасности. Не передаём третьим лицам.", fs=11, color="rgba(255,255,255,0.6)", w=400)

# Decorative elements
ellipse(C[0]+FULL-120, s15y+20, 80, 80, fill=WHITE, sw=0, op=8)
txt(C[0]+FULL-108, s15y+35, "✨", fs=32, color=WHITE, w=50)
ellipse(C[0]+FULL-60, s15y+100, 40, 40, fill=WHITE, sw=0, op=8)
txt(C[0]+FULL-52, s15y+108, "🚀", fs=18, color=WHITE, w=24)

# ════════════════════════════════════════════════════════════════════
# SECTION 16: FOOTER — full width
# ════════════════════════════════════════════════════════════════════
s16y = s15y + 280 + GAP_B  # 4092

footer_card = rect(C[0], s16y, FULL, 200, fill=DARK, stroke=DARK, rval=24)

# Footer columns
txt(C[0]+30, s16y+24, "🤖 Go2Rent", fs=22, color=WHITE, bold=True, w=200)
txt(C[0]+30, s16y+54, "Аренда роботов-собак Unitree Go2.\nТехнологии будущего для ваших проектов.", fs=12, color="rgba(255,255,255,0.6)", w=250)

txt(C[0]+320, s16y+24, "Навигация", fs=14, color=WHITE, bold=True, w=150)
nav_footer = ["Модели", "Преимущества", "Тарифы", "Калькулятор", "Отзывы"]
for i, item in enumerate(nav_footer):
    txt(C[0]+320, s16y+50+i*22, item, fs=12, color="rgba(255,255,255,0.6)", w=150)

txt(C[0]+480, s16y+24, "Контакты", fs=14, color=WHITE, bold=True, w=150)
contacts = ["📞 +7 (800) 000-00-00", "📧 hello@go2rent.ru", "📍 Москва, ул. Техно 42", "⏰ Пн-Вс 9:00-22:00"]
for i, item in enumerate(contacts):
    txt(C[0]+480, s16y+50+i*22, item, fs=12, color="rgba(255,255,255,0.6)", w=250)

txt(C[0]+680, s16y+24, "Мы в соцсетях", fs=14, color=WHITE, bold=True, w=150)
socials = ["📸 Instagram", "🎵 TikTok", "▶️ YouTube", "💬 Telegram"]
for i, item in enumerate(socials):
    txt(C[0]+680, s16y+50+i*22, item, fs=12, color="rgba(255,255,255,0.6)", w=150)

# Bottom bar
rect(C[0]+30, s16y+160, FULL-60, 1, fill="rgba(255,255,255,0.1)", sw=0)
txt(C[0]+30, s16y+172, "© 2025 Go2Rent. Все права защищены. Политика конфиденциальности.", fs=11, color="rgba(255,255,255,0.4)", w=600)
txt(C[0]+FULL-200, s16y+172, "Сделано с ❤️ в России", fs=11, color="rgba(255,255,255,0.4)", w=180)

# =====================================================================
# ANNOTATION: Layout guide labels
# =====================================================================
guide_y = s16y + 220
txt(C[0], guide_y, "═══════════════════ BENTO GRID v4 ═══════════════════", fs=11, color=L_GRAY, w=600)
txt(C[0], guide_y+18, "🔥 ЯРКИЙ КРЕАТИВНЫЙ МАКЕТ | 4 колонки | Асимметрия | Градиенты | Motion", fs=11, color=L_GRAY, w=800)
txt(C[0], guide_y+36, f"📐 Сетка: {COL_W}px колонки, {GAP}px gap | Всего {len(elements)} элементов | {16} секций", fs=11, color=L_GRAY, w=800)

# =====================================================================
# BUILD & SAVE
# =====================================================================
output = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": elements
}

path = "/opt/data/designs/robot-dog-bento-v4.json"
with open(path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"✅ Saved {path}")
print(f"   Elements: {len(elements)}")
print(f"   Canvas: {DW}×~{max(el['y'] + el['height'] for el in elements if 'y' in el) + 50}")
