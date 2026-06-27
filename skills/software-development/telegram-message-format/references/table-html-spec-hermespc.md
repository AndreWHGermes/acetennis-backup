# HermesPC Table — HTML + CSS спецификация

Источник: директива пользователя 26.06.2026 (вторая сессия). Спецификация скопирована из интерфейса HermesPC.

## Структура HTML

```html
<div class="report">
  <table>
    <thead>
      <tr><th>Заголовок 1</th><th>Заголовок 2</th></tr>
    </thead>
    <tbody>
      <tr><td>Данные 1</td><td>Данные 2</td></tr>
      <tr><td>Данные 3</td><td>Данные 4</td></tr>
    </tbody>
  </table>
</div>
```

## CSS-параметры

```css
.report {
  border: 1px solid #d9d9d9;
  border-radius: 18px;
  overflow: hidden;
  background: #ffffff;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th {
  background: #efefef;
  padding: 18px;
  font-weight: 600;
  text-align: left;
  border-right: 1px solid #d9d9d9;
  color: #222;
}
td {
  background: #ffffff;
  padding: 18px;
  border-top: 1px solid #d9d9d9;
  border-right: 1px solid #d9d9d9;
  vertical-align: top;
  color: #333;
}
th:last-child,
td:last-child {
  border-right: none;
}
```

## Ключевые параметры

- Скругление: только у контейнера (border-radius: 18px + overflow: hidden)
- Границы: 1px solid #d9d9d9
- Заголовок: #efefef
- Ячейки: #ffffff
- Отступы: 18px (или 20px)
- Последняя колонка: border-right: none

## Альтернатива — CSS Grid

Для максимального контроля над толщиной линий и скруглением углов:
```css
display: grid;
grid-template-columns: 40% 60%;
```
Каждая ячейка — отдельный `<div>`.
