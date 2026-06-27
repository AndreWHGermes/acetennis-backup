---
name: vision-provider-configuration
description: Настройка вспомогательной vision-модели для Hermes Agent. Google Gemini (через OpenAI-совместимый API), Ollama (локальные модели — медленно на CPU), и решение проблем (квоты, таймауты, формат запросов).
---

# Vision Provider Configuration for Hermes

Настройка `auxiliary.vision` в `config.yaml` для анализа изображений (скриншотов) в Hermes Agent.

## Установка через CLI (предпочтительно)

Вместо ручного редактирования config.yaml:

```bash
hermes config set auxiliary.vision.provider openai
hermes config set auxiliary.vision.model "gemini-2.5-flash"
hermes config set auxiliary.vision.base_url "https://generativelanguage.googleapis.com/v1beta/openai/"
hermes config set auxiliary.vision.api_key "AIza..."
```

После изменений — `/reset` для применения в текущем диалоге.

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
- Free tier Gemini — **20 запросов/день на ВЕСЬ Google Cloud проект**, не на модель
- Если одна кончилась — другие модели того же проекта тоже скоро кончатся
- Квота обновляется ~полночь по тихоокеанскому времени (UTC-7)

**Стратегия обхода квоты — несколько проектов/ключей (бесплатно):**
Вместо платного API (Qwen и т.п.) — создать несколько Google Cloud проектов на одном аккаунте Google. Каждый проект — отдельная квота 20 запросов/день. 3-5 проектов = 60-100 vision-запросов/день бесплатно.

```
Проект 1 → ключ AIza...aaa → квота 20/день
Проект 2 → ключ AIza...bbb → квота 20/день
Проект 3 → ключ AIza...ccc → квота 20/день
```

Как сделать:
1. Зайти на https://aistudio.google.com/apikey
2. Нажать «Create API Key» → «Create new project» (создаёт новый проект)
3. Повторить 2-3 раза — получить N ключей от N разных проектов
4. При 429 на первом ключе — переключить config.yaml на следующий
5. `/reset` — продолжать работу

**Формат ключа:**\n- Классический Gemini API ключ: `AIza...` (из AI Studio)\n- Также работают ключи Google Cloud API с префиксом `AQ.Ab8...` (из Google Cloud Console, если включён Gemini API)\n- **Признак работоспособности — не префикс, а ответ API.** Тестировать: `curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$KEY" -H "Content-Type: application/json" -d '{"contents":[{"parts":[{"text":"hi"}]}]}'` — если вернул `{"candidates":[...]}`, ключ работает независимо от формата.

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

### 4. Alibaba Cloud DashScope — Qwen VL (платная, без квоты)

**Когда нужен:** Gemini в квоте (429), а vision-функция нужна прямо сейчас.
**Что это:** API Alibaba Cloud Model Studio (DashScope/百炼) — OpenAI-совместимый эндпоинт, плата за токены.

**Актуальные модели (июнь 2026):**

| Модель | Описание |
|--------|----------|
| `qwen3-vl-plus` | Vision-language, spatial reasoning, 1M контекст |
| `qwen3.5-omni-plus` | Полная мультимодальность (текст+изображение+аудио) |

> Старая модель `qwen-vl-max` заменена на `qwen3-vl-plus`. В HuggingFace лежит Qwen-VL-7B (open-source, нужен GPU).

```yaml
auxiliary:
  vision:
    provider: openai
    model: qwen3-vl-plus              # или qwen3.5-omni-plus
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    api_key: sk-xxxx...               # DashScope API key
```

**Цены (примерные, за 1k токенов):**
- Input: ¥0.003 (~$0.0004)
- Output: ¥0.012 (~$0.0017)
- Одна картинка (224×224) ≈ 258 токенов → ~$0.0001

