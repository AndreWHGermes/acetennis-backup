---
name: client-communication-bot
description: "Build a universal AI-powered client communication bot with operator escalation. Multi-site configurable: Telegram bot → AI agent (first-line) → human operator takeover → CRM logging. All visible in a supergroup."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
---

# Client Communication Bot — Универсальный AI-консультант

Построить систему приёма заявок от клиентов на сайтах Бизнес-Машины. Клиент пишет в Telegram-бота, AI-агент отвечает сам, оператор может подключиться в любой момент. Все диалоги видны в супергруппе и пишутся в CRM.

## Архитектура

```
Сайт #1 (робот-собака) ─┐
Сайт #2 (теннис Ace)   ─┼── Telegram Bot(s) ── AI-агент ── Супергруппа ── CRM
Сайт #N (...)           ─┘       │                                 ▲
                                  │                                 │
                           Клиент пишет                     Оператор отвечает
                           в Telegram                       в треде супергруппы
```

### Три уровня обслуживания

| Уровень | Кто говорит | Когда |
|---------|------------|-------|
| 🤖 AI-агент | Hermes (business-agent) с per-site промптом | Первая линия — отвечает сам, консультирует |
| 🚨 Эскалация | AI → пинг оператора | Клиент просит человека / AI видит сложный контекст |
| 👤 Оператор | Человек в супергруппе | Отвечает в тред, AI замолкает |

### Развилка: один бот vs свой бот на каждый сайт

| Критерий | Один @BizBot | Свой @BotPerSite |
|----------|:-----------:|:----------------:|
| Токенов | 1 | N |
| Выбор сайта | Клиент выбирает в меню | Автоматически по боту |
| Сложность деплоя | Низкая | Выше (N токенов) |
| Разделение контекста | Через site_id | Жёсткое |
| Когда выбирать | MVP, 1-2 пилота | 5+ сайтов, чёткие бренды |

## Компоненты системы

### 1. Per-site конфиг (JSON)

```json
{
  "robot-dog": {
    "name": "Робот-собака",
    "bot_token": "TG_TOKEN_1",
    "greeting": "Привет! Я помогу выбрать робота-собаку.",
    "system_prompt": "Ты консультант. Знаешь модели X500, X300...",
    "knowledge": [
      "X500 — 1 200 000₽, грузоподъёмность 8кг",
      "X300 — 800 000₽, грузоподъёмность 5кг"
    ],
    "escalation_keywords": ["человек", "оператор", "живой", "позови"],
    "operators": ["@fedor_tg"]
  }
}
```

### 2. Telegram Bot

- aiogram / python-telegram-bot
- Принимает сообщения от клиентов
- Определяет site_id (по токену бота или выбору клиента)
- Отправляет в AI-агент
- Форвардит ответ клиенту
- Логирует всё в CRM

### 3. AI-агент (Hermes business-agent)

Вызывается через `delegate_task` с per-site контекстом:

```python
delegate_task(
    goal=f"Ответь клиенту {client_name} по сайту {site['name']}",
    context=f"""
Ты бизнес-агент для сайта «{site['name']}».

⚠️ ПРАВИЛА:
1. Отвечай вежливо и по делу
2. Используй knowledge base из конфига
3. Если не знаешь — не выдумывай, предложи позвать оператора
4. Если клиент пишет ключевые слова [{keywords}] — инициируй эскалацию
5. Если 3+ уточнений без чёткого ответа — эскалируй

{site['system_prompt']}

Знания:
{chr(10).join('- ' + k for k in site['knowledge'])}

Сообщение клиента: {message}
""",
    toolsets=['terminal', 'file', 'web']
)
```

### 4. Супергруппа

- Одна группа на все диалоги
- Каждое сообщение от клиента — новый пост (или тред) с префиксом `[site_name]`
- AI-ответы — с пометкой `🤖 [site]`
- Ответ от оператора в треде = перехват управления
- Оператор пишет `!join` или `я возьму №X` — AI передаёт управление

### 5. CRM (SQLite)

```sql
CREATE TABLE dialogs (
    id INTEGER PRIMARY KEY,
    site_id TEXT NOT NULL,
    client_id TEXT NOT NULL,
    client_name TEXT,
    client_username TEXT,
    status TEXT DEFAULT 'ai',           -- ai | escalation | operator | done
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE messages (
    id INTEGER PRIMARY KEY,
    dialog_id INTEGER REFERENCES dialogs(id),
    role TEXT NOT NULL,                  -- client | ai | operator
    content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE TABLE escalations (
    id INTEGER PRIMARY KEY,
    dialog_id INTEGER REFERENCES dialogs(id),
    triggered_by TEXT,                   -- client | ai | operator
    reason TEXT,
    resolved_by TEXT,
    resolved_at TIMESTAMP
);
```

## Сценарий работы (пошагово)

### Шаг 1 — Клиент пишет
→ Бот принимает сообщение
→ Определяет site_id (по своему токену / выбору клиента)
→ Создаёт/находит dialog в CRM (status='ai')
→ Пишет в CRM: message(role='client')
→ Постит в супергруппу: `🤖 [site] · Диалог #N` с текстом клиента
→ Запускает AI-агента

