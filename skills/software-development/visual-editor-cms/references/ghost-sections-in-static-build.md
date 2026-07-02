# Ghost sections in static rebuild output

## Симптом

Пользователь удаляет секцию через админку. API возвращает `{ok: true}`, тост «✅ Секция удалена». 
Но секция всё ещё отображается на сайте (`output/index.html`).

## Причина

Архитектура static-rebuild:

1. Админка → API → изменяет `sections.json` (данные корректны)
2. Сайт — это `output/index.html`, **статический слепок** на момент последней сборки
3. `build.php` не вызывается автоматически после DELETE/PUT

Удаление из `sections.json` ≠ удаление с сайта. Пока не пересобран `build.php`, 
старый HTML остаётся в `output/index.html`.

## Как проверить

```bash
# Сравнить количество секций
docker exec cms-php python3 -c "import json; print(len(json.load(open('/var/www/html/data/sections.json'))))"
grep -c 'fullscreen-overlay' /var/www/html/output/index.html  # должно совпадать
```

## Фикс

### В админке — автосборка после удаления

```javascript
async function confirmDelete() {
  if (!deleteTargetId) return;
  const id = deleteTargetId;
  closeDeleteModal();
  try {
    const r = await fetch('/api/sections.php?id=' + id, { method: 'DELETE' });
    const data = await r.json();
    if (data.ok) {
      toast('✅ Секция удалена');
      await load();
      // ⚡ Автосборка после удаления
      await fetch('/api/build.php');
      toast('✅ Сайт обновлён');
    }
  } catch(e) { toast('❌ Ошибка', 'error'); }
}
```

### Вручную

```bash
# Через API
curl http://91.132.57.16:8093/api/build.php

# Через docker exec
docker exec cms-php php /var/www/html/api/build.php
```

## Профилактика

Любое изменение данных (DELETE, PUT, POST, DnD reorder) требует пересборки. 
Админка уже имеет кнопку «♻️ Собрать сайт» — но при автоматических операциях 
(удаление, DnD) нужно вызывать `/api/build.php` программно.
