# Отладка drag-and-drop в админке CMS

## Быстрая диагностика

Когда пользователь говорит «перетаскиваю, написано «сохранено», но порядок не сохраняется»:

### 1. Проверить HTTP-метод

```javascript
// В консоли браузера (F12):
await fetch('/api/sections.php', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id:'fs-levels',order:5})}).then(r=>r.json())
// → {"ok": true, "message": "Section exists, use PUT"}  ❌ POST не обновляет!

await fetch('/api/sections.php', {method:'PUT', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id:'fs-levels',order:5})}).then(r=>r.json())
// → {"ok": true, "message": "Section updated"}  ✅ PUT работает
```

**Если POST возвращает `"Section exists, use PUT"`** — это Python CMS, нужно менять JS с POST на PUT.

### 2. Проверить ответ сервера на console.log

Добавить в `onDrop` перед каждым fetch:
```javascript
console.log('[DnD] PUT', s.id, '=', s.order);
const d = await r.json();
console.log('[DnD] ответ:', JSON.stringify(d));
```

### 3. Симулировать DnD из консоли

```javascript
(async () => {
  // Прочитать данные
  const r = await fetch('/api/sections.php');
  const data = await r.json();
  const main = data.filter(s => s.category==='main').sort((a,b)=>a.order-b.order);
  console.log('BEFORE:', main.map(s=>s.id).join(', '));

  // Переместить элемент в пределах категории main
  const srcId = 'fs-groups'; // ID секции
  const src = data.find(s => s.id === srcId);
  const targetCat = 'main';
  const targetIndex = 1;     // позиция в DOM (0-based)

  const others = data.filter(s => s.id !== srcId);
  const beforeNew = others.filter(s => (s.category||'main') !== targetCat);
  const inTarget = others.filter(s => (s.category||'main') === targetCat);
  src.category = targetCat;
  inTarget.splice(targetIndex, 0, src);
  const reindexed = [...beforeNew, ...inTarget];
  reindexed.forEach((s, i) => { s.order = i; });

  // Сохранить через PUT
  for (const s of reindexed) {
    if ((s.category||'main') === targetCat) {
      const resp = await fetch('/api/sections.php', {
        method:'PUT', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({id: s.id, order: s.order})
      });
      console.log(s.id, '→', s.order, (await resp.json()).ok ? '✅' : '❌');
    }
  }

  // Проверить
  const r2 = await fetch('/api/sections.php');
  const data2 = await r2.json();
  const main2 = data2.filter(s => s.category==='main').sort((a,b)=>a.order-b.order);
  console.log('AFTER:', main2.map(s=>s.id).join(', '));
  return 'done';
})();
```

### 4. Проверить файл на диске

```bash
python3 -c "
import json
data = json.load(open('/opt/data/cms/data/sections.json'))
for s in sorted(data, key=lambda x: (x.get('category',''), x.get('order',0))):
    print(f'{s[\"id\"]:20s} cat={s.get(\"category\",\"\"):10s} order={s.get(\"order\",0)}')
"
```

Если данные на диске верные, но в браузере старые — **кэш браузера** (см. Cache-Control).
Если данные на диске старые — **проблема в HTTP-методе** (POST вместо PUT).

## Типовые проблемы DnD

