# Трёхмаршевая П-образная лестница — исправление схемы

## Проблема

В первоначальной реализации П-образная (u_platform/u_winder) рисовалась неправильно: нижний марш по Z+, верхний — по X (вбок). Это неверно — П-образная лестница имеет **два параллельных марша, идущих в одном направлении**, повёрнутых на 180° друг относительно друга и соединённых площадкой.

## Правильная архитектура (вид сверху)

```
  ┌──────────────────────────┐
  │  Верхний марш            │
  │  7  8  9  10  11  12     │  ← идёт вверх по Z+
  │          (ступени)       │
  │                          │
  │  ┌──────────┐ ┌───────┐  │
  │  │  Пл.2    │ │ Пл.1  │  │  ← две или одна площадка
  │  └──────────┘ └───────┘  │
  │                          │
  │  1  2  3  4  5  6        │  → идёт вверх по Z+
  │  Нижний марш             │
  └──────────────────────────┘
      X-              X+
```

## Трёхмерная координатная схема (Three.js)

```javascript
// Все размеры в метрах (делим мм на 1000)
const w = W / 1000;              // ширина марша
const t = tread / 1000;          // проступь
const r = riser / 1000;          // подступенок
const sThick = 40 / 1000;        // толщина ступени

// Нижний марш (слева по X, идёт по Z+)
for (let i = 0; i < lowerSt; i++) {
  const step = new THREE.Mesh(
    new THREE.BoxGeometry(w, sThick, t),
    stairMat
  );
  step.position.set(
    -w * 0.75,                    // сдвиг влево
    i * r + sThick / 2,          // высота
    i * t + t / 2                // вдоль Z+
  );
  stairGroup.add(step);
}

// Площадка между маршами
const platZ = lowerSt * t + w / 2;
const plat = new THREE.Mesh(
  new THREE.BoxGeometry(w * 1.5, sThick + 0.001, w),
  platformMat
);
plat.position.set(0, lowerSt * r + sThick / 2, platZ);
stairGroup.add(plat);

// Верхний марш (справа по X, идёт по Z+, после площадки)
const upperZ = lowerSt * t + w;  // за площадкой
for (let i = 0; i < upperSt; i++) {
  const step = new THREE.Mesh(
    new THREE.BoxGeometry(w, sThick, t),
    stairMat
  );
  step.position.set(
    w * 0.75,                              // сдвиг вправо
    (lowerSt + i) * r + sThick / 2,       // высота продолжается от нижнего
    upperZ + i * t + t / 2                 // вдоль Z+ после площадки
  );
  stairGroup.add(step);
}
```

## Canvas 2D вид сверху

```javascript
// Масштаб: sc = px на метр (расчёт из draw2D)
const stepSz = sc * w;   // ширина марша в px
const tSz = sc * t;      // глубина ступени в px
const gap = stepSz;      // зазор между маршами = ширина одного марша

// Нижний марш (слева)
for (let i = 0; i < lowerSt; i++) {
  const x = cx - gap / 2 - stepSz;
  const y = cy + i * tSz;
  ctx.fillRect(x, y, stepSz, tSz);
  ctx.strokeRect(x, y, stepSz, tSz);
  ctx.fillText(i + 1, x + stepSz / 2, y + tSz / 2 + 3);
}

// Площадка
const platY = cy + lowerSt * tSz;
ctx.fillRect(cx - gap / 2 - stepSz, platY, stepSz, stepSz);  // Пл.1
ctx.fillText('Пл.1', cx - gap / 2, platY + stepSz / 2 + 3);
ctx.fillRect(cx + gap / 2, platY, stepSz, stepSz);            // Пл.2
ctx.fillText('Пл.2', cx + gap / 2 + stepSz / 2, platY + stepSz / 2 + 3);

// Верхний марш (справа, после площадки)
const upperStart = platY + stepSz;
for (let i = 0; i < upperSt; i++) {
  const x = cx + gap / 2;
  const y = upperStart + i * tSz;
  ctx.fillRect(x, y, stepSz, tSz);
  ctx.strokeRect(x, y, stepSz, tSz);
  ctx.fillText(lowerSt + winderSt + i + 1, x + stepSz / 2, y + tSz / 2 + 3);
}

// Случай забежных ступеней (winderSt > 0):
// Рисовать переходные трапеции/прямоугольники между позициями маршей
```

## Частые ошибки

1. **Верхний марш идёт назад (по -Z)** — марши должны быть параллельны и в ОДНОМ направлении
2. **Верхний марш идёт вбок (по X)** — это Г-образная, не П-образная
3. **Площадка одна, а нужно две** — для П-образной с платформой нужно два квадрата W×W рядом
4. **Забежные ступени в неправильном месте** — забежные стоят МЕЖДУ маршами, не до/после них
5. **Нумерация ступеней** — нижний марш: 1..lowerSt, площадка, верхний: (lowerSt+1)..total

## Проверка корректности

Созданный файл загружается с параметрами П-образной лестницы:
- Пользователь проходит квиз → выбирает П-образную → получает Mini App
- В Mini App на вкладке "Чертёж" видны: два параллельных ряда ступеней, площадка(и) наверху, размеры L₁, L₂, W
- На вкладке "3D модель" видны: два параллельных марша с тетивами/ступенями, площадка между ними
- Ступени пронумерованы последовательно: 1..lowerSt в нижнем, (lowerSt+1)..total в верхнем
