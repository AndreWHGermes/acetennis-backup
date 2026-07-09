# Page Flicker / Flash Diagnostics

Когда пользователь сообщает «страница моргает» — первым делом определить: **CSS-фликер** или **перезагрузка страницы**.

## 🔑 Ключевой вопрос пользователю

> «Вы видите значок обновления/загрузки браузера (вкладка перезагружается) или просто визуальное мерцание?»

| Ответ | Диагноз |
|---|---|
| «Значок обновления меняется» / «вкладка перезагружается» / «адресная строка подёргивается» | **Редирект-луп** (см. раздел «Перезагрузка страницы» ниже) |
| «Просто дёргается/мерцает изображение» / «при скролле» / «мелькает» | **CSS-фликер** (см. раздел «Визуальное мерцание» ниже) |

---

## 🔄 Перезагрузка страницы (редирект-луп)

### Причина: `redirectToCabinet()` с отсутствующей ролью

**Симптом:** при открытии `/booking/` (или любого админ-пути) страница перезагружается каждые 1-2 секунды. Браузер показывает индикатор загрузки.

**Причина:** в SPA с auth flow на `localStorage`:
1. `init()` → `isLoggedIn()` = true → `redirectToCabinet()`
2. `redirectToCabinet()` → `localStorage.getItem(LS_ROLE)` = null
3. `else` ветка → `window.location.href = '/booking/'`
4. `/booking/` → `init()` → `isLoggedIn()` = true → шаг 1
  
→ **Бесконечный цикл**, пока не очистить localStorage вручную.

**Фикс в коде:**

```javascript
// app.js — redirectToCabinet()
function redirectToCabinet() {
    const role = localStorage.getItem(LS_ROLE);
    if (role === 'admin' || role === 'director') {
        window.location.href = '/booking/admin/dashboard.html';
    } else if (role === 'client') {
        window.location.href = '/booking/client/dashboard.html';
    } else {
        // Token exists but no role — stale token, clear it
        localStorage.removeItem(LS_TOKEN);
        localStorage.removeItem(LS_PHONE);
        localStorage.removeItem(LS_ROLE);
        localStorage.removeItem(LS_USER);
        localStorage.removeItem(LS_NAME);
        window.location.href = '/booking/';  // now isLoggedIn() returns false
    }
}
```

```javascript
// index.html — init()
async function init() {
    if (isLoggedIn()) {
        const role = localStorage.getItem(LS_ROLE);
        if (role !== 'admin' && role !== 'director' && role !== 'client') {
            // Token exists but role missing/corrupt — clear stale session
            localStorage.removeItem(LS_TOKEN);
            localStorage.removeItem(LS_PHONE);
            localStorage.removeItem(LS_ROLE);
            localStorage.removeItem(LS_USER);
            localStorage.removeItem(LS_NAME);
            return; // stay on login page, no redirect loop
        }
        redirectToCabinet();
    }
}
```

### Другие причины редирект-лупа

- `<meta http-equiv="refresh" content="0; url=...">` — проверить `grep -r 'meta.*refresh\|http-equiv'`
- `window.location.reload()` в бесконечном цикле / setInterval
- Service worker, принудительно обновляющий страницу
- `@app.api_route("/{path:path}")` в FastAPI без fallback-обработчика — ловит все пути и отдаёт index.html

**Диагностика редирект-лупа:**
```javascript
// В консоли браузера — проверить, есть ли service worker
navigator.serviceWorker?.getRegistrations().then(regs => 
    console.log(regs.map(r => r.active?.scriptURL))
)
// Проверить localStorage на битые данные
console.log(localStorage.getItem('fc_token'), localStorage.getItem('fc_role'))
```

---

## 👁️ Визуальное мерцание (CSS-фликер)

### 1. `backdrop-filter: blur()` на sticky/fixed элементах

**Симптом:** страница мерцает при скролле, особенно в Chrome.

**Причина:** `backdrop-filter` на `position: sticky` или `position: fixed` элементе заставляет браузер перерисовывать всю страницу при каждом скролле.

**Фикс:** 
- Убрать `backdrop-filter` со sticky/fixed элементов
- Заменить полупрозрачный фон (`rgba(255,255,255,0.85)`) на сплошной (`#FFFFFF`)
- Добавить `contain: layout style paint` для изоляции перерисовки

**НЕ добавлять** `will-change: transform` и `transform: translateZ(0)` — на некоторых GPU эти свойства **усиливают** фликер на sticky-элементах, а не исправляют его.

