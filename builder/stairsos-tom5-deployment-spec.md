# StairsOS MVP — Том 5. DEPLOYMENT & INFRASTRUCTURE

**Версия:** 1.0  
**Статус:** Approved  

---

## 1. Архитектура

```
Internet → HTTPS (443) → Caddy → FastAPI → PostgreSQL / Redis / MinIO
                                                        ↑
                                                  Telegram Bot (aiogram)
```

## 2. Контейнеры (6 шт.)

| Контейнер | Образ | Назначение |
|---|---|---|
| `backend` | python:3.12-slim | FastAPI + Gunicorn |
| `postgres` | postgres:16 | БД |
| `redis` | redis:7-alpine | Очереди, кэш, locks |
| `minio` | minio/minio | Файловое хранилище |
| `caddy` | caddy:latest | HTTPS, reverse proxy |
| `bot` | python:3.12-slim | aiogram 3 Telegram bot |

## 3. Структура сервера

```
/opt/stairs/
├── backend/
├── bot/
├── postgres/
├── redis/
├── minio/
├── docker/
│   ├── docker-compose.yml
│   ├── Dockerfile.backend
│   └── Dockerfile.bot
├── backup/
├── logs/
│   ├── backend.log
│   ├── bot.log
│   ├── postgres.log
│   ├── redis.log
│   └── scheduler.log
└── scripts/
    ├── bootstrap.sh
    ├── backup.sh
    └── health-check.sh
```

## 4. .env (шаблон)

```
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=stairs_crm
POSTGRES_USER=stairs
POSTGRES_PASSWORD=<generate>

REDIS_HOST=redis
REDIS_PORT=6379

MINIO_ENDPOINT=http://minio:9000
MINIO_ACCESS_KEY=<generate>
MINIO_SECRET_KEY=<generate>

BOT_TOKEN=<from @BotFather>
JWT_SECRET=<64+ chars random>
DOMAIN=app.spbstairs.info
CADDY_EMAIL=admin@spbstairs.info
```

## 5. Docker Network

Отдельная сеть `stairs-network`. Внутренние порты не публикуются.

## 6. MinIO Buckets

```
contracts/
photos/
measurements/
production/
acts/
avatars/
templates/
```

## 7. Backup

- Ежедневно в 03:00
- pg_dump + архив MinIO + .env + docker-compose.yml
- Имя: `backup_YYYY_MM_DD_HHMM.tar.gz`
- Хранение: 14 дней
- RTO: ≤ 30 минут

## 8. Disaster Recovery (8 шагов)

1. Развернуть новый сервер (Ubuntu 24.04)
2. Установить Docker
3. Скопировать проект из backup
4. Восстановить PostgreSQL dump
5. Восстановить MinIO
6. Выполнить `docker compose up -d`
7. Проверить `/health`
8. Проверить Telegram-бот

## 9. Bootstrap (первый запуск)

- Создать администратора
- Создать роли (admin, manager, contractor, partner)
- Создать системные настройки
- Создать каталоги в MinIO
- Проверить соединения со всеми сервисами

## 10. Health Checks

```
GET /health → {"status":"ok"}
```

Каждый контейнер: health check. Если любой сервис недоступен → 503.

## 11. Ротация логов

100 MB, 10 архивов.

## 12. Требования к серверу

- CPU: 4 ядра
- RAM: 8 GB
- SSD: 100 GB
- Ubuntu Server 24.04 LTS
- Docker 24+

## 13. Безопасность

- Fail2Ban
- UFW (только 22, 80, 443)
- SSH только по ключам
- Запрет root по паролю
- Автообновления безопасности
- HTTPS (TLS 1.3)
- JWT Secret ≥ 64 символов

## 14. Автоматические проверки после установки

- [ ] Все контейнеры работают
- [ ] PostgreSQL доступен
- [ ] Redis доступен
- [ ] MinIO доступен
- [ ] Backend отвечает
- [ ] Telegram-бот авторизован
- [ ] Применены миграции
- [ ] Создан администратор
- [ ] Созданы справочники
- [ ] Health Check OK

## 15. Definition of Done

- [ ] Одна команда `docker compose up -d` поднимает всё
- [ ] Все сервисы запускаются после перезагрузки
- [ ] Backup без участия админа
- [ ] Восстановление проверено
- [ ] Все настройки в .env
- [ ] Health checks работают
- [ ] Внутренние сервисы не доступны из интернета
