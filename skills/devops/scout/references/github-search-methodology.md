# GitHub-поиск готовых решений — методика

Методология систематического поиска готовых инструментов на GitHub для Бизнес-Машины.

## Когда применять

- Пользователь просит «найди на GitHub готовое решение для X»
- Нужно оценить существующие open-source альтернативы перед написанием своего
- Исследование рынка инструментов

## Поисковые запросы (чеклист)

Для каждой задачи использовать **3-5 разных запросов**, комбинируя ключевые слова:

### Базовые комбинации
```
<tech> <feature> python
<tech> <feature> manager
<tech> multi <feature>
<tech> <feature> tool
<tech> <feature> bot
```

### Примеры для Telegram
```
telegram mtproto multi account manager
telegram userbot telethon
telegram channel monitoring python
telegram message scheduler pyrogram
telegram account pool python
telegram multi session manager
telegram channel aggregator
```

### Примеры для других технологий
```
slack bot multi workspace manager
discord multi account python
instagram api automation python
whatsapp multi device python
```

## Сортировка результатов

Всегда сортировать по **Most stars** (звёзды = популярность = поддержка).

## Оценка кандидатов

### Критерии для таблицы сравнения

| Критерий | Что проверять |
|---|---|
| Язык | Соответствует нашему стеку (Python предпочтительно) |
| Звёзды | >10 — живой проект, <5 — мелкий/заброшенный |
| Последний коммит | <1 года — поддерживается |
| Документация | Есть README, примеры кода |
| Лицензия | MIT/Apache/GPL — можно использовать |
| Зависимости | Тяжёлые (БД, Redis) или лёгкие (файлы) |
| Наш use-case | Покрывает задачу полностью или частично |
| Multi-account | Поддерживает несколько аккаунтов |

### Оценка «живучести» проекта
- ⭐ < 10: экспериментальный, может быть заброшен
- ⭐ 10-100: живой, но мелкий
- ⭐ 100-1000: зрелый, активный
- ⭐ 1000+: мейнстрим

## Инструменты для поиска

### Через browser (рекомендуется для вдумчивого поиска)
GitHub Search с разными запросами, чтение README через браузер.
```python
# Формат URL:
f"https://github.com/search?q={urllib.parse.quote(query)}&type=repositories&s=stars&o=desc"
```

### Через gh CLI (если установлен)
```bash
gh search repos "telegram multi account" --limit 20 --json name,description,url,stargazersCount --jq '.[] | "⭐ \(.stargazersCount) | \(.name) | \(.description)"'
```

### Через curl + GitHub API (без токена — лимит 60 запросов/час)
```bash
curl -s "https://api.github.com/search/repositories?q=telegram+mtproto+python&sort=stars&order=desc&per_page=5"
```

### С токеном — 5000 запросов/час
```bash
curl -s -H "Authorization: token $GH_TOKEN" \
  "https://api.github.com/search/repositories?q=telegram+userbot+python&sort=stars&order=desc&per_page=10"
```

## Date-filtered query — «новинки с быстрым ростом» (Daily Cron, дополнительно)

Стандартный `sort=stars` отдаёт устоявшиеся проекты. Чтобы ловить **быстрорастущие новинки** (созданные <1 недели назад, >100⭐/день), добавь 5-й запрос с фильтром по дате создания:

```bash
# 5. Hermes ecosystem — новинки, созданные за последние 7 дней
curl -s "https://api.github.com/search/repositories?q=hermes+agent+created:>$(date -d '7 days ago' +%Y-%m-%d)&sort=stars&order=desc&per_page=10"
```

Пример: `hermex` (474⭐, iOS Hermes) был создан 2 дня назад и в стандартной выдаче по звёздам оказался бы на ~10-й странице. Date-filtered query показал его первым.

**Применять когда:**
- Есть подозрение, что мог появиться новый трендовый инструмент (особенно после релиза новой модели / патча Hermes)
- Стандартные 4 запроса вернули те же проекты, что и вчера
- Ищем мобильные приложения, десктоп-клиенты, UI-обёртки — ниши, где новые проекты растут быстро

## AI-агент экосистема — проверенные запросы (Daily Cron)

Для ежедневного мониторинга AI-агент экосистемы (режим А скаута) используй **4 параллельных запроса** + 1 date-filtered:

**💡 Есть два скрипта для batch-режима:**
- `references/github-batch-search.py` — копируй целиком в `execute_code()`. Использует curl с shell env vars для GH_TOKEN. Самый быстрый (~5с).
- `scripts/gh-batch-search.py` — standalone Python-скрипт через urllib.request. Запускай как `python3 path/to/script.py` через terminal(). Надёжнее при проблемах с экранированием shell в execute_code(). Медленнее (~15с).

```bash
# 1. Hermes ecosystem — новые инструменты, форки, расширения
curl -s "https://api.github.com/search/repositories?q=hermes+agent+AI&sort=stars&order=desc&per_page=10"

# 2. AI-агенты и автоматизация (широкий поиск)
curl -s "https://api.github.com/search/repositories?q=AI+agent+tool+OR+agent+framework+python+automation&sort=stars&order=desc&per_page=10"

# 3. DeepSeek ecosystem — MCP servers, инструменты, утилиты
curl -s "https://api.github.com/search/repositories?q=deepseek+agent+OR+deepseek+tool+OR+mcp+server&sort=stars&order=desc&per_page=10"

# 4. Hermes UI/Desktop — веб-дашборды, десктоп-компаньоны
curl -s "https://api.github.com/search/repositories?q=hermes+dashboard+OR+hermes+web+OR+hermes+desktop&sort=stars&order=desc&per_page=10"
```

**Порог фильтрации:** для результатов ≥50⭐ — получить детальную метадату через `/repos/{full_name}` (created_at, pushed_at, topics, language).

**Данные запросы дают 300-2600 результатов в час.** Два прохода в день (утро/вечер) укладываются в лимит GitHub API без токена (60 req/hour), если не подгружать детали каждого репозитория.

## Ограничения

- GitHub API без токена: 60 req/hour — быстро исчерпывается
- GitHub Search индексирует только README и метаданные, не весь код
- Популярность (звёзды) ≠ качество. userbot'ы (Ultroid 2965⭐) популярны, но для бизнеса бесполезны
- Малозвёздные проекты могут быть релевантнее для нашей ниши
- Китайские/русские проекты могут быть плохо проиндексированы англоязычным поиском
