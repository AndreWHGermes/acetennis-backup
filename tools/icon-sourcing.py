#!/usr/bin/env python3
"""
icon-sourcing.py — SVG иконки для сайтов v1.0
===============================================
Поиск и скачивание SVG-иконок из открытых библиотек.
Без API-ключей, без регистраций, бесплатно.

Цепочка приоритетов:
  1. Lucide Icons (23k★) — 1500+ иконок, чистый stroke-style, MIT
  2. Tabler Icons (21k★) — 6000+ иконок, stroke-style, MIT (есть stairs, staircase)
  3. Feather Icons (26k★) — оригинал, 300+ иконок, MIT
  4. Heroicons (23.6k★) — от создателей Tailwind, MIT
  5. SVG fallback — простые SVG своими руками

Использование:
  python3 icon-sourcing.py --search stairs
  python3 icon-sourcing.py --search "arrow right" --lib tabler
  python3 icon-sourcing.py --search phone --inline
  python3 icon-sourcing.py --list
  python3 icon-sourcing.py --draw house
  python3 icon-sourcing.py --libs
"""

import json, os, sys, subprocess, re, uuid, math
from pathlib import Path
from urllib.parse import quote
from datetime import datetime

ICONS_DIR = "/opt/data/icons"
SVG_DIRS = {
    "lucide": f"{ICONS_DIR}/lucide",
    "tabler": f"{ICONS_DIR}/tabler",
    "feather": f"{ICONS_DIR}/feather",
    "heroicons": f"{ICONS_DIR}/heroicons",
    "phosphor": f"{ICONS_DIR}/phosphor",
}
for d in SVG_DIRS.values():
    os.makedirs(d, exist_ok=True)
os.makedirs(f"{ICONS_DIR}/custom", exist_ok=True)

# === БИБЛИОТЕКИ ===

LIBRARIES = {
    "lucide": {
        "url": "https://unpkg.com/lucide-static@1.21.0/icons/{name}.svg",
        "local": "/opt/data/icons/lucide/{name}.svg",
        "license": "MIT",
        "style": "stroke (1.5px, currentColor)",
        "count": 1987,
        "note": "Рекомендуемый — современный, чистый, stroke-style",
    },
    "tabler": {
        "url": "https://cdn.jsdelivr.net/npm/@tabler/icons/icons/{name}.svg",
        "local": "/opt/data/icons/tabler/{name}.svg",
        "license": "MIT",
        "style": "stroke (2px, currentColor)",
        "count": 5093,
        "note": "Самая большая — 5000+ иконок для бизнеса",
    },
    "feather": {
        "url": "https://unpkg.com/feather-icons/dist/icons/{name}.svg",
        "local": "/opt/data/icons/feather/{name}.svg",
        "license": "MIT",
        "style": "stroke (2px, currentColor)",
        "count": 287,
        "note": "Оригинал — Lucide форкнута отсюда",
    },
    "heroicons": {
        "url": "https://unpkg.com/@heroicons/react@2.2.0/outline/{name}.svg",
        "local": "/opt/data/icons/heroicons/{name}.svg",
        "license": "MIT",
        "style": "stroke (1.5px, currentColor)",
        "count": 312,
        "note": "От создателей Tailwind",
    },
    "phosphor": {
        "url": "https://unpkg.com/@phosphor-icons/core@2.1.1/assets/regular/{name}.svg",
        "local": "/opt/data/icons/phosphor/{name}.svg",
        "license": "MIT",
        "style": "fill (currentColor)",
        "count": 1512,
        "note": "Fill-стиль, 1500+ иконок",
    },
}

# === МАППИНГ: ключевые слова → иконки ===

