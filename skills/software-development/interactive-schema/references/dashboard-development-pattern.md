# Dashboard Development Pattern — Flat Design, Multi-Screen

> Отработан на дашборде Бизнес-Машины (8 экранов, 1570 строк, один HTML-файл).

## Когда использовать
Пользователь показывает макеты в плоском стиле (Flat Design: белый фон #F4F7F9, акцентный синий #0052CC, лёгкие тени, без градиентов и стекломорфизма).

## Анти-паттерн: Cloud Code + template literals в onclick

**Проблема:** Cloud Code генерирует JavaScript с template literals (`${...}`) внутри HTML-строк, что ломает обработчики событий:
```javascript
// ❌ Cloud Code так делает — ломается:
html += `<div onclick="toggle(${i})">...</div>`;
// В результате: onclick="toggle(' + i + ')" — буквально текст, не индекс
```

**Решение:** ВСЕГДА использовать конкатенацию строк с одинарными кавычками:
```javascript
// ✅ Правильно:
html += '<div class="header" onclick="toggle(' + i + ')">' + name + '</div>';
html += '<button onclick="openModal(\'' + id + '\')">Открыть</button>';
```

При передаче ТЗ Cloud Code — ЯВНО указать этот паттерн и запретить template literals для onclick.

## Дизайн-система
```css
:root {
  --blue: #0052CC; --blue-light: #E5F0FF; --blue-dark: #003D99;
  --white: #FFFFFF; --bg: #F4F7F9; --border: #E1E5EA;
  --text: #1A1A2E; --text-muted: #6B7280;
  --green: #16A34A; --green-bg: #DCFCE7;
  --orange: #F59E0B; --orange-bg: #FEF3C7;
  --red: #DC2626; --red-bg: #FEE2E2;
  --purple: #7C3AED; --purple-bg: #EDE9FE;
  --teal: #0D9488; --teal-bg: #CCFBF1;
  --sidebar-w: 240px; --radius: 8px;
  --shadow: 0 1px 3px rgba(0,0,0,0.08);
  --sidebar-bg: #0F1A2E; --sidebar-hover: #1A2D4A;
}
```

## Структура одного HTML-файла
```
<style>  — дизайн-система, раскладка, компоненты, responsive  </style>
<body>
  <div class="app">
    <aside class="sidebar"> — навигация (desktop) </aside>
    <main> — tab-content контейнеры </main>
    <nav class="bottom-nav"> — мобильная навигация </nav>
  </div>
  <script>
    var D = { ... };  // ВСЕ данные
    function renderDashboard() { ... }  // рендер каждого экрана
    function switchTab(id) { ... }      // навигация
    function toggleCollapse(...) { ... } // раскрывающиеся блоки
  </script>
</body>
```

## Раскрывающиеся блоки (collapse)
```html
<div class="collapse-section">
  <div class="collapse-header" onclick="toggleCollapse('bodyId','chevronId')">
    <span>📋 Заголовок</span>
    <span class="collapse-chevron" id="chevronId">▼</span>
  </div>
  <div class="collapse-body" id="bodyId">
    <div class="collapse-body-inner">...</div>
  </div>
</div>
```
```css
.collapse-body { display: none; }
.collapse-body.open { display: block; }
.collapse-chevron.open { transform: rotate(180deg); }
```
```javascript
function toggleCollapse(bodyId, chevronId) {
  document.getElementById(bodyId).classList.toggle('open');
  document.getElementById(chevronId).classList.toggle('open');
}
```

## Модальное окно (детали)
```javascript
function showModal(title, content) {
  var overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.innerHTML = '<div class="modal-window">' +
    '<div class="modal-close" onclick="this.closest(\'.modal-overlay\').remove()">✕</div>' +
    content + '</div>';
  document.body.appendChild(overlay);
  overlay.addEventListener('click', function(e) {
    if (e.target === overlay) overlay.remove();
  });
}
```

## Мобильная навигация
- Desktop (≥769px): сайдбар слева
- Mobile (≤768px): сайдбар скрыт, верхняя панель (position:fixed; top:0) с 5 иконками + «Ещё» popup
- Контент: padding-top: 80px чтобы не перекрывало
```css
@media (max-width: 768px) {
  .app { grid-template-columns: 1fr; }
  .sidebar { display: none; }
  .main { padding: 20px 16px; padding-top: 80px; }
  .bottom-nav { display: flex; position: fixed; top: 0; ... }
}
```

## Шаблон плана (используется на Главной и в проектах)
Единый формат для всех документов-планов:
```
Этап 1: Название этапа                    ✅ Выполнено · 100%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Описание этапа (1-2 предложения).
  ✅ Пункт 1
  🟡 Пункт 2 (80%)
  ⚪ Пункт 3

Этап 2: Название этапа                    🟡 В работе · 35%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
...
```
Структура данных:
```javascript
globalPlan: [
  { stage: 1, title: '...', status: 'done', pct: 100,
    summary: '...',
    items: [{ text: '...', done: true }, { text: '...', done: false, pct: 80 }]
  }, ...
]
```

## Группировка с легендой
Когда есть несколько групп элементов (агенты, инструменты, подключения):
- Вверху — легенда: цветные точки с названиями групп
- Каждая группа — раскрывающийся блок
- Цветовая кодировка: синий=управление, фиолетовый=исследование, зелёный=создание, оранжевый=анализ, бирюзовый=инфраструктура

## Деплой
```bash
cat index.html | sshpass -p 'PASS' ssh root@HOST "cat > /var/www/dashboard/index.html"
curl -s http://HOST/ | head -5
```

## Список демонов/сервисов: CSS от переполнения описания

В flex-строке с именем (flex:1), портом, описанием и статусом длинное описание (30+ символов) расталкивает соседние элементы — порт наезжает на имя, описание перекрывает статус.

```css
/* Исправление: */
.server-demon-name { flex:1; min-width:0; }          /* имя может сжиматься */
.server-demon-port { flex-shrink:0; }                /* порт фиксирован */
.server-demon-desc { max-width:260px; overflow:hidden; 
                     text-overflow:ellipsis; white-space:nowrap; 
                     flex-shrink:1; }                /* описание обрезается */
.server-demon-status { display:flex; flex-direction:column; 
                       align-items:center; min-width:50px; }  /* статус в колонку */
```

Статус: кружочек ● сверху, «active» снизу по центру — все демоны по одной вертикальной линии.

## Info-(i) подсказки на всех значениях

Каждое числовое значение на дашборде должно иметь поясняющую подсказку:

```html
<!-- CSS -->
.info-dot { display:inline-flex; align-items:center; justify-content:center;
  width:16px; height:16px; border-radius:50%; background:var(--border);
  color:var(--text-muted); font-size:10px; font-weight:700;
  font-style:italic; font-family:serif; cursor:help; margin-left:6px;
  position:relative; flex-shrink:0; }
.info-dot:hover { background:var(--blue); color:#fff; }
```

```javascript
// JS — data-tip рендерится через tooltip при hover/touch
statLabel + ' <span class="info-dot" data-tip="' + tipText + '">i</span>'
```

Где применять:
- Стат-карточки Главной (6 шт.)
- Имена агентов в Офисе (desc агента = tip)
- Продукты (desc продукта = tip)
- Схемы в Рисовалке (desc схемы = tip)
- Метрики Сервера (RAM, диск, CPU, память, State.db, Docker, Inodes) — уже есть
- Карточки финансов (Вчера, За месяц, Всего, Дней учёта)

**Важно:** не добавлять пустые data-tip (будет пустой tooltip). Если нет осмысленного текста — не добавлять info-dot вообще.

## Pitfalls
1. **Cloud Code + template literals** — НИКОГДА не использовать \`...${...}...\` для onclick. Только конкатенация строк.
2. **Мобильная навигация сверху** — Андрей предпочитает навигацию ВВЕРХУ (не снизу). Тень должна быть направлена вниз.
3. **Не показывать всё сразу** — группировать в раскрывающиеся блоки. Пользователь НЕ хочет видеть все данные на одном экране.
4. **Единый шаблон** — формат «Этап N: ...» используется во всех проектах, не придумывать новый под каждый.
5. **JS: `pct !== undefined` ловит 0** — при рендере иконок статуса (`⚪ 🟡 ✅`) выражение `pt.pct !== undefined ? '🟡' : '⚪'` даёт 🟡 для задач с `pct: 0`. Использовать `pt.pct && pt.pct > 0`. Ошибка затрагивает ВСЕ места с иконками: renderDashboard, showGlobalPlan, renderProjectDetail — исправлять сразу везде.
6. **Сущность → все вкладки** — при добавлении агента/продукта обновить data.json во всех секциях: agents, products, connectionGroups, kanban, projects.events, server.demons, stats. Чек-лист: `references/new-entity-checklist.md`.
