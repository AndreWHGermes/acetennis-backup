# Color-Grouped Agent/Entity Hierarchy with Legends

> Извлечено: 17 июня 2026, экран «Офис» дашборда Бизнес-Машины.

## Когда применять

Когда на одном экране нужно показать иерархию сущностей (агентов, сервисов, команд), разбитых на смысловые категории. Пользователь должен сразу видеть «кто к какому отделу относится» и быстро находить нужное.

## Модель данных

```javascript
agentCategories: {
  orchestration: { name: 'Управление',   color: '#0052CC', bg: '#E5F0FF' },
  research:      { name: 'Исследование', color: '#7C3AED', bg: '#EDE9FE' },
  creation:      { name: 'Создание',     color: '#059669', bg: '#DCFCE7' },
  analysis:      { name: 'Анализ',       color: '#D97706', bg: '#FEF3C7' },
  infrastructure:{ name: 'Инфраструктура', color: '#0D9488', bg: '#CCFBF1' }
},

agents: [
  { id:'orchestrator', name:'Гермес', category:'orchestration', status:'online',
    icon:'🤖', load:85, subAgents:[...] },
  { id:'researcher', name:'Исследователь', category:'research', status:'standby',
    icon:'🔍', load:0, subAgents:[...] },
  ...
]
```

## Структура экрана

```
┌─────────────────────────────────────────┐
│ ЛЕГЕНДА: ● Управление ● Исследование    │
│          ● Создание   ● Анализ          │
├─────────────────────────────────────────┤
│                                         │
│         ┌──────────────────┐            │
│         │  🤖 Гермес       │  ← синий   │
│         │  Оркестратор     │            │
│         │  Загрузка: 85%   │            │
│         └────────┬─────────┘            │
│                  │                      │
│    ┌─────┬───────┼───────┬─────┐        │
│    ▼     ▼       ▼       ▼     ▼        │
│  [🔍]  [✍️]    [🎨]    [💻]  [🔎]      │
│  фиол  зел     зел     зел   оранж      │
│                                         │
└─────────────────────────────────────────┘
```

## Легенда

```html
<div class="legend-bar">
  <span class="legend-title">Отделы:</span>
  <span class="legend-dot" style="background:#0052CC"></span> Управление
  <span class="legend-dot" style="background:#7C3AED"></span> Исследование
  <span class="legend-dot" style="background:#059669"></span> Создание
  <span class="legend-dot" style="background:#D97706"></span> Анализ
  <span class="legend-dot" style="background:#0D9488"></span> Инфраструктура
</div>
```

```css
.legend-bar {
  display: flex; align-items: center; gap: 16px;
  padding: 12px 16px; background: var(--white);
  border-radius: var(--radius); margin-bottom: 20px;
  flex-wrap: wrap; font-size: 13px;
}
.legend-dot {
  width: 10px; height: 10px; border-radius: 50%;
  display: inline-block; margin-right: 4px;
}
```

## Карточка агента с цветовой категорией

```javascript
// В renderOffice():
var cat = D.agentCategories[agent.category] || {};
var borderColor = cat.color || '#0052CC';
var catBg = cat.bg || '#E5F0FF';

html += '<div class="agent-card" style="border-top:3px solid ' + borderColor + '" onclick="openAgentModal(\'' + agent.id + '\')">';
html += '<div class="agent-icon">' + agent.icon + '</div>';
html += '<div class="agent-name">' + agent.name + '</div>';
html += '<div class="agent-role">' + agent.role + '</div>';
// Загрузка
html += '<div class="agent-load-bar"><div class="agent-load-fill" style="width:' + agent.load + '%"></div></div>';
html += '<div class="agent-load-label">Загрузка: ' + agent.load + '%</div>';
// Саб-агенты
html += '<div class="agent-sub-count">' + (agent.subAgents.length || 0) + ' помощников</div>';
html += '</div>';
```

## Модалка агента с саб-агентами

При клике на карточку — модальное окно с:
- Название, роль, иконка
- Категория (цветной бейдж)
- Шкала загрузки
- Список саб-агентов (если есть)
- «Нет помощников» (если пусто)

```javascript
function openAgentModal(agentId) {
  var agent = null;
  for (var i = 0; i < D.agents.length; i++) {
    if (D.agents[i].id === agentId) { agent = D.agents[i]; break; }
  }
  if (!agent) return;
  var cat = D.agentCategories[agent.category] || {};

  var html = '<div class="modal-window">';
  html += '<button class="modal-close" onclick="closeModal()">✕</button>';
  html += '<div class="modal-body">';
  html += '<div class="modal-icon">' + agent.icon + '</div>';
  html += '<h2 class="modal-title">' + agent.name + '</h2>';
  html += '<p class="modal-role">' + agent.role + '</p>';
  // Категория
  html += '<span class="modal-badge" style="background:' + cat.bg + ';color:' + cat.color + '">' + cat.name + '</span>';
  // Загрузка
  html += '<div class="modal-section"><div class="modal-label">Загрузка</div>';
  html += '<div class="progress-bar-track"><div class="progress-bar-fill" style="width:' + agent.load + '%"></div></div>';
  html += '<span>' + agent.load + '%</span></div>';
  // Саб-агенты
  html += '<div class="modal-section"><div class="modal-label">Помощники</div>';
  if (agent.subAgents && agent.subAgents.length > 0) {
    for (var s = 0; s < agent.subAgents.length; s++) {
      html += '<div class="sub-agent-item">📍 ' + agent.subAgents[s].name + ' — ' + agent.subAgents[s].desc + '</div>';
    }
  } else {
    html += '<p>Нет помощников</p>';
  }
  html += '</div></div></div>';

  showModal(html);
}
```

## Принципы

1. **Категории — первым делом**. Легенда всегда наверху. Без неё цвета непонятны.
2. **Цвета значимые, не декоративные**. Каждая категория = свой смысл (управление/исследование/создание).
3. **Загрузка видна сразу**. На карточке агента всегда progress bar.
4. **Саб-агенты — в модалке**. Не загромождают основной вид, но доступны по клику.
5. **Добавление новых агентов**. Модель `agents[]` расширяема — новый агент просто добавляется в массив с category.
