# CRM Mini App — Session Notes (11 June 2026)

## Architecture Evolution from v2

The initial prototype (10 June, v2) was a static HTML mockup with three roles, light theme, mobile-first.
This session evolved it into a **working integrated SPA + PHP/MySQL backend**.

### Key Changes

| Aspect | v2 (10 June) | v3 (11 June, this session) |
|--------|-------------|---------------------------|
| Data | Hardcoded mock data | PHP API + MySQL database |
| Backend | None | GET/POST/PUT /api/clients, users, stats |
| Roles | 3 buttons → alert() | 3 buttons → full cabined | 
| Kanban | Mockup only | Working with status transitions |
| Client card | Placeholder | Full modal with tabs |
| Calculator | Inline mock | Working formula, saves to BD |
| Hosting | Local file only | app.spbstairs.info (live) |

### Implementation Plan (13 этапов, MVP 6)

Full plan in /opt/data/PHASE_PLAN.md. Executed phases:

1. **Стартовая страница** — 3 кнопки выбора роли, красивый дизайн
2. **Список клиентов** — таблица с фильтрацией по роли, загрузка из API
3. **Создание клиента** — кнопка "+", модальная форма снизу
4. **Канбан-доска** — колонки по статусам, перемещение по кнопке →
5. **Карточка клиента** — модалка с тремя вкладками (Данные/Замер/История)
6. **Калькулятор** — формула стоимости с сохранением в БД

### Calculator Formula

```js
const MAT_COEFF = { 'Сосна': 1, 'Дуб': 2.5, 'Бук': 2, 'Ясень': 1.8, 'Металл': 1.2 };

// Расчёт:
area = (height_mm + width_mm) / 1000 * 2   // площадь в м²
base_price = area * 1500 * material_coeff
steps_price = steps_count * 2000
railing_price = railing ? 8000 : 0
finish_price = finish !== 'none' ? 5000 : 0
total = base_price + steps_price + railing_price + finish_price
```

### Technical Decisions

**Stack:** Single HTML file (SPA) + PHP backend + MySQL

**File structure on server (/var/www/stairs/):**
- `index.html` — single-page application (all HTML/CSS/JS inline)
- `api.php` — REST API router (handles /api/clients, /api/users, /api/stats, serves static files)
- `.htaccess` — Apache rewrite rules for clean URLs

**Role-based filtering** (client-side):
- Админ: all clients (no filter)
- Замерщик: lead, contact, measurement only
- Изготовитель: contract, production, delivery, completed only

**Status flow:** lead → contact → measurement → proposal → approval → contract → production → delivery → completed (rejected is separate)

**DB Schema:**
- `clients`: id, name, phone, address, status (ENUM), source, notes, height_mm, width_mm, depth_mm, stair_type, material, total_price, prepayment_pct, created_at, updated_at, role_assigned
- `users`: id, name, telegram_id, role, phone, commission_percent, is_active
- `documents`, `finance` (created but not yet used by frontend)

**Deployment:** Docker Compose (stairs-php :8081, stairs-mysql :3307), Caddy reverse proxy on server

### Pitfalls & Lessons

- **Cloud Code max_iterations on large files** — when editing a 25KB+ file, Cloud Code (via DeepSeek) hits output length limits. Solution: break work into smaller patches, or write new files and replace, rather than editing in place.
- **Reg.ru API zone management is fragile** — after removing A records with `remove_record`, the zone can be "empty" and `add_alias` returns NO_PARAM. Workaround: use `tune_parking` + `remove_record` cycle, or use the web UI directly.
- **Mobile-first matters for field workers** — Ирина (замерщица) uses the app on the phone at measurement sites. Desktop is secondary.
- **Связка блоков** — each new feature was designed to logically extend the previous one: role select → client list → create client → kanban → client card → calculator. This incremental approach was deliberate and user-approved.

### Next Steps (not done this session)
- Этап 7: Telegram Login (replace role selection buttons)
- Этап 8: Финансовый учёт (Админ)
- Этап 9: Документы (загрузка, не заглушки)
- Этап 10: Поиск/фильтры/сортировка расширенные
- Этап 11: Редактирование + удаление клиентов
- Этап 12: Полноценный Telegram Login
