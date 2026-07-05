---
title: LifeOS — Personal Life Assistant
name: lifeos-assistant
description: >-
  Build LifeOS — core component of the Бизнес-Машина (Business Machine):
  Telegram bot + web dashboard + finance tracking + task management + receipt
  scanning + calendar + strategic planning.
  Uses aiogram, FastAPI, SQLite, DeepSeek Flash (NLP), Gemini Flash (vision).
  LifeOS is NOT standalone — it serves the Business Machine: the system for
  generating and running businesses.
version: 5.0.0
related_skills: [multi-agent-system, voice-interaction-setup, business-machine]
---

## Session Learnings (2026-07-04)

### Who is talking: Андрей vs Фёдор
Two users interact with Hermes through Telegram:
- **Андрей** (@mrAndrez, Андрей Вишня) — личный диалог (DM) с ботом. Сообщения без префикса `[Федор]`.
- **Фёдор** (@fedorkap) — пишет **из супергруппы**. Сообщения в истории сессий отображаются с префиксом `[Федор]`.

Не путать! Если сообщение пришло из личного чата — это Андрей. Фёдор работает с проектами в супергруппе (WordPress, Page Builder, CMS).

Эти двое — разные люди. Когда Андрей пишет «Фёдор» в сообщении — он упоминает другого человека через @.

### One topic at a time
User (Андрей) gets confused when discussing two separate projects in one conversation. If conversation drifts to another topic (e.g. Headroom → LifeOS), user says «забудь про X» and returns. **Keep conversation focused on one project per session.** When user pivots, close the previous topic cleanly before starting the new one.

### Clear simple explanations
User does NOT want verbose technical breakdowns. Favor: one-liner analogy, bullet point, compact table. If user says «объясни более простыми словами», immediately simplify — drop jargon, use real-world comparison. Do NOT re-explain with more text.

### Multi-agent design flow for LifeOS features
When user wants to "продумать дизайн/интерфейс" for LifeOS dashboard:
1. **Stop** — don't start coding
2. **Dispatch Scout** — research best-in-class (Linear, Notion, Plane, Actual Budget, Vikunja) via delegate_task
3. **Dispatch Designer** — produce DESIGN.md with structure, tabs, layout, responsive, components
4. **Present to user** — discuss, iterate on structure before writing code
5. **Build** — implement in static/index.html

Do NOT skip the research+design phase. The user expects UX-driven development, not code-first.

### Overview page: calendar + important tasks on main
User wants the main overview tab to show **calendar + top-priority tasks side by side**, not just a budget section. When redesigning:
- Left column: compact month calendar with colored priority dots
- Right column: overdue tasks (⚠️) → today tasks (🔴🟡🟢) → upcoming high-priority
- Below: events for selected day
- Only on this tab, NOT in other tabs (separate full-page Calendar tab exists)

This mirrors Linear/Notion style where the dashboard IS the calendar + task list.

### Auth disabling for testing
```python
# In main.py — top of verify_auth function
def verify_auth(credentials):
    return True  # auth disabled for testing
```
**Pitfall:** Setting env var `LIFEOS_AUTH_DISABLE=true` via shell terminal may get masked to `***` by the output sanitizer. Patch the source code directly for dev. Restore before production.

### Image generation fallback
`image_generate` requires `FAL_KEY` env var. When not set:
- Create a CSS mockup HTML page with the actual brand tokens and layout
- Serve it at a dedicated endpoint (e.g. /style)
- Save prompts for AI image gen (Midjourney/DALL-E style) in `references/design-brief.md`

Do NOT try image_generate more than once if it fails — the error is definitive (missing env var).

---

# LifeOS — Personal Life Assistant

## Architecture

```
Telegram Group (Андрей + жена)
      │  @LifeOS_777_bot
      ├── NLP (DeepSeek Flash)
      │     └── system prompt in nlp.py (планировщик + финансы + календарь)
      ├── Vision (Gemini Flash для чеков)
      └── 🔘 Mini App (Telegram WebApp → дашборд)
               │
               ▼
         LifeOS API (FastAPI :7777)
               │
               ▼
         SQLite (tasks + transactions + budgets + projects)
```

## Components

### 1. Backend (FastAPI + SQLite)

```
/opt/data/lifeos/
├── main.py          ← FastAPI + REST endpoints
├── database.py      ← SQLite schema init + migrations (ALTER TABLE try/except)
├── static/
│   ├── index.html       ← Dashboard (4 вкладки, 1293 строки)
│   └── style-mockup.html ← CSS style mockup
├── DESIGN.md         ← Structure from Designer Agent (795 строк)
├── UX_RESEARCH.md    ← UX research from Scout (446 строк)
├── DESIGN_BRIEF.md   ← Prompts for AI image gen (Midjourney/DALL-E)
└── lifeos.db
```

**API endpoints:**

#### Задачи
| Method | Endpoint | Описание |
|--------|----------|---------|
| GET | `/api/tasks?column=X` | Список задач (фильтр по колонке) |
| POST | `/api/tasks` | Создать задачу |
| PUT | `/api/tasks/{id}` | Обновить |
| DELETE | `/api/tasks/{id}` | Удалить |
| POST | `/api/tasks/{id}/move?column=X` | Переместить |

#### Финансы
| Method | Endpoint | Описание |
|--------|----------|---------|
| GET | `/api/finance/summary` | Доходы/расходы/остаток/категории/бюджеты за месяц |
| GET | `/api/transactions?limit=N` | Список транзакций |
| POST | `/api/transactions` | Добавить транзакцию |
| POST | `/api/budgets` | Установить бюджет категории |
| GET | `/api/categories` | Категории расходов с суммами |

