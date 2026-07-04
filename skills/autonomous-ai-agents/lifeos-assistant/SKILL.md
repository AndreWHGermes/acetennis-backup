---
title: LifeOS — Personal Life Assistant
name: lifeos-assistant
description: >-
  Build a personal AI-powered Life Operating System: Telegram bot + web
  dashboard + finance tracking + task management + receipt scanning.
  Uses aiogram, FastAPI, SQLite, DeepSeek Flash (NLP), Gemini Flash (vision).
  Designed as a standalone Docker project, not part of any business stack.
version: 1.0.0
tags: [lifeos, ai-assistant, telegram-bot, finance, tasks, personal]
---

# LifeOS — Personal Life Assistant

## Architecture

```
Telegram (user + family)           Web Dashboard (port 7777)
         │                                │
         ▼                                ▼
   aiogram Bot ───→ LifeOS API (FastAPI) ───→ SQLite
         │                │
         ▼                ▼
   DeepSeek Flash     Gemini Flash
   (NLP: понимает      (Vision: сканирует
    намерения)           чеки по фото)
```

## Components

### 1. Backend (FastAPI + SQLite)

```
/opt/lifeos/
├── main.py          ← FastAPI + REST endpoints
├── database.py      ← SQLite schema init
├── static/
│   └── index.html   ← Web dashboard (kanban + finance)
└── lifeos.db        ← SQLite (автосоздаётся)
```

**API endpoints:**
- `GET /api/tasks` — список задач (фильтр по колонке)
- `POST /api/tasks` — создать задачу
- `PUT /api/tasks/{id}` — обновить задачу (двигать между колонками)
- `DELETE /api/tasks/{id}` — удалить
- `GET /api/transactions` — финансы
- `POST /api/transactions` — доход/расход (автообновляет баланс)
- `GET /api/finance/summary` — сводка за месяц
- `GET /api/advice` — советы от агента
- `POST /api/budgets` — лимиты по категориям

**Dashboard features:** kanban (4 колонки: надо/в работе/готово/отложено),
финансовые карточки (доходы/расходы/остаток), бюджет-бары, агент-советы.

### 2. Telegram Bot (aiogram)

```
/opt/lifeos-bot/
├── main.py          ← aiogram, все хендлеры + auth middleware
├── nlp.py           ← DeepSeek Flash — распознавание намерений
├── vision.py        ← Gemini Flash — сканирование чеков
├── config.py        ← токены + белый список пользователей
└── .env             ← BOT_TOKEN, DEEPSEEK_API_KEY, GEMINI_API_KEY
```

**Аутентификация:** aiogram middleware (`BaseMiddleware`) — белый список user_id.
Если список `ALLOWED_USERS` пуст — всех пропускает.

**Распознавание Pattern Matching (без API):**
- «купил X на Y» → расход
- «пришло Y» / «зарплата Y» → доход
- «сколько денег» → баланс
- «могу купить X за Y» → анализ трат
- «что делать» → план на день

**NLP (DeepSeek):** более сложные фразы через API. Возвращает JSON:
`{"type": "task|transaction|reminder|question", "data": {...}}`.

**Vision (Gemini Flash):** фото чека → Base64 → Gemini → сумма, магазин, категория.

## Free / Cheap API

| Провайдер | Задача | Цена |
|-----------|--------|------|
| DeepSeek V4 Flash | NLP (распознавание текста) | $0.14/M токенов (~50 000 сообщений за $1) |
| Gemini Flash | Vision (чеки) | Free tier: 60 RPM, 1000 запросов/день |
| OpenRouter | Fallback NLP | Есть бесплатные модели |

## Deployment (systemd)

```bash
# Backend
python3 -m uvicorn main:app --host 0.0.0.0 --port 7777
# systemd: lifeos.service

# Bot
python3 main.py
# systemd: lifeos-bot.service (After=lifeos.service)
```

Both sevices use `Restart=always` with 5s cooldown.

## Project References

- `/opt/data/lifeos/` — локальная разработка
- `/opt/lifeos/` — на сервере
- `/opt/data/lifeos-bot/` — бот локально
- `/opt/lifeos-bot/` — бот на сервере
