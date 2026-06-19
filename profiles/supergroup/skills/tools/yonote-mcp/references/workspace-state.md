# Yonote Workspace State (03.06.2026)

## Workspace
- URL: https://expobaza.yonote.ru
- Owner: Андрей Вишня (magilanss80@gmail.com) — Admin
- Token: WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5

## Collections

### 📖 Wiki Hermes
- ID: `8c7e6fa0-1d06-4ee4-bd58-aab9a03c312c`
- URL: https://expobaza.yonote.ru/collection/wiki-hermes-yLN7gCxMdj
- Color: #0300cc
- Documents: 4

| Title | URL ID | Purpose |
|---|---|---|
| 📖 База знаний: инструкция по работе с Hermes | J6l9Gk5Jcg | User manual |
| ⚙️ Структура системы: что подключено и работает | EIVIYUVL4u | Tech stack |
| 🎯 Проектное пространство: активные проекты | rrRzePLapY | Project statuses |
| 📋 База активных задач Hermes | 3HC5TtAM2i | Task tracking |

### 🏗️ Система и инфраструктура
- ID: `3faa3abd-4df9-4c86-98a1-516adc0de7f1`
- URL: https://expobaza.yonote.ru/collection/sistema-i-infrastruktura-3ikte4WLqw
- Documents: 5

| Title | URL ID |
|---|---|
| 🏗️ Система и инфраструктура Hermes — Панель управления | D5jziWqR5t |
| 📦 Скиллы | 6vQNlJN4Vc |
| 🧠 Память | DlXbD3uhV4 |
| 👑 Иерархия | FpAQdgGytS |
| 🤖 Субагенты | ecjcZIy8tZ |

### 🪜 Лестницы
- ID: `29b108f0-fb38-432a-8946-38e941379c5d`
- Documents: 9 (client base, workflows)

### Other
- **Привет! 👋** (ID: `663d86e0-79a3-4a6b-9750-5469697b0d70`) — 4 default Yonote docs

## Cron Jobs
- **Ежедневное обновление Wiki Yonote** — job_id: 4c88b5c5d6d2
  - Schedule: 0 23 * * * (daily at 23:00)
  - Updates all 4 Wiki Hermes docs from Hermes memory

## Known Issues
1. MCP stdin mode breaks on second instance — use REST API for create/update
2. Token in Python: `***` → `...` (Ellipsis literal), use separate variable assignment
3. `collections_documents` endpoint returns 404 — use `documents.list` instead
