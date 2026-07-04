# LifeOS Update 2026-07-03 — Phase 1 Complete + Telegram Bot

## Ссылки

- **Дашборд:** http://91.132.57.16:7777
- **Telegram Bot:** @LifeOS_777_bot
- **Репозиторий API:** /opt/lifeos/
- **Репозиторий бота:** /opt/lifeos-bot/

## Что сделано

### API (FastAPI + SQLite)

Полный REST API с таблицами: tasks, transactions, budgets, accounts, agent_advice.

**Маршруты:**
- `GET/POST /api/tasks`, `PUT/DELETE /api/tasks/{id}`, `POST /api/tasks/{id}/move`
- `GET /api/columns` — статистика по колонкам
- `GET/POST /api/transactions`
- `GET /api/finance/summary` — доходы, расходы, категории, бюджеты
- `POST /api/budgets`
- `GET /api/advice` — советы агента
- `GET /health`

### Веб-интерфейс (одна HTML-страница)

Блоки: header с балансом, советы агента, быстрое добавление задач, 3 карточки финансов (доход/расход/остаток), планки бюджетов по категориям, таблица последних транзакций, kanban-доска 4 колонки с drag-and-drop, модалка редактирования задачи (чек-лист, дедлайн, тег денег).

Material 3 стили под бренд `#65b730` / `#1d3454`.

### Telegram Bot (aiogram)

**Файлы:**
- `main.py` — aiogram 3.19, все хендлеры
- `nlp.py` — DeepSeek Flash: system prompt + JSON распознавание намерений
- `vision.py` — Gemini Flash: распознавание чеков по фото

**Команды:** `/start`, `/stats`, `/advice`, `/tasks`.

**Pattern Matching (без API):**
- `lower = text.lower()` + ключевые слова
- «сколько денег» → balance
- «могу купить» → финансовый анализ
- «что делать» → план на день

**NLP распознавание через DeepSeek:**
- «купил X на Y» → `{type: "transaction", data: {amount, category, description}}`
- «пришло Y» → `{type: "transaction", data: {is_expense: false, amount, source}}`
- «напомни X завтра» → `{type: "reminder", data: {text, date}}`

**Vision для чеков:**
1. Фото → Gemini Flash API
2. Возвращает JSON: store, amount, items[], category, date
3. Создаётся транзакция в LifeOS

### Деплой

```bash
# API (port 7777)
/etc/systemd/system/lifeos.service
ExecStart=/usr/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 7777

# Bot
/etc/systemd/system/lifeos-bot.service
ExecStart=/usr/bin/python3 /opt/lifeos-bot/main.py
```

### Бесплатные токены

| Сервис | Цена | Задача |
|--------|------|--------|
| DeepSeek Flash | $0.14/M вход | NLP |
| Gemini Flash | **Free** | Vision чеки |
| Pattern Matching | **Free** | Простые фразы |

## Питфолл

**DeepSeek API может лежать.** 2026-07-03 DeepSeek был в degraded состоянии ~1 час. Без fallback'а (OpenRouter или pattern matching) бот не отвечал.
