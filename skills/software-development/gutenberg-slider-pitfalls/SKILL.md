---
name: gutenberg-slider-pitfalls
description: Правила и грабли по работе со слайдерами (gbm-slider), Gutenberg layout, Cover блоками, Swiper и CSS grid/flex на wp-demo. Включает workflow управленца, приоритет Gutenberg-настроек над CSS, запрет фиксированных значений.
---

# Gutenberg + Слайдеры — Правила, Грабли и Workflow

## 🏗️ ФИЛОСОФИЯ ПОДХОДА (предпочтения Фёдора)

1. **Gutenberg layout — первичен, CSS — вторичен.** Сначала менять настройки layout в post_content (flex→grid, columnCount), потом уже CSS. Не лезть в CSS, если можно решить через редактор.
2. **Никаких фиксированных значений.** Ни `height: 300px`, ни `min-height: 250px`. Только структурное растяжение: grid сам делает ячейки одной высоты, flex stretch растягивает детей.
3. **!important — только для inline-стилей.** Когда в HTML стоит `style="min-height:250px"` — только !important перебьёт. Во всех остальных случаях — специфичность селекторов (2-3 класса).
4. **Hermes = управленец, subagent = программист.** Фёдор ожидает, что Hermes делегирует техническую работу программистам, а сам координирует и проверяет результат. Не делать CSS-правки самому в tool call.
5. **Один программист → один файл.** Не параллелить subagents на один и тот же файл — они не видят правки друг друга, результат — мусор/corruption.

---

## 🚨 ТОП-12 ГРАБЛЕЙ

### 1. Cover блоки в слайдерах — inline min-height побеждает CSS
**Симптом:** Cover блок (`.wp-block-cover`) внутри слайдера не растягивается на всю высоту, остаётся 250px.
**Причина:** В post_content инлайн-стиль `style="min-height:250px"`. CSS-правила без `!important` НЕ перебивают инлайн.
**Решение (предпочтительное):** Перевести контейнер на Gutenberg grid layout — grid сам растягивает ячейки, Cover наследует высоту строки.
**Решение (CSS, если grid недоступен):** Только `!important` перебивает инлайн:
```css
.gbm-slider .wp-block-cover { min-height: 100% !important; }
```

### 2. WordPress is-layout-flex перебивает display:grid
**Симптом:** Поставил `.gbm-scroll { display: grid }`, а в браузере всё равно flex.
**Причина:** WordPress добавляет класс `.is-layout-flex` с `display:flex`. Один класс против одного — побеждает порядок (WordPress загружает CSS после плагина).
**Решение:** Селектор с 2 классами или изменение layout в post_content на grid.

### 3. is-layout-flex ставит align-items: center
**Симптом:** Дети flex-контейнера не растягиваются.
**Причина:** WordPress `.is-layout-flex { align-items: center }`.
**Решение:** Явно `align-items: stretch` с селектором в 2+ класса.

### 4. height: 100% в flex-row циклически ломается
**Симптом:** Дети flex-row с `height: 100%` не растягиваются.
**Причина:** В flex-row высота контейнера = max child, `height: 100%` от контейнера = циклическая зависимость → auto.
**Решение:** Использовать `display: grid; grid-auto-flow: column; grid-auto-columns: 1fr` вместо flex.

### 5. ::after на swiper-wrapper создаёт лишний слайд
**Симптом:** В Swiper на мобильном показывает N+1 слайд (пустой).
**Причина:** CSS псевдоэлемент `.swiper-wrapper::after` с `display:block` попадает как дополнительный flex-ребёнок Swiper.
**Решение:** Не добавлять `::after` на `swiper-wrapper`, если он используется Swiper'ом.

