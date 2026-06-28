# Critic QA Checklist — WordPress Test Page Audit

Проверка выполнена 27.06.2026 на странице `http://91.132.57.16:8095/тестовая-новый-старт/`

## Пройденные секции (багов нет)

| Секция | Статус |
|--------|--------|
| 1. 2×2 сетка | ✅ OK — карточки одной высоты в каждом ряду |
| 2. 3 колонки | ✅ OK — выровнены |
| 3. 4 колонки (цифры) | ✅ OK — одинаковы |
| 4. 75/25 split | ✅ OK — пропорции соблюдены |
| 5. gbm-grid-2-mob | ✅ OK — ровная сетка |
| 6. split карточка | ✅ OK — текст не наезжает |

## Найденные баги (исторически, пофикшены)

| № | Баг | Серьёзность | Секция | Фикс |
|---|-----|-------------|--------|------|
| 1 | Кнопки навигации слайдеров скрыты (display:none) | 🔴 Высокая | 7, 8, 9 | **Сознательно** — убрали белые круги |
| 2 | Swiper не привязан к элементам навигации/пагинации | 🔴 Высокая | 7, 8, 9 | Заменён CDN на swiper-bundle, добавлен type:'bullets' |
| 3 | Горизонтальный скролл (overflow-x) | 🟡 Средняя | 10, 11 | Работает на мобильных через @media |
| 4 | Все изображения одинаковые | 🟢 Низкая | Все | Тестовые данные |
| 5 | Пропорции split-карточки | 🟢 Низкая | 6 | Косметика |
| 6 | Пагинация — круги вместо полосок | 🟡 Средняя | 7, 8, 9 | CSS заменён на полоски |

## Чеклист быстрой проверки

```javascript
// 1. Navigation buttons скрыты?
document.querySelectorAll('.swiper-button-next, .swiper-button-prev').forEach(b => {
  console.log(b.className, getComputedStyle(b).display);
});

// 2. Пагинация = полоски?
var bullet = document.querySelector('.swiper-pagination-bullet');
if (bullet) {
  var s = getComputedStyle(bullet);
  console.log('Bullet:', s.width, s.height, s.borderRadius, s.backgroundColor);
}

// 3. Swiper pagination работает?
var sw = document.querySelector('[class*="gbm-slider"]')?.swiper;
console.log('Pagination:', sw?.params?.pagination?.type, 'bullets:', document.querySelectorAll('.swiper-pagination-bullet').length);