ICON_MAP = {
    # Навигация
    "меню": [("lucide", "menu"), ("tabler", "menu-2")],
    "menu": [("lucide", "menu"), ("tabler", "menu-2")],
    "крестик": [("lucide", "x"), ("tabler", "x")],
    "close": [("lucide", "x"), ("tabler", "x")],
    "закрыть": [("lucide", "x"), ("tabler", "x")],
    "стрелка вправо": [("lucide", "arrow-right"), ("tabler", "arrow-right")],
    "arrow right": [("lucide", "arrow-right"), ("tabler", "arrow-right")],
    "стрелка влево": [("lucide", "arrow-left"), ("tabler", "arrow-left")],
    "arrow left": [("lucide", "arrow-left"), ("tabler", "arrow-left")],
    "стрелка вверх": [("lucide", "arrow-up"), ("tabler", "arrow-up")],
    "arrow up": [("lucide", "arrow-up"), ("tabler", "arrow-up")],
    "стрелка вниз": [("lucide", "arrow-down"), ("tabler", "arrow-down")],
    "arrow down": [("lucide", "arrow-down"), ("tabler", "arrow-down")],
    "галочка": [("lucide", "check"), ("tabler", "check")],
    "check": [("lucide", "check"), ("tabler", "check")],
    "плюс": [("lucide", "plus"), ("tabler", "plus")],
    "plus": [("lucide", "plus"), ("tabler", "plus")],
    "минус": [("lucide", "minus"), ("tabler", "minus")],
    "minus": [("lucide", "minus"), ("tabler", "minus")],
    "бургер": [("lucide", "menu"), ("tabler", "menu-2")],
    "hamburger": [("lucide", "menu"), ("tabler", "menu-2")],
    # Дом
    "дом": [("lucide", "home"), ("tabler", "home")],
    "home": [("lucide", "home"), ("tabler", "home")],
    "здание": [("tabler", "building"), ("lucide", "building")],
    "building": [("tabler", "building"), ("lucide", "building")],
    "офис": [("tabler", "building"), ("lucide", "building-2")],
    "office": [("tabler", "building"), ("lucide", "building-2")],
    "лестница": [("tabler", "stairs"), ("lucide", "stairs")],
    "stairs": [("tabler", "stairs"), ("lucide", "stairs")],
    "ступеньки": [("tabler", "stairs")],
    "вход": [("lucide", "door-open"), ("tabler", "door")],
    "door": [("lucide", "door-open"), ("tabler", "door")],
    "окно": [("tabler", "window"), ("lucide", "window")],
    "window": [("tabler", "window"), ("lucide", "window")],
    # Контакты
    "телефон": [("lucide", "phone"), ("tabler", "phone")],
    "phone": [("lucide", "phone"), ("tabler", "phone")],
    "звонок": [("lucide", "phone-call"), ("tabler", "phone-call")],
    "call": [("lucide", "phone-call"), ("tabler", "phone-call")],
    "почта": [("lucide", "mail"), ("tabler", "mail")],
    "mail": [("lucide", "mail"), ("tabler", "mail")],
    "email": [("lucide", "mail"), ("tabler", "mail")],
    "чат": [("lucide", "message-circle"), ("tabler", "message-circle")],
    "chat": [("lucide", "message-circle"), ("tabler", "message-circle")],
    "whatsapp": [("tabler", "brand-whatsapp")],
    "telegram": [("tabler", "brand-telegram")],
    "локация": [("lucide", "map-pin"), ("tabler", "map-pin")],
    "location": [("lucide", "map-pin"), ("tabler", "map-pin")],
    "адрес": [("lucide", "map-pin"), ("tabler", "map-pin")],
    "карта": [("lucide", "map"), ("tabler", "map")],
    "map": [("lucide", "map"), ("tabler", "map")],
    # Пользователи
    "пользователь": [("lucide", "user"), ("tabler", "user")],
    "user": [("lucide", "user"), ("tabler", "user")],
    "люди": [("lucide", "users"), ("tabler", "users")],
    "users": [("lucide", "users"), ("tabler", "users")],
    "команда": [("lucide", "users"), ("tabler", "users-group")],
    "team": [("lucide", "users"), ("tabler", "users-group")],
    "профиль": [("lucide", "user-circle"), ("tabler", "user-circle")],
    "profile": [("lucide", "user-circle"), ("tabler", "user-circle")],
    # Бизнес
    "звезда": [("lucide", "star"), ("tabler", "star")],
    "star": [("lucide", "star"), ("tabler", "star")],
    "избранное": [("lucide", "heart"), ("tabler", "heart")],
    "favorite": [("lucide", "heart"), ("tabler", "heart")],
    "настройки": [("lucide", "settings"), ("tabler", "settings")],
    "settings": [("lucide", "settings"), ("tabler", "settings")],
    "поиск": [("lucide", "search"), ("tabler", "search")],
    "search": [("lucide", "search"), ("tabler", "search")],
    "корзина": [("lucide", "shopping-cart"), ("tabler", "shopping-cart")],
    "cart": [("lucide", "shopping-cart"), ("tabler", "shopping-cart")],
    "магазин": [("lucide", "shopping-bag"), ("tabler", "shopping-bag")],
    "shop": [("lucide", "shopping-bag"), ("tabler", "shopping-bag")],
    "группа": [("lucide", "users"), ("tabler", "users")],
    # Медиа
    "камера": [("lucide", "camera"), ("tabler", "camera")],
    "camera": [("lucide", "camera"), ("tabler", "camera")],
    "фото": [("lucide", "image"), ("tabler", "photo")],
    "photo": [("lucide", "image"), ("tabler", "photo")],
    "видео": [("lucide", "video"), ("tabler", "video")],
    "video": [("lucide", "video"), ("tabler", "video")],
    "плей": [("lucide", "play"), ("tabler", "player-play")],
    "play": [("lucide", "play"), ("tabler", "player-play")],
    # Документы
    "файл": [("lucide", "file"), ("tabler", "file")],
    "file": [("lucide", "file"), ("tabler", "file")],
    "документ": [("lucide", "file-text"), ("tabler", "file-text")],
    "document": [("lucide", "file-text"), ("tabler", "file-text")],
    "скачать": [("lucide", "download"), ("tabler", "download")],
    "download": [("lucide", "download"), ("tabler", "download")],
    "загрузить": [("lucide", "upload"), ("tabler", "upload")],
    "upload": [("lucide", "upload"), ("tabler", "upload")],
    # UI
    "инфо": [("lucide", "info"), ("tabler", "info-circle")],
    "info": [("lucide", "info"), ("tabler", "info-circle")],
    "вопрос": [("lucide", "help-circle"), ("tabler", "help-circle")],
    "help": [("lucide", "help-circle"), ("tabler", "help-circle")],
    "предупреждение": [("lucide", "alert-triangle"), ("tabler", "alert-triangle")],
    "warning": [("lucide", "alert-triangle"), ("tabler", "alert-triangle")],
    "ошибка": [("lucide", "alert-circle"), ("tabler", "alert-circle")],
    "error": [("lucide", "alert-circle"), ("tabler", "alert-circle")],
    # Транспорт
    "грузовик": [("lucide", "truck"), ("tabler", "truck")],
    "truck": [("lucide", "truck"), ("tabler", "truck")],
    "доставка": [("lucide", "truck"), ("tabler", "truck-delivery")],
    "delivery": [("lucide", "truck"), ("tabler", "truck-delivery")],
    # Безопасность
    "замок": [("lucide", "lock"), ("tabler", "lock")],
    "lock": [("lucide", "lock"), ("tabler", "lock")],
    "щит": [("lucide", "shield"), ("tabler", "shield")],
    "shield": [("lucide", "shield"), ("tabler", "shield")],
    "ключ": [("lucide", "key"), ("tabler", "key")],
    "key": [("lucide", "key"), ("tabler", "key")],
    # Природа
    "дерево": [("lucide", "tree-pine"), ("tabler", "tree")],
    "tree": [("lucide", "tree-pine"), ("tabler", "tree")],
    "солнце": [("lucide", "sun"), ("tabler", "sun")],
    "sun": [("lucide", "sun"), ("tabler", "sun")],
    "луна": [("lucide", "moon"), ("tabler", "moon")],
    "moon": [("lucide", "moon"), ("tabler", "moon")],
    # Интернет
    "глобус": [("lucide", "globe"), ("tabler", "globe")],
    "globe": [("lucide", "globe"), ("tabler", "globe")],
    "линк": [("lucide", "link"), ("tabler", "link")],
    "link": [("lucide", "link"), ("tabler", "link")],
    # Редактура
    "редактировать": [("lucide", "edit"), ("tabler", "edit")],
    "edit": [("lucide", "edit"), ("tabler", "edit")],
    "удалить": [("lucide", "trash-2"), ("tabler", "trash")],
    "delete": [("lucide", "trash-2"), ("tabler", "trash")],
    "копировать": [("lucide", "copy"), ("tabler", "copy")],
    "copy": [("lucide", "copy"), ("tabler", "copy")],
    # Соцсети
    "instagram": [("tabler", "brand-instagram")],
    "facebook": [("tabler", "brand-facebook")],
    "twitter": [("tabler", "brand-twitter"), ("lucide", "twitter")],
    "youtube": [("tabler", "brand-youtube")],
    "vkontakte": [("tabler", "brand-vk")],
    "vk": [("tabler", "brand-vk")],
    "tiktok": [("tabler", "brand-tiktok")],
    "linkedin": [("tabler", "brand-linkedin")],
}

