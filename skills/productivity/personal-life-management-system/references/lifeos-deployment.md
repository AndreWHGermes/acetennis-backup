# LifeOS — Deployment Details (Phase 1)

## Server

| Параметр | Значение |
|----------|----------|
| URL | http://91.132.57.16:7777 |
| Порт | **7777** |
| Статус | ✅ Работает (systemd service) |
| Путь на сервере | `/opt/lifeos/` |
| Путь локально (dev) | `/opt/data/lifeos/` |
| DB (SQLite) | `/opt/lifeos/lifeos.db` |
| Процесс | `python3 -m uvicorn main:app --host 0.0.0.0 --port 7777` |

## Systemd service (lifeos.service)

```
/etc/systemd/system/lifeos.service
```

Команды:
```bash
systemctl status lifeos.service    # статус
systemctl restart lifeos.service   # перезапуск
journalctl -u lifeos.service -f    # логи
```

## API Endpoints

### Tasks
```
GET    /api/tasks?column=надо      — список задач (фильтр по колонке)
POST   /api/tasks                  — создать: {title, column_name, priority, ...}
PUT    /api/tasks/{id}             — обновить
DELETE /api/tasks/{id}             — удалить
POST   /api/tasks/{id}/move?column=готово  — переместить в колонку
GET    /api/columns                — статистика по колонкам
```

### Finance
```
GET    /api/finance/summary        — сводка (доходы/расходы/остаток/категории)
GET    /api/transactions           — список транзакций
POST   /api/transactions           — создать: {type, amount, category, description, source}
POST   /api/budgets                — установить бюджет категории
```

### AI/Agent
```
GET    /api/advice                 — советы агента (анализ задач + финансов)
```

## Data model

### Tasks
```
id, title, description, category ('личное','работа','дом',...),
column_name ('надо','в работе','готово','отложено'),
priority ('high','medium','low'),
is_finance (0/1), finance_amount (₽),
due_date (YYYY-MM-DD), checklist (JSON array),
created_at, updated_at
```

### Transactions
```
id, type ('income','expense'), amount, category,
description, source ('Зарплата','Фриланс',...),
date, receipt_image, created_at
```

### Agent advice
```
id, text, type ('advice','warning'), is_read, created_at
```

## Frontend

Одна HTML-страница (`/opt/lifeos/static/index.html`):
- 4-колоночная kanban-доска (drag-and-drop)
- Форма быстрого добавления задачи
- Блок финансов (доходы / расходы / остаток)
- Бюджетные планки по категориям
- Таблица последних операций
- Блок советов агента
- Модалка редактирования задачи

Автообновление каждые 60 секунд.

## Telegram integration (planned)

- Push-уведомления о дедлайнах
- Быстрый ввод задач: "Купил молоко за 150р"
- Финсоветник: "Могу купить X?"
- Скан чеков через фото
