# Бюджет токенов — чеклист механизмов экономии

Проверка при настройке нового проекта или при жалобах на стоимость.

## В Hermes (серверная сторона)

| Механизм | Путь | Проверка |
|----------|------|:--------:|
| Context compression | `config.yaml` → `compression.enabled` | `enabled: true` ✅ |
| Prompt caching | `config.yaml` → `prompt_caching.cache_ttl` | `5m` ✅ |
| OpenRouter response cache | `config.yaml` → `openrouter.response_cache` | `true` (TTL 300) ✅ |
| Ponytail plugin | `hermes plugins list` | `ponytail | enabled | 4.8.4` ✅ |

## В агенте (runtime)

| Механизм | Как активировать | Эффект |
|----------|-----------------|:------:|
| Ponytail (full) | Авто (плагин) + `skill_view(ponytail-lazy-senior-dev)` | -22% input, -54% output, -20% cost |
| Ponytail (ultra) | `/ponytail ultra` | Агрессивный режим |
| Context compression | Авто при >50% заполнения | Старые сообщения → до 20% объёма |

## Дополнительно (требует настройки)

| Механизм | Статус | Что нужно |
|----------|:------:|-----------|
| Внешний API-компрессор | ❌ Не подключён | Провайдер в `auxiliary: compression:` (как `token.eastai.com` для vision) |
| Модель-специфичные фичи (prompt caching у Claude/DeepSeek) | ❌ Не проверялось | API-ключ с поддержкой |
