# Паттерн: кнопка подробного плана на баннере

## Когда использовать
На главной странице дашборда есть синий баннер с глобальной целью. Нужно дать пользователю быстрый доступ к подробному пошаговому плану.

## HTML-паттерн

```html
<div class="banner">
  <div class="banner-text">🎯 Глобальная цель: ...</div>
  <button class="banner-btn" onclick="showGlobalPlan()">📄 Подробный план</button>
</div>
```

```css
.banner-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-top: 10px;
  padding: 6px 14px;
  background: rgba(255,255,255,0.2);
  color: var(--white);
  border: 1px solid rgba(255,255,255,0.3);
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s;
}
.banner-btn:hover { background: rgba(255,255,255,0.3); }
```

## JS: показать план в модалке

```javascript
function showGlobalPlan() {
  var overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.onclick = function(e) { if (e.target === overlay) overlay.remove(); };
  
  var html = '<div class="modal-window" style="max-width:640px;">';
  html += '<div class="modal-close" onclick="this.closest(\'.modal-overlay\').remove()">✕</div>';
  html += '<div class="modal-body">';
  html += '<div class="modal-title">📄 Подробный план</div>';
  
  // Рендер фаз с задачами
  for (var p = 0; p < D.globalPlan.length; p++) {
    var plan = D.globalPlan[p];
    var doneCount = plan.tasks.filter(function(t){return t.done;}).length;
    
    html += '<div style="...">';
    html += '<div>' + plan.phase + ' — ' + doneCount + '/' + plan.tasks.length + ' · ' + plan.pct + '%</div>';
    for (var i = 0; i < plan.tasks.length; i++) {
      var pt = plan.tasks[i];
      html += '<div class="' + (pt.done ? 'done' : '') + '">';
      html += '<span>' + (pt.done ? '✅' : '⚪') + '</span>';
      html += '<span>' + pt.task + '</span>';
      html += '</div>';
    }
    html += '</div>';
  }
  
  html += '</div></div>';
  overlay.innerHTML = html;
  document.body.appendChild(overlay);
}
```

## Структура данных

```javascript
globalPlan: [
  { phase: 'Фаза 0: Инфраструктура', pct: 100, tasks: [
    { task: 'Сервер — root-доступ, Caddy, Docker', done: true },
    { task: 'Домен + SSL', done: true },
    // ...
  ]},
  { phase: 'Фаза 1: Контент-завод', pct: 35, tasks: [...] },
  // ...
]
```

## Примечания
- Модалка = динамический DOM (createElement + appendChild)
- Клик по оверлею закрывает модалку
- Кнопка ✕ тоже закрывает
- План потом корректируется и превращается в чек-лист дорожной карты
