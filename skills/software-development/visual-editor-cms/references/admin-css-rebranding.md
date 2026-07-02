# Admin CSS Rebranding

Как перекрасить админ-панель CMS под бренд школы/компании.

## Цветовая схема

По умолчанию админка использует фиолетовый (#7C3AED). Для Теннисной школы «Эйс» заменено на:

| Роль | Был | Стал | 
|------|-----|------|
| Акцент | #7C3AED (фиолетовый) | #82B343 (зелёный) |
| Второстепенный | #A855F7 (светло-фиол) | #6A9635 (тёмно-зелёный) |
| Бренд | — | #293753 (тёмно-синий) |
| Бренд 2 | — | #3A4F6E (светло-синий) |
| Glow | rgba(124,58,237,0.3) | rgba(130,179,67,0.3) |

## CSS переменные

```css
:root {
  --brand: #293753;
  --brand2: #3A4F6E;
  --brand-light: #E9EDF3;
  --green: #82B343;
  --green2: #9CC85E;
  --green-dark: #6A9635;
  --green-light: rgba(130,179,67,0.15);
  --green-glow: rgba(130,179,67,0.3);
  /* Удалить: --purple, --purple2, --purple-light, --purple-glow */
}
```

## Что менять

1. **SIDEBAR** `--green` вместо фиолетового для active/hover
2. **BUTTONS**: `.btn-primary` → `--brand`/`--brand2` gradient; `.btn-success` → `--green`/`--green-dark`
3. **HOVERS**: все `border-color`, `background` на элементах → `--green`/`--green-light`
4. **DND indicators**: `--green`/`--green2` вместо фиолетового
5. **Icon picker**: `--green` вместо `--purple`
6. **Logo icon**: `--brand`/`--brand2` gradient
7. **Spin animation**: добавить `@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}` и класс `.spin{animation:spin 1s linear infinite}`

## Mobile responsive

Добавить три брейкпоинта:

```css
@media (max-width: 1024px) { /* tablet */ }
@media (max-width: 768px) { /* phone — horizontal sidebar */ }
@media (max-width: 480px) { /* small phone */ }
```

На 768px:
- `flex-direction: column` на `.app` — сайдбар сверху
- Сайдбар становится `flex-direction: row`, навигация горизонтальная
- Drag-handle скрыт на карточках секций
- Секции `flex-wrap: wrap`
- Кнопки `flex: 1; justify-content: center`
