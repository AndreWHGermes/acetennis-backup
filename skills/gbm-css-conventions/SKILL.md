---
name: gbm-css-conventions
title: CSS-правила для gbm-template
category: css
description: Конвенции по написанию CSS для проекта gbm-template — приоритет specificity над !important
---

# CSS Convention — gbm-template

## Принцип: specificity > `!important`

**`!important` — крайняя мера.** Используем только когда совсем нет другого варианта (например, перебиваем стили плагина/ядра WP, к которым нет доступа).

**Основной подход:** повышаем специфичность селектора, а не прибегаем к `!important`.

### Как повышать specificity (в порядке предпочтения)

1. **Добавить контекстный селектор** — самый простой способ. Если стиль для `.gbm-grid-2-mob` не пробивает общее правило, добавляем `#primary .entry-content`:

   ```css
   /* ❌ Плохо — не хватает веса, приходится !important */
   .is-layout-grid.gbm-grid-2-mob {
     grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
   }

   /* ✅ Хорошо — добавляем ID контейнера, вес тот же что у конкурента */
   #primary .entry-content .is-layout-grid.gbm-grid-2-mob {
     grid-template-columns: repeat(2, minmax(0, 1fr));
   }
   ```

2. **Цепочка классов** — если нужно без привязки к ID:

   ```css
   .wp-block-group.is-layout-grid.gbm-grid-2-mob { ... }
   ```

3. **Дублирование селектора** (если два класса не помогают):

   ```css
   .gbm-grid-2-mob.gbm-grid-2-mob { ... }
   ```

### WP inline block-supports — специальный случай

WordPress генерирует **inline `<style>` блоки** для каждого экземпляра блока с уникальными хэш-классами:

```css
.wp-block-gallery.wp-block-gallery-2 { gap: 0.5em; }
```

Селектор `.wp-block-gallery.wp-block-gallery-2` имеет вес **0,2,0**. Чтобы гарантированно переопределить, нужен ID + класс + класс (**0,2,3**):

```css
#primary .entry-content .wp-block-gallery.wp-block-gallery {
    gap: var(--content-block-gap);
}
```

Подробнее: `references/wp-block-supports-override.md`

### Когда `!important` допустим

- Переопределение inline-стилей, которые ставит Gutenberg / Swiper / сторонний скрипт.
- Анимации/переходы, где важна гарантия состояния.
- Крайне редко — в утилитарных классах (`.hide-mobile`, `.hide-all`).

### 🚨 `!important` на базовом правиле блокирует ВСЕ override'ы

**Проблема:** Если базовое правило использует `!important` (например, дефолтный мобильный грид), ни одно последующее правило с тем же или бо́льшим весом и без `!important` не сможет его переопределить — `!important` побеждает даже более специфичный селектор, расположенный ниже.

```css
/* ❌ Так нельзя — !important на базовом правиле навсегда блокирует gbm-grid-2-mob */
@media (max-width: 767px) {
    #primary .entry-content .is-layout-grid {
        grid-template-columns: minmax(0, 1fr) !important;
    }
    /* Это правило НИКОГДА не применится — !important на базовом сильнее */
    #primary .entry-content .is-layout-grid.gbm-grid-2-mob {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
```

**Решение:** Не ставить `!important` на правилах, которые должны переопределяться нашими же классами. Каскад и специфичность справляются без него:

```css
/* ✅ Так правильно — gbm-grid-2-mob (специфичнее, ниже) переопределяет */
@media (max-width: 767px) {
    #primary .entry-content .is-layout-grid {
        grid-template-columns: minmax(0, 1fr);  /* без !important */
    }
    #primary .entry-content .is-layout-grid.gbm-grid-2-mob {
        grid-template-columns: repeat(2, minmax(0, 1fr));  /* побеждает */
    }
}
```

**Хороший признак:** если у тебя внутри одной `@media` два правила с одинаковым селектором `#primary .entry-content`, и одно имеет `!important` а другое нет — это ошибка. Либо убери `!important` с базы, либо добавь на оба.

### Проверка перед коммитом

- Пробежаться по CSS и убрать лишние `!important`
- Если есть `!important` — подумать, можно ли заменить повышением specificity
- Если базовое правило имеет `!important`, убедиться что все его override'ы тоже имеют `!important` — ИЛИ убрать `!important` с базы

### 🔍 Питфолл: одинаковый селектор может жить в нескольких CSS-файлах

**Проблема:** Правило `.landing-page .entry-content { padding: 0 var(--site-shell-pad); }` существовало одновременно в `style.css` (строка 194) и `css/content.css` (строка 187). Удаление из одного файла НЕ убирает отступ — второй файл продолжает применяться.

**Когда так бывает:**
- `style.css` — основной файл темы, в нём дублируются правила из подключаемых CSS
- `css/content.css` — переопределение для content-секций, может повторять те же селекторы
- `css/gutenberg-styles.css` — стили для блоков, тоже может пересекаться

