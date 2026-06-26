#!/usr/bin/env python3
"""
image-gen.py — Универсальный генератор изображений v1.0
=======================================================
Цепочка приоритетов (бесплатно → платно, экономно):
  1. Wikimedia Commons — реальные фото, бесплатно
  2. Pollinations.ai — AI генерация, бесплатно
  3. HuggingFace Inference — Flux/SDXL, бесплатно (с токеном)
  4. Kie.ai — платно, экономно (твои ключи)

Использование:
  python3 image-gen.py --prompt "деревянная лестница" --category hero
  python3 image-gen.py --prompt "стеклянная лестница" --style photorealistic --size "1200x900"
  python3 image-gen.py --prompt "иконка лестницы" --style icon
  python3 image-gen.py --list
"""

import json, os, sys, subprocess, uuid, re, base64, urllib.request
from pathlib import Path
from urllib.parse import quote
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional

# === КОНФИГУРАЦИЯ ===
IMAGES_DIR = "/opt/data/images"
STYLES_DIR = "/opt/data/image-styles"
STATE_DIR = "/opt/data/state"
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(STYLES_DIR + "/categories", exist_ok=True)
os.makedirs(STYLES_DIR + "/styles", exist_ok=True)

# === ЗАГРУЗКА КЛЮЧЕЙ ===
def load_keys():
    """Загружает ключи из state."""
    keys = {"kie": {}, "hf": None}
    try:
        with open(f"{STATE_DIR}/kie_accounts.json") as f:
            data = json.load(f)
            for acc in data.get("accounts", []):
                name = acc.get("name", "")
                if "Magilan" in name:
                    keys["kie"]["secondary"] = acc["keys"]["standard"]
                    keys["kie"]["webhook_hmac"] = acc["keys"].get("webhook_hmac", "")
                else:
                    keys["kie"]["primary"] = acc["keys"].get("extended", acc["keys"]["standard"])
    except: pass
    try:
        with open(f"{STATE_DIR}/hf_token.json") as f:
            keys["hf"] = json.load(f).get("token")
    except: pass
    return keys

KEYS = load_keys()

# === СТИЛИ И ПРОМПТЫ ===
STYLE_CONFIGS = {
    "photorealistic": {
        "pollinations_suffix": "",
        "pollinations_prefix": "photorealistic, ultra detailed, 4k photography, ",
        "prompt_template": "professional photograph of {prompt}, award winning, soft natural lighting, 8k, highly detailed",
        "kie_model": "google/nano-banana",
        "note": "Фотореализм — для hero-секций, карточек товаров"
    },
    "premium": {
        "pollinations_suffix": "",
        "pollinations_prefix": "luxury, premium quality, elegant, ",
        "prompt_template": "luxury {prompt}, elegant design, premium quality, wide angle, architectural photography",
        "kie_model": "gpt-image-2",
        "note": "Премиум — для сайтов премиум-класса"
    },
    "minimal": {
        "pollinations_suffix": "",
        "pollinations_prefix": "minimalist, clean, white background, ",
        "prompt_template": "minimalist {prompt}, clean design, white background, simple, elegant, product photography",
        "kie_model": "google/nano-banana",
        "note": "Минимализм — для современных интерфейсов"
    },
    "illustration": {
        "pollinations_suffix": "&model=turbo",
        "pollinations_prefix": "digital illustration, vector art style, ",
        "prompt_template": "digital illustration of {prompt}, vector art, flat design, clean lines, professional",
        "kie_model": "gpt-image-2",
        "note": "Иллюстрация — для блогов, статей"
    },
    "icon": {
        "pollinations_suffix": "",
        "pollinations_prefix": "simple icon, flat vector, transparent background, ",
        "prompt_template": "simple flat icon of {prompt}, transparent background, minimalist, vector style, silhouette",
        "kie_model": "google/nano-banana",
        "note": "Иконка — маленькие изображения для UI"
    },
    "background": {
        "pollinations_suffix": "",
        "pollinations_prefix": "seamless texture, abstract background, ",
        "prompt_template": "seamless background texture, {prompt}, gentle gradient, abstract, soft colors",
        "kie_model": "google/nano-banana",
        "note": "Фон — текстуры и паттерны для сайтов"
    }
}

