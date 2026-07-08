# Архитектура системы бронирования «Тело в балансе» v2

## Файловая структура
```
/opt/data/builder/
├── server.py                    # FastAPI + auth + all endpoints
├── settings.json               # настройки клуба
├── booking.db                  # SQLite: users, bookings, abonements
└── tele-v-balance/
    ├── style.css               # дизайн в стиле Sport Priority
    ├── index.html              # главная (запись на занятие)
    ├── login.html              # вход по телефону (код через админа)
    ├── profile.html            # личный кабинет
    ├── admin.html              # админ-панель настройки
    ├── dashboard.html          # дашборд для админа
    └── admin/
        ├── clients.html        # управление клиентами
        └── bookings.html       # все брони
```

## Страницы и их функционал

### Клиентская часть (веб, с телефона)
| Страница | Функционал |
|----------|-----------|
| `/` | Календарь → выбор времени → выбор качели → имя + телефон (без регистрации) |
| `/login.html` | Вход по номеру телефона |
| `/profile.html` | Личный кабинет: активный абонемент, оставшиеся занятия, история прошлых занятий, кнопка «Записаться» |

### Админ-панель
| Страница | Функционал |
|----------|-----------|
| `/admin.html` | Настройки клуба (качели, часы, абонементы) |
| `/dashboard.html` | Статистика: сегодня, неделя, всего |
| `/admin/clients.html` | Список клиентов, их абонементы, история |
| `/admin/bookings.html` | Все брони с фильтрацией по дате/клиенту |

## База данных

### users
- id, phone, name, created_at, abonement_type, abonement_start, abonement_end, abonement_sessions_total, abonement_sessions_left

### bookings
- id, user_id, date, time, equip_id, equip_name, client_name, client_phone, status (confirmed/cancelled/completed), is_trial, created_at

### abonements (готовые типы)
- id, name, days, sessions_count (0 = безлимит)

### sessions_log (история)
- id, user_id, booking_id, date, time, equip_name, attended (bool)

## API endpoints

### Auth
- POST /api/auth/send-code — отправка кода на телефон (через админа или заглушку)
- POST /api/auth/login — вход по коду
- GET /api/auth/me — данные текущего пользователя

### Клиентские
- GET /api/settings — настройки клуба
- GET /api/bookings?date= — свободные/занятые слоты
- POST /api/book — создать бронь (с user_id если авторизован)
- GET /api/profile — данные профиля + абонемент + история
- GET /api/profile/history — история занятий

### Админские
- GET /api/clients — список клиентов
- GET /api/clients/{id} — клиент + его брони + абонемент
- POST /api/abonement/assign — назначить абонемент клиенту
- POST /api/abonement/decrement — списать занятие
- GET /api/stats — статистика
- POST /api/settings — сохранить настройки
