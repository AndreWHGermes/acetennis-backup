---
name: wordpress-content-editing-methods
description: Методы редактирования контента WordPress и когда их использовать
---

# Методы редактирования контента WordPress

## Сводка (коротко)

| Метод | Когда использовать | Надёжность |
|-------|------------------|------------|
| **wp.data API** | ✅ Всегда, когда открыт редактор в браузере | ⭐⭐⭐ Высокая |
| **Code Editor** | ⚠️ Только для маленьких вставок (< 500 символов) | ⭐⭐ Средняя |
| **REST API** | ✅ Когда редактор НЕ открыт, или нужна автоматизация | ⭐⭐⭐ Высокая |
| **Визуальный редактор** | ⚠️ Только точечные ручные правки | ⭐⭐ Средняя |
| **SSH/terminal (WP-CLI)** | ✅ Когда есть shell-доступ к серверу | ⭐⭐⭐ Высокая |

---

## Приоритет (по убыванию)

### 1. wp.data API — ОСНОВНОЙ МЕТОД для программируемых изменений

Когда редактор уже открыт в браузере — **всегда через wp.data**.

**Алгоритм:**
```javascript
// 1. Получить текущие блоки
const blocks = wp.data.select('core/block-editor').getBlocks();
const serialized = wp.blocks.serialize(blocks);

// 2. Трансформировать (замены, конвертации и т.д.)
const transformed = transformFunction(serialized);

// 3. Записать через Gutenberg store
wp.data.dispatch('core/editor').editPost({ content: transformed });
// Save включится автоматически

// 4. Нажать Save в браузере (browser_click на ref кнопки Save)
```

**Плюсы:** Нет ограничения длины (`browser_type` обрезает), правильный change detection, Save включается, Undo работает.

**Минусы:** Требует открытого редактора в браузере.

**Важно:** После `editPost({ content })` кнопка Save включается автоматически. Если Save не включился — content не изменился (проверить длину содержимого). Не нужно дополнительно триггерить savePost() — пользователь сам нажмёт Save.

**❗ НЕ использовать browser_type для записи содержимого Code Editor:** текст > 2000 символов обрезается, `input` event не всегда пробуждает Gutenberg store. Всегда через wp.data API.

### 2. REST API — для автоматизации без браузера

Когда нужно изменить контент без открытого редактора (или после завершения сессии).

**Алгоритм:**
```bash
# Получить nonce из страницы админки
NONCE=$(curl -s 'http://site/wp-admin/post.php?post=ID&action=edit' -b cookies.txt | grep -oP '_wpnonce=\K[a-f0-9]+')

# Обновить пост
curl -s -X POST 'http://site/wp-json/wp/v2/pages/ID' \
  -H "X-WP-Nonce: $NONCE" \
  -H "Content-Type: application/json" \
  ### 2. REST API — для автоматизации без браузера

  Когда нужно изменить контент без открытого редактора (или после завершения сессии).

  **❗ CRITICAL: используй `context=edit` для `content.raw`**

  `content.rendered` возвращает HTML без Gutenberg-комментариев. PUT такого контента → Classic Block.

  `content.raw` (доступен с `?context=edit`) — сырые комментарии Gutenberg. PUT → корректные отдельные блоки.

  **Алгоритм (через browser_console, когда браузер уже открыт):**
  ```javascript
  // 1. Получить nonce:
  const nonce = window.wpApiSettings?.nonce || '';

  // 2. GET raw content with Gutenberg comments (content.raw)
  const getRaw = (id) => {
    var x = new XMLHttpRequest();
    x.open('GET', `/wp-json/wp/v2/pages/${id}?context=edit&_fields=content`, false);
    x.setRequestHeader('X-WP-Nonce', nonce);
    x.send();
    return JSON.parse(x.responseText).content.raw;
  };

  // 3. Transform and PUT back
  const putPage = (id, rawContent) => {
    var x = new XMLHttpRequest();
    x.open('PUT', `/wp-json/wp/v2/pages/${id}?context=edit`, false);
    x.setRequestHeader('X-WP-Nonce', nonce);
    x.setRequestHeader('Content-Type', 'application/json');
    x.send(JSON.stringify({ content: rawContent }));
    return JSON.parse(x.responseText);
  };
  ```

**🥷 Copy page structure from one page to another** — `references/copy-page-structure-via-rest.md`
Полный рецепт: взять rendered content страницы-образца (GET), извлечь секцию (первый cover), модифицировать текст/классы, продублировать, отправить PUT в целевую страницу. Использует синхронный XHR для простоты.

**Если REST API не работает** (ошибка nonce/cookie) — падаем на wp.data API (если редактор открыт).

### 3. Code Editor — ТОЛЬКО для микро-правок

Категорически НЕ ИСПОЛЬЗОВАТЬ для массовых замен! `browser_type` обрезает текст > 2000 символов.

**Максимум:** заменить одно слово, исправить один атрибут в небольшом блоке.

**Если нужно сделать замену:**
1. Открыть Code Editor
2. Получить содержимое через browser_console: `document.querySelectorAll('textarea')[1].value`
3. Трансформировать в Python/JS (в execute_code)
4. Записать обратно через wp.data API (выход из Code Editor → выполнить через консоль)

### 4. Визуальный редактор — точечные ручные правки

Использовать для:
- Изменить текст одной карточки
- Добавить/удалить одну карточку
- Поменять атрибуты через боковую панель

НЕ использовать для массовых конвертаций блоков.

### 5. Редактирование CSS файлов темы (через Theme File Editor)

Через `/wp-admin/theme-editor.php?file=style.css&theme=gbm-template`.

**Алгоритм (через браузерную консоль):**
```javascript
// 1. Найти textarea
const ta = document.getElementById('newcontent');