CATEGORY_CONFIGS = {
    "hero": {
        "description": "Главный экран сайта",
        "recommended_style": "photorealistic",
        "default_size": "1400x800",
        "prompt_suffix": "hero banner, wide angle, dramatic lighting"
    },
    "product": {
        "description": "Карточка товара/услуги",
        "recommended_style": "premium",
        "default_size": "800x800",
        "prompt_suffix": "product shot, studio lighting, isolated"
    },
    "blog": {
        "description": "Иллюстрация для статьи",
        "recommended_style": "illustration",
        "default_size": "1200x630",
        "prompt_suffix": "blog illustration, storytelling"
    },
    "icon": {
        "description": "Иконка/символ",
        "recommended_style": "icon",
        "default_size": "512x512",
        "prompt_suffix": ""
    },
    "background": {
        "description": "Фоновое изображение",
        "recommended_style": "background",
        "default_size": "1920x1080",
        "prompt_suffix": "subtle, not distracting"
    },
    "team": {
        "description": "Фото команды/офиса",
        "recommended_style": "photorealistic",
        "default_size": "800x600",
        "prompt_suffix": "professional team, office, casual"
    }
}

# === ЦЕПОЧКА ГЕНЕРАТОРОВ ===

def curl_get(url, timeout=30, output=None):
    """curl GET запрос."""
    cmd = ["curl", "-s", "-L", "--max-time", str(timeout)]
    if output:
        cmd.extend(["-o", output])
    cmd.append(url)
    result = subprocess.run(cmd, capture_output=output is None, text=output is None, timeout=timeout+5)
    return result

def search_wikimedia(query, limit=5):
    """Поиск реальных фото через Wikimedia Commons."""
    search_url = (
        f"https://commons.wikimedia.org/w/api.php?"
        f"action=query&generator=search&gsrsearch={quote(query)}&gsrnamespace=6"
        f"&gsrlimit={limit}&prop=imageinfo&iiprop=url&format=json"
    )
    result = curl_get(search_url)
    if result.returncode != 0: return []
    try:
        data = json.loads(result.stdout)
    except: return []
    images = []
    for pid, page in data.get("query", {}).get("pages", {}).items():
        title = page.get("title", "")
        urls = page.get("imageinfo", [])
        if urls and "url" in urls[0]:
            img_url = urls[0]["url"]
            ext = os.path.splitext(img_url.lower())[1]
            if ext in ['.jpg', '.jpeg', '.png', '.webp']:
                # URL с ограничением размера для быстрой загрузки
                thumb_url = img_url.replace("/commons/", "/commons/thumb/") + "/800px-" + title.replace("File:", "")
                images.append({"title": title.replace("File:", ""), "url": thumb_url, "source": "wikimedia"})
                if len(images) >= limit: break
    return images

def generate_pollinations(prompt, style="photorealistic", size="800x600"):
    """Генерация через Pollinations.ai (бесплатно)."""
    style_config = STYLE_CONFIGS.get(style, STYLE_CONFIGS["photorealistic"])
    full_prompt = f"{style_config['pollinations_prefix']}{prompt}"
    # URL-encode
    encoded = quote(full_prompt[:500])
    width, height = size.split("x") if "x" in size else (800, 600)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&nologo=true"
    
    filename = f"pollinations_{uuid.uuid4().hex[:8]}.jpg"
    filepath = f"{IMAGES_DIR}/{filename}"
    
    result = curl_get(url, timeout=30, output=filepath)
    if result.returncode != 0 or not os.path.exists(filepath) or os.path.getsize(filepath) < 1000:
        if os.path.exists(filepath): os.remove(filepath)
        return None
    
    return {"filepath": filepath, "filename": filename, "source": "pollinations", "style": style, "prompt": full_prompt}

