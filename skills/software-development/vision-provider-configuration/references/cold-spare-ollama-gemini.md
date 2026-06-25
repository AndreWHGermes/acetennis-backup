# Cold-Spare Vision Architecture: Ollama + Gemini

## Принцип

На CPU-only сервере vision-модели через Ollama работают неприемлемо медленно (30-60 сек на картинку). Решение: **Gemini 2.5 Flash как основной провайдер, Ollama как холодный резерв**.

```
Дневная работа → Gemini 2.5 Flash (быстро, бесплатно)
Авария (квота/429) → подтянуть модель в Ollama, переключиться
```

## Конфигурация

### Основной — Gemini (всегда активен)

```yaml
auxiliary:
  vision:
    provider: openai
    model: gemini-2.5-flash
    base_url: https://generativelanguage.googleapis.com/v1beta/openai/
    # api_key — из .env (GOOGLE_API_KEY)
```

### Холодный резерв — Ollama (без моделей, только движок)

```yaml
auxiliary:
  vision:
    provider: openai
    model: llava:7b              # или moondream
    base_url: http://172.17.0.1:11434/v1
    api_key: ollama
```

## Процедура переключения на резерв

Когда Gemini выдаёт 429 (квота исчерпана):

```bash
# 1. Скачать модель в Ollama
ssh root@host "docker exec ollama ollama pull moondream"

# 2. Сменить конфиг
hermes config set auxiliary.vision.model moondream
hermes config set auxiliary.vision.base_url http://172.17.0.1:11434/v1
hermes config set auxiliary.vision.api_key ollama

# 3. Сказать пользователю отправить /reset
```

## Экономия диска

Модели не хранятся постоянно — скачиваются по необходимости:

| Модель | Размер | Тип |
|--------|--------|-----|
| moondream | 1.7 GB | Лёгкая, но всё равно медленная на CPU (30-60 сек) |
| llava:7b | 4.7 GB | Тяжёлая, очень медленно на CPU |

Вывод: на CPU-only сервере **не держать модели постоянно**. Только когда Gemini недоступен — скачать moondream (наименьший вес, но всё равно медленно ~30-60 сек на ответ). После использования — удалить, чтобы не занимать место.

```bash
docker exec ollama ollama rm moondream
docker exec ollama ollama rm llava:7b
```

## Почему не удалять Ollama совсем

- Gemini — бесплатный, но с квотой
- Если Google изменит условия — нужна замена
- Если сеть потеряна — локальная модель единственный вариант
- Ollama занимает ~200 MB как образ Docker — ничтожно мало
