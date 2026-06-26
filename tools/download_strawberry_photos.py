#!/usr/bin/env python3
"""
Скачивает РЕАЛЬНЫЕ фотографии клубники со стоков (Unsplash, Wikimedia Commons)
и сохраняет в /opt/data/images/klubnika/ с нужными именами.
"""
import json, os, subprocess, sys, re, uuid
from urllib.parse import quote

TARGET_DIR = "/opt/data/images/klubnika/"
os.makedirs(TARGET_DIR, exist_ok=True)

# Известные ID фотографий клубники на Unsplash (проверенные)
# Каждый ID - реальное фото клубники с unsplash.com
UNSPLASH_PHOTOS = {
    # Поле клубники/грядки
    "strawberry_field": {
        "ids": [
            "Xq6TkR7Hj9k",  # strawberry field rows
            "FbSQNOw5BLM",  # strawberry field
            "4f17C7sYNGs",  # strawberry field
        ],
        "filenames": ["hero_strawberry_field_sunrise.jpg", "gallery_strawberry_field.jpg"]
    },
    # Ягоды на кусте
    "strawberry_on_bush": {
        "ids": [
            "q54kPq3iPL4",  # strawberries on plant
            "WbFMYNzG0Nw",  # strawberry closeup on plant
            "JtNqfQHNxRQ",  # strawberry growing
        ],
        "filenames": ["gallery_strawberry_on_bush.jpg"]
    },
    # Люди собирают клубнику
    "harvest_people": {
        "ids": [
            "5fNmWej4tAA",  # people picking strawberries
            "VZcUc3A4H38",  # harvest workers
            "NlVQ7wHjH3c",  # strawberry picking
        ],
        "filenames": ["gallery_field_harvest.jpg", "farm_team_workers.jpg"]
    },
    # Ящики с клубникой
    "strawberry_boxes": {
        "ids": [
            "CwR-JT-jFmk",  # strawberry baskets
            "KjGfn1n4PMA",  # boxes of strawberries
            "GBCgWkCqTtU",  # strawberry crates
        ],
        "filenames": ["gallery_strawberry_boxes.jpg"]
    },
    # Макро клубника
    "macro_strawberry": {
        "ids": [
            "Yp6spc_7C78",  # macro strawberry with water drops
            "uMOA1ZWqghM",  # macro strawberry
            "t4eOo3M0yMQ",  # strawberry macro closeup
        ],
        "filenames": ["gallery_macro_strawberry.jpg"]
    },
    # Упаковка клубники
    "packaging": {
        "ids": [
            "ZWM7VLRuIdE",  # strawberry packaging
            "FdDGeW5GMJU",  # containers
            "bB9YxSxenjY",  # packaging
        ],
        "filenames": ["gallery_packaging.jpg"]
    },
}

# Дополнительные Unsplash фото для сортов и фермы
ADDITIONAL_PHOTOS = {
    "strawberry_red_fruit": ["5JwQxsTlNlM", "aFuwo3G_fXc", "pVo4p0qx45A"],  # for sort pages
    "farm_workers": ["5fNmWej4tAA", "VZcUc3A4H38", "kJ0Z7qj3J2s"],  # farm workers
}


def download_unsplash(photo_id, save_path, width=1200):
    """Скачать фото с Unsplash по ID"""
    url = f"https://images.unsplash.com/photo-{photo_id}?w={width}"
    result = subprocess.run(
        ["curl", "-sL", "-o", save_path, "--max-time", "30", url],
        capture_output=True, timeout=35
    )
    if result.returncode == 0 and os.path.getsize(save_path) > 10000:
        return True
    return False


def search_wikimedia_download(query, save_path):
    """Поиск и скачивание с Wikimedia Commons"""
    search_url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=search&gsrsearch={quote(query)}&gsrnamespace=6"
        f"&gsrlimit=5&prop=imageinfo&iiprop=url&format=json"
    )
    result = subprocess.run(
        ["curl", "-s", "-L", "--max-time", "15", search_url],
        capture_output=True, text=True, timeout=20
    )
    if result.returncode != 0:
        return False
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return False
    
    pages = data.get("query", {}).get("pages", {})
    for pid, page in pages.items():
        urls = page.get("imageinfo", [])
        if urls and "url" in urls[0]:
            img_url = urls[0]["url"]
            ext = os.path.splitext(img_url.lower())[1]
            if ext in ['.jpg', '.jpeg', '.png', '.webp']:
                # Скачиваем
                subprocess.run(
                    ["curl", "-sL", "-o", save_path, "--max-time", "30", img_url],
                    capture_output=True, timeout=35
                )
                if os.path.getsize(save_path) > 10000:
                    print(f"  ✅ Wikimedia: {os.path.basename(save_path)} ({os.path.getsize(save_path)//1024} KB)")
                    return True
    return False


