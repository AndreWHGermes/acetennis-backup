# 32-Screen CRM Design Spec

**Source:** Session 2026-06-14, user provided complete screen-by-screen spec for a production-grade CRM.
**Produced via:** ChatGPT → Lovable.dev (1 screen = 1 image) + Claude Opus 4.8-fast (HTML mockup)
**Status:** Design reference — screens approved as visual spec, not yet coded.

## Architecture Principle: 1 Screen = 1 Image

The user established that for AI-based UI generation (Midjourney, GPT Image, Figma AI, Lovable.dev), each screen should be generated as a **separate image/prompt**, not one big multi-screen file. This produces higher-quality, more detailed designs.

## Screen Structure (5 Blocks, 32 Screens)

### Block 1: Administrator (9 screens)

| # | Screen | Purpose |
|---|--------|---------|
| 1 | Главная / Заказы | Main dashboard: KPI cards (revenue, orders, clients, conversion), search, order list, bottom nav |
| 2 | Детализация выручки | Revenue detail: bar chart by month, top-3 orders by value, export button |
| 3 | Детализация заказов | Order detail: status filter chips (Все/Лид/Замер/КП/Договор/Производство), kanban preview |
| 4 | Детализация конверсии | Conversion funnel: 18 leads → 12 measurements → 9 quotes → 7 contracts → 5 productions → 5 completed |
| 5 | Аналитика | Analytics dashboard: revenue chart, status donut, average check, profit, conversion, monthly forecast |
| 6 | Аналитика источников | Source analytics: donut chart (Avito/Site/Recommendations/Instagram/Telegram), source table with conversion |
| 7 | Сотрудники | Employee cards: photo, name, role, online status, earnings, KPI |
| 8 | Профиль сотрудника | Employee profile: photo, name, role, KPI chart, order count, earnings, action history |
| 9 | Финансы компании | Company finances: received, expected, salaries, commissions, accounts receivable, cash flow chart |

### Block 2: Manager (6 screens)

| # | Screen | Purpose |
|---|--------|---------|
| 10 | Лиды | Leads: overdue counter (red), lead list, large "+ Новый лид" button |
| 11 | Новый лид | New lead form: name, phone, address, source, stair type, comment, save button |
| 12 | Сегодня | Today timeline: 10:00 measurement, 12:30 call, 15:00 meeting, 17:30 send CP |
| 13 | Карточка лида | Lead card: name, phone, address, source, comment, call history, action buttons (Call/WhatsApp/Schedule survey) |
| 14 | КП клиенту | Commercial proposal: 3D preview, cost breakdown (staircase, installation, delivery, discount), total, send buttons |
| 15 | Календарь менеджера | Monthly calendar: measurements, meetings, calls, overdue marks |

### Block 3: Surveyor (5 screens)

| # | Screen | Purpose |
|---|--------|---------|
| 16 | Сегодняшние выезды | Today's visits: time-sorted list, status buttons |
| 17 | Карточка замера | Measurement card: address, client, phone, dimensions (height/width/opening), comments, photos |
| 18 | Фотофиксация | Photo grid: stairwell opening, walls, floor, ceiling. Camera button |
| 19 | Маршрут | Route map with markers + numbered list below |
| 20 | Завершение замера | Checklist: dimensions filled, photos taken, comments added, "Передать в расчёт" button |

### Block 4: Manufacturer (4 screens)

| # | Screen | Purpose |
|---|--------|---------|
| 21 | Производство | Production queue: cards with progress bars, deadlines, statuses |
| 22 | Производственная карта | Production card: vertical steps timeline (cutting ✓, welding ✓, grinding ✓, painting ○, assembly ○, installation ○) |
| 23 | Карточка заказа в производстве | Order card: drawing, material, cost, deadline, responsible person, process photos |
| 24 | Финансы изготовителя | Manufacturer finances: total earnings, per-order breakdown (received, remaining, payment status) |

### Block 5: Common Screens (8 screens)

| # | Screen | Purpose |
|---|--------|---------|
| 25 | Полная карточка заказа | Full order card: client, phone, address, source, amount, material, status, timeline, documents, photos, comments, chat |
| 26 | Канбан-доска | Kanban: columns (Lead / Measurement / CP / Contract / Production / Installation / Completed), draggable cards |
| 27 | Чат по заказу | Order chat: messages, files, photos, voice, input field |
| 28 | Документы | Documents: list with PDF previews (CP, contract, act, drawings, photos) |
| 29 | Уведомления | Notification feed: new lead, measurement done, contract signed, payment received, installation complete |
| 30 | AI-Помощник | AI chat: deal probability (82%), production delay risk, next best action suggestions |
| 31 | Календарь производства | Production calendar: weekly view, orders by day, workshop load, deadlines, installations |
| 32 | Партнёры | Partner list: architects, designers, foremen. Per partner: orders brought, sales total, commission, paid |

## Key Design Principles from Approved Mockups

### Dashboard Metrics (Admin)
- 4 clickable KPI cards in a row (different background colors)
- Each card opens a **modal** with detailed breakdown + mini-chart + filtered order list
- Metrics: Revenue 1.96M₽, Orders 12, Clients 8, Conversion 68%

### Color Scheme (confirmed)
- Primary: #1e40af, Accent: #3b82f6, Surface: #ffffff, Background: #f1f5f9, Text: #0f172a
- Metric cards: blue #3b82f6, green #10b981, purple #8b5cf6, orange #f59e0b
- Status badges: Lead #94a3b8, Survey #3b82f6, CP #f59e0b, Contract #10b981, Production #1d4ed8, Completed #047857, Cancelled #ef4444

### Bottom Navigation Per Role
- Admin: Orders | Analytics | Team | Profile
- Manager: Orders | Today | Profile
- Surveyor: Orders | Route | Profile
- Manufacturer: Orders | Finances | Profile

### Card Design
- Client initials in colored circle (left)
- Name (bold), material/address below
- Price + status badge (right)
- Next action date at bottom
- Urgent items: red left border

## Prompt Template for Lovable/ChatGPT (1 screen = 1 image)

When generating individual screens via image-generation AI:

```
Создай мобильный экран (390px, iPhone 15 Pro) для [НАЗВАНИЕ ЭКРАНА] в CRM "Лестницы".

ДИЗАЙН-СИСТЕМА:
- Цвета: primary #1e40af, accent #3b82f6, surface #ffffff, bg #f1f5f9
- Типографика: Inter/system-ui, заголовки 18px bold, текст 14px, мелкий 12px
- Скругления: карточки 16px, кнопки 12px
- Тени: 0 2px 8px rgba(0,0,0,0.06)

[ПОДРОБНОЕ ОПИСАНИЕ ЭКРАНА — все элементы, их расположение, данные, цвета]

СТИЛЬ: продуктовый дизайн уровня Tinkoff / YouDo. Чисто, воздушно, профессионально.
```

## This Design Supersedes

The 32-screen spec replaces the earlier 7-screen and 14-screen prototypes. All new CRM development should reference this complete screen list.