**Фикс — всегда проверять `grep` по ВСЕЙ теме перед выводом «готово»:**
```bash
# Перед тем как сказать что правило удалено — проверить ВСЕ css-файлы
grep -rn "селектор" /var/www/html/wp-content/themes/gbm-template/css/
grep -rn "селектор" /var/www/html/wp-content/themes/gbm-template/style.css
```

### 🧩 Gutenberg auto-generated grid (`core-block-supports-inline-css`)

WordPress Gutenberg генерирует **inline `<style>` блок** в `<head>` с уникальными хэш-классами для каждого layout:

```css
.wp-container-core-group-is-layout-0fed8f92 {
    grid-template-columns: repeat(3, minmax(0, 1fr));
}
```

Этот `<style id="core-block-supports-inline-css">` живёт в самом HTML, не в файлах темы. Его **нельзя отредактировать** через CSS-файлы — только переопределить более специфичным селектором.

**Как переопределить (тема vs Gutenberg):**

```css
/* Gutenberg auto-generates: .wp-container-... { grid-template-columns: repeat(3, 1fr) } (0,1,0) */
/* Theme overrides with ID: */
#primary .entry-content .is-layout-grid {
    grid-template-columns: minmax(0, 1fr);  /* (0,1,2,0) — побеждает */
}
```

**Класс `bento-grid-mobile` — сохраняет десктопную сетку на мобильном**

Добавляется в Gutenberg в поле «Дополнительные CSS-классы» группы-сетки. На мобильном grid НЕ схлопывается в 1 колонку, а сохраняет десктопное количество колонок.

**Механизм — `:not(.bento-grid-mobile)` на мобильном правиле:**

В `@media (max-width: 767px)` все правила, которые схлопывают сетку в 1 колонку, используют `:not(.bento-grid-mobile)` — чтобы исключить группы с этим классом:

```css
@media (max-width: 767px) {
    /* Все сетки → 1 колонка, КРОМЕ bento-grid-mobile */
    #primary .entry-content .is-layout-grid:not(.bento-grid-mobile),
    #primary .entry-content .wp-block-group.is-layout-grid:not(.bento-grid-mobile) {
        grid-template-columns: minmax(0, 1fr);
    }

    #primary .entry-content .landing-grid-scroll.is-layout-grid:not(.bento-grid-mobile) {
        grid-template-columns: minmax(0, 1fr);
    }

    /* А классы mobile-stack-2 / gbm-grid-2-mob — выше специфичностью, переопределяют даже :not */
    #primary .entry-content .landing-grid-scroll.is-layout-grid.mobile-stack-2 {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    }
}
```

**Результат:**
| | Без класса | С `.bento-grid-mobile` |
|---|---|---|
| Десктоп | 3 колонки | 3 колонки |
| Мобильный | 1 колонка (схлопнута) | **3 колонки** (десктопная) |

**Важно:** Сам класс `.bento-grid-mobile` НЕ определяет `grid-template-columns` — он просто исключает элемент из мобильного схлопывания. Десктопные колонки задаются Gutenberg auto-generated `wp-container-*` классом.

**CSS (плагин — `style.css` И `editor.css`):** Если класс живёт в кастомном плагине (bm-blocks), CSS-правило нужно добавить в ОБА файла:
- `style.css` — для фронтенда
- `editor.css` — для превью в редакторе Gutenberg

Плагин подключает оба через `block.json`: `"style": "file:./style.css"`, `"editorStyle": "file:./editor.css"`.

Класс переопределяет Gutenberg auto-generated `grid-template-columns` (специфичность 0,1,2,0 > 0,0,1,0).

**Проверить текущие auto-generated стили:**
```javascript
document.getElementById('core-block-supports-inline-css').textContent
```

### Editor-only CSS (админка, не фронтенд)

WordPress editor загружает отдельный набор стилей. **Правила, которые выглядят как баг на фронте, могут быть только в редакторе.**

#### Ключевые отличия редактора

1. **Editor CSS загружается в дополнительном порядке:**
   ```
   1. wp-includes/css/dist/edit-post/classic.min.css   ← core (паттерн classic)
   2. ...другие core стили...
   3. gutenberg-styles.css                                ← тема
   4. gutenberg-editor.css                                ← тема, editor-only (загружается последним!)
   ```

2. **`classic.min.css`** — это файл ядра WordPress, а не темы. Он находится в `wp-includes/css/dist/edit-post/classic.min.css` и грузится **только в редакторе** (не на фронтенд).

3. **Проблемное правило classic.min.css:**
   ```css
   @media (min-width: 600px) {
       [data-align=full] .wp-block-group > .wp-block {
           padding-left: 0;
           padding-right: 0;
       }
   }
   ```
   Оно обнуляет паддинги у **любых** `.wp-block` внутри full-width групп в редакторе. Кастомные блоки (BM Card) тоже попадают под него, теряя свои отступы.

4. **Где исправлять:** Все editor-only overrides — в **`gutenberg-editor.css`** (тема) или **`editor.css`** плагина кастомного блока (например, `bm-blocks/blocks/gbm-card/editor.css`). Эти файлы загружаются последними в редакторе, чтобы побеждать core-стили.\n\n   **Если Theme/Plugin Editor не может сохранить** (нет прав на запись через веб-интерфейс):\n   - Отредактировать через SSH/FTP\n   - Использовать WordPress Customizer → Additional CSS (но стили ниже по специфичности)

