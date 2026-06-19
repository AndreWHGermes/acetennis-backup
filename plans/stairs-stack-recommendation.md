# Рекомендация по стеку — CRM для лестниц

Дата: 14.06.2026  
Источник: [stairs-brief.md](./stairs-brief.md)  
Выполнил: Cloud Code (Claude) — архитектурный анализ

---

## Жёсткие ограничения (не нарушаемые)

| Ограничение | Влияние на выбор стека |
|---|---|
| **~900MB RAM** на LXC контейнер | Никаких тяжёлых фреймворков (Symfony, Spring, .NET). Минимальный футпринт. |
| **Нет root-доступа** из контейнера | Всё через Docker Compose. Порт 80/443 — на хосте (Caddy). Мы слушаем на 8080 (или другом) внутри. |
| **Порты >1024 заблокированы** | На самом деле — стандартно блокируются <1024 без root. Caddy на хосте проксирует на наш внутренний порт. Значит, приложение внутри контейнера слушает на 8080 (или 3000, 8000), Caddy терминирует HTTPS на хосте. |
| **Caddy на хосте форсит HTTPS** | Приложение НЕ занимается TLS. Просто HTTP на internal port. |
| **Mobile-first** | Frontend обязан работать на телефонах. Светлая тема. |
| **Закрытая система → публичная** | Аутентификация должна масштабироваться от PIN-кода до Telegram OAuth. |

---

## Вариант A (рекомендованный) — Python FastAPI + Vue 3 + PostgreSQL

### Стек

| Компонент | Выбор | Почему |
|---|---|---|
| **Backend** | Python 3.13 + **FastAPI** + SQLAlchemy 2.0 + Alembic | FastAPI — ~600KB в памяти на процесс (+uvicorn). Асинхронный, современный типизированный API. |
| **Frontend** | **Vue 3** (Composition API) + Vite + Tailwind CSS 3 + Headless UI | SPA, mobile-first из коробки. Tailwind — минимальный CSS bundle (~10KB gzip). |
| **Database** | **PostgreSQL 16** | Единственная адекватная БД для 21 таблицы с FK, комиссиями, статусами. Лучше MySQL по аналитике/CTE. |
| **Auth** | JWT access+refresh tokens. На старте — PIN-код (6 цифр). В будущем — Login via Telegram (Bot API). | Нативная реализация. Никаких Keycloak/Auth0 — сожрут RAM. |
| **Инфра** | Docker Compose: backend, frontend (nginx static), postgres. Caddy на хосте проксирует на :8080. | Всё в 2-3 контейнерах. Никакого Kubernetes. |
| **Background** | Celery — НЕТ (сожрёт RAM). Использовать BackgroundTasks FastAPI + `asyncio` для уведомлений. | До 100-200 заказов в день / месяцев — очереди не нужны. |

### Примерная RAM при старте

| Компонент | RAM | Примечание |
|---|---|---|
| PostgreSQL 16 | ~150-200MB | tuned `shared_buffers=128MB`, `effective_cache_size=256MB` |
| FastAPI (uvicorn) | ~60-80MB | 1 worker (хватит на старте) |
| Nginx (frontend static) | ~15-30MB | Отдаёт собранный SPA |
| Итого | ~250-300MB | Запас ~600MB на OS + будущий калькулятор |

### Плюсы

- **FastAPI пишется в 2-3 раза быстрее PHP/JS** для REST CRUD (автоматическая документация через Swagger, Pydantic-валидация, Dependency Injection)
- **SQLAlchemy 2.0 + Alembic** — лучший ORM с миграциями для 21 таблицы. Составные ключи, наследование, JSON-поля — всё есть
- **PostgreSQL** — `ENUM` для 10 статусов, `WITH CHECK OPTION` для ролевого доступа, оконные функции для финансовой аналитики
- **Vue 3 SPA** — канбан-доска на Dragula/dnd-kit, модалки для документов — всё реактивно, без перезагрузки страницы
- **Python** на сервере уже установлен (3.13), `uv` для управления зависимостями
- **Асинхронность** — без блокировок при загрузке файлов (договоры, фото)
- **Легко встроить Telegram Bot** (aiogram) для уведомлений о смене статуса

