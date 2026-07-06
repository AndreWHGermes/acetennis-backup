# Headroom Proxy — сжатие контекста для Бизнес-Машины

## Что это

[Headroom](https://github.com/headroomlabs-ai/headroom) — прослойка между AI-агентом (Hermes) и LLM (DeepSeek), которая сжимает контекст перед отправкой модели. 60-95% меньше токенов при тех же ответах.

Установлена версия **0.30.0** на порту **8787** (127.0.0.1, только localhost).

## Схема работы

```
Hermes Agent  →  Headroom Proxy (:8787)  →  api.deepseek.com/v1
                    │
                    ├─ SmartCrusher (JSON)
                    ├─ CodeCompressor (AST)
                    └─ Kompress-v2-base (ML)
                    │  Output Shaper (сокращает выход модели)
```

## Установка

```bash
# Войти в нужный venv (headroom установлен в lifeos-bot)
. /opt/data/lifeos-bot/.venv/bin/activate

# Установка
pip install "headroom-ai[proxy]"
# Для ML-сжатия кода: pip install "headroom-ai[proxy,code]"
# Полная: pip install "headroom-ai[proxy,all]"
```

## Конфигурация

Скрипт запуска: `/opt/data/start-headroom-proxy.sh`

```bash
#!/bin/bash
set -o allexport
source /opt/data/.env 2>/dev/null || true
set +o allexport

# DeepSeek как upstream для OpenAI-запросов
export OPENAI_TARGET_API_URL="https://api.deepseek.com/v1"
export HEADROOM_API_KEY="${DEE...port HEADROOM_OUTPUT_SHAPER=1   # сокращает выходные токены
export HEADROOM_VERBOSITY_AUTOTUNE=1  # автонастройка краткости

. /opt/data/lifeos-bot/.venv/bin/activate

exec headroom proxy \
  --port 8787 \
  --host 127.0.0.1 \
  --log-file /opt/data/headroom-proxy.log \
  2>&1
```

**Важно:** `HEADROOM_API_KEY` мапится на `DEEPSEEK_API_KEY` из `.env`. Прокси использует его для аутентификации перед DeepSeek.

## Настройка Hermes

В `/opt/data/home/.hermes/config.yaml` добавлено:

```yaml
model:
  provider: deepseek
  default: deepseek-v4-flash
  base_url: http://127.0.0.1:8787/v1
  api_key: "${DEEPSEEK_API_KEY}"
```

Изменения вступают в силу после `/reset` (новой сессии).

## Запуск

```bash
# Ручной запуск
bash /opt/data/start-headroom-proxy.sh

# Проверка
curl -s http://127.0.0.1:8787/health | python3 -m json.tool

# Проверка что DeepSeek отвечает
curl -s http://127.0.0.1:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer *** \
  -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"Hello"}]}'
```

## Автозапуск (systemd)

Требует `sudo`. Файл: `/etc/systemd/system/headroom-proxy.service`

```ini
[Unit]
Description=Headroom Proxy — Context Compression
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/data
ExecStart=/bin/bash /opt/data/start-headroom-proxy.sh
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable headroom-proxy
sudo systemctl start headroom-proxy
```

## Проверка сжатия

```bash
# Логи сжатия
tail -20 /opt/data/headroom-proxy.log

# Формат лога — JSONL:
# {"input_tokens_original": 4462, "input_tokens_optimized": 3320, ...}
```

**Метрики в логах:**
- `input_tokens_original` — сколько токенов пришло от Hermes
- `input_tokens_optimized` — сколько отправлено DeepSeek после сжатия

## Экономия

| Тип контента | Экономия | По данным |
|-------------|----------|-----------|
| Выводы инструментов (JSON) | 70-90% | Headroom benchmark |
| Код (AST-сжатие) | 60-85% | Headroom benchmark |
| Логи и повторяющийся текст | 50-90% | Headroom benchmark |
| Обычный текст (проза) | 20-30% | Тест на этом сервере |
| Выходные токены (Output Shaper) | ~30% | Headroom benchmark |

## Pitfalls

### Нет автозапуска
Текущий юзер `hermes` (10000) не имеет sudo. После перезагрузки сервера прокси нужно запустить вручную:
```bash
bash /opt/data/start-headroom-proxy.sh
```

### API-ключ
В скрипте `start-headroom-proxy.sh` ключ читается через `source /opt/data/.env`. Если `.env` отсутствует или повреждён — прокси запустится, но ответит 401 на все запросы.

### DeepSeek через OpenAI-совместимый протокол
Прокси использует OpenAI-маршрут для DeepSeek. Если сменить провайдера на Anthropic — нужно менять конфиг прокси (headroom proxy перезапустить с --anthropic-api-url или настроить бэкенд).

### Output Shaper включается отдельно
Переменная `HEADROOM_OUTPUT_SHAPER=1` читается при старте прокси. Без неё модель не получает инструкций быть краткой — только входящее сжатие.

## Релевантные файлы

| Файл | Описание |
|------|----------|
| `/opt/data/start-headroom-proxy.sh` | Скрипт запуска |
| `/opt/data/headroom-proxy.log` | Логи всех запросов с метриками сжатия |
| `/opt/data/home/.hermes/config.yaml` | Конфиг Hermes с base_url → прокси |
| `/opt/data/lifeos-bot/.venv/bin/headroom` | Бинарник headroom |
