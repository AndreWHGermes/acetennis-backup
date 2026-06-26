#!/usr/bin/env python3
"""
image-overlay.py — Наложение текста и графики на изображения v1.0
=================================================================
Модуль для добавления русского текста, фигур, логотипов на изображения.
Три движка: Pillow (сложная графика), ffmpeg (быстрый), cairosvg (SVG-шаблоны).

Использование:
  python3 image-overlay.py --input photo.jpg --text "Привет мир" --position bottom
  python3 image-overlay.py --input photo.jpg --badge "СКИДКА 30%" --engine pillow
  python3 image-overlay.py --input photo.jpg --watermark "© Бизнес-Машина"
  python3 image-overlay.py --input photo.jpg --card --title "Заголовок" --desc "Описание"
  python3 image-overlay.py --input photo.jpg --banner --text "Бизнес-Машина" --subtext "AI-агенты"
"""

import argparse, json, os, subprocess, sys, uuid
from pathlib import Path
from datetime import datetime

IMAGES_DIR = "/opt/data/images"
os.makedirs(IMAGES_DIR, exist_ok=True)

FONTS = {
    "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "regular": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "liberation": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "liberation-bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
}

# === ДВИЖОК 1: ffmpeg drawtext (быстрый, текстовые оверлеи) ===

def engine_ffmpeg(input_path, text, position="bottom", font_size=32, 
                  color="white", bg_color="black@0.6", watermark=False, 
                  badge=False, output_path=None):
    """Быстрый текстовый оверлей через ffmpeg drawtext."""
    if not output_path:
        output_path = f"{IMAGES_DIR}/overlay_ff_{uuid.uuid4().hex[:8]}.jpg"
    
    # Определяем позицию
    pos_map = {
        "top": "x=(w-text_w)/2:y=50",
        "bottom": "x=(w-text_w)/2:y=h-text_h-50",
        "top-left": "x=50:y=50",
        "top-right": "x=w-text_w-50:y=50",
        "bottom-left": "x=50:y=h-text_h-50",
        "bottom-right": "x=w-text_w-50:y=h-text_h-50",
        "center": "x=(w-text_w)/2:y=(h-text_h)/2",
    }
    pos = pos_map.get(position, pos_map["bottom"])
    
    filter_parts = []
    
    if watermark:
        # Водяной знак — полупрозрачный, без поворота (rotation не работает с drawtext)
        filter_parts.append(
            f"drawtext=text='{text}':fontfile={FONTS['bold']}:fontsize={font_size}:"
            f"fontcolor=white@0.15:x=(w-text_w)/2:y=(h-text_h)/2"
        )
    elif badge:
        # Бейдж в правом верхнем углу
        filter_parts.append(
            f"drawbox=x=w-250:y=20:w=230:h=60:color=#EB4235@0.9:t=fill,"
            f"drawtext=text='{text}':fontfile={FONTS['bold']}:fontsize={font_size}:"
            f"fontcolor=white:x=w-text_w-130:y=35:box=0"
        )
    else:
        # Текст с подложкой
        filter_parts.append(
            f"drawtext=text='{text}':fontfile={FONTS['regular']}:fontsize={font_size}:"
            f"fontcolor={color}:{pos}:box=1:boxcolor={bg_color}:boxborderw=15"
        )
    
    cmd = ["ffmpeg", "-y", "-i", input_path, "-vf", ",".join(filter_parts),
           "-frames:v", "1", output_path]
    
    result = subprocess.run(cmd, capture_output=True, timeout=30)
    if result.returncode != 0 or not os.path.exists(output_path):
        return None
    
    return output_path


# === ДВИЖОК 2: Python Pillow (сложная графика) ===

