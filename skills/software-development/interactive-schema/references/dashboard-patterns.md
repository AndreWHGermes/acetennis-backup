# Паттерны дашборда Бизнес-Машины

Проверенные подходы, выученные на пересборке дашборда (17.06.2026).

## 1. Раскрывающиеся блоки (collapse)

```css
.collapse-section { margin-bottom:12px; }
.collapse-header { 
  cursor:pointer; padding:12px 16px; background:var(--white);
  border-radius:var(--radius); box-shadow:var(--shadow);
  display:flex; justify-content:space-between; align-items:center;
  font-weight:600;
}
.collapse-body { display:none; }
.collapse-body.open { display:block; }
```

**JS:** `toggleCollapse(bodyId, chevronId)` — принимает ID блока и шеврона.

## 2. Модалка с подробным планом

Для документов с этапами — создавать модалку динамически (не статический HTML):
- `document.createElement('div')` с классом `modal-overlay`
- Контент генерируется из данных `D.globalPlan`
- Закрытие: клик по оверлею + кнопка ✕ + Escape
- `max-height:70vh; overflow-y:auto` чтобы не уходило за экран

## 3. Агенты с цветовыми категориями

- Каждая категория — свой цвет (см. agent-definitions.md)
- Карточки компактные: 120-130px ширины, padding 8-10px
- В модалке: промт (monospace блок), ВХОД/ВЫХОД (цветные блоки), саб-агенты с промтами
- Группировка по отделам: `.dept-group` с цветной рамкой и `.dept-header`

## 4. Канбан — компактный

```css
.kanban-board { display:flex; gap:10px; overflow-x:auto; }
.kanban-column { min-width:180px; max-width:220px; flex-shrink:0; }
```

- 5 колонок: Бэклог, К выполнению, В работе, Проверка, Готово
- Кнопка «Развернуть/Сжать» меняет max-width
- Карточка кликабельна → модалка с деталями задачи (проект, описание, прогресс)

## 5. Шкаф инструментов

- Легенда — компактная: цветные блоки с названием группы и счётчиком (3/4)
- Каждая группа — раскрывающийся блок с таблицей
- Каждый инструмент — **кликабельная строка** → модалка с описанием, проектами, портами

## 6. ONCLICK — только конкатенация строк

**ПРАВИЛЬНО:**
```javascript
html += '<div onclick="openModal(\'' + id + '\')">...</div>';
```

**НЕПРАВИЛЬНО (template literals ломаются):**
```javascript
html += `<div onclick="openModal('${id}')">...</div>`;
```

Cloud Code при сборке использовал template literals — все onclick сломались. Урок: только конкатенация с одинарными кавычками.
