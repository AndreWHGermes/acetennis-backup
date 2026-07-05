# LifeOS Dashboard — Visual Design Pattern

## Best-of-both-worlds: dark sidebar + bright plates + Material 3 light content

This design emerged from user feedback combining a ChatGPT-generated dark-sidebar concept with the agent's Material 3 light approach.

### Layout
```
┌─────────────┬─────────────────────────────────┐
│  SIDEBAR    │  MAIN CONTENT                   │
│  (dark)     │  (light bg #f2f4f8)             │
│             │                                  │
│  🌿 LifeOS  │  Доброе утро, Андрей! 👋        │
│             │                                  │
│  📋 Обзор   │  ┌──────┬──────┬──────┐         │
│  ✅ Задачи  │  │Зел. │ Крас.│ Син. │         │
│  📅 Кален   │  │Доходы│Расх. │Балнс │         │
│  🎯 Страт   │  └──────┴──────┴──────┘         │
│  💰 Финансы │                                  │
│             │  [Kanban 4 колонки]              │
│  👤 Андрей  │  [Calendar month + events]       │
│    Premium  │  [Strategy projects]             │
└─────────────┴─────────────────────────────────┘
```

### Mobile (<768px)
- Sidebar **hidden** — replaced by **bottom tab bar** (5 кнопок)
- Hamburger menu (☰) in mobile header opens sidebar as overlay
- Bottom tab bar: `📋 📅 ✅ 🎯 💰` with labels
- Full-width content, padding 16px
- Safe area for notch devices: `env(safe-area-inset-bottom)`

### Color tokens
```
--primary: #65b730 (green)           — акценты, кнопки
--secondary: #1d3454 (dark navy)     — sidebar bg, balance card
--surface: #ffffff                    — карточки
--surface-dim: #f2f4f8               — фон страницы
--sidebar-bg: #0f1a2e               — тёмный сайдбар
--error: #ef4444                     — расходы, просрочки
--success: #10b981                   — доходы, готово
--warning: #f59e0b                   — предупреждения
```

### Finance plates (3 cards row)
Each card has: label, large amount in bold, change indicator, subtle mini-chart icon:
- **Income** — light green gradient (#f0fdf4), green text
- **Expenses** — light red gradient (#fef2f2), red text
- **Balance** — dark navy gradient (#1d3454→#1a3050), white text

### Kanban
4 columns: надо / в работе / готово / отложено
- Top color marker on each column header
- Task cards with priority dots (🔴 high, 🟡 medium, 🟢 low)
- Finance tag, date, overdue warning

### Calendar
3 views (Месяц/Неделя/День):
- Month: grid with colored dots by priority (red/orange/green)
- Today: green circle highlight
- Click day → shows events in side panel
- Navigation arrows for prev/next month

### Strategy (projects)
- Card per project: name + percentage + progress bar
- Stages listed: ✅ готово (green) / 🔄 в работе (orange bg) / ⬜ не начато (gray)

### Responsive breakpoints
- <640px: single column everything
- <768px: sidebar → bottom tabs, finance grid → single col, kanban → single col
- <900px: kanban → 2 cols, calendar section → single col