### 6. Изменение post_content через wp-cli — ВСЕГДА backup
**Симптом:** После `wp post update --post_content="..."` страница пустая или битая.
**Решение:**
```bash
# 1. Бэкап
docker exec wp-demo wp post get {ID} --field=post_content > /tmp/backup_{ID}.html
wc -c /tmp/backup_{ID}.html  # запомнить размер!

# 2. Обновить
docker exec wp-demo wp post update {ID} --post_content="$(cat /tmp/new_content.html)"

# 3. Проверить размер ПОСЛЕ (должен быть близок)
docker exec wp-demo wp post get {ID} --field=post_content | wc -c
```

### 7. Несколько subagents на один файл — гарантированный мусор
**Симптом:** Второй программист перетирает изменения первого, или в CSS попадает мусор.
**Причина:** Subagents не видят контекст друг друга.
**Решение:** ОДИН subagent = ВСЕ изменения одного файла. Не параллелить на файлы.

### 8. JSON в HTML атрибутах — грязные кавычки
**Решение:** Всегда через htmlspecialchars + json_encode:
```php
echo 'data-options="' . htmlspecialchars(json_encode($data), ENT_QUOTES) . '"';
```

### 9. После делегации — ОБЯЗАТЕЛЬНО проверить результат
**Правило:** После того как subagent отрапортовал "done", Hermes ПРОВЕРЯЕТ сам:
1. browser_navigate на страницу (не пустая?)
2. browser_console: измерить высоты/структуру
3. browser_vision: скриншот (не пустая, карточки ровные?)
4. Если сломано — восстановить из бэкапа, переделегировать с уточнениями

### 10. Subagent результат VS реальность — не доверять на слово
**Симптом:** Subagent пишет "Всё ок, файл изменён", а на деле страница пустая или файл не тронут.
**Правило:** Всегда проверять file modification + browser. Subagent может врать или ошибаться.

### 11. Cover + !important на мобильном ломает Cover везде
**Симптом:** Добавил `min-height: 100% !important` на Cover в слайдере — и Cover блоки вне слайдера схлопнулись.
**Причина:** Селектор слишком широкий.
**Решение:** Ограничивать селектор конкретным слайдером: `.gbm-scroll .wp-block-cover` (не просто `.wp-block-cover`).

### 12. После отката бэкапа — проверить страницу визуально
**Симптом:** Восстановил post_content и CSS из бэкапов, страница пустая.
**Решение:** После любого отката: browser_navigate + browser_vision. Если пусто — возможна проблема с кэшем или бэкап тоже битый.

### 13. gbm-slider-mob: JS не запускается на десктопе — CSS для `.swiper-*` классов мёртвый код
**Симптом:** На десктопе gbm-slider-mob показывает только 1 карточку в grid, или карточки разной высоты, или CSS-правила для `.swiper-wrapper` не работают.
**Причина:** `frontend.js` → `getSwiperConfig()` возвращает `null` для `gbm-slider-mob` при `window.innerWidth >= 782`. `initSlider()` выходит раньше `prepareSwiperDOM()`. Ни `.swiper-wrapper`, ни `.swiper-slide` НЕ СОЗДАЮТСЯ в DOM на десктопе.
**Следствие:** CSS-правила `.gbm-slider-mob .swiper-wrapper { ... }` и `.gbm-slider-mob .swiper-slide { ... }` на desktop — мёртвый код. Они НИЧЕГО не таргетят.
**Диагностика:** `document.querySelector('.gbm-slider-mob .swiper-wrapper')` → `null` на десктопе (даже при наличии правил в CSS).
**Решение:** Для стилизации gbm-slider-mob на десктопе таргетить REAL DOM-детей, а не Swiper-классы:
```css
.gbm-slider-mob.swiper { display: grid; grid-template-columns: repeat(3, 1fr); }
.gbm-slider-mob.swiper > * { /* прямые карточки, а не swiper-slide */ }
```
Проверять фактические классы детей: `.gbm-slider-mob.swiper > .wp-block-group, .gbm-slider-mob.swiper > .wp-block-cover`.