# === SVG SHAPES (fallback) ===

SVG_SHAPES = {
    "circle": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/></svg>',
    "square": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18"/></svg>',
    "triangle": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 22 22 2 22"/></svg>',
    "house": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12l9-9 9 9"/><path d="M5 10v9a1 1 0 001 1h3v-5h6v5h3a1 1 0 001-1v-9"/></svg>',
    "stairs": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 5h-5v5h-5v5h-5v5h-5"/></svg>',
    "arrow-right": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>',
    "check": '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>',
}

# === СИСТЕМА ВЕСОВ И РЕЙТИНГОВ ===

RATINGS_FILE = f"{ICONS_DIR}/icon-ratings.json"

def load_ratings():
    """Загружает статистику использования иконок."""
    try:
        with open(RATINGS_FILE) as f:
            return json.load(f)
    except:
        return {}

def save_ratings(ratings):
    """Сохраняет статистику."""
    with open(RATINGS_FILE, "w") as f:
        json.dump(ratings, f, indent=2, ensure_ascii=False)

def track_usage(lib, name, query=""):
    """Отмечает использование иконки: +1 к счётчику, обновляет дату."""
    ratings = load_ratings()
    key = f"{lib}/{name}"
    now = datetime.now().isoformat()
    
    if key not in ratings:
        ratings[key] = {
            "uses": 0,
            "rating": 3.0,
            "rating_count": 0,
            "first_used": now,
            "last_used": now,
            "queries": [],
        }
    
    ratings[key]["uses"] += 1
    ratings[key]["last_used"] = now
    if query and query not in ratings[key]["queries"]:
        ratings[key]["queries"].append(query)
        if len(ratings[key]["queries"]) > 20:
            ratings[key]["queries"] = ratings[key]["queries"][-20:]
    
    save_ratings(ratings)
    return ratings[key]

