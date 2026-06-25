---
name: vision-provider-configuration
description: Настройка вспомогательной vision-модели для Hermes Agent. Google Gemini (через OpenAI-совместимый API), Ollama (локальные модели — медленно на CPU), и решение проблем (квоты, таймауты, формат запросов).
---

# Vision Provider Configuration for Hermes

Настройка `auxiliary.vision` в `config.yaml` для анализа изображений (скриншотов) в Hermes Agent.

## Структура конфига

```yaml
auxiliary:
  vision:
    provider: openai        # openai (для Gemini/Ollama) или google
    model: gemini-2.5-flash  # модель
    base_url: <endpoint>     # API endpoint
    api_key: <key>           # ключ API
```

## Варианты провайдеров

### 1. Google Gemini 2.5 Flash (рекомендуется — быстрый, бесплатный)

Использовать **OpenAI-совместимый эндпоинт** Google, т.к. Hermes шлёт запросы в OpenAI-формате (`image_url`), который Gemini понимает только через /openai/ подпуть.

```yaml
auxiliary:
  vision:
    provider: openai
    model: gemini-2.5-flash
    base_url: https://generativelanguage.googleapis.com/v1beta/openai/
    api_key: <KEY_AIza...>
```

**Проверка модели:**
```bash
# Текстовый запрос (проверить квоту)
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents": [{"parts":[{"text":"hi"}]}]}'

# Vision с изображением
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $KEY" \
  -d '{"model":"gemini-2.5-flash","messages":[{"role":"user","content":[{"type":"text","text":"Describe"},{"type":"image_url","image_url":{"url":"data:image/png;base64,'$(base64 -w0 /tmp/test.png)'"}}]}]}'
```

**Квоты бесплатного тарифа:**
- У каждой модели Gemini **своя квота**
- `gemini-2.0-flash` — 1500 запросов/день, популярная, квота часто исчерпана
- `gemini-2.5-flash` — новее, квота обычно есть, когда на 2.0-flash уже 429
- `gemini-2.5-flash-lite` — ещё одна модель с отдельной квотой
- Если на старой модели 429 — всегда пробовать более новую модель, не сдаваться
- Квота обновляется ~полночь по тихоокеанскому времени (UTC-7)

### 2. Ollama (локально на сервере, безлимитно)

Запустить Ollama в Docker на сервере, скачать лёгкую vision-модель.

```bash
# Запуск Ollama
docker run -d --restart unless-stopped -p 11434:11434 --name ollama ollama/ollama

# Выбор модели (от лёгкой к тяжёлой):
docker exec ollama ollama pull moondream       # 1.6 GB — тоже медленно на CPU
docker exec ollama ollama pull llava:7b         # 4.7 GB — медленно на CPU
docker exec ollama ollama pull llama3.2-vision  # 7+ GB — тяжело для CPU
```

**Важно:** На CPU (без GPU) ЛЮБАЯ vision-модель работает неприемлемо медленно — 30–60 секунд на картинку. Даже moondream (1.6 GB) неюзабельна для реальной работы. Не рассчитывай на локальную CPU-модель как основной вариант.

**Удаление моделей из Ollama в Docker (освобождение места):**
```bash
docker exec ollama ollama rm moondream    # -1.7 GB
docker exec ollama ollama rm llava:7b     # -4.7 GB
# Проверка оставшихся моделей:
docker exec ollama ollama list
```

Конфиг Hermes:
```yaml
auxiliary:
  vision:
    provider: openai
    model: moondream          # или llava:7b
    base_url: http://<host>:11434/v1
    api_key: ollama           # любое значение, Ollama не проверяет
```

### 3. HuggingFace Inference API (бесплатно, без ключа)

```yaml
auxiliary:
  vision:
    provider: openai
    model: microsoft/Florence-2-large
    base_url: https://api-inference.huggingface.co/models/
    api_key: <optional>
```

## Рекомендуемая архитектура: Cold-Spare

На серверах без GPU используй Gemini 2.5 Flash как основной провайдер, а Ollama держи как «холодный резерв» — движок без моделей. Модели скачиваются только когда Gemini недоступен (квота 429).

## Диагностика: vision не работает

Если `browser_vision` возвращает ошибку 404, 401, или пустой ответ:

### 1. Проверь ключ API
```bash
# В контейнере Hermes:
cat /opt/data/home/.env | grep GOOGLE_API_KEY
# Если пусто — ключ пропал. Добавь в .env:
echo 'GOOGLE_API_KEY=AIza...' >> /opt/data/home/.env
```

Ключ может быть:
- `AIza...` — стандартный ключ Google AI Studio
- `AQ...` — OAuth-токен (альтернативный формат, тоже работает)

### 2. Проверь доступность Gemini
```bash
# Текстовый запрос (быстрая проверка квоты)
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents": [{"parts":[{"text":"hi"}]}]}'
```

### 3. Типичные коды ошибок
| Код | Причина | Действие |
|-----|---------|----------|
| 401 | Невалидный ключ | Проверь .env, перезагрузи gateway |
| 404 | Модель не найдена | Попробуй другую модель (gemini-2.5-flash-lite) |
| 429 | Квота исчерпана | Жди ~24ч или переключи модель |
| 503 | Модель перегружена | Повтори через 5-10 секунд |

> 📎 Подробности: `references/cold-spare-ollama-gemini.md` — процедура переключения, экономия диска, why-not-remove-ollama

## Питфоллы

1. **Пустой `api_key: ''` в config.yaml переопределяет реальный ключ из `.env`.** Всегда удаляй пустые `api_key` строки из config.yaml, если ключ задан через .env.

2. **После изменения конфига нужен `/reset` или перезапуск gateway.** Hermes читает auxiliary.vision при создании сессии. Изменения в config.yaml не подхватываются в текущей сессии.

3. **`provider: google` не работает для vision через Hermes.** Используй `provider: openai` с base_url на OpenAI-совместимый эндпоинт (Google Gemini, Ollama, HuggingFace).

4. **HTTP 429 (quota exceeded) ≠ 401 (invalid key).** 429 — квота закончилась, ключ валидный. Всегда проверяй код ответа: 401 = ключ недействителен, 429 = надо другую модель/подождать.

5. **HTTP 503 (model overloaded) — временно.** Повторить через 5-10 секунд. Не менять конфиг.

6. **Ollama на CPU — любая vision-модель медленная.** Даже moondream (1.6 GB) отвечает 30–60 секунд на картинку — неприемлемо для日常工作. На сервере без GPU не рассчитывай на локальные vision-модели как основной вариант. Держи их как холодный резерв (без загруженных моделей) для аварийного переключения, когда облачный API недоступен.

7. **Контейнер Hermes не видит localhost хоста.** Используй `172.17.0.1` (Docker gateway) для доступа к сервисам на хосте.