### Минусы

- Нужен `npm` для сборки фронтенда (но node_modules только на dev-машине)
- Python не так быстр как Go/Rust при 1000+ одновременных запросов, но для B2B CRM с ~50 пользователями — не проблема
- ORM-прокладка даёт overhead ~10-15% по CPU (не критично на 900MB)

---

## Вариант B — PHP 8.3 (Laravel 11) + Livewire + SQLite/PostgreSQL

### Стек

| Компонент | Выбор |
|---|---|
| **Backend** | PHP 8.3 + Laravel 11 + Octane (RoadRunner) |
| **Frontend** | Laravel Blade + Livewire 3 + Tailwind CSS (MPA — Multi-Page Application) |
| **Database** | SQLite (MVP) → PostgreSQL (масштабирование) |
| **Auth** | Laravel Sanctum (токены) |

### Плюсы

- **Максимально быстро для MVP** — одна кодовая база (бэк + фронт). Livewire рендерит HTML на сервере, не нужны отдельные API-эндпоинты
- **Laravel** — батарейки: авторизация, миграции, очереди, админ-панель (Filament)
- **SQLite** на старте — 0 конфигурации, 0 RAM для БД. Когда вырастет — миграция на PostgreSQL
- **Blade + Livewire** — минимальный JavaScript для mobile-first. Тяжёлая работа на сервере
- **Octane + RoadRunner** — PHP в памяти между запросами (~40MB/worker)

### Минусы

- **PHP + Laravel + Octane** — ~120-160MB RAM. SQLite — ещё ~50MB. Итого ближе к 350-400MB с запасом
- **Livewire на мобильных** — каждое действие (drag-n-drop канбана) = AJAX-запрос на сервер. На мобильном интернете лаги. Для реального mobile-first — SPA подходит лучше
- **PHP медленнее Python** для финансовых расчётов с комиссиями (хотя разница не критична)
- **Будущий калькулятор лестниц** (сложные геометрические расчёты) на PHP писать больно. Python (numpy/scipy) справится легче
- **SQLite** — нет `ROW LEVEL SECURITY`, нет параллельной записи (а у нас 5 ролей пишут одновременно — замерщик, менеджер, изготовитель). Проблема при 10+ одновременных запросах
- **Нет Swagger-документации из коробки** (нужен сторонний пакет)

### Вердикт: хорошо для прототипа, слабо для роста

---

## Вариант C — Node.js (Express/Fastify) + React/Vue + PostgreSQL

### Стек

| Компонент | Выбор |
|---|---|
| **Backend** | Node.js 22 + Fastify + Prisma ORM |
| **Frontend** | React 19 (Next.js SSR) или Vue 3 SPA |
| **Database** | PostgreSQL 16 |
| **Auth** | JWT + Telegram login widget (passport-telegram) |

### Плюсы

- **Node.js + Prisma** — типизированный ORM на уровне TypeScript. 21 таблица = автоматические типы, автокомплит, валидация
- **Fastify** — ~2× быстрее Express. ~30MB RAM на процесс. Extremely low overhead
- **Одна экосистема JS/TS** на фронте и бэке — меньше контекстных переключений для разработчика
- **Next.js SSR** — отличный SEO для будущего публичного каталога лестниц (минус — сейчас не нужно, но будет)
- **Telegram login widget** — нативная поддержка через библиотеки
- **Prisma Studio** — визуальный просмотр БД для админа (удобно)

### Минусы

