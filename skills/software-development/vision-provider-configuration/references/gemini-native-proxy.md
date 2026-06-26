# Gemini Native API Proxy — когда OpenAI endpoint падает

## Когда нужен прокси

OpenAI-совместимый эндпоинт Gemini (`/v1beta/openai/chat/completions`) часто возвращает 503 (overloaded) для моделей вроде `gemini-2.5-flash-lite`. Нативный API (`/v1beta/models/{model}:generateContent`) работает стабильнее, но Hermes умеет слать vision-запросы только в OpenAI-формате.

**Решение:** Локальный прокси на Python — конвертирует OpenAI-формат в Gemini native API.

## Прокси

Файл: `/opt/data/tools/gemini-vision-proxy.py`

Ключевые фичи реализации:
1. Конвертирует OpenAI `image_url` формат → Gemini `inline_data`
2. **Ретраит 503 ошибки с backoff** (1s, 2s, 4s) — модель может быть временно перегружена
3. **Falls back через список моделей**: `gemini-2.5-flash-lite` → `gemini-2.5-flash`
4. При 429 (quota) сразу переключает модель, не тратя время на ретраи
5. Читает `GOOGLE_API_KEY` из env (не требует ключа в конфиге Hermes)

## Запуск

```bash
# Через Python subprocess с полным env из .env
source /opt/hermes/.venv/bin/activate
python3 -c "
import subprocess, os
env = os.environ.copy()
with open('/opt/data/.env') as f:
    for line in f:
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1)
            env[k] = v.strip('\"\\'')
proc = subprocess.Popen(
    ['python3', '/opt/data/tools/gemini-vision-proxy.py'],
    env=env,
    stdout=open('/tmp/vision-proxy.log','w'),
    stderr=subprocess.STDOUT
)
print(f'Proxy PID: {proc.pid}')
"

# Проверка
cat /tmp/vision-proxy.log
# Должен быть: "Gemini Vision Proxy on http://127.0.0.1:8643"
```

## Конфигурация Hermes

```yaml
auxiliary:
  vision:
    provider: openai
    model: gemini-2.5-flash-lite
    base_url: http://127.0.0.1:8643
    api_key: ''
```

## Как это работает (детали конвертации)

### Запрос (OpenAI → Gemini native)

Hermes шлёт в OpenAI-формате:
```json
{"messages": [{"content": [{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,..."}}]}]}
```

Прокси конвертирует в Gemini native:
```json
{"contents": [{"parts": [{"inline_data": {"mime_type":"image/jpeg","data":"base64..."}}]}]}
```

### Ответ (Gemini native → OpenAI)

Gemini возвращает:
```json
{"candidates": [{"content": {"parts": [{"text": "..."}]}}]}
```

Прокси конвертирует в:
```json
{"choices": [{"message": {"content": "..."}}]}
```

## Стратегия ретраев и fallback

```
for each model in [requested, ...fallbacks]:
    for retry in 0, 1, 2:
        try:
            call Gemini native API
            if success -> return
        except HTTP 503 (overloaded):
            sleep(2^retry seconds)  # 1s, 2s, 4s
            continue retry
        except HTTP 429 (quota):
            break  # переключить модель, не ретраить
        except other error:
            break  # переключить модель
    continue to next model
```

## Ограничения

- **Квота:** Бесплатный Gemini — 20 запросов/день на весь проект (~1000 запросов на модель). Прокси не увеличивает квоту.
- **Lite модель тоже имеет квоту:** после исчерпания `gemini-2.5-flash-lite` тоже возвращает 429. Тогда и flash тоже 429.
- **Квота сбрасывается ~07:00 UTC** (~10:00 МСК).
- **Прокси — single point of failure.** Если упал, vision ломается до перезапуска.

## Мониторинг

```bash
# Лог прокси
cat /tmp/vision-proxy.log | grep "VISION PROXY"

# Пример вывода при проблемах:
# [VISION PROXY] gemini-2.5-flash-lite: HTTP 503 - overloaded (ретрай)
# [VISION PROXY] gemini-2.5-flash: HTTP 429 - quota exceeded
# [VISION PROXY] gemini-2.5-flash-lite: HTTP 429 - quota exceeded
```
