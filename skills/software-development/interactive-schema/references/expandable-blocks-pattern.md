# Expandable/Collapsible Block Pattern — compact dashboards

> Извлечено: 17 июня 2026, переработка дашборда Бизнес-Машины (8 экранов).

## Когда применять

Пользователь хочет компактный обзор с возможностью провалиться в детали. Вместо плоского списка — раскрывающиеся блоки. Каждый блок закрыт по умолчанию, открывается по клику на заголовок.

## Паттерн HTML

```html
<div class="collapse-section">
  <div class="collapse-header" onclick="toggleCollapse('bodyId','chevronId')">
    <span>📋 Заголовок блока</span>
    <span class="collapse-chevron" id="chevronId">▼</span>
  </div>
  <div class="collapse-body" id="bodyId">
    <div class="collapse-body-inner">
      <!-- содержимое -->
    </div>
  </div>
</div>
```

## CSS

```css
.collapse-section {
  background: var(--white);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  margin-bottom: 16px;
  overflow: hidden;
}

.collapse-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  cursor: pointer;
  user-select: none;
  font-weight: 600;
  font-size: 15px;
  transition: background 0.15s;
}

.collapse-header:hover {
  background: var(--blue-light);
}

.collapse-chevron {
  font-size: 12px;
  color: var(--text-muted);
  transition: transform 0.2s;
}

.collapse-chevron.open {
  transform: rotate(180deg);
}

.collapse-body {
  display: none;
  border-top: 1px solid var(--border);
}

.collapse-body.open {
  display: block;
}

.collapse-body-inner {
  padding: 16px 20px;
}
```

## JS

```javascript
function toggleCollapse(bodyId, chevronId) {
  var body = document.getElementById(bodyId);
  var chevron = document.getElementById(chevronId);
  if (body) body.classList.toggle('open');
  if (chevron) chevron.classList.toggle('open');
}
```

## Варианты содержимого

### Чек-лист
```html
<div class="checklist-item">
  <span class="checklist-check">✅</span>
  <span class="checklist-text">Задача выполнена</span>
</div>
<div class="checklist-item">
  <span class="checklist-check">🟡 40%</span>
  <span class="checklist-text">В процессе</span>
</div>
```

### Дорожная карта (фазы с прогресс-барами)
```html
<li class="phase-item">
  <span class="phase-icon">✅</span>
  <span class="phase-info">
    <span class="phase-name">Фаза 0: Инфраструктура</span>
    <span class="phase-desc">Сервер, Caddy, домены</span>
  </span>
  <span class="phase-bar">
    <span class="phase-fill done" style="width:100%"></span>
  </span>
  <span class="phase-pct">100%</span>
</li>
```

### Таблица задач с прогрессом
```html
<table class="todos-table">
  <thead><tr><th>Задача</th><th>Прогресс</th></tr></thead>
  <tbody>
    <tr>
      <td class="task-name">Агент Researcher</td>
      <td>
        <span class="mini-bar"><span class="mini-fill" style="width:20%"></span></span>
        <span class="pct-text">20%</span>
      </td>
    </tr>
  </tbody>
</table>
```

## Принцип: drill-down, не flat list

Пользователь хочет видеть общую картину → кликает → видит детали. На главной странице ВСЕ большие блоки должны быть свёрнуты по умолчанию. Стат-карточки внизу — единственное что видно всегда.
