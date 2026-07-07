# 🏗 Проект: CRM для межэтажных лестниц — полный контекст
**Дата:** 6 июля 2026
**Домен:** app.spbstairs.info
**Сервер:** 91.132.57.16 (порт 8760 → Docker, порт 8081 → crm-old)
**Автор плана:** Андрей Вишня + Hermes Agent

---

## 1. Исходное состояние

### На сервере (app.spbstairs.info)
- Docker: PHP 8.2 (apache) + MySQL 8.0, Caddy прокси
- `api.php` — полный REST API: CRUD клиентов, пользователи, статистика
- `schema.sql` — 4 таблицы: clients, users, documents, finance
- Падение системы ~28 июня — контейнеры не восстановлены

### Локально (stairs-miniapp/)
- `index.html` — SPA на мок-данных (9 клиентов):
  - Таблица + Канбан-доска (6 колонок: Лид→Замер→КП→Производство→Доставка→Завершено)
  - Модалка карточки клиента с таймлайном
  - Диаграмма Ганта
  - Поиск/фильтр
  - Переключение Table/Kanban
- `v2/index.html` — мобильная версия с ролевым переключением

### Ещё есть на диске сервера
- `/opt/data/rlm-analysis-wooden-stairs.md` — RLM-анализ (7 конкурентов, MVP)
- `/opt/data/sketches/lesnitsy-bento/index.html` — макет (бенто-стиль, тёмная тема)
- `/opt/data/sketches/lesnitsy-mockup/index.html` — макет (mobile-first, светлая)
- RAG: site-plan-lesnitsy.md, copywriter-texts.md — план и тексты

---

## 2. Ролевая модель (из UX-аудита)

| Роль | Кто | Что видит |
|------|-----|-----------|
| 👑 Администратор | Андрей | Всё: канбан, таблица, финансы, админ-панель, профиль |
| 📞 Менеджер | — | Заявки до согласования, список с контактами, статистика просрочек |
| 📐 Инженер-замерщик | Ирина | Только свои замеры, назначенные клиенты |
| 🏭 Изготовитель | Василий | Заказы от договора и дальше, контакты клиента — после подписания |

---

## 3. API эндпоинты (api.php)

| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/clients | Список клиентов (фильтр: ?role=measurer) |
| POST | /api/clients | Создать клиента |
| GET | /api/clients/:id | Карточка клиента |
| PUT | /api/clients/:id | Обновить |
| DELETE | /api/clients/:id | Удалить |
| GET | /api/users | Список пользователей |
| POST | /api/users | Создать пользователя |
| GET | /api/finance?client_id=X | Платежи клиента |
| POST | /api/finance | Добавить платеж |
| GET | /api/finance/summary | Сводка |
| GET | /api/documents?client_id=X | Документы |
| POST | /api/documents | Загрузить файл |
| GET | /api/documents/:id/download | Скачать |

---

## 4. Поэтапный план разработки (13 этапов)

### MVP (быстрый запуск — 1 день)
1. **Docker + БД** — поднять контейнеры, инициализировать MySQL
2. **Стартовая страница + выбор роли** — 3 кнопки: Админ/Замерщик/Изготовитель
3. **Список клиентов из API** — таблица вместо моков
4. **Канбан + модалка** — переиспользовать из stairs-miniapp/index.html
5. **Разграничение по ролям** — Админ видит всё, Замерщик → Лид/Замер/КП, Изготовитель → Производство/Доставка/Завершено
6. **Деплой** — скопировать на сервер, проверить

### После MVP
7. **Калькулятор лестницы** (Замерщик) — высота×ширина×коэф.типа×коэф.материала
8. **Финансовый учёт** (Админ) — таблица finance, платежи, сводка
9. **Документы** (Изготовитель) — загрузка/скачивание PDF
10. **Поиск, фильтры, сортировка** — ?search=, ?status=, ?sort=
11. **Редактирование + удаление** — CRUD
12. **Telegram Login** — вместо кнопок, авторизация через TG
13. **Финальный деплой**

---

## 5. Структура БД (schema.sql)

**clients**: id, name, phone, address, source, status (lead|contact|measure|offer|production|delivery|completed), responsible_id, height_mm, width_mm, depth_mm, stair_type, material, total_price, notes, created_at, updated_at

**users**: id, name, role (admin|manager|measurer|manufacturer), telegram_id, phone, email, created_at

**documents**: id, client_id, name, type, file_path, uploaded_by, created_at

**finance**: id, client_id, type (deposit|payment|commission|refund), amount, description, date, created_by, created_at

---

## 6. Калькулятор лестницы

Базовая цена = высота×ширина×коэффициент_типа×коэффициент_материала

**Типы**: маршевая=1.0, винтовая=1.3, на косоурах=0.9, на больцах=1.1
**Материалы**: металлокаркас=1.0, дерево=1.5, бетон=0.8, стекло=2.0