| Симптом | Причина | Фикс |
|---------|---------|------|
| Визуально переставляется, toast «сохранено», после F5 — старый порядок | POST не обновляет (Python CMS) | Заменить `method: 'POST'` на `method: 'PUT'` |
| После F5 — часть данных потеряна (вместо заголовка — `0 символов`) | Race condition: параллельные `fetch` ломают JSON | `for await` — последовательные запросы |
| При перетаскивании в пустую категорию — ничего не происходит | `onZoneDragOver` не устанавливает `dropTarget` | В `onZoneDragOver` установить `dropTarget` |
| При быстром движении мыши — индикатор моргает, секция не перемещается | `onCardDragLeave` очищает `dropTarget` | Удалить сброс `dropTarget` из dragleave |
| Toast «сохранено», API отвечает `ok: true`, но файл не меняется | **POST не обновляет (Python CMS)** — ответ обманчивый | Проверить curl: `curl -X POST ...` → `"use PUT"`, `curl -X PUT ...` → `"Section updated"` |
| После F5 порядок неправильный, хотя данные в JSON верные | **render() не сортирует по order** — отображает в file order | Добавить `.sort((a,b) => (a.order||0)-(b.order||0))` в render() |
| Секция вставляется не туда, куда показывает индикатор | **inTarget не отсортирован** — splice по индексу из DOM (sorted) вставляет в файловый порядок (unsorted) | Сортировать `inTarget` перед splice: `.sort((a,b) => (a.order||0)-(b.order||0))` |
| Изменённый index.html не подхватывается Apache | **Apache кэширует через MMapFile** — держит старый inode в памяти | Удалить и пересоздать файл (новый inode), или перезапустить Apache |

## 🚨 Двойной сервер на одном порту (Apache + Python proxy)

**Ситуация:** Docker контейнер с `network_mode: host` + Apache на хосте. Оба слушают порт 8093 (через SO_REUSEADDR):

```bash
# Внутри контейнера (127.0.0.1) → Python proxy → CMS сервер (8094)
curl -s http://127.0.0.1:8093/api/sections.php  # Server: BaseHTTP/0.6 Python

# Снаружи (Docker gateway / внешний IP) → Apache → PHP backend
curl -s http://172.17.0.1:8093/api/sections.php  # Server: Apache/2.4.67
curl -s http://91.132.57.16:8093/api/sections.php # Server: Apache/2.4.67
```

**Проверка — какой сервер отвечает:**
```bash
curl -s -D - http://URL:PORT/ -o /dev/null 2>&1 | grep "Server:"
# Server: BaseHTTP/0.6 — Python proxy (внутренний)
# Server: Apache/2.4.67 — PHP Apache (внешний)
```

**Почему так происходит:**
- Docker-compose: `network_mode: host` — контейнер делит сетевой стек хоста
- Apache на хосте стартует первым и слушает 0.0.0.0:8093
- Python proxy стартует позже с SO_REUSEADDR и тоже слушает 0.0.0.0:8093
- Ядро распределяет входящие соединения: localhost → последний забиндившийся (Python), внешние → первый (Apache)

**Значение для отладки DnD:**
- Если пользователь заходит через внешний URL — он попадает на Apache/PHP
- Python CMS (требует PUT) → Apache PHP (принимает POST) — разные требования к HTTP-методам!
- Всегда проверять какой сервер отвечает (`Server:` header) перед правками DnD-кода

**Фикс — синхронизировать файлы или использовать прокси:**
1. Скопировать исправленный index.html в Apache docroot (на хосте)
2. Или запустить отдельный прокси-сервер, который API проксирует на Apache, а index.html отдаёт исправленный

## 🚨 Проверка HTTP-метода при DnD: POST vs PUT (Python CMS vs PHP)

**Симптом:** Админка визуально переставляет карточки, показывает `✅ Порядок сохранён`, но после F5 порядок возвращается к старому.

**Причина:** Python CMS сервер разделяет POST и PUT:
- `do_PUT` — обновляет существующую секцию (merge полей) ✅
- `do_POST` — только **создаёт** новые секции. Для существующей возвращает `{"ok": true, "message": "Section exists, use PUT"}` — JS видит `ok: true` и думает «сохранено», но данные **на диск не записаны** ❌

**В PHP CMS оба метода работают** (array_merge в POST-обработчике обновляет существующие записи).

**Фикс — использовать PUT для Python CMS, POST/PUT подходят для PHP CMS.**
```javascript
// Всегда проверять на конкретном сервере!
// 1. Какой Server: заголовок? Python BaseHTTP → PUT. Apache → POST/PUT.
// 2. curl -X POST ...d '{id, order}' → что возвращает?
```
