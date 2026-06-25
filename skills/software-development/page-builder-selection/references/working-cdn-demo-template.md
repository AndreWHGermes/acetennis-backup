# Рабочий шаблон демо GrapesJS (CDN)

Проверено 25.06.2026: работает через CDN, контент виден в iframe.

## Базовый HTML

```html
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>GrapesJS Demo</title>
  <link rel="stylesheet" href="https://unpkg.com/grapesjs/dist/css/grapes.min.css">
  <style>
    body { margin: 0; }
    #gjs { height: 100vh; }
  </style>
</head>
<body>
<div id="gjs"></div>

<script src="https://unpkg.com/grapesjs"></script>
<script>
const editor = grapesjs.init({
  container: '#gjs',
  fromElement: true,             // обязательно
  storageManager: false,         // своё сохранение
  styleManager: {
    sectors: [{
      name: 'CSS Grid', open: true,
      buildProps: ['display', 'grid-template-columns', 'grid-template-rows', 'gap']
    }]
  },
});

// Блоки регистрируются сразу после init()
editor.BlockManager.add('grid2', {
  label: '2 колонки',
  category: '📐 Сетка',
  content: '<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:20px;">...</div>'
});

// Контент — ТОЛЬКО в on('load')
editor.on('load', () => {
  editor.setComponents(`<div>...</div>`);
  // Открыть панель блоков
  setTimeout(() => {
    const btn = editor.Panels.getButton('views', 'open-blocks');
    if (btn) btn.set('active', true);
  }, 300);
});

// Сохранение в localStorage
function saveProject() {
  localStorage.setItem('gjs', JSON.stringify(editor.getProjectData()));
}

// Экспорт HTML
function exportHTML() {
  const html = editor.getHtml();
  const full = '<!DOCTYPE html>...' + html + '</body></html>';
  // создать Blob → скачать
}
</script>
</body>
</html>
```

## Ключевые требования для работы

1. **CDN для grapesjs** (не локальный файл) — иначе iframe пуст
2. **`fromElement: true`** — обязательно
3. **Блоки** — через BlockManager.add() без сторонних плагинов-пресетов
4. **setComponents()** — только внутри editor.on('load')
5. **Плагин toolbox** — НЕ через CDN (ломает редактор)

## Верификация

После деплоя на Caddy:
1. Открыть URL в browser_navigate
2. Проверить что внутри iframe есть HTML-элементы (видно в accessibility snapshot)
3. Кликнуть на ▣ (квадратик) — открыть панель блоков
4. Перетащить блок на канвас
5. Нажать 💾 Сохранить → обновить страницу → 📂 Загрузить — данные восстановились