def engine_pillow(input_path, text=None, title=None, desc=None, 
                  position="bottom", font_size=32, color="white",
                  card=False, badge_text=None, show_icons=False,
                  footer=None, logo_text=None, output_path=None):
    """Полноценный графический оверлей через Pillow."""
    if not output_path:
        output_path = f"{IMAGES_DIR}/overlay_pil_{uuid.uuid4().hex[:8]}.png"
    
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        # Try from the uv venv
        sys.path.insert(0, "/opt/hermes/.venv/lib/python3.13/site-packages")
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            print("Pillow not available. Install: uv pip install Pillow")
            return None
    
    img = Image.open(input_path).convert("RGBA")
    W, H = img.size
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    font_big = ImageFont.truetype(FONTS["bold"], 48)
    font_med = ImageFont.truetype(FONTS["bold"], 32)
    font_reg = ImageFont.truetype(FONTS["regular"], 24)
    font_sml = ImageFont.truetype(FONTS["regular"], 18)
    
    if card and title:
        # Блок с информационной карточкой внизу
        card_y = H - 160
        draw.rounded_rectangle([20, card_y, W-20, card_y+140], radius=12, 
                               fill=(0, 0, 0, 160), outline=(255, 255, 255, 40), width=1)
        
        if title:
            draw.text((50, card_y+20), title, fill=(255, 255, 255, 240), font=font_med)
        if desc:
            draw.text((50, card_y+65), desc, fill=(200, 215, 240, 200), font=font_reg)
        if text:
            draw.text((50, card_y+100), text, fill=(150, 180, 220, 160), font=font_sml)
    
    if badge_text:
        # Бейдж акции в правом верхнем углу
        bx = W - 260
        draw.rounded_rectangle([bx, 20, bx+230, 80], radius=10, fill=(235, 66, 53, 230))
        draw.rounded_rectangle([bx, 20, bx+230, 80], radius=10, outline=(255, 255, 255, 150), width=2)
        draw.text((bx+115, 48), badge_text, fill=(255, 255, 255, 255), font=font_reg, anchor="mm")
    
    if logo_text:
        # Верхняя плашка с логотипом
        draw.rectangle([(0, 0), (W, 90)], fill=(49, 130, 206, 200))
        draw.text((40, 22), logo_text, fill=(255, 255, 255, 255), font=font_big)
        if desc:
            draw.text((40, 60), desc, fill=(200, 220, 250, 200), font=font_sml)
    
    if footer:
        # Нижняя плашка
        draw.rectangle([(0, H-40), (W, H)], fill=(0, 0, 0, 160))
        draw.text((W//2, H-24), footer, fill=(200, 200, 200, 180), font=font_sml, anchor="mm")
    
    # Простой текст на позиции
    if text and not card and not logo_text:
        pos_map = {
            "top": (W//2, 60), "bottom": (W//2, H-80),
            "top-left": (40, 40), "top-right": (W-40, 40),
            "bottom-left": (40, H-40), "bottom-right": (W-40, H-40),
            "center": (W//2, H//2),
        }
        px, py = pos_map.get(position, pos_map["bottom"])
        # Полупрозрачная подложка
        bbox = draw.textbbox((0, 0), text, font=font_med)
        tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
        draw.rounded_rectangle([px-20, py-10, px+tw+20, py+th+10], 
                               radius=8, fill=(0, 0, 0, 140))
        draw.text((px, py), text, fill=(255, 255, 255, 240), font=font_med)
    
    # Комбинируем
    result = Image.alpha_composite(img, overlay).convert("RGB")
    result.save(output_path, quality=92)
    return output_path


# === ДВИЖОК 3: cairosvg (SVG-шаблоны) ===

def engine_svg(input_path, text="", subtext="", button_text=None,
               banner=False, gradient_from="#3182CE", gradient_to="#4FD1C5",
               output_path=None):
    """SVG-шаблон для создания баннеров/плашек."""
    if not output_path:
        output_path = f"{IMAGES_DIR}/overlay_svg_{uuid.uuid4().hex[:8]}.png"
    
    if not banner:
        return None
    
    # cairosvg живёт в uv venv
    import sys
    _venv_paths = [
        "/opt/hermes/.venv/lib/python3.13/site-packages",
    ]
    for _p in _venv_paths:
        if _p not in sys.path:
            sys.path.insert(0, _p)
    
    try:
        import cairosvg
    except ImportError:
        print("  ⚠️ cairosvg not available (try: uv pip install cairosvg)")
        return None
    
    # Определяем размеры из исходного изображения
    try:
        from PIL import Image
        img = Image.open(input_path)
        W, H = img.size
    except:
        W, H = 1200, 630
    
    # SVG с русским текстом
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{gradient_from};stop-opacity:0.92" />
      <stop offset="100%" style="stop-color:{gradient_to};stop-opacity:0.92" />
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="0" fill="url(#g)"/>
  <text x="{W//2}" y="{H//2-30}" text-anchor="middle" 
        font-family="DejaVu Sans" font-size="48" fill="white" font-weight="bold">{text}</text>
  <text x="{W//2}" y="{H//2+40}" text-anchor="middle" 
        font-family="DejaVu Sans" font-size="24" fill="#BEE3F8">{subtext}</text>'''
    
    if button_text:
        btn_w, btn_h = 220, 44
        btn_x, btn_y = W//2 - btn_w//2, H//2 + 80
        svg += f'''
  <rect x="{btn_x}" y="{btn_y}" width="{btn_w}" height="{btn_h}" rx="22" fill="white" opacity="0.95"/>
  <text x="{W//2}" y="{btn_y+30}" text-anchor="middle" 
        font-family="DejaVu Sans" font-size="18" fill="{gradient_from}" font-weight="bold">{button_text}</text>'''
    
    svg += '</svg>'
    
    svg_path = f"/tmp/overlay_{uuid.uuid4().hex[:8]}.svg"
    with open(svg_path, "w") as f:
        f.write(svg)
    
    # Создаём баннер как отдельное изображение
    banner_path = f"{IMAGES_DIR}/banner_{uuid.uuid4().hex[:8]}.png"
    try:
        import cairosvg
        cairosvg.svg2png(url=svg_path, write_to=banner_path, output_width=W*2)
    except:
        print("cairosvg not available")
        return None
    
    # Накладываем баннер на исходное изображение
    try:
        from PIL import Image
        bg = Image.open(input_path).convert("RGBA")
        banner_img = Image.open(banner_path).convert("RGBA")
        # Изменяем размер баннера под фон
        banner_img = banner_img.resize((W, H), Image.LANCZOS)
        # Накладываем с прозрачностью
        combined = Image.alpha_composite(bg, banner_img)
        combined.convert("RGB").save(output_path, quality=92)
        return output_path
    except:
        return banner_path


# === CLI ===

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Наложение текста/графики на изображения")
    parser.add_argument("--input", required=True, help="Исходное изображение")
    parser.add_argument("--text", help="Текст для наложения")
    parser.add_argument("--title", help="Заголовок (для карточки/логотипа)")
    parser.add_argument("--desc", help="Подзаголовок")
    parser.add_argument("--position", default="bottom",
                       choices=["top", "bottom", "center", "top-left", "top-right", "bottom-left", "bottom-right"],
                       help="Позиция текста")
    parser.add_argument("--font-size", type=int, default=32, help="Размер шрифта")
    parser.add_argument("--color", default="white", help="Цвет текста")
    parser.add_argument("--engine", choices=["auto", "ffmpeg", "pillow", "svg"], default="auto",
                       help="Движок: ffmpeg (быстрый), pillow (сложный), svg (баннеры)")
    parser.add_argument("--watermark", action="store_true", help="Водяной знак")
    parser.add_argument("--badge", help="Текст бейджа (например 'СКИДКА 30%')")
    parser.add_argument("--card", action="store_true", help="Информационная карточка")
    parser.add_argument("--banner", action="store_true", help="SVG-баннер с градиентом")
    parser.add_argument("--footer", help="Нижний колонтитул")
    parser.add_argument("--gradient-from", default="#3182CE", help="Начальный цвет градиента")
    parser.add_argument("--gradient-to", default="#4FD1C5", help="Конечный цвет градиента")
    parser.add_argument("--output", help="Выходной файл (опционально)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"❌ Файл не найден: {args.input}")
        sys.exit(1)
    
    print(f"🖼️ Вход: {args.input}")
    
    # Выбор движка
    engine = args.engine
    if engine == "auto":
        if args.banner:
            engine = "svg"
        elif args.card or args.title:
            engine = "pillow"
        else:
            engine = "ffmpeg"
    
    result = None
    
    if engine == "ffmpeg":
        result = engine_ffmpeg(
            args.input, args.text or "", 
            position=args.position, font_size=args.font_size,
            color=args.color, watermark=args.watermark, badge=bool(args.badge),
            output_path=args.output
        )
        if result:
            print(f"  Движок: ffmpeg drawtext")
    
    elif engine == "pillow":
        result = engine_pillow(
            args.input, text=args.text, title=args.title, desc=args.desc,
            position=args.position, font_size=args.font_size, color=args.color,
            card=args.card, badge_text=args.badge, footer=args.footer,
            logo_text=args.title, output_path=args.output
        )
        if result:
            print(f"  Движок: Pillow (Python)")
    
    elif engine == "svg":
        result = engine_svg(
            args.input, text=args.text or "", subtext=args.desc or "",
            button_text=args.badge, banner=True,
            gradient_from=args.gradient_from, gradient_to=args.gradient_to,
            output_path=args.output
        )
        if result:
            print(f"  Движок: cairosvg (SVG)")
    
    if result:
        size_kb = os.path.getsize(result) // 1024
        print(f"✅ Готово: {result} ({size_kb}KB)")
    else:
        print(f"❌ Ошибка генерации")
        sys.exit(1)