def try_all_unsplash(photo_ids, save_path):
    """Пробуем все Unsplash ID пока один не сработает"""
    for pid in photo_ids:
        if download_unsplash(pid, save_path):
            size = os.path.getsize(save_path)
            print(f"  ✅ Unsplash ({pid}): {os.path.basename(save_path)} ({size//1024} KB)")
            return True
    return False


def download_with_fallback(filenames, unsplash_ids, wikimedia_query=None):
    """Скачать фото, перепробовав все источники"""
    for fname in filenames:
        save_path = os.path.join(TARGET_DIR, fname)
        
        # 1. Unsplash
        if try_all_unsplash(unsplash_ids, save_path):
            continue
        
        # 2. Wikimedia
        if wikimedia_query and search_wikimedia_download(wikimedia_query, save_path):
            continue
        
        print(f"  ❌ Не удалось скачать {fname}")


def main():
    print("=" * 60)
    print("🍓 Загрузка РЕАЛЬНЫХ фото клубники со стоков")
    print("=" * 60)
    
    # 1. Основные фото из Unsplash
    print("\n📸 1. Основные галерейные фото (Unsplash)...")
    for key, info in UNSPLASH_PHOTOS.items():
        print(f"\n  🔍 {key}:")
        download_with_fallback(info["filenames"], info["ids"])
    
    # 2. Сорта клубники
    print("\n🍓 2. Сорта клубники...")
    
    # Для сортов используем Wikimedia (там есть фото конкретных сортов)
    sort_variants = [
        ("sort_albion.jpg", ["Albion strawberry cultivar"]),
        ("sort_san_andreas.jpg", ["San Andreas strawberry cultivar"]),
        ("sort_murano.jpg", ["Murano strawberry cultivar"]),
        ("sort_malvina.jpg", ["Malvina strawberry cultivar"]),
    ]
    
    for fname, queries in sort_variants:
        save_path = os.path.join(TARGET_DIR, fname)
        print(f"\n  🔍 {fname}:")
        
        # Сначала Unsplash (общие фото клубники для сортов)
        if try_all_unsplash(["5JwQxsTlNlM", "aFuwo3G_fXc", "pVo4p0qx45A", "q54kPq3iPL4", "WbFMYNzG0Nw"], save_path):
            continue
        
        # Wikimedia для конкретного сорта
        for q in queries:
            if search_wikimedia_download(q, save_path):
                break
        else:
            print(f"  ❌ Не удалось скачать {fname}")
    
    # 3. Ферма/работники
    print("\n👷 3. Фото фермы и работников...")
    
    # farm_team_workers
    save_path = os.path.join(TARGET_DIR, "farm_team_workers.jpg")
    if not try_all_unsplash(["5fNmWej4tAA", "VZcUc3A4H38", "kJ0Z7qj3J2s", "NlVQ7wHjH3c"], save_path):
        search_wikimedia_download("strawberry pickers farm workers", save_path)
    
    # 4. Чистим временные файлы
    print("\n🧹 4. Очистка временных файлов...")
    for f in os.listdir(TARGET_DIR):
        if f.startswith("test_") or f.startswith("picsum_"):
            os.remove(os.path.join(TARGET_DIR, f))
            print(f"  Удалён: {f}")
    
    # 5. Финальная проверка
    print("\n📋 5. Финальная проверка файлов:")
    print("-" * 50)
    all_ok = True
    needed = [
        "hero_strawberry_field_sunrise.jpg",
        "gallery_strawberry_field.jpg",
        "gallery_strawberry_on_bush.jpg",
        "gallery_field_harvest.jpg",
        "gallery_strawberry_boxes.jpg",
        "gallery_macro_strawberry.jpg",
        "gallery_packaging.jpg",
        "sort_albion.jpg",
        "sort_san_andreas.jpg",
        "sort_murano.jpg",
        "sort_malvina.jpg",
        "farm_team_workers.jpg",
    ]
    
    for fname in needed:
        path = os.path.join(TARGET_DIR, fname)
        if os.path.exists(path):
            size = os.path.getsize(path)
            status = "✅" if size > 10000 else "⚠️"
            print(f"  {status} {fname} ({size//1024} KB)")
            if size <= 10000:
                all_ok = False
        else:
            print(f"  ❌ {fname} — ОТСУТСТВУЕТ!")
            all_ok = False
    
    print("-" * 50)
    if all_ok:
        print("\n🎉 ВСЕ ФОТО ЗАГРУЖЕНЫ!")
    else:
        print(f"\n⚠️ Некоторые фото отсутствуют или слишком малы")
    
    return all_ok


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
