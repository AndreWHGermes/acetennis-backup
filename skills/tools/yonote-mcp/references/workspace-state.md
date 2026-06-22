# Yonote Workspace State (03.06.2026)

## Workspace
- URL: https://expobaza.yonote.ru
- Owner: Андрей Вишня (magilanss80@gmail.com) — Admin
- Token: WVJHiUzTBGNKqZQKo0TOpgjttgQWzW1XZTIjY5 (admin, активен, с 03.06.2026 — всё ещё работает 21.06.2026)
- Сервер: Debian 13 (trixie), Python 3.13.5, uv 0.11.6, Linux 5.15.0-181-generic
- Hermes Agent: v0.15.1 (2026.5.29)
- Системные показатели (21.06.2026):
  - MEMORY.md: 1113 строк, 180 КБ — заполнен, содержит все факты и конфигурацию
  - USER.md: 22 строки — профиль Андрея
  - state.db: 332 МБ — 3663 сессии, 40171 сообщение (3514 cron / 149 telegram)

## Collections

### 📖 Wiki Hermes
- ID: `8c7e6fa0-1d06-4ee4-bd58-aab9a03c312c`
- URL: https://expobaza.yonote.ru/collection/wiki-hermes-yLN7gCxMdj
- Color: #0300cc
- Documents: 4

Document IDs (stable — не меняются между обновлениями):

| Title | Document UUID | URL ID | Purpose | Revision (21.06.2026) |
|---|---|---|---|---|
| База знаний: инструкция по работе с Hermes | f1f44f44-f144-4feb-8628-ffb3294f0e99 | J6l9Gk5Jcg | User manual | 23 |
| Структура системы: что подключено и работает | c9525584-58fd-425f-8f7c-64c24e5765c3 | EIVIYUVL4u | Tech stack | 21 |
| Проектное пространство: активные проекты | 46039d93-78bb-4b33-97ee-4b5ba5c34f51 | rrRzePLapY | Project statuses | 21 |
| База активных задач Hermes | 9dad0aee-5e87-4b38-b099-7db2e100544e | 3HC5TtAM2i | Task tracking | 22 |

**Revision timeline:**
- 03.06.2026 — rev 4 (initial cron run)
- 04.06.2026 — rev 5
- 05.06.2026 — rev 6
- 06.06.2026 — rev 7
- 07.06.2026 — rev 8
- 08-12.06.2026 — rev 9-13 (continuous daily updates)
- 13.06.2026 — rev 14
- 18.06.2026 — rev 17/17/17/18
- 19.06.2026 — rev 18/18/18/19
- 20.06.2026 — rev 17/17/17/18 (reset after major edit) → 18/18/18/19
- 21.06.2026 — rev 23/21/21/22

**Note:** There are duplicate docs with emoji prefixes (📖 ⚙️ 🎯 📋). The cron updates target the clean-title versions (without emoji). Revision increments by ~1 per day from cron.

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
