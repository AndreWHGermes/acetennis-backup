---
name: stair-bot-visualization
description: "Use when building or fixing 3D/2D stair visualizations in @Stairsmaster_bot — Three.js 3D render, Canvas 2D top view, SVG drawing, П-образная/Г-образная/прямая геометрия."
version: 1.0.0
author: Hermes Agent (Андрей Вишня)
license: MIT
metadata:
  hermes:
    tags: [stairs, three.js, canvas, svg, visualization, stair_bot]
    related_skills: []
---

# Stair Bot — 3D/2D Visualization

## Overview

@Stairsmaster_bot — Telegram bot для расчёта и визуализации деревянных лестниц. Визуализация включает:
- **3D модель** (Three.js r128 + OrbitControls) — встроена в Mini App
- **2D чертёж вид сверху** (Canvas) — встроен в Mini App
- **SVG-чертёж** (для отправки в чат PNG)

## П-образная лестница — правильная геометрия

### Вид сверху (2D Canvas / SVG)

```
  ┌──────────────────────┐
  │  Верхний марш (7..N)  │  ← идёт вверх (по Z+ на экране — вниз)
  │  ┌────────┐ ┌─────┐  │
  │  │ Пл.2   │ │Пл.1 │  │  ← площадки на уровне поворота
  │  └────────┘ └─────┘  │
  │  Нижний марш (1..6)   │  → идёт вверх (по Z+ на экране — вниз)
  └──────────────────────┘
```

**Правила:**
1. **Нижний марш** слева, **верхний марш** справа
2. **Оба марша идут в одном направлении** (по Z+, что на экране = вниз)
3. Марши **параллельны**, сдвинуты по X
4. **Зазор между маршами** = ширина марша (W)
5. **Площадка** — квадрат W×W на уровне окончания нижнего марша
6. **Общая ширина** ≈ 3W (W + W + W)
7. **Нумерация ступеней**: нижний 1..lowerSt, верхний (lowerSt+1)..totalSteps
8. **Для забежных** (winder): трапеции между маршами, сужающиеся от нижнего к верхнему

### 3D модель (Three.js)

Та же логика в трёх измерениях:

```
Вид сверху:
  ────┼────→ X
      │
  ←───┼───→ Z (направление маршей)
  Нижн │ Верхн
  марш │ марш
```

**Параметры в метрах** (все размеры /1000):
- `w` = ширина марша (W/1000)
- `t` = проступь (tread/1000)
- `r` = подступенок (riser/1000)
- `sThick` = толщина ступени (40/1000)
- `stThick` = толщина тетивы (50/1000)

**П-образная:**
- **Нижний марш** (слева): сдвиг X = `-w * 0.75`, ступени от z=0, y=0
- **Площадка**: между маршами (x=0), на высоте `lowerSt * r`
- **Верхний марш** (справа): сдвиг X = `+w * 0.75`, ступени от z=площадка, y=lowerSt*r
- **Тетивы**: BoxGeometry(width=stThick, height=высота_марша, depth=длина_марша) вдоль оси Z
- **Ступени**: BoxGeometry(width=w, height=sThick, depth=t) или ExtrudeGeometry

**Ограждение:**
- На **внутренних сторонах** маршей (между маршами):
  - Нижний марш: ограждение справа (X = xShiftLower + w/2)
  - Верхний марш: ограждение слева (X = xShiftUpper - w/2)
  - Площадка: короткое ограждение между маршами
- Элементы: поручень (Box 0.04×0.04×длина), балясины (Box 0.03×0.9×0.03, шаг = 2 проступи), нижняя рейка

**Г-образная (L):**
- Нижний марш по X, верхний марш по Z (поворот на 90°)
- Площадка или забежные на повороте

### Mini App структура

В файле `/opt/data/stair_bot/mini-app/index.html` (копия в `/var/www/html/stair-mini-app/`):

**Функции:**
- `buildStair3D(p)` — 3D рендер, три блока: straight / l_platform+l_winder / u_platform+u_winder
- `draw2D(p)` — 2D Canvas чертёж, внутри `drawTopView(cx, cy, sc)` для вида сверху
- `load()` — загрузка данных из URL

**Передача параметров в Mini App (URL):**
```
stairType, height, width, steps, riser, tread, angle, length,
lowerSteps, upperSteps, winderSteps, lowerLen, upperLen,
material, grade, finish, constructPrice, treadPrice, railingPrice,
finishPrice, assemblyPrice, discount, price, config, checks (JSON)
```

### SVG-чертёж (для PNG в чат)

Файл: `/opt/data/stair_bot/utils/svg_drawing.py`

Функция `generate_stair_svg(result)` — генерирует SVG вид сверху.
Функция `_draw_top_view(result)` — рисует ступени, площадки, размерные линии (L₁, L₂, W).
П-образная: нижний марш слева, зазор = W, площадки, верхний марш справа, все идут вниз.

## Cloudflare Tunnel

Mini App доступен через временный trycloudflare туннель. Команда:
```
cloudflared tunnel --url http://localhost:8081 --no-autoupdate
```
При запуске создаётся новый URL вида `https://<random>.trycloudflare.com`.

**Важно:** туннели живут не вечно. При `ERR_NAME_NOT_RESOLVED` — создать новый.

Текущий URL и MINI_APP_URL в коде бота (`keyboards/main.py`, `survey.py`) нужно синхронизировать.

## Common Pitfalls

1. **Масштаб 2D чертежа** — `sc` передаётся в `drawTopView()` как пикселей на 1 метр. Расчёт: `sc = viewSize * 0.7 / maxDim * 1000`, где `maxDim` — реальный размер лестницы в мм.
2. **П-образная ≠ два марша в разные стороны.** Оба марша идут в ОДНОМ направлении, просто сдвинуты по X.
3. **Забежные ступени** — не просто прямоугольники, а трапеции, сужающиеся от нижнего марша к верхнему.
4. **URL с русскими символами** может давать 400 Bad Request если слишком длинный. Использовать URL-кодирование через `quote()`.
5. **Cloudflare туннель протухает** — при ошибках соединения с Mini App нужно создать новый.
