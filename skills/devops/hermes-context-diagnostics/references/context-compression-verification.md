# Context Compression Verification

## Когда использовать

Когда пользователь спрашивает про экономию токенов, работу системы сжатия контекста, или установленный «софт для снижения расходов» на API нейросетей.

## Две разные системы компрессии в Hermes

### 1. Встроенная компрессия (`config.yaml → compression:`)

```yaml
compression:
  enabled: true               # включена/выключена
  threshold: 0.5              # срабатывает при заполнении контекста на 50%
  target_ratio: 0.2           # сжимает до 20% от исходного
  protect_last_n: 20          # не трогает последние 20 сообщений
  protect_first_n: 3          # не трогает первые 3 (system prompt и т.д.)
  hygiene_hard_message_limit: 400
  abort_on_summary_failure: false
  codex_gpt55_autoraise: true
  in_place: true              # заменяет сжатое прямо в контексте
```

**Как проверить, что работает:**
- Смотреть в логах gateway — искать сообщения с `compression` или `compact`
- `/compress` в сессии — ручная компрессия (проверка, что модуль жив)
- Если контекст сессии не превышает `threshold * context_length`, компрессия не срабатывает — это нормально

**Механизм:** Когда сессия заполняет контекст больше чем на `threshold` (50%), старые сообщения саммаризируются дешёвой моделью (auxiliary compression provider) до `target_ratio` (20%). Сжатая часть помечается как `[CONTEXT COMPACTION — REFERENCE ONLY]`.

### 2. Внешняя компрессия (`config.yaml → auxiliary: compression:`)

```yaml
auxiliary:
  compression:
    provider: auto           # обычно auto → наследует от главного провайдера
    model: ''                # если пусто — НЕ настроена!
    base_url: ''             # если пусто — НЕ настроена!
    api_key: ''
    timeout: 120
```

**Как проверить, настроена ли:**
```bash
grep -A 8 '^  compression:' /opt/data/config.yaml
```

Если `model: ''` или `base_url: ''` — внешний компрессор **не работает**. Встроенная компрессия (`compression:`) при этом может быть включена отдельно.

### 3. Прокси экономии токенов (token-saving proxy)

Если в `auxiliary: vision` (или других auxiliary секциях) стоит нестандартный `base_url`:
```yaml
auxiliary:
  vision:
    base_url: https://token.eastai.com/v1   # прокси для экономии токенов
```

Этот прокси работает только для своей секции (в примере — только для vision-запросов), НЕ для основной модели. Экономия применяется только к тем запросам, которые через него проходят.

## Типовые сценарии

### «Поставили софт для снижения расходов, но экономии не вижу»

Проверочные вопросы к пользователю:
1. Какой именно софт/прокси ставили? (название, URL, repo)
2. Куда он должен применяться — на все запросы или только на определённые (vision, compression)?
3. Как смотреть метрики/статистику экономии? (дашборд, логи, счётчик токенов)

Диагностика:
```bash
# Проверить, что софт вообще запущен
docker ps | grep -i <название> || ps aux | grep -i <название>
# Проверить, ходят ли запросы через него
grep -i <url_прокси> /opt/data/logs/gateway.log | tail -20
# Проверить конфиг на наличие нестандартных base_url
grep -E 'base_url|api_key' /opt/data/config.yaml | grep -v ':\s*$'
```

### «Работает ли компрессия контекста сейчас?»

```bash
# Проверить конфиг
grep -A 15 '^compression:' /opt/data/config.yaml
# Проверить auxiliary компрессор
grep -A 6 '^  compression:' /opt/data/config.yaml
# Поискать логи компрессии
grep -i 'compress\|compact\|summar' ~/.hermes/logs/*.log 2>/dev/null | tail -30
```

## Терминология (чтобы не путать)

| Термин пользователя | Что означает | Где искать |
|---|---|---|
| «сжатие контента» | LLM context compression (токены) | `compression:` в config.yaml |
| «gzip на сервере» | Web server compression (трафик) | `/etc/nginx/nginx.conf` |
| «софт для снижения расходов» | Token-saving proxy / cache | `auxiliary.*.base_url` в config.yaml |
| «экономия на API» | Сокращение токенов | Логи gateway + статистика провайдера |
