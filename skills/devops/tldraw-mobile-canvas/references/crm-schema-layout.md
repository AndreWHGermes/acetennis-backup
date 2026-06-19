# Full CRM Schema — Layout Reference

Layout used for the spbstairs.info CRM canvas. All Y-coordinates are absolute (px).

## Sections (top to bottom)

| Section           | Y-start | Elements | Notes |
|-------------------|---------|----------|-------|
| Title             | 8       | 1 text   | "🏗️ CRM «Лестницы»" |
| Lifecycle Row 1   | 88      | 6 rects + arrows | Лид → Контакт → Выезд → Замер → Предрасчёт → КП |
| Lifecycle Row 2   | 157     | 6 rects + arrows | Согласование → Договор → Предоплата → Производство → Доставка → Монтаж |
| Bridge arrow      | 142→157 | 1 arrow  | Connects row1-end to row2-start |
| Completed + Act   | 157     | 2 rects  | ✅ Завершено, 📋 Акт сдачи |
| Reject branch     | 261     | 1 rect + 4 sub | ❌ Отказ → Недозвон, Нецелевой, Дорого, Другой |
| Roles             | 375     | 6 rects (2×3) | Админ, Менеджер, Замерщик, Изготовитель, Рекл.партнёр, Прораб |
| Financial         | 559     | 5 rects + arrows | Договор(100%)→Предоплата(30%)→Готовность(+40%)→Доставка(+20%)→Сдача(+10%) |
| Documents         | 673     | 5 rects | Договор, Приложение, Акт доставки, Акт закрытия, Допсоглашение |
| Materials         | 777     | 5 rects | Сосна(×1.0), Лиственница(×1.6), Бук(×2.0), Ясень(×2.3), Дуб(×2.5-2.6) |
| Catalog           | 885     | 6 rects (2×3) | Каркас, Ограждения, Оснащение, Стекло, Фурнитура, Услуги |
| Delivery zones    | 1069    | 4 rects | Зона 1-4 |

Total: ~153 elements, canvas height ~1124px.

## Color palette

- Lifecycle blues: `#dbeafe` → `#bfdbfe` → `#93c5fd`
- Lifecycle yellows: `#fef3c7` → `#fde68a` → `#fed7aa`
- Lifecycle greens: `#d9f99d` → `#86efac` → `#4ade80`
- Lifecycle cyans: `#67e8f9` → `#7dd3fc`
- Complete greens: `#6ee7b7`, `#34d399`
- Reject reds: `#fecaca`, `#fee2e2`
- Roles purples: `#e9d5ff`, `#ddd6fe`, `#c7d2fe`, `#a5f3fc`, `#fecdd3`, `#fed7aa`
- Finance greens: `#d1fae5`
- Doc yellows: `#fef3c7`, `#fde68a`, `#fed7aa`, `#fdba74`, `#fca5a5`
- Material warm: `#fffbeb`, `#fef3c7`, `#fde68a`, `#fed7aa`, `#fdba74`
- Catalog blues: `#dbeafe`, `#bfdbfe`, `#93c5fd`, `#e0e7ff`, `#c7d2fe`, `#a5b4fc`
- Delivery purples: `#ede9fe`, `#ddd6fe`, `#c4b5fd`, `#a78bfa`

## Spacing rules

- Label: 25px above its blocks
- Gap between label and blocks: 5px
- Block height: 54px (H)
- Gap between rows within a section: 8px
- Gap between sections: 35px (label-to-label)
- Block width varies: 108px (lifecycle), 155px (roles), 130px (finance), 140px (docs), 135px (materials), 150px (catalog), 140px (delivery)
- Horizontal gap between blocks: 22px (lifecycle), 15px (roles/finance), 12px (docs/materials)

## JSON structure reminder

Every element needs: `versionNonce` (unique), `isDeleted: false`, `seed` (random int).
Text inside rectangles uses `containerId` + rectangle's `boundElements`.
Arrows use `points: [[0,0], [dx,dy]]` where dx=x2-x1, dy=y2-y1.