def generate_huggingface(prompt, style="photorealistic", size="1024x1024"):
    """Генерация через HuggingFace Inference API (бесплатно, с токеном)."""
    hf_token = KEYS.get("hf")
    if not hf_token:
        return None
    
    style_config = STYLE_CONFIGS.get(style, STYLE_CONFIGS["photorealistic"])
    full_prompt = f"{style_config['prompt_template'].format(prompt=prompt)}"
    
    # Пробуем Flux, если нет — SDXL
    models = [
        "black-forest-labs/FLUX.1-dev",
        "stabilityai/stable-diffusion-xl-base-1.0"
    ]
    
    for model in models:
        url = f"https://api-inference.huggingface.co/models/{model}"
        req = urllib.request.Request(url, method="POST")
        req.add_header("Authorization", f"Bearer {hf_token}")
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps({"inputs": full_prompt[:500]}).encode()
        req.add_header("X-Use-Cache", "false")
        
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
                ct = resp.headers.get("Content-Type", "")
                if "image" in ct and len(body) > 1000:
                    filename = f"hf_{model.split('/')[-1]}_{uuid.uuid4().hex[:8]}.png"
                    filepath = f"{IMAGES_DIR}/{filename}"
                    with open(filepath, "wb") as f:
                        f.write(body)
                    return {"filepath": filepath, "filename": filename, "source": f"hf_{model.split('/')[-1]}",
                           "style": style, "prompt": full_prompt}
        except urllib.error.HTTPError as e:
            if e.code == 503:
                continue  # model loading, try next
            elif e.code == 429:
                continue  # rate limited
            else:
                continue
        except:
            continue
    
    return None

def generate_kie(prompt, style="photorealistic", size="1024x1024", key_type="primary"):
    """Генерация через Kie.ai playground API (Nano Banana).
    Правильный API (найден на GitHub andrewlwn77/kie-ai-mcp-server):
    POST /api/v1/playground/createTask + GET /api/v1/playground/recordInfo (polling).
    """
    api_key = KEYS.get("kie", {}).get(key_type)
    if not api_key:
        api_key = KEYS.get("kie", {}).get("primary" if key_type == "secondary" else "secondary")
    if not api_key:
        return None
    
    model = STYLE_CONFIGS.get(style, STYLE_CONFIGS["photorealistic"])["kie_model"]
    
    # Определяем размерность для модели
    if "1024" in size or "1400" in size or "1920" in size:
        resolution = "1024x1024"  # Nano Banana default
    else:
        resolution = "1024x1024"
    
    # 1. Создаём задачу
    import urllib.request
    import time
    
    payload = {
        "model": model,
        "input": {
            "prompt": prompt[:1000]  # Nano Banana limit
        }
    }
    
    try:
        req = urllib.request.Request(
            'https://api.kie.ai/api/v1/playground/createTask',
            data=json.dumps(payload).encode(),
            method='POST'
        )
        req.add_header('Authorization', f'Bearer {api_key}')
        req.add_header('Content-Type', 'application/json')
        
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
            if result.get('code') != 200:
                return None
            task_id = result['data'].get('taskId')
            if not task_id:
                return None
    except Exception as e:
        print(f"  ⚠️ Kie.ai createTask error: {e}")
        # Попробовать другой ключ
        fallback_key = KEYS.get("kie", {}).get("secondary" if key_type == "primary" else "primary")
        if fallback_key and fallback_key != api_key:
            return generate_kie(prompt, style, size, 
                              "secondary" if key_type == "primary" else "primary")
        return None
    
    # 2. Polling статуса (до 60 сек)
    for attempt in range(20):
        time.sleep(3)
        try:
            req = urllib.request.Request(
                f'https://api.kie.ai/api/v1/playground/recordInfo?taskId={task_id}',
                method='GET'
            )
            req.add_header('Authorization', f'Bearer {api_key}')
            
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
                state = data.get('data', {}).get('state', '')
                
                if state == 'success':
                    result_json = json.loads(data['data']['resultJson'])
                    image_urls = result_json.get('resultUrls', [])
                    if not image_urls:
                        return None
                    
                    image_url = image_urls[0]
                    filename = f"kie_{model.split('/')[-1]}_{uuid.uuid4().hex[:8]}.png"
                    filepath = f"{IMAGES_DIR}/{filename}"
                    
                    # Скачиваем изображение через curl (CDN блокирует urllib)
                    import subprocess
                    dl_cmd = [
                        "curl", "-sL", "-o", filepath,
                        "-H", "User-Agent: Mozilla/5.0",
                        "-H", "Referer: https://api.kie.ai/",
                        "--max-time", "30",
                        image_url
                    ]
                    subprocess.run(dl_cmd, timeout=35)
                    
                    if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
                        return {"filepath": filepath, "filename": filename, "source": f"kie_{model.split('/')[-1]}",
                               "style": style, "prompt": prompt}
                    return None
                    
                elif state == 'FAILED':
                    print(f"  ⚠️ Kie.ai task FAILED")
                    return None
                # else: still 'waiting' or 'processing', continue polling
        except Exception as e:
            if attempt > 10:  # After 30+ sec, give up
                print(f"  ⚠️ Kie.ai polling error: {e}")
                return None
            continue
    
    return None