def rate_icon(lib, name, score):
    """Оценить иконку (1-5). Обновляет средний рейтинг."""
    ratings = load_ratings()
    key = f"{lib}/{name}"
    now = datetime.now().isoformat()
    
    if key not in ratings:
        ratings[key] = {"uses": 0, "rating": 0, "rating_count": 0, "first_used": now, "last_used": now, "queries": []}
    
    old_count = ratings[key].get("rating_count", 0)
    old_rating = ratings[key].get("rating", 0)
    
    # EMA: плавное обновление рейтинга
    if old_count == 0:
        ratings[key]["rating"] = float(score)
    else:
        alpha = 0.3  # вес новой оценки
        ratings[key]["rating"] = old_rating * (1 - alpha) + float(score) * alpha
    
    ratings[key]["rating_count"] = old_count + 1
    ratings[key]["last_used"] = now
    
    save_ratings(ratings)
    return ratings[key]

def get_icon_weight(lib, name):
    """Получить вес иконки (0-100) на основе использования и рейтинга."""
    ratings = load_ratings()
    key = f"{lib}/{name}"
    info = ratings.get(key, {})
    
    uses = info.get("uses", 0)
    rating = info.get("rating", 3.0)
    
    # Вес = рейтинг (0-5) * 10 + log2(использования) * 5
    weight = rating * 10 + math.log2(max(uses, 1)) * 5
    return min(weight, 100)

def search_icon_weighted(query, preferred_lib=None):
    """Поиск иконок с сортировкой по весу (рейтинг + популярность)."""
    results = search_icon(query, preferred_lib)
    if not results:
        return results
    
    # Сортируем по весу (убывание)
    weighted = [(lib, name, get_icon_weight(lib, name)) for lib, name in results]
    weighted.sort(key=lambda x: x[2], reverse=True)
    
    return [(lib, name) for lib, name, w in weighted]

def list_top_icons(limit=15):
    """Топ иконок по весу."""
    ratings = load_ratings()
    if not ratings:
        return []
    
    scored = []
    for key, info in ratings.items():
        if "/" in key:
            lib, name = key.split("/", 1)
            weight = get_icon_weight(lib, name)
            scored.append((lib, name, weight, info.get("uses", 0), info.get("rating", 0)))
    
    scored.sort(key=lambda x: x[2], reverse=True)
    return scored[:limit]

