#!/usr/bin/env python3
"""
Скачивание РЕАЛЬНЫХ фото клубники — финальная версия.
Использует curl для всех HTTP-запросов.
"""
import json, os, subprocess, sys, time

TARGET_DIR = "/opt/data/images/klubnika/"
os.makedirs(TARGET_DIR, exist_ok=True)

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"


def curl_get(url, timeout=20):
    """curl GET, возвращает stdout"""
    try:
        r = subprocess.run(
            ["curl", "-s", "-L", "--max-time", str(timeout), 
             "-H", f"User-Agent: {UA}", url],
            capture_output=True, text=True, timeout=timeout+5
        )
        return r.stdout if r.returncode == 0 else ""
    except:
        return ""


def curl_download(url, save_path, timeout=30):
    """curl GET, сохраняет в файл"""
    try:
        r = subprocess.run(
            ["curl", "-sL", "-o", save_path, "--max-time", str(timeout),
             "-H", f"User-Agent: {UA}", url],
            capture_output=True, timeout=timeout+5
        )
        if r.returncode == 0 and os.path.getsize(save_path) > 10000:
            return True
    except:
        pass
    return False


def search_wikimedia(query, limit=10):
    """Поиск фото на Wikimedia через curl"""
    import urllib.parse
    url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=search&gsrsearch={urllib.parse.quote(query)}&gsrnamespace=6"
        f"&gsrlimit={limit}&prop=imageinfo&iiprop=url&format=json"
    )
    raw = curl_get(url)
    if not raw:
        return []
    
    try:
        data = json.loads(raw)
    except:
        return []
    
    images = []
    bad_kw = ["catalog", "watercolor", "grave", "illustration", "drawing", 
              "pomological", "book", "catalogue", "poster", "newspaper",
              "audio", "ogg", "wav", "pdf"]
    
    pages = data.get("query", {}).get("pages", {})
    for pid in sorted(pages.keys(), key=int):
        page = pages[pid]
        title = page.get("title", "")
        info = page.get("imageinfo", [])
        if not info or "url" not in info[0]:
            continue
        url = info[0]["url"]
        ext = url.lower().rsplit(".", 1)[-1] if "." in url else ""
        if ext not in ("jpg", "jpeg", "png"):
            continue
        tl = title.lower()
        if any(kw in tl for kw in bad_kw):
            continue
        images.append({"title": title, "url": url})
    
    return images


def get_category_photos(category, limit=30):
    """Фото из категории Wikimedia"""
    import urllib.parse
    bad_kw = ["catalog", "watercolor", "grave", "illustration", "drawing", 
              "pomological", "book", "catalogue", "poster", "newspaper",
              "audio", "ogg", "wav", "pdf"]
    
    url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=categorymembers&gcmtitle=Category:{urllib.parse.quote(category)}&gcmtype=file"
        f"&gcmlimit={limit}&prop=imageinfo&iiprop=url&format=json"
    )
    raw = curl_get(url)
    if not raw:
        return []
    
    try:
        data = json.loads(raw)
    except:
        return []
    
    images = []
    pages = data.get("query", {}).get("pages", {})
    for pid in sorted(pages.keys(), key=int):
        page = pages[pid]
        title = page.get("title", "")
        info = page.get("imageinfo", [])
        if not info or "url" not in info[0]:
            continue
        url = info[0]["url"]
        ext = url.lower().rsplit(".", 1)[-1] if "." in url else ""
        if ext not in ("jpg", "jpeg", "png"):
            continue
        tl = title.lower()
        if any(kw in tl for kw in bad_kw):
            continue
        images.append({"title": title, "url": url})
    
    return images


def try_unsplash(photo_id, save_path):
    """Скачать с Unsplash по ID"""
    url = f"https://images.unsplash.com/photo-{photo_id}?w=1200"
    return curl_download(url, save_path)


def download_one(save_name, unsplash_ids=None, wikimedia_queries=None, 
                 wikimedia_cats=None):
    """Скачать одно фото"""
    save_path = os.path.join(TARGET_DIR, save_name)
    print(f"\n  🔍 {save_name}:")
    
    # 1. Unsplash
    if unsplash_ids:
        for pid in unsplash_ids:
            if try_unsplash(pid, save_path):
                sz = os.path.getsize(save_path)
                print(f"    ✅ Unsplash: {sz//1024} KB")
                return True
    
    # 2. Wikimedia categories
    if wikimedia_cats:
        for cat in wikimedia_cats:
            photos = get_category_photos(cat, 20)
            for p in photos:
                if curl_download(p["url"], save_path):
                    sz = os.path.getsize(save_path)
                    print(f"    ✅ Wikimedia cat '{cat}': {sz//1024} KB")
                    return True
    
    # 3. Wikimedia search
    if wikimedia_queries:
        for q in wikimedia_queries:
            photos = search_wikimedia(q, 10)
            for p in photos:
                if curl_download(p["url"], save_path):
                    sz = os.path.getsize(save_path)
                    print(f"    ✅ Wikimedia search: {sz//1024} KB")
                    return True
    
    print(f"    ❌ Не удалось")
    return False