def generate_image(prompt, category="hero", style=None, size=None, force_source=None):
    """
    Универсальная генерация: цепочка приоритетов.
    Возвращает: {filepath, filename, source, style, prompt} или None
    """
    # Определяем параметры
    cat_config = CATEGORY_CONFIGS.get(category, CATEGORY_CONFIGS["hero"])
    if not style:
        style = cat_config["recommended_style"]
    if not size:
        size = cat_config["default_size"]
    
    # Расширяем промпт
    full_prompt = f"{prompt}, {cat_config['prompt_suffix']}" if cat_config['prompt_suffix'] else prompt
    
    # Цепочка приоритетов
    result = None
    
    if force_source == "wikimedia" or (not force_source):
        # Шаг 1: Wikimedia Commons (реальные фото, бесплатно)
        wikimedia_results = search_wikimedia(prompt, limit=3)
        if wikimedia_results:
            img = wikimedia_results[0]
            filename = f"wikimedia_{uuid.uuid4().hex[:8]}.jpg"
            filepath = f"{IMAGES_DIR}/{filename}"
            dl = curl_get(img["url"], timeout=20, output=filepath)
            if dl.returncode == 0 and os.path.getsize(filepath) > 1000:
                result = {"filepath": filepath, "filename": filename, "source": "wikimedia",
                         "style": "real_photo", "prompt": prompt, "title": img["title"]}
    
    if not result and (force_source == "pollinations" or (not force_source)):
        # Шаг 2: Pollinations.ai (AI генерация, бесплатно)
        result = generate_pollinations(full_prompt, style, size)
    
    if not result and (force_source == "huggingface" or (not force_source)):
        # Шаг 3: HuggingFace Inference (бесплатно, с токеном) — Flux/SDXL
        result = generate_huggingface(full_prompt, style, size)
    
    if not result and (force_source == "kie" or (not force_source)):
        # Шаг 3: Kie.ai (платно, экономно)
        # Пока резервируем - вернём инструкцию для ручного запуска
        result = generate_kie(full_prompt, style, size)
    
    # Если ничего не вышло — placehold.co заглушка
    if not result:
        width, height = size.split("x") if "x" in size else (800, 600)
        placeholder_text = quote(prompt[:50])
        filename = f"placeholder_{uuid.uuid4().hex[:8]}.png"
        filepath = f"{IMAGES_DIR}/{filename}"
        curl_get(f"https://placehold.co/{width}x{height}/EEE/999?text={placeholder_text}", timeout=10, output=filepath)
        if os.path.exists(filepath):
            result = {"filepath": filepath, "filename": filename, "source": "placeholder",
                     "style": "placeholder", "prompt": prompt}
    
    # Сохраняем в реестр
    if result:
        registry_file = f"{IMAGES_DIR}/images.json"
        try:
            with open(registry_file) as f:
                raw = json.load(f)
            # Support both list and dict formats
            if isinstance(raw, dict):
                registry = raw.get("images", [])
            else:
                registry = raw
        except:
            registry = []
        registry.append({
            "filename": result["filename"],
            "source": result["source"],
            "style": result.get("style", ""),
            "prompt": prompt,
            "category": category,
            "created_at": datetime.now().isoformat()
        })
        # Оставляем только последние 100 записей
        registry = registry[-100:]
        with open(registry_file, "w") as f:
            json.dump(registry, f, indent=2, ensure_ascii=False)
    
    return result

