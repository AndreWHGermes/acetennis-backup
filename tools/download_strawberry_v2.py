#!/usr/bin/env python3
"""
Комплексный скрипт для поиска и скачивания РЕАЛЬНЫХ фото клубники.
Использует Wikimedia Commons (реальные фото) и Unsplash.
"""
import json, os, subprocess, sys, re, urllib.request, urllib.parse, time

TARGET_DIR = "/opt/data/images/klubnika/"
os.makedirs(TARGET_DIR, exist_ok=True)

def search_wikimedia(query, max_results=5):
    """Поиск реальных фото на Wikimedia Commons"""
    url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=search&gsrsearch={urllib.parse.quote(query)}&gsrnamespace=6"
        f"&gsrlimit={max_results}&prop=imageinfo&iiprop=url&format=json"
    )
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read())
    except Exception:
        return []
    
    pages = data.get("query", {}).get("pages", {})
    images = []
    bad_keywords = ["catalog", "watercolor", "grave", "illustration", "drawing", "pomological"]
    
    for pid, page in sorted(pages.items(), key=lambda x: int(x[0])):
        title = page.get("title", "")
        info = page.get("imageinfo", [])
        if not info or "url" not in info[0]:
            continue
        url = info[0]["url"]
        ext = url.lower().split(".")[-1] if "." in url else ""
        if ext not in ("jpg", "jpeg", "png"):
            continue
        title_lower = title.lower()
        if any(kw in title_lower for kw in bad_keywords):
            continue
        images.append({"title": title, "url": url})
    
    return images


def get_category_photos(category, max_results=20):
    """Получить фото из категории Wikimedia Commons"""
    url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=categorymembers&gcmtitle=Category:{urllib.parse.quote(category)}&gcmtype=file"
        f"&gcmlimit={max_results}&prop=imageinfo&iiprop=url&format=json"
    )
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read())
    except Exception:
        return []
    
    pages = data.get("query", {}).get("pages", {})
    images = []
    bad_keywords = ["catalog", "watercolor", "grave", "illustration", "drawing", "pomological",
                    "book", "catalogue", "poster", "newspaper"]
    
    for pid, page in sorted(pages.items(), key=lambda x: int(x[0])):
        title = page.get("title", "")
        info = page.get("imageinfo", [])
        if not info or "url" not in info[0]:
            continue
        url = info[0]["url"]
        ext = url.lower().split(".")[-1] if "." in url else ""
        if ext not in ("jpg", "jpeg", "png"):
            continue
        title_lower = title.lower()
        if any(kw in title_lower for kw in bad_keywords):
            continue
        images.append({"title": title, "url": url})
    
    return images


def download_file(url, save_path, max_size_mb=10):
    """Скачать файл с проверкой размера"""
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = resp.read()
            if len(data) < 10000:
                return False
            if len(data) > max_size_mb * 1024 * 1024:
                # Download a smaller version if available
                # For Wikimedia, we can try ?width=1200
                pass
            with open(save_path, "wb") as f:
                f.write(data)
            return True
    except Exception:
        return False


def try_unsplash_curl(photo_id, save_path):
    """Скачать фото с Unsplash через curl"""
    url = f"https://images.unsplash.com/photo-{photo_id}?w=1200"
    try:
        result = subprocess.run(
            ["curl", "-sL", "-o", save_path, "--max-time", "30", url],
            capture_output=True, timeout=35
        )
        if result.returncode == 0 and os.path.getsize(save_path) > 10000:
            return True
    except Exception:
        pass
    return False


def try_unsplash_source_curl(query, save_path):
    """Попробовать Unsplash source API"""
    url = f"https://source.unsplash.com/1200x800/?{urllib.parse.quote(query)}"
    try:
        result = subprocess.run(
            ["curl", "-sL", "-o", save_path, "--max-time", "30", "-H", 
             "User-Agent: Mozilla/5.0", url],
            capture_output=True, timeout=35
        )
        if result.returncode == 0 and os.path.getsize(save_path) > 10000:
            return True
    except Exception:
        pass
    return False


def download_photo(save_name, wikimedia_queries=None, unsplash_ids=None, 
                   wikimedia_categories=None, fallback_query=None):
    """Скачать фото для заданного имени, перепробовав все источники"""
    save_path = os.path.join(TARGET_DIR, save_name)
    
    print(f"\n  🔍 {save_name}:")
    
    # 1. Unsplash (прямые ID)
    if unsplash_ids:
        for pid in unsplash_ids:
            if try_unsplash_curl(pid, save_path):
                size = os.path.getsize(save_path)
                print(f"    ✅ Unsplash ({pid}): {size//1024} KB")
                return True
    
    # 2. Unsplash source API
    if fallback_query:
        if try_unsplash_source_curl(fallback_query, save_path):
            size = os.path.getsize(save_path)
            print(f"    ✅ Unsplash Source: {size//1024} KB")
            return True
    
    # 3. Wikimedia категории
    if wikimedia_categories:
        for cat in wikimedia_categories:
            photos = get_category_photos(cat)
            for photo in photos:
                if download_file(photo["url"], save_path):
                    size = os.path.getsize(save_path)
                    print(f"    ✅ Wikimedia ({cat}): {photo['title']} ({size//1024} KB)")
                    return True
    
    # 4. Wikimedia поиск
    if wikimedia_queries:
        for q in wikimedia_queries:
            photos = search_wikimedia(q)
            for photo in photos:
                if download_file(photo["url"], save_path):
                    size = os.path.getsize(save_path)
                    print(f"    ✅ Wikimedia (search): {photo['title']} ({size//1024} KB)")
                    return True
    
    # 5. Fallback: общий поиск на Wikimedia
    if fallback_query:
        photos = search_wikimedia(fallback_query)
        for photo in photos:
            if download_file(photo["url"], save_path):
                size = os.path.getsize(save_path)
                print(f"    ✅ Wikimedia (fallback): {photo['title']} ({size//1024} KB)")
                return True
    
    print(f"    ❌ Не удалось скачать")
    return False


