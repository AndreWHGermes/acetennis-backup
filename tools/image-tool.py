#!/usr/bin/env python3
"""
image-tool.py — Система изображений для сайтов v1.0
====================================================
Бесплатно, без API-ключей, без GPU.

Режимы:
  --find <тема>        Найти и скачать релевантную картинку
  --placeholder <текст> Сгенерировать placeholder-заглушку
  --list               Показать скачанные изображения

Источники (chain):
  1. Wikimedia Commons — миллионы реальных фото, поиск по ключевым словам
  2. picsum.photos — случайные высококачественные фото (если Wikimedia не дал)
  3. placehold.co — цветная заглушка с текстом (всегда срабатывает)

Использование:
  # Найти картинку лестницы
  python3 image-tool.py --find "wooden stairs interior" --save ./images/

  # Встроить в HTML (прямая ссылка)
  python3 image-tool.py --find "modern kitchen" --url

  # Placeholder для прототипа
  python3 image-tool.py --placeholder "Лестница из дуба" --width 800 --height 600
"""

import json, os, sys, subprocess, uuid, re
from pathlib import Path
from urllib.parse import quote
from datetime import datetime

IMAGES_DIR = "/opt/data/images"
os.makedirs(IMAGES_DIR, exist_ok=True)

def curl_get(url, timeout=20, output=None):
    """curl GET запрос"""
    cmd = ["curl", "-s", "-L", "--max-time", str(timeout)]
    if output:
        cmd.extend(["-o", output])
    cmd.append(url)
    result = subprocess.run(cmd, capture_output=output is None, text=output is None, timeout=timeout+5)
    return result

def search_wikimedia(query, limit=5):
    """Поиск картинок через Wikimedia Commons"""
    # Шаг 1: ищем файлы
    search_url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=search&gsrsearch={quote(query)}&gsrnamespace=6"
        f"&gsrlimit={limit}&prop=imageinfo&iiprop=url&format=json"
    )
    result = curl_get(search_url)
    if result.returncode != 0:
        return []
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    
    images = []
    pages = data.get("query", {}).get("pages", {})
    for pid, page in pages.items():
        title = page.get("title", "")
        urls = page.get("imageinfo", [])
        if urls and "url" in urls[0]:
            img_url = urls[0]["url"]
            # Только фото (не SVG, не иконки)
            ext = os.path.splitext(img_url.lower())[1]
            if ext in ['.jpg', '.jpeg', '.png', '.webp']:
                # Используем URL как есть (Wikimedia даёт полный размер)
                # Для больших файлов можно добавить ?width=800
                images.append({
                    "title": title.replace("File:", ""),
                    "url": img_url,
                    "source": "wikimedia"
                })
    
    return images

def download_image(url, save_path):
    """Скачать изображение"""
    result = curl_get(url, timeout=30, output=save_path)
    if result.returncode == 0 and os.path.getsize(save_path) > 2000:
        return True
    return False

def picsum_random(query="", width=800, height=600):
    """Случайное фото с picsum.photos"""
    seed = query.replace(" ", "-") if query else str(uuid.uuid4())[:8]
    url = f"https://picsum.photos/seed/{seed}/{width}/{height}"
    return url

def placeholder_text(text, width=800, height=600):
    """Цветная заглушка с текстом"""
    bg_color = "3b82f6"  # синий #3182CE
    fg_color = "ffffff"
    safe_text = quote(text[:50])
    url = f"https://placehold.co/{width}x{height}/{bg_color}/{fg_color}?text={safe_text}"
    return url