def list_images():
    """Список сгенерированных изображений."""
    registry_file = f"{IMAGES_DIR}/images.json"
    try:
        with open(registry_file) as f:
            return json.load(f)
    except:
        return []

def save_style_entry(category, prompt, rating=3, notes=""):
    """Сохранить удачный промпт в style library."""
    filepath = f"{STYLES_DIR}/categories/{category}.json"
    try:
        with open(filepath) as f:
            entries = json.load(f)
    except:
        entries = []
    
    entry = {
        "prompt": prompt,
        "rating": rating,
        "notes": notes,
        "created_at": datetime.now().isoformat()
    }
    entries.append(entry)
    # Keep last 50
    entries = entries[-50:]
    with open(filepath, "w") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    return True


# === CLI ===
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Универсальный генератор изображений")
    parser.add_argument("--prompt", help="Описание изображения")
    parser.add_argument("--category", default="hero", choices=list(CATEGORY_CONFIGS.keys()),
                       help="Категория использования")
    parser.add_argument("--style", choices=list(STYLE_CONFIGS.keys()),
                       help="Стиль изображения")
    parser.add_argument("--size", help="Размер (напр. 1200x900)")
    parser.add_argument("--source", choices=["wikimedia", "pollinations", "kie"],
                       help="Принудительный источник")
    parser.add_argument("--save-style", action="store_true",
                       help="Сохранить промпт в библиотеку стилей")
    parser.add_argument("--rating", type=int, default=3,
                       help="Оценка промпта (1-5)")
    parser.add_argument("--list", action="store_true", help="Список изображений")
    parser.add_argument("--styles", action="store_true", help="Показать доступные стили")
    
    args = parser.parse_args()
    
    if args.list:
        imgs = list_images()
        if not imgs:
            print("📸 Нет изображений в реестре.")
        else:
            print(f"📸 Всего: {len(imgs)} изображений")
            for img in imgs[-10:]:
                print(f"  [{img['source']}] {img['filename']} — {img['prompt'][:60]}")
        sys.exit(0)
    
    if args.styles:
        print("🎨 Доступные стили:")
        for s, cfg in STYLE_CONFIGS.items():
            print(f"  {s}: {cfg['note']}")
        print("\n📂 Категории:")
        for c, cfg in CATEGORY_CONFIGS.items():
            print(f"  {c}: {cfg['description']} (рекомендуемый стиль: {cfg['recommended_style']})")
        sys.exit(0)
    
    if not args.prompt:
        parser.print_help()
        sys.exit(1)
    
    print(f"🎨 Генерация: {args.prompt}")
    print(f"📂 Категория: {args.category}, Стиль: {args.style or 'auto'}, Размер: {args.size or 'auto'}")
    
    result = generate_image(args.prompt, args.category, args.style, args.size, args.source)
    
    if result and result.get("filepath"):
        size_kb = os.path.getsize(result["filepath"]) // 1024
        print(f"\n✅ Готово!")
        print(f"  Источник: {result['source']}")
        print(f"  Файл: {result['filepath']} ({size_kb}KB)")
        print(f"  Промпт: {result.get('prompt', '')[:100]}")
        
        if args.save_style:
            save_style_entry(args.category, args.prompt, args.rating)
            print(f"  💾 Промпт сохранён в библиотеку стилей")
    else:
        print(f"\n❌ Не удалось сгенерировать изображение")
        print(f"  Использована заглушка (placeholder)")