### 2. `transition: all` на множестве селекторов

**Симптом:** страница «дёргается» при взаимодействии.

**Причина:** `transition: all` заставляет браузер анимировать ЛЮБОЕ изменение CSS-свойства, включая layout-свойства (width, height, padding, margin, top, left), что вызывает принудительный reflow.

**Фикс:** заменить `transition: all` на конкретные свойства:
```css
/* ❌ Плохо */
.btn { transition: all 0.15s; }

/* ✅ Хорошо */
.btn { transition: background 0.15s, color 0.15s, border-color 0.15s, box-shadow 0.15s; }
```

Проверка: `grep -r 'transition: all' /path/to/css/`

### 3. Loading state + content visible simultaneously

**Симптом:** при загрузке страницы виден «всплеск» — мигает loading-спиннер и контент одновременно.

**Причина:** класс `.hidden` не существует в CSS, поэтому `class="hidden"` не работает — элемент остаётся видимым.

**Фикс:** определить `.hidden { display: none !important; }` в CSS. Проверить что в HTML контент скрыт через этот класс, а loading показан, и JS переключает классы после загрузки:
```javascript
// В HTML: <div id="loading" class="loading-state">... и <div id="mainContent" class="hidden">
// После загрузки API:
document.getElementById('loading').classList.add('hidden');
document.getElementById('mainContent').classList.remove('hidden');
```

### 4. Двойной вызов renderCalendar() / перестроение DOM

**Симптом:** календарь «перерисовывается» при каждом клике, видна пульсация.

**Причина:** функция `selectDay()` вызывает `renderCalendar()` непосредственно, а затем `loadDayBookings()` (или `loadDayShifts()`) снова вызывает `renderCalendar()` — итого два полных innerHTML подряд.

**Фикс:** убрать прямой вызов `renderCalendar()` из `selectDay()`, оставить только опосредованный (через `loadDayBookings()/loadDayShifts()`).

### 5. `resize` listener без debounce

**Симптом:** на мобильных устройствах при повороте/скролле страница дёргается.

**Причина:** `window.addEventListener('resize', handler)` вызывается до 60 раз в секунду, и каждый вызов может вызывать reflow.

**Фикс:**
```javascript
let resizeTimer;
window.addEventListener('resize', function() {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(toggleMobileMenu, 150);
});
```

### 6. Иконки и шрифты «всплывают» после загрузки страницы

**Симптом:** страница сначала загружается без иконок/шрифтов, потом они резко появляются.

**Причина:** 
- Lucide icons: `lucide.createIcons()` заменяет `<i data-lucide>` на SVG после загрузки страницы. Между парсингом HTML и выполнением `createIcons()` иконки невидимы/пусты.
- Google Fonts: загружаются через `@import` в CSS, что блокирует рендеринг или вызывает FOUT.

**Фиксы:**

a) **Fade-in body** — скрыть страницу до рендера иконок:
```html
<body style="opacity:0;">
```
```javascript
lucide.createIcons();
document.body.style.transition = 'opacity 0.15s ease';
document.body.style.opacity = '1';
```

b) **Preconnect для Google Fonts** — ускорить загрузку шрифтов:
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
```

### 7. will-change + translateZ на sticky-элементе

**Симптом:** мерцание при скролле (похоже на backdrop-filter, но фильтра нет).

**Причина:** `will-change: transform` плюс `transform: translateZ(0)` на `position: sticky` элементе. Браузер выделяет отдельный композитный слой, и на некоторых GPU/driver комбинациях это вызывает мерцание.

**Фикс:** убрать `will-change: transform` и `transform: translateZ(0)` со sticky-элементов. Оставить только `contain: layout style paint`.

---

## Порядок расследования

1. **Спросить пользователя:** «Видите значок загрузки/обновления браузера?» — различает редирект-луп и CSS-фликер
2. `browser_console()` — JS-ошибки
3. `browser_navigate()` — проверить что страница открывается
4. Если подозрение на редирект-луп — `navigator.serviceWorker?.getRegistrations()`, проверить localStorage на битые токены
5. Проверить `transition: all` в CSS (`grep -r 'transition: all'`)
6. Проверить `backdrop-filter` на sticky/fixed элементах
7. Проверить `.hidden` класс определён и используется
8. Проверить двойные вызовы render/update функций
9. Проверить debounce на resize/scroll слушателях
10. Проверить Lucide-иконки и Google Fonts
11. Проверить `will-change + translateZ` на sticky-элементах
