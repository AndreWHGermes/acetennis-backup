# RAG Memory — Production Setup (Бизнес-Машина, 25.06.2026)

## Параметры сервера

| Параметр | Значение |
|-----------|---------|
| Порт | 8769 (localhost, внутри контейнера) |
| Модель | `paraphrase-multilingual-MiniLM-L12-v2` (fastembed) |
| Размер | ~460MB RAM (+ ~200MB ChromaDB) |
| Измерение | 384 |
| Чанков загружено | ~1297 |
| Файлов проиндексировано | ~673 |
| Venv | `/opt/data/rag/.venv/` (Python 3.13) |
| Сервер | `/opt/data/rag/rag_server.py` |
| Хранилище | `/opt/data/rag/chroma_db/` (SQLite + векторы) |
| Watchdog | `/opt/data/scripts/rag-watchdog.sh` (cron каждые 5 мин) |

## Структура загруженных данных

```
/opt/data/rag/documents/
├── golden-library/     — файлы из /opt/data/golden-library/sites/
├── standards/          — файлы из /opt/data/standards/
├── profiles/           — SOUL.md всех 13 агентов
├── skills/             — все скиллы
├── scripts/            — скрипты инструментов
├── playbook/           — правила и кейсы
├── state/              — agent_ratings, feedback_history, weight_history
├── topics/             — контексты топиков
├── registry/           — ports.md и другие реестры
├── yonote/             — 18 документов из Wiki Hermes (Yonote MCP)
└── tools/              — мета-инструменты (vector-vote.py, pipeline-builder.py etc.)
```

## Автозапуск

Watchdog cron (каждые 5 минут) проверяет что порт 8769 отвечает.
Если сервер упал — перезапускает:

```bash
/opt/data/scripts/rag-watchdog.sh
```

s6-сервис не установлен (нет прав root на /etc/s6-overlay).

## Проверка работоспособности

```bash
# Статус
curl -s http://localhost:8769/status | python3 -m json.tool

# Поиск
curl -s "http://localhost:8769/search?q=дизайн сайта" | python3 -m json.tool

# Добавление
curl -s -X POST http://localhost:8769/add \
  -d '{"file":"/opt/data/profiles/critic/SOUL.md"}'

# Удаление документа
curl -s -X POST http://localhost:8769/delete \
  -d '{"source":"critic-SOUL.md"}'
```

## Связанные инструменты

| Инструмент | Назначение |
|-----------|-----------|
| `/opt/data/tools/rag-query.py` | Форматированный вывод RAG-поиска в консоль |
| `/opt/data/rag/.venv/bin/python3` | venv с fastembed + chromadb |
| `/opt/data/scripts/rag-watchdog.sh` | Watchdog перезапуска |
| `/opt/data/rag/chroma_db/` | Персистентное хранилище ChromaDB |
