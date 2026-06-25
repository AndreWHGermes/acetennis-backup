# GrapesJS Demo — установка и настройка

**Дата установки:** 24.06.2026
**Сервер:** acetennis.ru (91.132.57.16), Docker-контейнер → хост Caddy
**Порт:** 8092
**Ссылка:** http://91.132.57.16:8092/

## Что установлено

| Компонент | Версия | Откуда |
|---|---|---|
| GrapesJS | latest | npm, CDN через unpkg |
| grapesjs-plugin-toolbox | latest | npm, dist скопирован на хост |
| Caddy | 2.11.3 | хост Ubuntu |

## Структура на хосте

```
/var/www/grapesjs-demo/
├── index.html          # сам редактор
├── js/
│   ├── grapes.min.js   # 1.1 MB (290KB gzip)
│   └── grapesjs-plugin-toolbox.min.js  # 43 KB
└── css/
    ├── grapes.min.css   # 61 KB
    └── grapesjs-plugin-toolbox.min.css  # 10 KB
```

## Caddy config

```caddyfile
http://:8092 {
	root * /var/www/grapesjs-demo
	file_server
}
```

## Что работает в демо

### Панель управления (верхняя)
- 💾 **Сохранить** — проект в localStorage, автосохранение каждые 30 сек
- 📂 **Загрузить** — восстановить из localStorage
- 📄 **Экспорт HTML** — скачать site.html (полный документ с inline стилями)
- 📋 **Экспорт JSON** — скачать project-data.json (для передачи/бэкапа)
- **Ctrl+S** — быстрое сохранение

### Визуальный редактор
- Левая панель: блоки (текст, заголовки, изображения, кнопки, видео, карты, embed)
- Центр: WYSIWYG канвас с drag-and-drop
- Верхняя панель: слои, стили, настройки, device preview (desktop/tablet/mobile)
- Правая панель: Style Manager с секцией CSS Grid

### CSS Grid (через grapesjs-plugin-toolbox)
Плагин добавляет компонент `css-grid` с:
- Визуальные направляющие на канвасе
- Настройка `grid-template-columns` / `grid-template-rows`
- Поддержка `fr`, `px`, `%`, `em`, `rem`, `minmax()`, `auto-fill`
- Настройка column-gap / row-gap
- Drag-and-drop ячеек

### Style Manager — секция "CSS Grid"
Добавлена кастомно через JavaScript после инициализации редактора:
```js
styleManager: {
  sectors: [
    { name: 'CSS Grid', open: false, buildProps: [
      'display', 'grid-template-columns', 'grid-template-rows',
      'grid-auto-flow', 'gap', 'justify-items', 'align-items',
      'justify-content', 'align-content',
    ]},
  ]
}
```

## Как использовать

1. Открыть http://91.132.57.16:8092/
2. Таскать блоки слева на канвас
3. Правой кнопкой — настройки каждого блока
4. Выбрать блок → правая панель Style Manager → CSS Grid
5. После редактирования: 💾 Сохранить (или Ctrl+S)
6. 📄 Экспорт HTML — готовый сайт

## Известные проблемы

- Плагин `grapesjs-plugin-toolbox` использует устаревший jQuery-подобный API — может требовать адаптации под новые версии GrapesJS
- При повторной установке: проверить что порт 8092 не занят другим проектом
