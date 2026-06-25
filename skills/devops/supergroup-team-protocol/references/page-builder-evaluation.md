# Page Builder Evaluation (24.06.2026)

## Итоговый выбор: GrapesJS + grapesjs-plugin-toolbox

Для Бизнес-Машины выбран **GrapesJS** как основной visual page builder. Дополняется плагином `grapesjs-plugin-toolbox` для полноценной поддержки CSS Grid.

## Почему не другие

| Инструмент | Причина отказа |
|---|---|
| **Payload CMS** | Нет drag-and-drop page builder. Нужен Postgres. Нельзя «отдать клиенту» (зависимость от Node.js + БД). |
| **Editor.js** | Плоский массив блоков — нет nested blocks, нет контейнеров. Нельзя сделать сетку/колонки с редактируемым содержимым. |
| **TipTap (ProseMirror)** | Rich-text редактор, не page builder. Сетку, колонки, слайдер, карточки — писать с нуля 2-3 месяца. Нет готового WYSIWYG канваса. |
| **BlockNote** | Только React, молодая экосистема, только базовые блоки. |

## GrapesJS: возможности

- WYSIWYG drag-and-drop page builder из коробки
- Все блоки Gutenberg: текст, заголовки, изображения, кнопки, цитаты, списки, таблицы, разделители, видео/embed
- Flexbox-колонки и CSS Grid (через `grapesjs-plugin-toolbox`)
- Style Manager с кастомными секторами (добавлен сектор CSS Grid)
- Экспорт в чистый HTML + CSS + JSON
- Не требует БД — результат статика
- BSD-3 лицензия (максимально свободная)
- ~290 KB gzip
- 343 плагина в экосистеме

## grapesjs-plugin-toolbox (CSS Grid)

Единственный плагин для GrapesJS, добавляющий визуальный редактор CSS Grid:
- Компонент `css-grid` — контейнер с `display: grid`
- Компонент `grid-cell` — ячейки сетки с направляющими на canvas
- Редактирование `grid-template-columns` / `grid-template-rows` с поддержкой fr, px, %, em, rem, minmax(), auto-fill
- Drag-and-drop ячеек внутри grid-контейнера
- Внутрь ячеек можно добавлять любые блоки (текст, изображения, кнопки, карточки)

Установка: `npm install grapesjs-plugin-toolbox`

## Деплой демки на сервер

```bash
# 1. Установка
cd /opt/data/grapesjs-demo/
npm init -y
npm install grapesjs grapesjs-plugin-toolbox

# 2. Создать index.html с редактором (подключить из node_modules/dist/)

# 3. Скопировать на хост
scp -i ~/.ssh/id_ed25519 index.html root@172.17.0.1:/var/www/grapesjs-demo/
scp -i ~/.ssh/id_ed25519 node_modules/grapesjs/dist/js/* root@172.17.0.1:/var/www/grapesjs-demo/js/
scp -i ~/.ssh/id_ed25519 node_modules/grapesjs/dist/css/* root@172.17.0.1:/var/www/grapesjs-demo/css/

# 4. Права (критично — иначе Caddy отдаёт 404)
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "chmod 644 /var/www/grapesjs-demo/index.html"

# 5. Caddy
ssh ... "echo $'\\nhttp://:8092 {\\n\\troot * /var/www/grapesjs-demo\\n\\tfile_server\\n}' >> /etc/caddy/Caddyfile"
ssh ... "caddy fmt --overwrite /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile"

# 6. Проверить извне
browser_navigate("http://91.132.57.16:8092/")
```

## Важные замечания для демки

1. **Не использовать внешний CSS через canvas.styles** — GrapesJS inlines его в iframe, что может конфликтовать с редактором. Лучше inline-стили прямо в HTML элементах.
2. **Открытие панели блоков** — после `editor.on('load')` ждать ~200ms, потом:
   ```js
   const btn = editor.Panels.getButton('views', 'open-blocks');
   if (btn) btn.set('active', true);
   ```
3. **Сохранение** — через localStorage: `localStorage.setItem('key', JSON.stringify(editor.getProjectData()))`
4. **Автосохранение** — `setInterval(saveProject, 30000)`
5. **Ctrl+S** — перехватывать keydown

## Кастомные блоки (добавляются через JS)

```js
editor.BlockManager.add('grid-2col', {
  label: '2 колонки',
  category: '📐 Сетка',
  content: '<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:20px;">...</div>'
});
```

Блоки группируются по категориям: Сетка, Текст, Медиа, Карточки, Слайдер.

## Бизнес-модель

- Подписка: GrapesJS на нашем сервере, Hermes управляет
- Запасной сервер: скопировать статику на отдельный VPS
- Отказ клиента: отдать ZIP с HTML + JSON проекта — клиент открывает в любом браузере/хостинге
