# tokens.css: Дизайн-токены — правила оптимизации

## Принцип: плоские значения вместо calc-цепочек

**Плохо:**
```css
--space-step: 2px;
--space-md: calc(var(--space-step) * 7);  /* = 14px */
--button-padding-y: calc(var(--space-step) * 7);  /* = 14px */
```

**Хорошо:**
```css
--space-md: 14px;
--button-padding-y: 14px;
```

### Почему?

1. **Никто не меняет `--space-step`.** Если бы шаг менялся, сломались бы ВСЕ отступы сразу. Это не гибкость, а хрупкость.
2. **Читаемость.** `14px` понятнее, чем `calc(var(--space-step) * 7)`. Дизайнер выбирает 14px как конкретное значение, а не как «2 × 7».
3. **Производительность.** Меньше вычислений в браузере (микрооптимизация, но в сумме по ~100 переменных даёт эффект).

### Когда calc всё ещё оправдан

Настоящие вычисления, где значение ЗАВИСИТ от других переменных, которые действительно меняются:

```css
/* ✅ Оправдано: зависит от site-header-height (меняется в шапке) */
--site-header-clearance: calc(var(--site-header-height, 78px) + var(--space-sm));

/* ✅ Оправдано: зависит от viewport */
--content-rail-item-width-mobile: calc((100vw - var(--content-rail-pad-x-mobile) * 2) * 0.82);

/* ✅ Оправдано: динамическая высота */
--offcanvas-panel-height: calc(100vh - var(--site-header-height, 78px));
```

### Правило для новых переменных

1. Напиши прямые px/em/%. Если значение — результат умножения константы (2px × N), просто вычисли на ходу.
2. Только если значение строится из ДВУХ динамических переменных — используй `calc()`.
3. Не создавай промежуточные `--*-step` переменные. Они не нужны.
4. **Всегда ставь единицы измерения** (`px`, `em`, `%`). Никогда не пиши голые числа для CSS-значений — `5px`, не `5`. Исключение: `opacity`, `line-height`, `z-index`, `flex-grow/shrink` — настоящие unitless-свойства, не CSS-длины.

## Что было удалено из tokens.css

| Удалено | Тип | Причина |
|---------|-----|---------|
| `--scale-1px` | step-var | Все `calc(var(--scale-1px) * N)` заменены на `Npx` |
| `--scale-2px` | step-var | Был `calc(1px * 2)` → `2px`, заменён на `2px` везде |
| `--space-step` | step-var | Все `calc(var(--space-step) * N)` заменены на `N*2px` |
| `--font-step` | step-var | Все `calc(var(--font-step) * N)` заменены на `Npx` |
| `--radius-step` | step-var | Заменён на `2px` (`--radius`) и `20px` (`--radius-card`) |
| `--radius-soft` | дубликат | = `--radius`, нигде не использовался отдельно |
| `--border-soft` | дубликат | = `--border-muted`, нигде не использовался |
| `--border-default` | дубликат | = `--border-muted`, заменён в `--table-border-color` |
| `--cover-bg-blur: 5` | unitless | Исправлено на `5px` |
| `--bullet-size: 8` | unitless | Исправлено на `8px` |
| + ещё 5 unitless-значений | unitless | Исправлены на `Npx` (29.06.2026) |
