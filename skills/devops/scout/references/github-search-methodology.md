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

## Ограничения

- GitHub API без токена: 60 req/hour — быстро исчерпывается
- GitHub Search индексирует только README и метаданные, не весь код
- Популярность (звёзды) ≠ качество. userbot'ы (Ultroid 2965⭐) популярны, но для бизнеса бесполезны
- Малозвёздные проекты могут быть релевантнее для нашей ниши
- Китайские/русские проекты могут быть плохо проиндексированы англоязычным поиском