# === СЕМАНТИЧЕСКИЙ ПОИСК ПО МЕТАДАННЫМ ===

METADATA_FILE = f"{ICONS_DIR}/metadata/icon-index.json"

def load_metadata():
    """Загружает семантический индекс иконок."""
    try:
        with open(METADATA_FILE) as f:
            return json.load(f)
    except:
        return {}

def semantic_search(query, limit=5):
    """Поиск иконок по семантике: тегам, категориям, ключевым словам, русскому языку.
    
    Ищет: имя файла, теги, категории, русские/английские ключевые слова.
    Пример: 'связь с клиентом' → phone, mail, message-circle (коммуникация)
    """
    metadata = load_metadata()
    if not metadata:
        return search_icon_weighted(query)  # fallback
    
    q = query.lower().strip()
    q_words = set(q.split())
    
    scored = []
    
    for key, info in metadata.items():
        lib = info.get("lib", "")
        name = info.get("name", "")
        score = 0
        
        # 1. Точное совпадение имени
        if q == name:
            score += 100
        elif q in name:
            score += 50
        
        # 2. Совпадение по тегам (самый важный сигнал)
        for tag in info.get("tags", []):
            tag_lower = tag.lower()
            if q == tag_lower:
                score += 40
            elif q in tag_lower:
                score += 20
            # Слова из запроса в тегах
            for w in q_words:
                if len(w) > 2 and w in tag_lower:
                    score += 15
        
        # 3. Совпадение по категории
        cat = info.get("category", "").lower()
        if q == cat:
            score += 30
        elif q in cat:
            score += 15
        
        # 4. Совпадение по ключевым словам (включая русские)
        kw = info.get("keywords", "").lower()
        if q == kw:
            score += 25
        elif q in kw:
            score += 15
        for w in q_words:
            if len(w) > 2 and w in kw:
                score += 10
            # Стемминг: если точное слово не найдено, ищем по корню (первые 4+ буквы)
            elif len(w) >= 4:
                # Проверяем, есть ли в kw слово, начинающееся с первых 4 букв w
                for kw_word in kw.split():
                    if len(kw_word) >= 4 and kw_word[:4] == w[:4]:
                        score += 7
                        break
        
        # 5. Бонус за популярность (только для tie-breaking)
        try:
            ratings = load_ratings()
            rkey = f"{lib}/{name}"
            if rkey in ratings:
                uses = ratings[rkey].get("uses", 0)
                rating = ratings[rkey].get("rating", 3.0)
                score += uses * 0.1 + rating * 0.3
        except:
            pass
        
        if score > 0:
            # Приоритет Lucide и Tabler
            lib_bonus = 5 if lib in ("lucide", "tabler") else 0
            scored.append((lib, name, score + lib_bonus))
    
    # Минимальный порог: если есть semantic score (теги/категории/ключевые слова),
    # отфильтровываем результаты только с popularity
    max_score = max([s for _,_,s in scored]) if scored else 0
    semantic_cutoff = max(3, max_score * 0.15)  # минимум 15% от лучшего
    scored = [(lib, name, s) for lib, name, s in scored if s >= semantic_cutoff]
    
    # Сортируем по убыванию и берём топ
    scored.sort(key=lambda x: x[2], reverse=True)
    
    # Берём топ результатов (разные иконки, без жёсткой дедупликации)
    unique = []
    for lib, name, s in scored[:limit*2]:
        unique.append((lib, name))
        if len(unique) >= limit:
            break
    
    return unique if unique else search_icon_weighted(query)

def search_icon(query, preferred_lib=None):
    q = query.lower().strip()
    if q in ICON_MAP:
        results = ICON_MAP[q]
        if preferred_lib:
            results = [r for r in results if r[0] == preferred_lib] or results
        return results
    matches = []
    for key, icons in ICON_MAP.items():
        if q in key or key in q:
            matches.extend(icons)
    if not matches:
        return [("lucide", q.replace(" ", "-")), ("tabler", q.replace(" ", "-"))]
    return matches[:5]