def main():
    print("=" * 70)
    print("🍓 Загрузка РЕАЛЬНЫХ фото клубники для сайта ЛенЯгода")
    print("=" * 70)
    
    results = {}
    
    # --- 1. hero_strawberry_field_sunrise.jpg - поле клубники, рассвет ---
    results["hero_strawberry_field_sunrise.jpg"] = download_photo(
        "hero_strawberry_field_sunrise.jpg",
        unsplash_ids=["1464965911861-746a04b4bca6"],
        wikimedia_categories=["Fragaria"],
        fallback_query="strawberry field sunrise"
    )
    
    # --- 2. gallery_strawberry_field.jpg - поле издалека ---
    results["gallery_strawberry_field.jpg"] = download_photo(
        "gallery_strawberry_field.jpg",
        wikimedia_categories=["Fragaria", "Strawberry_fields"],
        wikimedia_queries=["strawberry field plantation landscape", 
                          "strawberry field agriculture",
                          "Erdbeerfeld Landwirtschaft"],
        fallback_query="strawberry field landscape rows"
    )
    
    # --- 3. gallery_strawberry_on_bush.jpg - ягоды на кусте ---
    results["gallery_strawberry_on_bush.jpg"] = download_photo(
        "gallery_strawberry_on_bush.jpg",
        wikimedia_categories=["Fragaria"],
        wikimedia_queries=["strawberry on plant growing", 
                          "Fragaria fruit plant",
                          "Erdbeere Pflanze Frucht"],
        fallback_query="strawberry plant growing"
    )
    
    # --- 4. gallery_field_harvest.jpg - люди собирают ---
    results["gallery_field_harvest.jpg"] = download_photo(
        "gallery_field_harvest.jpg",
        wikimedia_categories=["Strawberry_harvest"],
        wikimedia_queries=["strawberry harvest picking people",
                          "strawberry picker worker",
                          "Erdbeerernte"],
        fallback_query="strawberry harvest picking"
    )
    
    # --- 5. gallery_strawberry_boxes.jpg - ящики с клубникой ---
    results["gallery_strawberry_boxes.jpg"] = download_photo(
        "gallery_strawberry_boxes.jpg",
        wikimedia_categories=["Fragaria"],
        wikimedia_queries=["strawberry basket box crate",
                          "strawberry container",
                          "Erdbeeren Korb"],
        fallback_query="strawberry basket box"
    )
    
    # --- 6. gallery_macro_strawberry.jpg - макро ---
    results["gallery_macro_strawberry.jpg"] = download_photo(
        "gallery_macro_strawberry.jpg",
        wikimedia_categories=["Fragaria"],
        wikimedia_queries=["strawberry macro closeup detail",
                          "Fragaria macro photography",
                          "Erdbeere Makro"],
        fallback_query="strawberry macro closeup"
    )
    
    # --- 7. gallery_packaging.jpg - упаковка ---
    results["gallery_packaging.jpg"] = download_photo(
        "gallery_packaging.jpg",
        wikimedia_categories=["Fragaria"],
        wikimedia_queries=["strawberry packaging container punnet",
                          "strawberry box packaging",
                          "Erdbeere Verpackung"],
        fallback_query="strawberry packaging box"
    )
    
    # --- 8-11. Сорта ---
    results["sort_albion.jpg"] = download_photo(
        "sort_albion.jpg",
        wikimedia_queries=["Albion strawberry cultivar Fragaria",
                          "Albion strawberry variety",
                          "Fragaria Albion"],
        fallback_query="strawberry red fruit"
    )
    
    results["sort_san_andreas.jpg"] = download_photo(
        "sort_san_andreas.jpg",
        wikimedia_queries=["San Andreas strawberry cultivar",
                          "San Andreas strawberry variety",
                          "Fragaria San Andreas"],
        fallback_query="strawberry ripe fruit closeup"
    )
    
    results["sort_murano.jpg"] = download_photo(
        "sort_murano.jpg",
        wikimedia_queries=["Murano strawberry cultivar",
                          "Murano strawberry variety",
                          "Fragaria Murano"],
        fallback_query="strawberry bright red"
    )
    
    results["sort_malvina.jpg"] = download_photo(
        "sort_malvina.jpg",
        wikimedia_queries=["Malvina strawberry cultivar",
                          "Malvina strawberry variety",
                          "Fragaria Malvina dark"],
        fallback_query="strawberry dark red berry"
    )
    
    # --- 12. farm_team_workers.jpg ---
    results["farm_team_workers.jpg"] = download_photo(
        "farm_team_workers.jpg",
        wikimedia_categories=["Strawberry_harvest"],
        wikimedia_queries=["strawberry farm workers picking",
                          "strawberry field workers harvest",
                          "Erdbeerfeld Arbeiter"],
        fallback_query="strawberry farm workers"
    )
    
    # --- Финальный чеклист ---
    print("\n" + "=" * 70)
    print("📋 ФИНАЛЬНЫЙ ЧЕКЛИСТ:")
    print("=" * 70)
    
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
    
    print("-" * 70)
    if all_ok:
        print("🎉 ВСЕ 12 ФОТОГРАФИЙ УСПЕШНО ЗАГРУЖЕНЫ!")
    else:
        print(f"⚠️ Некоторые фото требуют доработки")
    
    return all_ok


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
