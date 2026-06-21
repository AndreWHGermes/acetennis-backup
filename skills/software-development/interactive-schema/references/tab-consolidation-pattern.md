# Паттерн консолидации вкладок дашборда (12→9)

## Контекст
Дашборд Бизнес-Машины v2.1 имел 12 вкладок. Аудит выявил дублирование и концептуальную путаницу.

## Проблемы до консолидации

| Проблема | Суть |
|----------|------|
| Проекты vs Продукты | Одни и те же сущности в двух вкладках (CRM Лестниц, Дашборд, EXCALIBUR) |
| Процессы vs Рисовалка | Два инструмента визуализации, близкие по смыслу |
| Сервер vs Финансы | Обе системные вкладки |
| Нет ленты событий | Чтобы узнать «что нового» — заходить в каждый проект |
| Главная перегружена | 11 этапов, но нет сводки «сегодня произошло» |

## Решение: 9 вкладок

| Было | Стало | Что изменилось |
|------|-------|---------------|
| Главная | 📊 **Сводка** | + лента событий из data.activity[] |
| Офис | 🏢 **Офис** | Без изменений |
| Канбан | 📋 **Задачи** | Без изменений (только название) |
| Проекты + Продукты | 📁 **Проекты** | + секция «Продукты проекта» внутри каждого |
| Шкаф | 🗄️ **Инструменты** | Без изменений (только название) |
| Подключения | 🔌 **Подключения** | Без изменений |
| Процессы + Рисовалка | 🎨 **Схемы** | Flow-iframe + список схем |
| Участники | 👥 **Команда** | Без изменений (только название) |
| Сервер + Финансы | ⚙️ **Система** | Сервер (сводка+детали) + Финансы (расходы+график+протокол) |

## Шаги реализации

### 1. Обновить data.json
```python
# Добавить products[] в каждый проект
for proj in D['projects']:
    proj['products'] = [...]  # имя, тип, url, статус, дата

# Добавить activity feed
D['activity'] = []  # собрать последние 8 событий из всех projects[].events

# Добавить flow-схемы в schemas[]
D['schemas'].append({'name': 'Контент-завод', 'type': 'Процесс', ...})
```

### 2. Заменить табы в HTML (через patch, не Python!)
- Сайдбар: 12 nav-item → 9 (переименовать + убрать products/draw/server/finance/flow)
- Tab content divs: заменить id и заголовки
- Bottom nav (mobile): 4 основных + «Ещё»
- Mobile popup: 5 пунктов (Инструменты, Подключения, Схемы, Команда, Система)

### 3. Обновить JS
- `TAB_NAMES`: 12 записей → 9
- `switchTab()`: выпилить старые tabId, добавить tab-schemas и tab-system
- `refreshCurrentTab()`: то же самое

### 4. Заменить render-функции
- `renderProducts()` → удалить (поглощён renderProjects)
- `renderDraw()` → удалить (поглощён renderSchemas)
- `renderServer()` → удалить (поглощён renderSystem)
- `renderFinance()` → удалить (поглощён renderSystem)
- Добавить `renderSchemas()`: flow iframe + schema list
- Добавить `renderSystem()`: server summary + finance (async)
- Добавить `buildFinanceChart(fd)`: график + протокол (вызывается из renderSystem)

### 5. renderSystem — особый случай
Сервер рендерится синхронно, финансы асинхронно:
```javascript
function renderSystem() {
  // Сервер — сразу
  el.innerHTML = serverHTML + financeSummaryHTML;
  
  // Финансы — асинхронно через колбэк
  loadFinanceData(function() {
    el.innerHTML += buildFinanceChart(financeData);
  });
}
```

### 6. renderProjects — добавить секцию продуктов
```javascript
if (p.products && p.products.length > 0) {
  html += '<div class="project-body-label">📦 Продукты проекта</div>';
  for (var pr = 0; pr < p.products.length; pr++) {
    var prod = p.products[pr];
    html += '<a href="' + prod.url + '">' + prod.name + ' ' + prod.type + '</a>';
  }
}
```

### 7. Проверка перед деплоем
```bash
# Баланс скобок JS
python3 -c "import re; m=re.search(r'<script>(.*?)</script>', open('index.html').read(), re.DOTALL); js=m.group(1); print(f'Braces: {js.count(chr(123))} open, {js.count(chr(125))} close')"
# Должно быть: open == close

# Проверить что старые tab-id не упоминаются
grep -c 'tab-products\|tab-draw\|tab-server\|tab-finance\|tab-flow' index.html
# Должно быть: 0 (или только в комментариях)

# Проверить что новые функции существуют
grep -c 'function renderSchemas\|function renderSystem\|function buildFinanceChart' index.html
# Должно быть: по 1 на каждую
```

## Типичные ошибки при консолидации

1. **Потеря `}` у loadFinanceData** — при замене renderFinance на renderSystem, закрывающая скобка `loadFinanceData` теряется. Симптом: все вкладки пустые, `D is not defined`. Исправление: добавить `}` после `.catch()` блока.

2. **Python UnicodeEncodeError** — при использовании `open().write()` для HTML с эмодзи. Решение: использовать только `patch`.

3. **Старые tab-id в mobile popup** — если забыть заменить мобильное меню, останутся ссылки на несуществующие вкладки.

4. **renderSystem: двойной вызов el.innerHTML** — сначала `el.innerHTML = html`, потом `el.innerHTML += chartHtml`. Если между ними был клик пользователя — контент сбросится. Лучше: `sysEl.innerHTML += chartHtml` (с проверкой что sysEl существует).
