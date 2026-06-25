# Image Processing Setup — Референс

## Установленные инструменты

| Инструмент | Статус | Путь |
|---|---|---|
| image-tool | ✅ Работает | `/opt/data/tools/image-tool.py` |
| ComfyUI skill | 📦 Есть (не установлен) | `/opt/data/skills/creative/comfyui/` |
| Pillow/PIL | ❌ Не установлен | — |

## image-tool.py — команды

```bash
# Найти фото по теме (скачать)
python3 /opt/data/tools/image-tool.py --find "wooden stairs modern"

# Получить прямую ссылку для HTML
python3 /opt/data/tools/image-tool.py --find "modern kitchen" --url

# Placeholder-заглушка
python3 /opt/data/tools/image-tool.py --placeholder "Скоро фото" --width 800 --height 600

# Посмотреть скачанные
python3 /opt/data/tools/image-tool.py --list
```

## Источники (chain fallback)

1. **Wikimedia Commons** — реальные фото, поиск по ключевым словам, без API-ключа
2. **picsum.photos** — случайные высококачественные фото (если Wikimedia не дал)
3. **placehold.co** — цветная заглушка с текстом (всегда срабатывает)

## Планы на будущее (когда появятся ключи)

- Unsplash API (50 req/h, лучшее качество)
- Pexels API (200 req/h)
- Pixabay API (5000 req/h)
- HuggingFace Inference API (free AI generation)
- Local ComfyUI (нужен GPU или Comfy Cloud)
