# МАППИНГ: Существующий код → Целевая архитектура

## Что берём из index.html / index.js / core-data.js

### 1. Данные (core-data.js) → Backend SQLAlchemy модели + Seed данные
| Существующее | Куда переносим |
|---|---|
| STATUSES (14 статусов) | `backend/app/models/reference.py` → таблица statuses + ENUM |
| USERS (5 пользователей) | `backend/app/models/user.py` → таблица users + Seed |
| CLIENTS (10 клиентов) | `backend/app/models/client.py` → таблица clients + Seed |
| DEALS (сделки) | `backend/app/models/deal.py` → таблица deals |
| DEAL_FINANCE | `backend/app/models/deal.py` → таблица payments |
| TASKS, EVENTS | `backend/app/models/deal.py` → lead_log |

### 2. Бизнес-логика (index.js) → Backend services
| Функция | Куда переносим |
|---|---|
| getClients() — фильтрация по ролям | `backend/app/services/client_service.py` |
| filter по статусу/ответственному | `backend/app/routers/clients.py` → query params |
| Сортировка просрочек (od) | `backend/app/services/client_service.py` |
| Финансы (расчёт комиссий) | `backend/app/services/finance_service.py` |

### 3. Вёрстка (index.html CSS) → Vue 3 компоненты
| CSS блок | Vue компонент |
|---|---|
| .card, .cr (карточки) | `components/ui/ClientCard.vue` |
| .kb, .kc, .kcd (канбан) | `components/ui/KanbanColumn.vue`, `KanbanCard.vue` |
| .mo, .mw (модалка) | `components/ui/Modal.vue` |
| .filters (фильтры) | `components/ui/FilterBar.vue` |
| .sb, .fc (финансы) | `components/ui/FinanceTable.vue` |
| .bn (нижняя навигация) | `components/layout/AppSidebar.vue` |
| .ph, .bal (профиль) | `components/layout/AppHeader.vue` |
| .ro (выбор роли) | `views/auth/LoginView.vue` |

### 4. HTML разметка страниц → Vue views
| Страница | Vue view |
|---|---|
| roleScreen → выбор роли | `views/auth/LoginView.vue` |
| home (канбан) | `views/shared/KanbanBoard.vue` |
| allClients (таблица) | `views/admin/AdminDashboard.vue` |
| finPage (финансы) | `views/admin/AdminFinance.vue` |
| adminPage (управление) | `views/admin/AdminUsers.vue` |
| profilePage (профиль) | `views/shared/ProfileView.vue` |
| modal (карточка клиента) | `views/shared/ClientDetail.vue` |

### 5. Что НЕ берём
| Элемент | Причина |
|---|---|
| Роль "Партнёр" в базовом UI | Не в MVP (будет позже) |
| Drag-n-drop код канбана | Перепишем на vue-draggable-plus |
| Моковые данные (будут живыми) | Только для seed |
| Старый Dockerfile + nginx-conf | Новый Docker Compose с нуля |

---

## ПРОЦЕСС РАЗРАБОТКИ — СТАРТ

### Задача 1: Репозиторий + структура + Docker Compose
🤖🔵 **Hermes + DeepSeek Coder**
