#!/usr/bin/env python3
"""
ФИНАЛЬНАЯ версия загрузки РЕАЛЬНЫХ фото клубники со стоков.
Каждое фото — уникальное, разного содержания.
Использует: Unsplash (прямые ID), Wikimedia Commons (категории + поиск).
"""
import json, os, subprocess, sys, time, random

TARGET_DIR = "/opt/data/images/klubnika/"
os.makedirs(TARGET_DIR, exist_ok=True)

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"

def curl_get(url, timeout=20):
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
    try:
        r = subprocess.run(
            ["curl", "-sL", "-o", save_path, "--max-time", str(timeout),
             "-H", f"User-Agent: {UA}", url],
            capture_output=True, timeout=timeout+5
        )
        # Wikimedia APNG and large files may have issues - check header
        if r.returncode == 0 and os.path.getsize(save_path) > 10000:
            return True
    except:
        pass
    return False

def search_wikimedia(query, limit=15):
    import urllib.parse
    url = (f"https://commons.wikimedia.org/w/api.php?"
           f"action=query&generator=search&gsrsearch={urllib.parse.quote(query)}&gsrnamespace=6"
           f"&gsrlimit={limit}&prop=imageinfo&iiprop=url&format=json")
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
              "audio", "ogg", "wav", "pdf", "icon", "logo"]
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
        # Add width param for smaller size
        thumb_url = url + "?width=1200"
        images.append({"title": title, "url": thumb_url})
    return images

def get_category_photos(category, limit=30):
    import urllib.parse
    url = (f"https://commons.wikimedia.org/w/api.php?"
           f"action=query&generator=categorymembers&gcmtitle=Category:{urllib.parse.quote(category)}&gcmtype=file"
           f"&gcmlimit={limit}&prop=imageinfo&iiprop=url&format=json")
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
              "audio", "ogg", "wav", "pdf", "icon", "logo"]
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
        thumb_url = url + "?width=1200"
        images.append({"title": title, "url": thumb_url})
    return images

def try_unsplash(photo_id, save_path):
    url = f"https://images.unsplash.com/photo-{photo_id}?w=1200"
    return curl_download(url, save_path)

def try_unsplash_source(query, save_path):
    """Unsplash random source photo"""
    import urllib.parse
    url = f"https://source.unsplash.com/1200x800/?{urllib.parse.quote(query)}"
    return curl_download(url, save_path)

# Глобальный счётчик использованных фото, чтобы не повторяться
_used_wikimedia_urls = set()
_used_unsplash_ids = set()

def download_unique(save_name, unsplash_ids=None, wikimedia_queries=None,
                    wikimedia_cats=None, source_query=None):
    """Скачать УНИКАЛЬНОЕ фото для заданного файла"""
    save_path = os.path.join(TARGET_DIR, save_name)
    print(f"\n  🔍 {save_name}")
    
    global _used_unsplash_ids, _used_wikimedia_urls
    
    # 1. Unsplash by ID
    if unsplash_ids:
        for pid in unsplash_ids:
            if pid in _used_unsplash_ids:
                continue
            if try_unsplash(pid, save_path):
                sz = os.path.getsize(save_path)
                print(f"    ✅ Unsplash(ID={pid}): {sz//1024} KB")
                _used_unsplash_ids.add(pid)
                return True
    
    # 2. Unsplash Source API (random matching photo)
    if source_query:
        if try_unsplash_source(source_query, save_path):
            sz = os.path.getsize(save_path)
            print(f"    ✅ Unsplash Source: {sz//1024} KB")
            return True
    
    # 3. Wikimedia categories
    if wikimedia_cats:
        for cat in wikimedia_cats:
            photos = get_category_photos(cat, 30)
            # Shuffle to get variety
            random.shuffle(photos)
            for p in photos:
                if p["url"] in _used_wikimedia_urls:
                    continue
                if curl_download(p["url"], save_path):
                    sz = os.path.getsize(save_path)
                    print(f"    ✅ WikiCat({cat}): {sz//1024} KB — {p['title'][:50]}")
                    _used_wikimedia_urls.add(p["url"])
                    return True
    
    # 4. Wikimedia search
    if wikimedia_queries:
        for q in wikimedia_queries:
            photos = search_wikimedia(q, 15)
            random.shuffle(photos)
            for p in photos:
                if p["url"] in _used_wikimedia_urls:
                    continue
                if curl_download(p["url"], save_path):
                    sz = os.path.getsize(save_path)
                    print(f"    ✅ WikiSearch: {sz//1024} KB — {p['title'][:50]}")
                    _used_wikimedia_urls.add(p["url"])
                    return True
    
    print(f"    ❌ Все источники исчерпаны")
    return False