def main():
    print("=" * 70)
    print("🍓 Загрузка РЕАЛЬНЫХ фото клубники — ЛенЯгода")
    print("=" * 70)
    
    # Проверяем Wikimedia API
    print("\n📡 Проверка Wikimedia API...")
    test_photos = get_category_photos("Fragaria", 3)
    if test_photos:
        print(f"    ✅ Wikimedia работает! Найдено фото в категории Fragaria")
        for p in test_photos[:2]:
            print(f"      - {p['title']}")
    else:
        print(f"    ⚠️ Wikimedia не ответил, пробую поиск...")
        test_photos = search_wikimedia("strawberry fruit", 3)
        if test_photos:
            print(f"    ✅ Поиск Wikimedia работает!")
        else:
            print(f"    ⚠️ Wikimedia поиск тоже не работает")
    
    # --- 1. hero ---
    download_one("hero_strawberry_field_sunrise.jpg",
        unsplash_ids=["1464965911861-746a04b4bca6"],
        wikimedia_cats=["Fragaria", "Strawberry_fields"])
    
    # --- 2. gallery_strawberry_field ---
    download_one("gallery_strawberry_field.jpg",
        wikimedia_cats=["Fragaria", "Strawberry_fields"],
        wikimedia_queries=["strawberry field plantation rows landscape",
                          "strawberry field agriculture",
                          "Erdbeerfeld Landwirtschaft",
                          "aardbei veld"])
    
    # --- 3. gallery_strawberry_on_bush ---
    download_one("gallery_strawberry_on_bush.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry on plant growing fruit",
                          "Fragaria fruit plant bush",
                          "Erdbeere Pflanze Frucht",
                          "strawberry plant red berry"])
    
    # --- 4. gallery_field_harvest ---
    download_one("gallery_field_harvest.jpg",
        wikimedia_cats=["Strawberry_harvest"],
        wikimedia_queries=["strawberry harvest picking people workers",
                          "strawberry picker worker field",
                          "Erdbeerernte",
                          "aardbeien plukken"])
    
    # --- 5. gallery_strawberry_boxes ---
    download_one("gallery_strawberry_boxes.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry basket box crate",
                          "strawberry container basket",
                          "Erdbeeren Korb Schale",
                          "strawberry punnet"])
    
    # --- 6. gallery_macro_strawberry ---
    download_one("gallery_macro_strawberry.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry macro closeup detail",
                          "Fragaria macro photography",
                          "Erdbeere Makro Nahaufnahme",
                          "strawberry closeup red"])
    
    # --- 7. gallery_packaging ---
    download_one("gallery_packaging.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry packaging container punnet",
                          "strawberry clamshell packaging",
                          "Erdbeere Verpackung",
                          "strawberry box container"])
    
    # --- 8-11. Сорта ---
    download_one("sort_albion.jpg",
        wikimedia_queries=["Albion strawberry cultivar Fragaria",
                          "Albion strawberry variety",
                          "Fragaria Albion strawberry",
                          "strawberry red ripe fruit"])
    
    download_one("sort_san_andreas.jpg",
        wikimedia_queries=["San Andreas strawberry cultivar Fragaria",
                          "San Andreas strawberry variety",
                          "Fragaria San Andreas",
                          "strawberry ripe fruit closeup"])
    
    download_one("sort_murano.jpg",
        wikimedia_queries=["Murano strawberry cultivar",
                          "Murano Fragaria variety",
                          "Fragaria Murano strawberry",
                          "strawberry bright red berry"])
    
    download_one("sort_malvina.jpg",
        wikimedia_queries=["Malvina strawberry cultivar Fragaria",
                          "Malvina strawberry variety late",
                          "Fragaria Malvina",
                          "strawberry dark red berry"])
    
    # --- 12. farm_team_workers ---
    download_one("farm_team_workers.jpg",
        wikimedia_cats=["Strawberry_harvest"],
        wikimedia_queries=["strawberry farm workers picking field",
                          "strawberry field harvest workers",
                          "Erdbeerfeld Arbeiter Ernte",
                          "farm workers strawberry pickers"])
    
    # --- Чеклист ---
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
            sz = os.path.getsize(path)
            status = "✅" if sz > 10000 else "⚠️"
            print(f"  {status} {fname} ({sz//1024} KB)")
            if sz <= 10000:
                all_ok = False
        else:
            print(f"  ❌ {fname} — ОТСУТСТВУЕТ!")
            all_ok = False
    
    print("-" * 70)
    if all_ok:
        print("🎉 ВСЕ 12 ФОТОГРАФИЙ ЗАГРУЖЕНЫ!")
    else:
        print(f"⚠️ Нужно доработать неудавшиеся фото")
    
    return all_ok


if __name__ == "__main__":
    main()