def download_svg(lib_name, icon_name):
    """Скачать SVG иконку из библиотеки. Сначала проверяет локально."""
    lib = LIBRARIES.get(lib_name)
    if not lib:
        return None, None
    
    # Шаг 1: проверить локально
    local_path = lib.get("local", "").format(name=icon_name)
    if local_path and os.path.exists(local_path) and os.path.getsize(local_path) > 50:
        with open(local_path) as f:
            svg_content = f.read()
        if "<svg" in svg_content:
            return local_path, svg_content
    
    # Шаг 2: скачать с CDN
    url = lib["url"].format(name=icon_name)
    filepath = f"{SVG_DIRS[lib_name]}/{icon_name}.svg"
    result = subprocess.run(
        ["curl", "-sL", "-o", filepath, "--max-time", "10", url],
        capture_output=True, timeout=15
    )
    if result.returncode != 0 or not os.path.exists(filepath):
        return None, None
    size = os.path.getsize(filepath)
    if size < 50:
        os.remove(filepath)
        return None, None
    with open(filepath) as f:
        svg_content = f.read()
    if "<svg" not in svg_content:
        os.remove(filepath)
        return None, None
    return filepath, svg_content

def get_inline_svg(svg_content, size=24):
    """Подготовить SVG для inline-вставки (нужный размер и цвет)."""
    # Заменяем только атрибуты тега <svg>, не stroke-width
    svg = re.sub(r'(<svg[^>]*?)\s+width="\d+"', f'\\1 width="{size}"', svg_content)
    svg = re.sub(r'(<svg[^>]*?)\s+height="\d+"', f'\\1 height="{size}"', svg)
    svg = re.sub(r' class="[^"]*"', '', svg)
    return svg

def list_downloaded():
    icons = []
    for lib_name, lib_dir in SVG_DIRS.items():
        if not os.path.exists(lib_dir):
            continue
        for fname in sorted(os.listdir(lib_dir)):
            if fname.endswith(".svg"):
                fpath = os.path.join(lib_dir, fname)
                icons.append({"lib": lib_name, "name": fname.replace(".svg", ""), "path": fpath, "size": os.path.getsize(fpath)})
    return icons

def draw_fallback(shape_name):
    shape = SVG_SHAPES.get(shape_name.lower())
    if not shape:
        return None
    filename = f"shape_{shape_name}_{uuid.uuid4().hex[:8]}.svg"
    filepath = f"{ICONS_DIR}/custom/{filename}"
    with open(filepath, "w") as f:
        f.write(shape)
    return filepath