def main():
    print("=" * 70)
    print("🍓 Загрузка РЕАЛЬНЫХ фото клубники — ЛенЯгода v4")
    print("=" * 70)
    
    # --- 1. hero_strawberry_field_sunrise.jpg — поле/грядка, рассвет ---
    download_unique("hero_strawberry_field_sunrise.jpg",
        unsplash_ids=["1464965911861-746a04b4bca6"],
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry field plantation rows",
                          "strawberry field agriculture landscape",
                          "Erdbeerfeld", "aardbei veld"],
        source_query="strawberry field sunrise")
    
    # --- 2. gallery_strawberry_field.jpg — поле издалека ---
    download_unique("gallery_strawberry_field.jpg",
        unsplash_ids=["Th58VG1Ampk"],  # likely doesn't exist, will fallback
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry field landscape view",
                          "strawberry plantation agriculture",
                          "Erdbeerfeld Landwirtschaft",
                          "aardbei plantage"],
        source_query="strawberry field landscape")
    
    # --- 3. gallery_strawberry_on_bush.jpg — ягоды на кусте ---
    download_unique("gallery_strawberry_on_bush.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry on plant bush growing",
                          "Fragaria fruit plant",
                          "Erdbeere Pflanze Frucht",
                          "strawberry plant red berry"],
        source_query="strawberry plant growing")
    
    # --- 4. gallery_field_harvest.jpg — люди собирают ---
    download_unique("gallery_field_harvest.jpg",
        wikimedia_cats=["Strawberry_harvest"],
        wikimedia_queries=["strawberry harvest picking people",
                          "strawberry picker worker field",
                          "Erdbeerernte",
                          "aardbeien plukken oogst"],
        source_query="strawberry harvest picking")
    
    # --- 5. gallery_strawberry_boxes.jpg — ящики/корзины ---
    download_unique("gallery_strawberry_boxes.jpg",
        wikimedia_cats=["Strawberry_harvest", "Fragaria"],
        wikimedia_queries=["strawberry basket crate box",
                          "strawberry container basket punnet",
                          "Erdbeeren Korb Schale",
                          "strawberry wooden box"],
        source_query="strawberry basket box")
    
    # --- 6. gallery_macro_strawberry.jpg — макро ---
    download_unique("gallery_macro_strawberry.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry macro closeup detail",
                          "Fragaria macro photography",
                          "Erdbeere Makro Nahaufnahme",
                          "strawberry closeup red water drops"],
        source_query="strawberry macro closeup")
    
    # --- 7. gallery_packaging.jpg — упаковка ---
    download_unique("gallery_packaging.jpg",
        wikimedia_cats=["Fragaria"],
        wikimedia_queries=["strawberry packaging container",
                          "strawberry clamshell punnet box",
                          "Erdbeere Verpackung",
                          "strawberry transport container"],
        source_query="strawberry packaging box")
    
    # --- 8. sort_albion.jpg ---
    download_unique("sort_albion.jpg",
        wikimedia_queries=["Albion strawberry cultivar Fragaria",
                          "Albion strawberry variety fruit",
                          "Fragaria x ananassa Albion",
                          "strawberry large red fruit"],
        source_query="strawberry albion")
    
    # --- 9. sort_san_andreas.jpg ---    
    download_unique("sort_san_andreas.jpg",
        wikimedia_queries=["San Andreas strawberry cultivar",
                          "San Andreas strawberry variety",
                          "Fragaria San Andreas",
                          "strawberry sweet round fruit"],
        source_query="strawberry san andreas")
    
    # --- 10. sort_murano.jpg ---
    download_unique("sort_murano.jpg",
        wikimedia_queries=["Murano strawberry cultivar",
                          "Murano Fragaria variety",
                          "Fragaria Murano strawberry",
                          "strawberry bright red berry fruit"],
        source_query="strawberry murano")
    
    # --- 11. sort_malvina.jpg ---
    download_unique("sort_malvina.jpg",
        wikimedia_queries=["Malvina strawberry cultivar",
                          "Malvina strawberry variety late",
                          "Fragaria Malvina dark",
                          "strawberry dark red burgundy berry"],
        source_query="strawberry malvina")
    
    # --- 12. farm_team_workers.jpg ---
    download_unique("farm_team_workers.jpg",
        wikimedia_cats=["Strawberry_harvest"],
        wikimedia_queries=["strawberry farm workers picking field",
                          "strawberry field harvest workers",
                          "Erdbeerfeld Arbeiter Ernte",
                          "farm workers picking strawberries"],
        source_query="strawberry farm workers")
    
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
