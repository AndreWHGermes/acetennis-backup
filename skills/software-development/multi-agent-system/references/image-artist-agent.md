# Image Artist Agent — Интеграция в мультиагентную систему

Создан: 25.06.2026

## Профиль

- **Профиль:** `/opt/data/profiles/image-artist/SOUL.md`
- **Инструмент:** `/opt/data/tools/image-gen.py`
- **Векторные веса:** добавлен в `agent-vectors.json` + `vector-vote.py`
- **Pipeline:** добавлен в `pipeline-builder.py` (этап «Изображения»)

## Место в pipeline

```
BA → Scout → Growth → Designer 
                     ↓
              🎭 Image Artist — создаёт картинки
                     ↓
              Chief — вставляет в вёрстку
                     ↓
              Critic — проверяет
```

Источник изображений выбирается по приоритету:
1. **Wikimedia Commons** — реальные фото, бесплатно
2. **Pollinations.ai** — AI-генерация, бесплатно (HTTP 200, ключ не нужен)
3. **Kie.ai** — платно, экономно (~$0.03-0.08/карт)

## Ключи Kie.ai

Два аккаунта (см. `/opt/data/state/kie_accounts.json` и vault):
1. **Андрей Вишняков** (anres87@gmail.com) — 92.5 credits + extended key
2. **Magilan SS** (magilanss80@gmail.com) — 80 credits + webhook HMAC

API: `https://api.kie.ai`, эндпоинт: `POST /api/v1/generate` (асинхронный, нужен callback URL)

## Команды

```bash
# Генерация (авто-выбор источника)
python3 /opt/data/tools/image-gen.py --prompt "стеклянная лестница хай-тек" --category hero

# Стиль и размер
python3 /opt/data/tools/image-gen.py --prompt "..." --style premium --size "1200x900"

# Принудительный источник
python3 /opt/data/tools/image-gen.py --prompt "..." --source wikimedia

# Список изображений
python3 /opt/data/tools/image-gen.py --list

# Доступные стили
python3 /opt/data/tools/image-gen.py --styles
```

## Prompt Engineering

Хороший промпт содержит: объект, материалы, окружение, освещение, стиль, качество.

| Стиль | Для чего | Пример префикса |
|---|---|---|
| photorealistic | Hero-секции, фото товаров | "professional photograph of ..." |
| premium | Премиум-сайты | "luxury ... elegant design" |
| minimal | Современные интерфейсы | "minimalist ... clean design" |
| illustration | Блоги, статьи | "digital illustration of ..." |
| icon | UI-элементы | "simple flat icon of ..." |
| background | Фоны сайта | "seamless background texture ..." |

## Style Library

Удачные промпты сохраняются в `/opt/data/image-styles/categories/<category>.json`.
