#!/usr/bin/env python3
"""
v5 - ОТЛАДОЧНАЯ версия. Качает каждое фото отдельно с выводом ошибок.
"""
import json, os, subprocess, sys, time, random

TARGET_DIR = "/opt/data/images/klubnika/"
os.makedirs(TARGET_DIR, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"

_used_urls = set()

def wikimedia_cat_photos(category, limit=20):
    import urllib.parse
    url = (f"https://commons.wikimedia.org/w/api.php?"
           f"action=query&generator=categorymembers&gcmtitle=Category:{urllib.parse.quote(category)}&gcmtype=file"
           f"&gcmlimit={limit}&prop=imageinfo&iiprop=url&format=json")
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "15",
                        "-H", f"User-Agent: {UA}", url],
                       capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        print(f"    ⚠️ curl error: {r.returncode}")
        return []
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        print(f"    ⚠️ JSON error: {e}")
        return []
    
    images = []
    bad = ["catalog", "watercolor", "grave", "illustration", "drawing",
           "pomological", "book", "catalogue", "poster", "newspaper", "audio"]
    for pid, page in data.get("query", {}).get("pages", {}).items():
        title = page.get("title","")
        info = page.get("imageinfo",[])
        if info and "url" in info[0]:
            u = info[0]["url"]
            ext = u.lower().rsplit(".",1)[-1]
            if ext in ("jpg","jpeg","png") and not any(kw in title.lower() for kw in bad):
                images.append({"title": title, "url": u})
    return images

def wikimedia_search(query, limit=10):
    import urllib.parse
    url = (f"https://commons.wikimedia.org/w/api.php?"
           f"action=query&generator=search&gsrsearch={urllib.parse.quote(query)}&gsrnamespace=6"
           f"&gsrlimit={limit}&prop=imageinfo&iiprop=url&format=json")
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "15",
                        "-H", f"User-Agent: {UA}", url],
                       capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        return []
    try:
        data = json.loads(r.stdout)
    except:
        return []
    images = []
    bad = ["catalog", "watercolor", "grave", "illustration", "drawing",
           "pomological", "book", "catalogue", "poster", "newspaper", "audio"]
    for pid, page in data.get("query",{}).get("pages",{}).items():
        title = page.get("title","")
        info = page.get("imageinfo",[])
        if info and "url" in info[0]:
            u = info[0]["url"]
            ext = u.lower().rsplit(".",1)[-1]
            if ext in ("jpg","jpeg","png") and not any(kw in title.lower() for kw in bad):
                images.append({"title": title, "url": u})
    return images

def download_img(url, save_path):
    """Download with retry, using width=1200 for smaller size"""
    # Try with width parameter
    dl_url = url + "?width=1200"
    r = subprocess.run(["curl", "-sL", "-o", save_path, "--max-time", "30",
                        "-H", f"User-Agent: {UA}", dl_url],
                       capture_output=True, timeout=35)
    if r.returncode == 0 and os.path.getsize(save_path) > 10000:
        return True
    # Try without width
    r = subprocess.run(["curl", "-sL", "-o", save_path, "--max-time", "30",
                        "-H", f"User-Agent: {UA}", url],
                       capture_output=True, timeout=35)
    if r.returncode == 0 and os.path.getsize(save_path) > 10000:
        return True
    return False