# === CLI ===

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="SVG иконки для сайтов")
    parser.add_argument("--search", help="Поиск иконки по ключевым словам")
    parser.add_argument("--lib", default="auto",
                       choices=list(LIBRARIES.keys()) + ["auto"],
                       help="Предпочитаемая библиотека (auto = по приоритету)")
    parser.add_argument("--size", type=int, default=24, help="Размер иконки в px")
    parser.add_argument("--inline", action="store_true", help="Вывести inline SVG")
    parser.add_argument("--save", action="store_true", help="Сохранить SVG локально")
    parser.add_argument("--draw", help="Нарисовать простую SVG фигуру")
    parser.add_argument("--list", action="store_true", help="Список скачанных иконок")
    parser.add_argument("--libs", action="store_true", help="Показать библиотеки")
    parser.add_argument("--rate", nargs=3, metavar=("LIB", "NAME", "SCORE"),
                       help="Оценить иконку (1-5): --rate lucide home 5")
    parser.add_argument("--top", type=int, nargs="?", const=15, metavar="N",
                       help="Топ N иконок по весу")
    parser.add_argument("--stats", metavar="LIB/NAME",
                       help="Статистика иконки: --stats lucide/home")

    args = parser.parse_args()

    if args.libs:
        print("📚 Доступные библиотеки иконок:")
        for name, lib in LIBRARIES.items():
            print(f"\n  {name} ({lib['count']} иконок, {lib['license']})")
            print(f"    Стиль: {lib['style']}")
            print(f"    Пример: {lib['url'].format(name='icon-name')}")
            print(f"    {lib['note']}")
        sys.exit(0)

    if args.list:
        icons = list_downloaded()
        if not icons:
            print("📦 Нет скачанных иконок.")
        else:
            print(f"📦 Всего: {len(icons)} иконок")
            for icon in icons:
                print(f"  [{icon['lib']}] {icon['name']} ({icon['size']}B)")
        sys.exit(0)

    if args.draw:
        filepath = draw_fallback(args.draw)
        if filepath:
            with open(filepath) as f:
                svg = f.read()
            print(f"✅ SVG создана: {filepath}")
            print(f"  {svg}")
        else:
            print(f"❌ Фигура '{args.draw}' неизвестна. Доступны: {', '.join(SVG_SHAPES.keys())}")
        sys.exit(0)

    if args.rate:
        lib, name, score = args.rate
        try:
            score = int(score)
            if score < 1 or score > 5:
                raise ValueError
        except:
            print("❌ Оценка должна быть от 1 до 5")
            sys.exit(1)
        result = rate_icon(lib, name, score)
        print(f"⭐ Оценено: {lib}/{name} = {score}/5")
        print(f"   Средний рейтинг: {result['rating']:.1f}/5 ({result['rating_count']} оценок)")
        sys.exit(0)

    if args.top is not None:
        top = list_top_icons(args.top)
        if not top:
            print("📊 Нет данных. Используйте --search для начала.")
        else:
            print(f"📊 Топ {len(top)} иконок по весу:")
            print(f"  {'#':<3} {'Вес':<6} {'Иконка':<25} {'Исп.'} {'Рейтинг'}")
            for i, (lib, name, weight, uses, rating) in enumerate(top, 1):
                icon_str = f"{lib}/{name}"
                print(f"  {i:<3} {weight:<5.0f} {icon_str:<25} {uses:<4} {rating:.1f}/5")
        sys.exit(0)

    if args.stats:
        if "/" not in args.stats:
            print("❌ Формат: --stats lucide/home (библиотека/имя)")
            sys.exit(1)
        lib, name = args.stats.split("/", 1)
        ratings = load_ratings()
        key = f"{lib}/{name}"
        info = ratings.get(key, {})
        if not info:
            print(f"📭 Нет данных для {key}")
        else:
            w = get_icon_weight(lib, name)
            print(f"📊 Статистика: {key}")
            print(f"  Вес: {w:.0f}/100")
            print(f"  Использований: {info.get('uses', 0)}")
            print(f"  Рейтинг: {info.get('rating', 0):.1f}/5 ({info.get('rating_count', 0)} оценок)")
            print(f"  Первое использование: {info.get('first_used', '-')}")
            print(f"  Последнее: {info.get('last_used', '-')}")
            queries = info.get('queries', [])
            if queries:
                print(f"  Искали по запросам: {', '.join(queries[:5])}")
        sys.exit(0)

    if not args.search:
        parser.print_help()
        sys.exit(1)

    query = args.search
    preferred = None if args.lib == "auto" else args.lib

    print(f"🔍 Поиск иконки: '{query}'")

    # Сначала семантический поиск, затем weighted fallback
    results = semantic_search(query)
    if not results:
        results = search_icon_weighted(query, preferred)
    if not results:
        print("❌ Ничего не найдено.")
        sys.exit(1)
    
    print(f"  Найдено вариантов: {len(results)}")

    downloaded = None
    svg_content = None
    for lib_name, icon_name in results:
        print(f"  → {lib_name}/{icon_name}...", end=" ")
        fp, svg = download_svg(lib_name, icon_name)
        if fp and svg:
            print(f"✅ ({os.path.getsize(fp)//1024}KB)")
            downloaded = fp
            svg_content = svg
            # Отмечаем использование
            track_usage(lib_name, icon_name, query)
            # Показываем вес
            w = get_icon_weight(lib_name, icon_name)
            if w > 30:
                print(f"     Вес: {w:.0f}/100 ⭐")
            break
        else:
            print("❌")

    if not downloaded:
        shape_match = [k for k in SVG_SHAPES if query.lower() in k]
        if shape_match:
            print(f"  Рисую fallback: {shape_match[0]}")
            downloaded = draw_fallback(shape_match[0])
            if downloaded:
                with open(downloaded) as f:
                    svg_content = f.read()
        else:
            print(f"\n❌ Иконка не найдена")
            sys.exit(1)

    if args.inline and svg_content:
        inline = get_inline_svg(svg_content, args.size)
        print(f"\n📄 Inline SVG (size={args.size}):")
        print(inline)

    if downloaded:
        print(f"\n✅ Сохранена: {downloaded} ({os.path.getsize(downloaded)}B)")
        lib_used = Path(downloaded).parent.name
        name_used = Path(downloaded).stem

        print(f"\n📋 HTML:")
        print(f"  <img src=\"/icons/{lib_used}/{name_used}.svg\"")
        print(f"       alt=\"\" width=\"{args.size}\" height=\"{args.size}\">")