// 2. Прочитать, трансформировать, записать
let css = ta.value;
css = css.replace('старое', 'новое');
ta.value = css;

// 3. Отправить форму через fetch (ВАЖНО: form.submit() не работает!)
const form = document.forms[1]; // форма с name="template"
const fd = new FormData(form);
fd.set('newcontent', ta.value);
fd.delete('submit'); // ⚠️ Без этого fetch ломается — input name="submit" shadowит нативный метод
const res = await fetch(form.getAttribute('action'), { method: 'POST', body: fd });
// res.text() должен содержать 'File edited successfully'
```

**ВАЖНО:** `form.submit()` не работает, т.к. input с `name="submit"` shadowит нативный `HTMLFormElement.submit()`. Всегда через `FormData` + `fetch`.

### 6. WP-CLI (через terminal)

Когда есть SSH-доступ к серверу WordPress (WP-CLI установлен):

```bash
wp post update 123 --post_content='<serialized blocks>' --path=/var/www/wp
```

---

## Типовые сценарии

### Конвертация типа блоков (Group → BM Card)
**Метод:** wp.data API
```javascript
// 1. Сериализовать
// 2. Заменить регуляркой
// 3. editPost({ content })
// 4. Нажать Save
```
**Почему:** много замен, browser_type оборвёт, Code Editor не подходит.

### Замена текста в заголовках
**Метод:** wp.data API или REST API
```javascript
// Через wp.data проще — замена в сериализованном виде
```

### Добавление новой карточки в конец секции
**Метод:** визуальный редактор или wp.data API
- Если блок простой → нажать "Add block" в редакторе
- Если нужно программно → через wp.data

### Смена паддинга/цвета у всех карточек
**Метод:** wp.data API + замена атрибутов в сериализованном виде

---

## Типовые проблемы и решения

| Проблема | Решение |
|----------|---------|
| `browser_type` оборвал текст | Использовать wp.data API напрямую |
| Save не включается после замены | Проверить, что `wp.data.dispatch('core/editor').editPost()` вызван и content изменился |
| REST API: `rest_cookie_invalid_nonce` | Nonce устарел или не совпадает с cookie. Обновить страницу админки (логин заново) и получить свежий через `window.wpApiSettings.nonce` |
| Рендеред HTML через REST API → Classic Block | Использовать `?context=edit` для получения `content.raw` (с Gutenberg-комментариями), не `content.rendered` |
| Editor canvas пустой после Code Editor | Выйти из Code Editor → Gutenberg перепарсит. Если ошибка — откроется визуальный редактор без изменений |
| Нужно отменить изменения | Нажать Undo (кнопка в тулбаре) или `wp.data.dispatch('core/editor').undo()` |