**Получение ключа:**
1. Зарегистрироваться на [bailian.console.aliyun.com](https://bailian.console.aliyun.com)
2. Создать API-ключ DashScope (sk-...)
3. Новым пользователям дают бесплатные токены (~1M токенов)

**Как отличить open-source от API:**
- HuggingFace → open-source модель, требует GPU для запуска
- DashScope/百炼 → API, платишь за вызовы
- Qwen-VL (HF: `Qwen/Qwen-VL`) = 7B open-source
- Qwen-VL-Max / Qwen3-VL-Plus = API на DashScope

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

## Отслеживание остатка квоты (usage tracker)

Gemini free tier не отдаёт остаток по квоте через API. Для отслеживания — локальный счётчик:

```bash
python3 /opt/data/scripts/vision-counter.py use     # +1 запрос, показать остаток
python3 /opt/data/scripts/vision-counter.py check   # просто показать остаток
```

Счётчик файловый, сбрасывается каждый день. Лимит: 30 запросов/день.

> 📎 `scripts/vision-counter.py` — исполняемый скрипт счётчика.
> 📎 `references/vision-usage-counter.md` — детали работы и расширения.

## Рекомендуемая архитектура: Cold-Spare

На серверах без GPU используй Gemini 2.5 Flash как основной провайдер, а Ollama держи как «холодный резерв» — движок без моделей. Модели скачиваются только когда Gemini недоступен (квота 429).

## Диагностика: vision не работает

Если `browser_vision` возвращает ошибку 404, 401, или пустой ответ:

### 1. Проверь валидность ключа

**Проверка что ключ реально работает (независимо от префикса AIza/AQ):**
```bash
# Быстрый тест — вернёт ответ, если ключ валидный
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents": [{"parts":[{"text":"hi"}]}]}'
# Ожидаемый ответ: {"candidates":[...]} — ключ работает
# Если {"error":...} — ключ невалидный / квота кончилась / не тот формат
```

### 3. Типичные коды ошибок

| Код | Причина | Действие |
|-----|---------|----------|
| 401 | Невалидный ключ | Проверить прямым curl: `curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$KEY" -H "Content-Type: application/json" -d '{"contents":[{"parts":[{"text":"hi"}]}]}'`. Если ошибка — ключ истёк или Gemini API не включён для проекта. Перевыпустить в AI Studio |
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

**Две возможные причины:**

1. **Gemini API вернул ошибку** (429 quota exceeded, 401 invalid key, 503 overloaded) — тело ответа не в OpenAI-формате, Hermes не может распарсить. Проверить прямым curl-запросом к native Gemini API.

2. **base_url указывает на неработающий локальный прокси** — если `base_url: http://127.0.0.1:8643`, а proxy-скрипт не запущен, curl возвращает ошибку соединения, которая тоже парсится как "unknown variant". Проверить: `curl -s http://127.0.0.1:8643` — должен ответить, а не висеть/отваливаться.

**Что делать:**

1. Проверить, какой base_url в config.yaml: `grep -A2 'base_url' /opt/data/config.yaml | grep vision -A3`
2. Если указан `127.0.0.1:8643` — убедиться что gemini-vision-proxy запущен (systemctl status gemini-vision-proxy)
3. Лучше: переключиться на прямой OpenAI-совместимый эндпоинт Google вместо локального прокси:

**Важно:** Gemini 2.5 Flash free tier даёт всего **20 запросов в день**. Этого хватает на час активной работы с картинками. Планировать использование vision экономно.

## Питфоллы

1. **Пустой `api_key: ''` в config.yaml переопределяет реальный ключ из `.env`.** Всегда удаляй пустые `api_key` строки из config.yaml, если ключ задан через .env.

2. **После изменения конфига нужен `/reset` или перезапуск gateway.** Hermes читает auxiliary.vision при создании сессии. Изменения в config.yaml не подхватываются в текущей сессии.

3. **`provider: google` не работает для vision через Hermes.** Используй `provider: openai` с base_url на OpenAI-совместимый эндпоинт (Google Gemini, Ollama, HuggingFace).

4. **HTTP 429 (quota exceeded) ≠ 401 (invalid key).** 429 — квота закончилась, ключ валидный. Всегда проверяй код ответа: 401 = ключ недействителен, 429 = надо другую модель/подождать.

5. **HTTP 503 (model overloaded) — временно.** Повторить через 5-10 секунд. Не менять конфиг.

6. **Ollama на CPU — любая vision-модель медленная.** Даже moondream (1.6 GB) отвечает 30–60 секунд на картинку — неприемлемо для日常工作. На сервере без GPU не рассчитывай на локальные vision-модели как основной вариант. Держи их как холодный резерв (без загруженных моделей) для аварийного переключения, когда облачный API недоступен.

7. **Контейнер Hermes не видит localhost хоста.** Используй `172.17.0.1` (Docker gateway) для доступа к сервисам на хосте.

8. **Локальный proxy (`127.0.0.1:8643`) не запущен — ошибка "unknown variant `image_url`".** Если `base_url: http://127.0.0.1:8643`, а gemini-vision-proxy не запущен (нет systemd unit / упал процесс), Hermes получает ошибку соединения и выдаёт ту же ошибку, что и при 429. Диагностика: `curl -s http://127.0.0.1:8643` — должен ответить. Решение: переключиться на прямой Google OpenAI-эндпоинт или запустить прокси.

9. **После переноса ключа из .env в config.yaml (api_key) — удалить дублирующие строки из .env.** Hermes читает api_key из config.yaml в приоритете над .env. Но если оставить дубли в .env, при отладке легко запутаться, какой из них реально используется.