def save_image_info(filename, source, query, url):
    """Сохранить метаданные о картинке"""
    info_path = os.path.join(IMAGES_DIR, "images.json")
    try:
        with open(info_path, 'r') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {"images": []}
    
    data["images"].append({
        "filename": filename,
        "source": source,
        "query": query,
        "url": url,
        "downloaded": datetime.now().isoformat(),
        "used_in": None
    })
    
    with open(info_path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def find_image(query, save_dir=None, as_url=False):
    """Найти и скачать картинку по запросу (основная функция)"""
    if not save_dir:
        save_dir = IMAGES_DIR
    os.makedirs(save_dir, exist_ok=True)
    
    query_clean = re.sub(r'[^a-zA-Z0-9а-яА-Я\s-]', '', query)[:60]
    filename_base = query_clean.replace(" ", "_").lower()[:40]
    
    # Шаг 1: Wikimedia Commons
    print(f"🔍 Ищу: {query}")
    images = search_wikimedia(query)
    
    if images:
        img = images[0]
        print(f"  ✅ Wikimedia: {img['title']}")
        
        if as_url:
            return {"success": True, "url": img["url"], "source": "wikimedia", "title": img["title"]}
        
        filename = f"{filename_base}_{uuid.uuid4().hex[:6]}.jpg"
        save_path = os.path.join(save_dir, filename)
        
        if download_image(img["url"], save_path):
            size = os.path.getsize(save_path)
            print(f"  💾 Скачано: {filename} ({size//1024} KB)")
            save_image_info(filename, "wikimedia", query, img["url"])
            return {"success": True, "file": save_path, "url": img["url"], "source": "wikimedia", "size": size}
    
    # Шаг 2: Picsum (если Wikimedia не дал)
    print(f"  ⚠️ Wikimedia пуст. picsum.photos...")
    picsum_url = picsum_random(query)
    
    if as_url:
        return {"success": True, "url": picsum_url, "source": "picsum"}
    
    filename = f"picsum_{filename_base}_{uuid.uuid4().hex[:6]}.jpg"
    save_path = os.path.join(save_dir, filename)
    
    if download_image(picsum_url, save_path):
        size = os.path.getsize(save_path)
        print(f"  ✅ Picsum: {filename} ({size//1024} KB)")
        save_image_info(filename, "picsum", query, picsum_url)
        return {"success": True, "file": save_path, "source": "picsum", "size": size}
    
    # Шаг 3: Placeholder (всегда срабатывает)
    print(f"  ⚠️ Picsum не дал. Placeholder...")
    ph_url = placeholder_text(query)
    
    if as_url:
        return {"success": True, "url": ph_url, "source": "placeholder"}
    
    filename = f"placeholder_{filename_base}.jpg"
    save_path = os.path.join(save_dir, filename)
    
    if download_image(ph_url, save_path):
        size = os.path.getsize(save_path)
        print(f"  ✅ Placeholder: {filename} ({size//1024} KB)")
        save_image_info(filename, "placeholder", query, ph_url)
        return {"success": True, "file": save_path, "source": "placeholder", "size": size}
    
    return {"success": False, "error": "Не удалось получить изображение"}

def make_placeholder(text, width=800, height=600, save_dir=None):
    """Создать placeholder-заглушку"""
    if not save_dir:
        save_dir = IMAGES_DIR
    os.makedirs(save_dir, exist_ok=True)
    
    url = placeholder_text(text, width, height)
    filename = f"placeholder_{text.replace(' ','_')[:30]}.png"
    save_path = os.path.join(save_dir, filename)
    
    if download_image(url, save_path):
        size = os.path.getsize(save_path)
        print(f"  ✅ Placeholder создан: {filename} ({size//1024} KB)")
        save_image_info(filename, "placeholder", text, url)
        return {"success": True, "file": save_path, "url": url}
    
    return {"success": False, "error": "Не удалось создать placeholder"}

def list_images():
    """Показать все скачанные изображения"""
    info_path = os.path.join(IMAGES_DIR, "images.json")
    try:
        with open(info_path, 'r') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        print("Нет скачанных изображений")
        return
    
    images = data.get("images", [])
    print(f"📸 Всего изображений: {len(images)}")
    print()
    for img in reversed(images[-20:]):  # последние 20
        used = " ✓" if img.get("used_in") else ""
        print(f"  [{img['source']}] {img['filename']} — {img['query']}{used}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Система изображений для сайтов")
    parser.add_argument("--find", help="Найти картинку по запросу")
    parser.add_argument("--placeholder", help="Создать заглушку с текстом")
    parser.add_argument("--save", default=IMAGES_DIR, help="Куда сохранять")
    parser.add_argument("--width", type=int, default=800)
    parser.add_argument("--height", type=int, default=600)
    parser.add_argument("--url", action="store_true", help="Вернуть URL вместо скачивания")
    parser.add_argument("--list", action="store_true", help="Показать скачанные")
    
    args = parser.parse_args()
    
    if args.list:
        list_images()
        return
    
    if args.find:
        result = find_image(args.find, args.save, as_url=args.url)
        if args.url and result.get("success"):
            print(f"\n{result['url']}")
        elif not result.get("success"):
            print(f"\n❌ {result.get('error', 'Ошибка')}")
        return
    
    if args.placeholder:
        result = make_placeholder(args.placeholder, args.width, args.height, args.save)
        if result.get("success"):
            if args.url:
                print(result["url"])
            else:
                print(f"\n✅ {result['file']}")
        return
    
    parser.print_help()

if __name__ == "__main__":
    main()