#### Как переопределить core editor стиль

```css\n/* В gutenberg-editor.css (тема) или editor.css (плагин блока) — побеждает classic.min.css */\n@media (min-width: 600px) {\n    [data-align="full"] .wp-block-group > .wp-block.wp-block-gbm-template-card {\n        padding-left: var(--content-card-padding) !important;\n        padding-right: var(--content-card-padding) !important;\n    }\n}\n```\n\n**🚨 `inherit` НЕ РАБОТАЕТ — используй CSS-переменную:**\n```css\npadding-left: inherit !important;  /* ❌ даёт 0px — наследует 0 от родителя */\npadding-left: var(--content-card-padding) !important;  /* ✅ берёт из CSS-переменной */\n```\n\n**Почему `inherit` не годится:** core-стиль `[data-align=full] .wp-block-group > .wp-block { padding-left: 0 }` обнуляет padding у родительской группы. `inherit` наследует это обнулённое значение — ничего не исправляет.\n\n**Почему нужен специфичный селектор по классу блока (`.wp-block-gbm-template-card`):**\n- Core использует универсальный селектор `.wp-block`, который ловит ВСЕ блоки\n- Если написать такой же универсальный override (`[data-align=full] .wp-block-group > .wp-block`), он будет той же специфичности и победит только если грузится ПОСЛЕ classic.min.css\n- Добавление класса кастомного блока гарантирует победу независимо от порядка загрузки

**Если gutenberg-editor.css не редактируется через Theme Editor (нет прав на запись):**
- Использовать WordPress Customizer → Additional CSS — но его стили ниже по специфичности (инлайн `<style>` в `<head>`)
- Или `!important` напрямую в Additional CSS
- Или редактировать через SSH/FTP

#### Фронтенд vs редактор — как проверить

```javascript\n// В консоли редактора — проверить паддинги BM Card\nconst f = document.querySelector('iframe');\nif (!f) { console.error('iframe не найден'); }\nconst doc = f.contentDocument;\nconst card = doc.querySelector('.wp-block-gbm-template-card');\nif (!card) { console.error('BM Card не найден'); }\ngetComputedStyle(card).paddingLeft;  // '0px' = core перебил, '24px' (или значение --content-card-padding) = OK\n\n// После сохранения editor.css может потребоваться сброс кэша:\nconst link = Array.from(doc.querySelectorAll('link[rel=\"stylesheet\"]'))\n  .find(l => l.href.includes('editor.css'));\nif (link) link.href = link.href.split('?')[0] + '?cb=' + Date.now();\n```

На фронтенде эта проблема **не возникает** — classic.min.css не загружается на готовой странице.

### Порядок загрузки CSS

Наши кастомные стили должны загружаться **после всех базовых/внешних** для правильного каскада.

Актуальный порядок в `<head>` (frontend):
```
 1. gbm-template-tokens.css        (токены)
 2. gbm-template-reset.css         (сброс)
 3. gbm-template-style.css         (основной style.css)
 4. gbm-template-form-controls.css (компоненты форм)
 5. gbm-template-content-components.css
 6. gbm-template-cf7-styles.css
 7. gbm-template-swiper.css        (свайпер — внешняя)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 8. gbm-template-gutenberg-styles.css  ← НАШИ кастомные
 9. gbm-template-block-*.css           ← стили блоков
10. footer.css, navigation.css, ...
```

**Новые CSS-файлы добавлять:**
- В `functions.php` — **после строки с комментарием** `// Кастомные стили gbm-template`
- В `gbm_template_get_shared_block_styles()` — в конец массива

### Оптимизация CSS-переменных (`:root` / tokens.css)

Принципы:
1. **Плоские значения вместо calc-цепочек.** `14px` лучше, чем `calc(var(--space-step) * 7)`. Никто не меняет `--space-step`, так зачем лишняя косвенность?
2. **Одна цепочка, не глубже 2 уровней.** Если `--foo: var(--bar) → var(--baz)`, лучше развернуть.
3. **Удалять мёртвые дубликаты.** Переменная, которая равна другой и не используется отдельно — кандидат на удаление.
4. **Радиусы — отдельно для разных контекстов.** `--radius` (2px) — для кнопок/инпутов. `--radius-card: 20px` — для карточек/блоков. `--radius-pill: 999px` — для бейджей.

Подробнее со списком удалённых переменных: `references/tokens-optimization.md`

### Примеры из проекта

| Было (с !important) | Стало (specificity) |
|---|---|
| `.is-layout-grid.gbm-grid-2-mob { ... !important }` | `#primary .entry-content .is-layout-grid.gbm-grid-2-mob { ... }` |
| `.pg-reviews { ... !important }` | Переименовать класс на `.gbm-reviews` и использовать контекст |
| `.scroll-row { display: flex !important }` | `#primary .entry-content .gbm-scroll-row.is-layout-grid { display: flex }` |
