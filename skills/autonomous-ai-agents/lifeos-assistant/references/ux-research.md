# LifeOS UX Research — Best Dashboard Patterns

## 6 исследованных продуктов

| Продукт | Тип | Что брать |
|---------|-----|-----------|
| **Linear.app** | PM для команд | Cmd+K, 5 layouts (List/Board/Calendar/Gantt/Table), минимализм |
| **Notion** | All-in-one workspace | Linked databases, 6 views, Relation + Rollup |
| **Plane.so** | Open Source Jira | Initiatives → Milestones, 7 типов виджетов, Saved Views |
| **Vikunja** | Open Source tasks | Quick Add Magic (NLP), subtasks с прогрессом, recurring |
| **Actual Budget** | Personal finance | Envelope budgeting, Cash Flow графики, Rules engine |
| **Habitica** | Gamification | XP + Level, Streak, HP loss за просрочку, награды |

## Рекомендации для LifeOS

### Навигация
- Bottom tab bar на мобилке (5 иконок: Today/Tasks/Calendar/Strategy/Finance)
- Power K (Cmd+K) — глобальный поиск + быстрые действия
- Никакого глубокого сайдбара (Linear-style, а не Notion)

### Календарь
- 3 переключаемых режима: Месяц / Неделя / День
- Цветные точки (🔴🟡🟢) по приоритетам задач — Linear-style
- Текущий день — зелёный кружок (#65b730)
- Клик по дню → список задач
- Длительные этапы проектов — цветные блоки по дням

### Проекты (Стратегический план)
- Initiatives → Milestones (Plane-style)
- Progress bar + % завершения
- Этапы: ✅ готово / 🔄 в работе / ⬜ не начато
- Зависимости между этапами

### Финансы
- Envelope budgeting (Actual-style): категории с лимитами
- Cash Flow график (доходы vs расходы по времени)
- Rules engine — авто-категоризация по ключевым словам

### Геймификация (Phase 5)
- XP за выполненные задачи + closed транзакции
- Level-up: новые возможности дашборда
- Streak: 🔥 N дней без просрочек
- HP loss: накопление просрочек → минус HP
- Награды: 100 XP → час досуга

### Mobile / Responsive
- Каждая вкладка на весь экран
- Tab bar иконки (без текста) на узких экранах
- FAB (Floating Action Button) — быстрая задача
- Scrollable horizontal для финансовых карточек

## Anti-patterns (чегоНЕ делать)
- ❌ Notion-style ∞ вложенность — утонет в долгосрочных проектах
- ❌ Habitica-style RPG аватар на главном экране — отвлекает
- ❌ Сложные кастомные дашборды с перетаскиванием виджетов (Plane-style) — слишком heavy для телефона
- ❌ Много текста на карточках задач (Vikunja) — на мобилке нечитаемо
