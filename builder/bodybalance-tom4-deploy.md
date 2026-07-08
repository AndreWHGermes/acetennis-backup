# Тело в балансе — Том 4. ДЕПЛОЙ И ИНФРАСТРУКТУРА

**Версия:** 1.0
**Статус:** Draft
**Дата:** 7 июля 2026

---

## 1. АРХИТЕКТУРА ДЕПЛОЯ

```
Интернет → 91.132.57.16:80 (Nginx на хосте)
              │
              ├── /booking/ → прокси → localhost:8110 (FastAPI)
              └── / → другие проекты
```

Nginx на хосте проксирует `/booking/` на порт 8110 внутри Docker-контейнера Hermes.

---

## 2. ФАЙЛОВАЯ СТРУКТУРА НА СЕРВЕРЕ

```
/opt/data/builder/
├── server.py                   # FastAPI-приложение
├── booking.db                  # SQLite (автосоздание)
├── settings.json               # Настройки клуба
├── tele-v-balance/             # Статические файлы
│   ├── index.html              # Единая точка входа
│   ├── style.css               # Стили (Sport Priority)
│   ├── app.js                  # JS-маршрутизация
│   ├── admin/                  # Вкладки админа
│   │   ├── dashboard.html      # Статистика
│   │   ├── calendar.html       # Календарь броней
│   │   ├── clients.html        # Список клиентов
│   │   └── settings.html       # Настройки клуба
│   └── client/                 # Вкладки клиента
│       ├── booking.html        # Календарь записи
│       ├── abonement.html      # Мой абонемент
│       ├── contacts.html       # Контакты клуба
│       └── buy.html            # Купить абонемент
├── bodybalance-tom1-concept.md      # Документация
├── bodybalance-tom2-backend-api.md
├── bodybalance-tom3-uiux.md
└── bodybalance-tom4-deploy.md
```

---

## 3. ЗАПУСК

```bash
cd /opt/data/builder && /opt/hermes/.venv/bin/python3 server.py
```

Сервер слушает на `0.0.0.0:8110` с авто-релоад (reload=True для разработки, для продакшна выключить).

---

## 4. АВТОМАТИЧЕСКИЙ ПЕРЕЗАПУСК

**Скрипт-вотчер:** `~/.hermes/scripts/booking-watch.sh`
```bash
#!/bin/bash
if ! curl -sf http://localhost:8110/api/v1/health > /dev/null 2>&1; then
    cd /opt/data/builder
    pkill -f "server.py" 2>/dev/null; sleep 1
    /opt/hermes/.venv/bin/python3 server.py > /opt/data/logs/booking-server.log 2>&1 &
fi
```

**Cron-расписание:** `*/5 * * * *` (каждые 5 минут, no_agent mode)

---

## 5. БЭКАПЫ

База данных: `/opt/data/builder/booking.db`
Настройки: `/opt/data/builder/settings.json`

Для бэкапа достаточно копировать эти 2 файла. Предлагаемый скрипт:

```bash
#!/bin/bash
BACKUP_DIR="/opt/data/backups/booking/"
mkdir -p "$BACKUP_DIR"
cp /opt/data/builder/booking.db "$BACKUP_DIR/booking_$(date +%Y%m%d_%H%M%S).db"
cp /opt/data/builder/settings.json "$BACKUP_DIR/settings_$(date +%Y%m%d_%H%M%S).json"
# Хранить 7 дней
find "$BACKUP_DIR" -name "*.db" -mtime +7 -delete
```

---

## 6. ПРОВЕРКА РАБОТЫ

```bash
# Здоровье API
curl http://91.132.57.16/booking/api/v1/health
# → {"status":"ok","database":"connected"}

# Проверка номера
curl -X POST http://91.132.57.16/booking/api/v1/auth/check \
  -H "Content-Type: application/json" \
  -d '{"phone":"88888888"}'
# → {"success":true,"data":{"status":"admin"}}

# Главная страница
curl http://91.132.57.16/booking/
# → HTML 200
```

---