- **Node.js однопоточный** — для финансовых вычислений и отчётов нужно вручную управлять worker_threads или отдельным процессом. Python с asyncio справляется легче
- **Prisma** — толстый ORM (~100MB в node_modules). Для 21 таблицы — нормально, но контейнер будет тяжелее
- **TypeScript сборка** — `npm install` на сервере = ~200-300MB диска + RAM на dev зависимости (надо multi-stage build в Docker)
- **Express/Fastify** — нет встроенной автодокументации (Fastify — swagger через плагин, но без Pydantic-уровня валидации)
- **При 900MB RAM** — NodeJS + React build + Postgres влетают в ~500-600MB. Остаётся 300MB на будущие фичи — мало

### Вердикт: хороший вариант, если команда уже пишет на JS. Но по RAM и сложности — проигрывает Python.

---

## Сравнительная таблица

| Критерий | **A: Python FastAPI + Vue 3** | B: PHP Laravel + Livewire | C: Node.js + React/Next |
|---|---|---|---|
| **RAM (базово)** | ~250-300MB ✅ | ~350-400MB ⚠️ | ~500-600MB ⚠️ |
| **Скорость MVP** | Средняя (FastAPI быстро пишется) | Высокая (Laravel + Blade) | Средняя (TS настройка дольше) |
| **Mobile-first UX** | Отлично (SPA Vue) ⭐ | Слабо (Livewire = лаги на телефоне) | Отлично (React/Vue SSR) |
| **21 таблица / миграции** | SQLAlchemy + Alembic ✅ | Laravel Migrations ✅ | Prisma ✅ |
| **Документация API** | **Swagger — из коробки** ⭐ | Vendor-пакет | plugin fastify-swagger |
| **Калькулятор** (будущее) | Python = numpy ✅ | PHP = ручная реализация ❌ | Node — средне (mathjs) |
| **Telegram интеграция** | aiogram ✅ | botman/open | node-telegram-bot-api |
| **Обучение команды** | Python = low барьер | Laravel — специфичен | TS — средне |
| **Производительность** | Достаточно для 500+ заказов/день | Достаточно | Достаточно |
| **Размер Docker image** | ~150-200MB ✅ | ~250-350MB ⚠️ | ~400-600MB (TS+build) ❌ |

---

## Выбор: Вариант A — Python (FastAPI) + Vue 3 + PostgreSQL + Docker Compose

### Почему именно он

1. **RAM — решающий фактор.** ~250-300MB при старте — почти 2× запас против варианта C. PostgreSQL отъедает ~150MB в любом стеке, но Python FastAPI легче Node.js с TypeScript. PHP Laravel с Octane/RoadRunner тоже тяжелее.

2. **FastAPI + Pydantic** — автодокументация (Swagger/OpenAPI). Для CRM с ролями и финансовыми расчётами — критично: каждый эндпоинт описан и провалидирован. Меньше багов с комиссиями.

3. **Python для будущего калькулятора.** Лестничный калькулятор — это геометрия (теорема Пифагора, синусы, расчёт шага/подступёнка). Python с `math` / в перспективе `numpy` делает это тривиально. На PHP или JS — больше кода.

4. **Vue 3 SPA для mobile-first.** Канбан-доска с drag-and-drop, загрузка фото с телефона, фильтры — всё работает без перезагрузки. Tailwind CSS — light theme из коробки. Итоговый bundle ~30KB gzip — быстро на 3G.

5. **Telegram логин** — aiogram + python-telegram-bot. Telegram Login Widget работает из коробки. На старте — собственный JWT с PIN-кодом, при расширении — кнопка "Войти через Telegram".

6. **Асинхронность** — FastAPI асинхронный от природы. Загрузка фото/договоров не блокирует другие запросы. PostgreSQL через asyncpg — полноценная async поддержка.

### Детали реализации (инфраструктура)