#### Календарь / Планирование
| Method | Endpoint | Описание |
|--------|----------|---------|
| GET | `/api/calendar?year=2026&month=7` | Задачи по дням на месяц, grouped by day |
| GET | `/api/today` | Расписание на сегодня (задачи + просрочки + платежи + финансы) |

#### Стратегические проекты
| Method | Endpoint | Описание |
|--------|----------|---------|
| GET | `/api/projects` | Проекты с этапами и прогрессом (progress_pct) |

#### AI-советник
| Method | Endpoint | Описание |
|--------|----------|---------|
| GET | `/api/advice` | Советы агента (просрочки, задачи на сегодня, финансы) |

#### Утилиты
| Method | Endpoint | Описание |
|--------|----------|---------|
| GET | `/` | HTML-дашборд (4 вкладки) |
| GET | `/style` | CSS style mockup |
| GET | `/health` | Health check |

### 2. Telegram Bot (aiogram)

```
/opt/data/lifeos-bot/
├── main.py          ← aiogram, хендлеры + auth middleware
├── nlp.py           ← DeepSeek Flash — распознавание намерений + system prompt
├── vision.py        ← Gemini Flash — сканирование чеков
├── config.py        ← токены + белый список пользователей
├── .env             ← BOT_TOKEN, DEEPSEEK_API_KEY, GEMINI_API_KEY
```

**Режим работы:** Telegram-группа (Андрей + жена). Общие задачи, общий дашборд.
- Белый список user_id через aiogram middleware
- Бот отвечает на `@LifeOS_777_bot`

**NLP pipeline:**
1. Сообщение пользователя → DeepSeek Flash с system prompt
2. Возвращает JSON: `{"type": "task|transaction|question|plan|done|reschedule|cancel", "data": {...}}`
3. main.py обрабатывает JSON и обновляет БД

### 3. System Prompt (в nlp.py)

Промпт для DeepSeek Flash. Полный текст — в `references/system-prompt.md`.

**Роль:** персональный AI-ассистент и консультант. НЕ разработчик, НЕ devops.

**Финансы (10 категорий):** продукты, коммуналка, транспорт, жильё, связь, здоровье, одежда, развлечения, ребёнок, прочее
**Доходы (5):** зарплата, фриланс, возврат, подарок, прочее

**Приоритеты задач:**
- «срочно/важно/горит» → high
- есть дата («до пятницы», «к 15-му») → medium
- без срока → low

**Повторения:** monthly/weekly/daily (recurring + recurring_day)

**Проекты:** task может иметь project + stage поля. Проект собирается из задач через /api/projects.

**Планирование дня:** задачи + просрочки + платежи + финансы.

**Чего НЕ делает:** не пишет код, не настраивает сервер, не подключает API.

### 4. Database Schema

**tasks (с миграциями):**
`id, title, description, category, column_name, priority, is_finance, finance_amount, due_date, checklist, project, stage, recurring, recurring_day, assignee, created_at, updated_at`

Миграции добавляются через `ALTER TABLE` в database.py с try/except.

**transactions:** id, type, amount, category, description, source, date, receipt_image, created_at
**budgets:** id, category (unique), monthly_limit, color
**accounts:** id, name, balance, type
**agent_advice:** id, text, type, is_read, created_at

### 5. Dashboard (веб-интерфейс)

Одностраничный SPA в `/static/index.html`. 4 вкладки:

| Вкладка | Содержание | Статус |
|---------|-----------|--------|
| 📋 Задачи | Kanban 4 колонки, drag & drop, quick-add, модалка редактирования | ✅ |
| 📅 Календарь | Месяц/Неделя/День, цветные точки по приоритетам | ✅ |
| 🎯 Стратегия | Проекты с progress bar + этапы (✅🔄⬜) | ✅ |
| 💰 Финансы | Доходы/расходы/остаток, бюджет-бары, таблица операций | ✅ |

### 6. Аутентификация

- **Разработка:** HTTP Basic Auth (user/пароль из env). Отключить — закомментировать/заменить verify_auth.
- **Production (Mini App):** Telegram Init Data вместо Basic Auth. Белый список user_id.

## 📐 Dashboard Design Pattern

**See `references/dashboard-design-pattern.md`** for the complete visual spec: dark sidebar + bright finance plates + Material 3 light content + mobile bottom tab bar.

## 📱 Telegram Mini App

**See `references/telegram-mini-app-integration.md`** for:
- WebApp button in bot (InlineKeyboardButton with WebAppInfo)
- HTML-side Telegram.WebApp API setup
- HTTPS requirement (Caddy reverse proxy with Let's Encrypt)
- Init Data verification
- Bot message formatting pitfalls (`\n` vs real newlines)

## Фазы внедрения

### Phase 1 (сделано)
- ✅ FastAPI + SQLite + kanban + финансы
- ✅ Telegram бот (aiogram)
- ✅ System prompt для DeepSeek Flash
- ✅ Календарь API (/api/calendar, /api/today)
- ✅ Стратегические проекты (/api/projects)
- ✅ Миграции БД (project, stage, recurring, assignee)

### Phase 2 (следующие шаги)
- ⬜ Добавить бота в супергруппу + настроить white list
- ⬜ Mini App WebApp (Telegram WebApp + Init Data auth)
- ⬜ Чек-лист с галочками через NLP (done/reschedule/cancel)

## Deployment

```bash
# Backend
cd /opt/data/lifeos && .venv/bin/uvicorn main:app --host 0.0.0.0 --port 7777

# Bot
cd /opt/data/lifeos-bot && python3 main.py
```

Для production: systemd с Restart=always.
