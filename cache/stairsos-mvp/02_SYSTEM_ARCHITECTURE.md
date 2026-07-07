# Архитектура

Telegram Bot
    |
 FastAPI
    |
Business Services
 |   |   |
PostgreSQL Redis MinIO

Фоновые задачи:
- уведомления
- резервное копирование
- синхронизация Google Sheets