```
docker-compose.yml
├── postgres:16-alpine       — :5432 (internal)
├── backend:                  — :8080 (FastAPI + uvicorn)
│   ├── Python 3.13 slim
│   ├── FastAPI + SQLAlchemy + Alembic
│   └── Async + JWT Auth
├── frontend:                 — отдаёт статику через nginx:alpine
│   ├── Vue 3 + Vite build
│   └── nginx на :3000 (internal)
│
└── Caddy (на хосте)          — :443 → :8080 (backend)
                              — /static → :3000 (frontend)
```

**Схема портов:**
- Хост Caddy: 443 (HTTPS) → контейнер :8080 (FastAPI)
- FastAPI раздаёт SPA-статику или проксирует API
- PostgreSQL только внутри Docker network (не наружу)

**Для старта — достаточно 2 Docker контейнера (без nginx-static):**
```
postgres:16-alpine + backend (FastAPI сам отдаёт статику в dev-режиме)
```

### Аутентификация (поэтапно)

| Фаза | Механизм | Реализация |
|---|---|---|
| **MVP** (текущее) | PIN-код (6 цифр) | Создаётся админом для пользователя. Хранится bcrypt. Вход: PIN → JWT (access + refresh). |
| **Фаза 2** (партнёры) | PIN + пароль | К PIN добавляется passphrase. |
| **Фаза 3** (клиенты) | Telegram Login Widget | OAuth через Telegram Bot. После авторизации — JWT как обычно. |

PIN-код — временная мера. JWT-токены с коротким TTL (15m access + 7d refresh). Refresh token — httpOnly cookie.

### База данных (PostgreSQL — почему не MySQL)

| Критерий | PostgreSQL | MySQL |
|---|---|---|
| **ENUM для статусов** | Нативная поддержка ✅ | Имитация через VARCHAR ❌ |
| **CTE / оконки для финансов** | Отлично ✅ | Средне (с 8.0 — норм) ⚠️ |
| **JSON для гибких полей** | JSONB — супер быстрый ✅ | JSON — медленнее ⚠️ |
| **Row-Level Security** | Нативная RLS ✅ — можно разграничить строки по ролям без middleware | Нет ❌ |
| **shared_buffers** | 128MB хватит ✅ | Буферный пул жрёт больше ⚠️ |
| **Миграции (Alembic)** | Поддержка отличная ✅ | Поддержка отличная ✅ |

PostgreSQL выигрывает по RLS (замерщик видит только свои строки — на уровне БД), аналитике (оконные функции для отчётов по комиссиям) и JSONB для будущих кастомных полей.

### Что НЕ БЕРЁМ и почему

| Технология | Почему нет |
|---|---|
| **Symfony / Laravel** | Тяжёлые (500MB+ контейнер). PHP не нужен под эту задачу |
| **Next.js / Nuxt SSR** | SEO не нужен на старте (закрытая CRM). Только overhead |
| **SQLite** | Нет параллельной записи — а у нас 5 ролей пишут в одну БД |
| **Celery / Redis** | ~100MB+ RAM. Для 10-50 сделок в день не нужны очереди |
| **Adminer / phpMyAdmin** | Лишний вектор атаки. Миграции через Alembic |
| **Django** | Тяжелее FastAPI (~80-100MB vs 60MB). Для REST-бэка — избыточен |
| **GraphQL** | Для CRM с 21 таблицей GraphQL добавит сложности без выгоды |

---

## Итоговая рекомендация

**Использовать Вариант A: Python FastAPI + Vue 3 (SPA) + PostgreSQL + Docker Compose.**

Обоснование:
1. Укладывается в ~300MB RAM — 3-кратный запас
2. Python — лучший язык для будущего калькулятора лестниц
3. FastAPI даёт Swagger-документацию бесплатно (критично для финансов)
4. Vue 3 SPA — лучший UX для мобильной канбан-доски
5. PostgreSQL с RLS — безопасность на уровне строк из БД
6. Изоляция через Docker — Caddy на хосте не трогаем
7. Постепенная миграция аутентификации: PIN → Telegram
