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
