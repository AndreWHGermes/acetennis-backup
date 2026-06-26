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

### Gemini 2.5 Flash Lite — запасная модель

Если `gemini-2.5-flash` (основная) вернула 429, попробуй `gemini-2.5-flash-lite`:

```yaml
auxiliary:
  vision:
    provider: openai
    model: gemini-2.5-flash-lite
    base_url: https://generativelanguage.googleapis.com/v1beta/openai/
    api_key: <KEY>
```

Но: **free tier даёт всего 20 запросов/день на ВЕСЬ проект Google Cloud**, не на модель. Когда `gemini-2.5-flash` даёт 429 — обычно и `gemini-2.5-flash-lite` тоже скоро 429. Все модели Gemini под одним проектом бьются в общий лимит.

**Стратегия экономии квоты:**
- Не делать тестовых vision-запросов впустую — каждый запрос сжигает квоту
- Если квота кончилась — ждать ~07:00 UTC (10:00 МСК) до сброса
- Альтернатива: другой Google Cloud проект с отдельной квотой (если есть второй ключ AIza...)
- Или: создать второй Google Cloud проект, включить Gemini API, получить второй ключ

### Gemini Native API Proxy (когда OpenAI endpoint падает)

**Проблема:** OpenAI-совместимый эндпоинт Gemini (`/v1beta/openai/chat/completions`) часто возвращает 503 (overloaded) или не поддерживает `image_url` формат для некоторых моделей. Нативный API (`/v1beta/models/{model}:generateContent`) работает стабильнее.

**Решение:** Локальный прокси-сервер (`gemini-vision-proxy.py`) — принимает OpenAI-формат запросов, конвертирует в Gemini native API, возвращает ответ в OpenAI-формате.

```yaml
# config.yaml — vision через локальный прокси
auxiliary:
  vision:
    provider: openai
    model: gemini-2.5-flash-lite      # или gemini-2.5-flash
    base_url: http://127.0.0.1:8643   # локальный прокси
    api_key: ''                        # ключ читается прокси из .env
```

**Плюсы прокси:**
- Работает когда OpenAI-эндпоинт Gemini недоступен (503)
- Пробует несколько моделей (lite → flash) с ретраем при 503
- Не требует API key в конфиге (читает из .env)

**Минусы:**
- Лишний процесс (нужен supervisor/systemd чтобы не умирал)
- Не решает проблему квоты (20 запросов/день на проект)

**Подробнее:** `scripts/gemini-vision-proxy.py` — исполняемый скрипт прокси. `references/gemini-native-proxy.md` — документация, установка, запуск, автозапуск.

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
| 404 | Модель не найдена | Попробуй другую модель (gemini-2.5-flash-lite, gemini-3.5-flash) |
| 429 | Квота исчерпана | Жди ~24ч или переключи модель (у каждой модели своя квота) |
| 503 | Модель перегружена | Повтори через 1-5 секунд с backoff (1s, 2s, 4s). Если не помогает — пробуй другую модель |

### 4. Проверка доступных моделей

```bash
# Список всех Gemini моделей, доступных по ключу
curl -s "https://generativelanguage.googleapis.com/v1beta/models?key=$GOOGLE_API_KEY" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); [print(m['name']) for m in d.get('models',[]) if 'gemini' in m['name']]"
```

Доступные vision-модели (на июнь 2026):
- `gemini-2.5-flash` — основная, быстрая, 20 запросов/день free
- `gemini-2.5-flash-lite` — облегчённая, может работать когда 2.5-flash в квоте
- `gemini-2.0-flash` — старая, часто 429
- `gemini-3.1-flash-image` — image-оптимизированная
- `gemini-3.5-flash` — новейшая, часто 503 (high demand)
- `gemini-3-pro-preview` — самая мощная, может быть без квоты

Принцип: если одна модель 429 — пробуй другую. Если 503 — ретрай.
| 503 | Модель перегружена | Повтори через 5-10 секунд |

> 📎 Подробности: `references/cold-spare-ollama-gemini.md` — процедура переключения, экономия диска, why-not-remove-ollama

## Диагностика: странная ошибка при вызове vision

Если `vision_analyze` возвращает ошибку:

```
unknown variant `image_url`, expected `text`
```

**Это НЕ ошибка формата запроса.** Это Gemini API вернул HTTP 429 (quota exceeded) или 4xx, но тело ответа не в OpenAI-формате, и Hermes не может его распарсить. Настоящая проблема — квота или недоступность модели, а не формат image_url.

**Что делать при этой ошибке:**

1. Проверить квоту Gemini прямым curl-запросом (см. раздел «Диагностика: vision не работает»)
2. Если 429 — подождать до сброса квоты (~10:00 МСК) или переключить модель
3. Если другая 4xx — проверить ключ и base_url

**Важно:** Gemini 2.5 Flash free tier даёт всего **20 запросов в день**. Этого хватает на час активной работы с картинками. Планировать использование vision экономно.

## Питфоллы

1. **Пустой `api_key: ''` в config.yaml переопределяет реальный ключ из `.env`.** Всегда удаляй пустые `api_key` строки из config.yaml, если ключ задан через .env.

2. **После изменения конфига нужен `/reset` или перезапуск gateway.** Hermes читает auxiliary.vision при создании сессии. Изменения в config.yaml не подхватываются в текущей сессии.

3. **`provider: google` не работает для vision через Hermes.** Используй `provider: openai` с base_url на OpenAI-совместимый эндпоинт (Google Gemini, Ollama, HuggingFace).

4. **HTTP 429 (quota exceeded) ≠ 401 (invalid key).** 429 — квота закончилась, ключ валидный. Всегда проверяй код ответа: 401 = ключ недействителен, 429 = надо другую модель/подождать.

5. **HTTP 503 (model overloaded) — временно.** Повторить через 5-10 секунд. Не менять конфиг.

6. **Ollama на CPU — любая vision-модель медленная.** Даже moondream (1.6 GB) отвечает 30–60 секунд на картинку — неприемлемо для日常工作. На сервере без GPU не рассчитывай на локальные vision-модели как основной вариант. Держи их как холодный резерв (без загруженных моделей) для аварийного переключения, когда облачный API недоступен.

7. **Контейнер Hermes не видит localhost хоста.** Используй `172.17.0.1` (Docker gateway) для доступа к сервисам на хосте.