### Шаг 2 — AI отвечает
→ Получает ответ от агента
→ Отправляет клиенту
→ Пишет в CRM: message(role='ai')
→ Постит в супергруппу: `🤖 [site] · Ответ #N`

### Шаг 3 — Эскалация (если нужно)

| Триггер | Действие |
|---------|----------|
| Клиент: «позови человека» | Бот сам постит 🚨 Эскалация в супергруппу + пинг операторов |
| AI-агент вернул `{"escalate": true, "reason": "..."}` | Бот постит 🚨, CRM: status='escalation' |
| Оператор пишет `!join #N` в группе | Бот переключает CRM: status='operator', ответы AI блокируются |

### Шаг 4 — Оператор отвечает
→ Пишет в треде супергруппы
→ Бот видит ответ от оператора (пользователя) в треде
→ Отправляет клиенту
→ CRM: message(role='operator')
→ Все следующие сообщения клиента → напрямую оператору (AI отключён)

### Шаг 5 — Завершение
→ Клиент или оператор закрывает диалог
→ CRM: status='done'

## Структура файлов для деплоя

```
/opt/data/biz-bot/
├── sites.json              # Per-site конфигурация
├── bot.py                  # Основной Telegram bot
├── crm.py                  # CRM-слой (SQLite)
├── agent.py                # Вызов AI-агента через delege_task
├── crm.db                  # SQLite база (создаётся автоматически)
├── requirements.txt        # Зависимости
├── templates/
│   └── site-config.json    # Шаблон конфига для нового сайта
└── references/
    └── README.md           # Ссылки на примеры и кейсы
```

## Pitfalls

| Проблема | Симптом | Решение |
|----------|---------|---------|
| Ответ от AI не ушёл клиенту | Ошибка Telegram API | `ParseMode.HTML` + `html.escape()`, не Markdown |
| Оператор ответил, но AI перехватил | Конфликт управления | CRM-флаг `status != 'ai'` блокирует AI |
| Клиент пишет в личку бота и в супергруппу | Дубль сообщения | CRM dedup по `(site, client_id, text_hash)` |
| Токен бота утек | Бот угнан | .env с chmod 600, не в репозитории |
| Супергруппа спамится каждым чихом AI | Шум | Только первое + эскалации, обычные ответы — в тред |

## B2B Lead Processing Pipeline

Когда клиент приходит через партнёрский сайт (не через Telegram-бота напрямую), схема обработки отличается.

### Полный цикл заявки с сайта

```
## B2B Lead Processing Pipeline

Когда клиент приходит через партнёрский сайт (не через Telegram-бота напрямую), схема обработки отличается.

### Полный цикл заявки с сайта

```
Сайт (форма заявки)
     ↓
Telegram-уведомление владельцу в супергруппу
     ↓
Бот-консультант уточняет детали у клиента (в DM)
     ↓
Бот предлагает слоты в календаре
     ↓
Клиент выбирает → запись создаётся в CRM
     ↓
Подтверждение клиенту + владельцу
     ↓
Напоминание за 1 час (автоматическое)
```

### Типы форм захвата на сайте

| Тип формы | Куда ведёт |
|-----------|-----------|
| «Стать партнёром» | → Бот: сбор контактов + компания |
| «Заказать демонстрацию» | → Бот: выбор даты/времени |
| «Купить / арендовать» | → Бот: выбор модели + контакт |

### CRM-статусы для B2B-заявок

| Статус | Описание |
|--------|----------|
| `new` | Заявка с сайта, контакт получен |
| `ai_processing` | Бот-консультант уточняет детали |
| `ai_readytotransfer` | Клиент квалифицирован, готов к контакту |
| `operator_scheduled` | Назначена встреча / демонстрация |
| `negotiation` | Оператор ведёт переговоры |
| `deal` | Сделка закрыта |
| `archived` | Архив / потерян |

### Calendar integration

Минимальный календарь для записи:
- Хранится в той же CRM-БД (таблица `events`)
- Поля: client_id, title, datetime, status (scheduled/done/cancelled)
- Бот подтверждает запись и напоминает за 1 час
- Опционально: синхронизация с Google Calendar через API

### Integration with site forms

Форма на сайте → отправляет POST на эндпоинт CRM (или в Telegram Bot API):
```
POST /api/lead
{
  "site": "robot-dog",
  "type": "partner",  // partner | demo | buy
  "name": "...",
  "contact": "@username",
  "company": "...",
  "comment": "..."
}
```

→ CRM создаёт dialog со статусом `new`
→ Бот пишет клиенту первым: «Спасибо за заявку! Уточните пару деталей...»
→ В супергруппу падает уведомление с контактами и статусом клиента

## Related skills
- `telegram-claude-agent` — Telegram-бот как прокси к Claude Code
- `telegram-mtproto` — подключение личных аккаунтов Telegram
- `hermes-agent` — настройка Hermes, cron, profiles