### 14. `getComputedStyle(gridTemplateColumns)` возвращает разрешённые px
**Симптом:** `getComputedStyle(el).gridTemplateColumns` показывает `"592px 272px 272px"` вместо `"1fr 1fr 1fr"`.
**Причина:** Это нормальное поведение браузера — computed style разрешает `1fr` в пиксели.
**Решение:** Не путать с неправильным CSS. Чтобы проверить, что реально в CSS — читать файл через `cat`/`grep`, не computed style.

### 15. `align-items: center` от `is-layout-flex` ломает stretch даже в CSS Grid
**Симптом:** В Grid-контейнере карточки разной высоты, хотя grid должен stretch.
**Причина:** WordPress Group с `layout: flex` получает `.is-layout-flex { align-items: center }`. Даже при `display: grid`, если не переопределён `align-items` — дети центрируются по вертикали.
**Решение:** Явно `align-items: stretch` с селектором в 2+ класса (не ниже специфичности `is-layout-flex`):
```css
.gbm-slider-mob.swiper { align-items: stretch; }
```

### 16. `browser_navigate` может кешировать страницу
**Симптом:** После правки CSS/контента и `browser_navigate` — страница показывает старую версию.
**Решение:** Использовать cache-busting URL-параметр: `http://site.com/page/?t=12345`.
Либо проверить через `browser_console: document.querySelector('.gbm-slider-mob').children.length` — если не совпадает с ожиданиями, навигация закеширована.

---

## ✅ ПРОВЕРЕННЫЕ РЕШЕНИЯ

### Приоритет способов решения (от лучшего к худшему)

| Способ | Пример | Когда |
|--------|--------|-------|
| **Gutenberg layout** | `layout:{"type":"grid","columnCount":4}` | Всегда первым делом |
| **CSS structural** | `align-items: stretch` + 2 класса селектор | Если layout не даёт stretch |
| **CSS !important** | `min-height: 100% !important` | Только для перебивания inline-стилей |

### Равная высота: Gutenberg grid (предпочтительно)

В post_content заменить layout:
```json
// Было (flex — сломает stretch)
"layout":{"type":"flex","flexWrap":"nowrap"}

// Стало (grid — сам растягивает)
"layout":{"type":"grid","columnCount":4}
```
WordPress добавит `.is-layout-grid` + `grid-template-columns: repeat(4, 1fr)`. Если CSS контейнера перебивает display — удалить CSS-правило.

### Равная высота: structural CSS (без !important)

```css
/* Для gbm-scroll на мобильном — только stretch, без height */
@media (max-width: 781px) {
    .gbm-scroll,
    .gbm-scroll-sm {
        align-items: stretch;
    }
}
```

### Удаление лишнего слайда (::after)

Удалить из CSS строку с `gbm-slider-mob.swiper .swiper-wrapper::after`.

### Важно: JS не создаёт Swiper-элементы на десктопе для gbm-slider-mob

При `window.innerWidth >= 782` frontend.js пропускает gbm-slider-mob целиком — `.swiper-wrapper` и `.swiper-slide` НЕ СУЩЕСТВУЮТ в DOM.  
Детальный разбор: `references/swiper-mob-desktop-grid-debug.md`

---

## 🔧 SSH + Docker протокол

```bash
export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0

# Чтение файла
setsid ssh root@91.132.57.16 'docker exec wp-demo cat /путь'

# PHP внутри контейнера
cat script.php | setsid ssh root@91.132.57.16 'docker exec -i wp-demo php'

# Shell
setsid ssh root@91.132.57.16 'docker exec wp-demo sh -c "команда"'

# WP-CLI
setsid ssh root@91.132.57.16 'docker exec wp-demo wp --allow-root post get {ID} --field=post_content'
```

Пароль root: @ceTenn1s
Контейнер: wp-demo
Плагин: gblocks-block-modes (/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css)
Тема: bm-theme (/var/www/html/wp-content/themes/bm-theme/assets/css/cards.css)