def download_one(save_name, cat=None, queries=None):
    save_path = os.path.join(TARGET_DIR, save_name)
    print(f"\n  🔍 {save_name}")
    
    # Try Wikimedia category first
    if cat:
        photos = wikimedia_cat_photos(cat, 30)
        print(f"    📸 Category '{cat}': {len(photos)} photos found")
        random.shuffle(photos)
        for p in photos:
            if p["url"] in _used_urls:
                continue
            if download_img(p["url"], save_path):
                sz = os.path.getsize(save_path)
                print(f"    ✅ WikiCat: {sz//1024} KB — {p['title'][:60]}")
                _used_urls.add(p["url"])
                return True
    
    # Try searches
    if queries:
        for q in queries:
            print(f"    🔎 Searching: {q[:50]}")
            photos = wikimedia_search(q, 10)
            print(f"       Found: {len(photos)}")
            random.shuffle(photos)
            for p in photos:
                if p["url"] in _used_urls:
                    continue
                if download_img(p["url"], save_path):
                    sz = os.path.getsize(save_path)
                    print(f"    ✅ WikiSearch: {sz//1024} KB — {p['title'][:60]}")
                    _used_urls.add(p["url"])
                    return True
    
    print(f"    ❌ FAILED for {save_name}")
    return False


def main():
    print("=" * 70)
    print("🍓 v5 - Загрузка реальных фото клубники")
    print("=" * 70)
    
    # 1
    download_one("hero_strawberry_field_sunrise.jpg",
        cat="Fragaria")
    
    time.sleep(1)
    
    # 2
    download_one("gallery_strawberry_field.jpg",
        cat="Fragaria",
        queries=["strawberry field plantation rows landscape",
                 "strawberry field agriculture",
                 "Erdbeerfeld Landwirtschaft"])
    
    time.sleep(1)
    
    # 3
    download_one("gallery_strawberry_on_bush.jpg",
        cat="Fragaria",
        queries=["strawberry on plant growing fruit",
                 "Fragaria fruit plant bush",
                 "strawberry plant red berry"])
    
    time.sleep(1)
    
    # 4
    download_one("gallery_field_harvest.jpg",
        cat="Strawberry_harvest",
        queries=["strawberry harvest picking people workers",
                 "strawberry picker worker field",
                 "Erdbeerernte"])
    
    time.sleep(1)
    
    # 5
    download_one("gallery_strawberry_boxes.jpg",
        cat="Fragaria",
        queries=["strawberry basket box crate",
                 "strawberry container basket",
                 "Erdbeeren Korb Schale"])
    
    time.sleep(1)
    
    # 6
    download_one("gallery_macro_strawberry.jpg",
        cat="Fragaria",
        queries=["strawberry macro closeup detail",
                 "Fragaria macro photography",
                 "Erdbeere Makro Nahaufnahme"])
    
    time.sleep(1)
    
    # 7
    download_one("gallery_packaging.jpg",
        cat="Fragaria",
        queries=["strawberry packaging container punnet",
                 "strawberry box packaging",
                 "Erdbeere Verpackung"])
    
    time.sleep(1)
    
    # 8
    download_one("sort_albion.jpg",
        queries=["Albion strawberry cultivar Fragaria",
                 "Albion strawberry variety fruit",
                 "Fragaria x ananassa Albion"])
    
    time.sleep(1)
    
    # 9
    download_one("sort_san_andreas.jpg",
        queries=["San Andreas strawberry cultivar Fragaria",
                 "San Andreas strawberry variety",
                 "Fragaria San Andreas"])
    
    time.sleep(1)
    
    # 10
    download_one("sort_murano.jpg",
        queries=["Murano strawberry cultivar",
                 "Murano Fragaria variety",
                 "Fragaria Murano strawberry"])
    
    time.sleep(1)
    
    # 11
    download_one("sort_malvina.jpg",
        queries=["Malvina strawberry cultivar",
                 "Malvina strawberry variety late",
                 "Fragaria Malvina dark"])
    
    time.sleep(1)
    
    # 12
    download_one("farm_team_workers.jpg",
        cat="Strawberry_harvest",
        queries=["strawberry farm workers picking field",
                 "strawberry field harvest workers",
                 "Erdbeerfeld Arbeiter Ernte"])
    
    # Чеклист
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
            print(f"  ❌ {fname} — MISSING!")
            all_ok = False
    
    if all_ok:
        print("\n🎉 ALL 12 PHOTOS DOWNLOADED!")
    else:
        print("\n⚠️ Some photos need fixing")

if __name__ == "__main__":
    main()
