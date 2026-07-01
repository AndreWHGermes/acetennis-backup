# Content-First Pipeline — workflow from client materials

## Когда применять

Клиент дал сырой материал (статьи, заметки, голосовые расшифровки, списки ценностей) и хочет страницу. Дизайн ещё не обсуждался. Нужно сначала утвердить контент и структуру.

## Этапы

### 1. Анализ исходников

Прочитать всё, что дал клиент. Выписать:
- **УТП** — чем школа/продукт отличается от других
- **Форматы** — какие услуги, цены, условия
- **Тон** — разговорный/официальный/дерзкий
- **Ценности** — всё, что клиент считает важным (выписать список)

### 2. Структурирование по блокам

Определить порядок блоков. Стандартная структура для школы/клуба:

1. **Hero (Cover)** — название, адрес, ключевой месседж, CTA
2. **О школе** — кто мы, где, форматы (col-6)
3. **Ценности** — теги + тезисы (col-6)
4. **Два направления** — взрослые / дети (full-width, 2 колонки, с призывами к набору)
5. **Процесс обучения** — как построено (full-width, 3 колонки)
6. **Форматы тренировок** — подробно (full-width, 3 колонки)
7. **Уровни** — таблица NTRP (full-width)
8. **Логика выбора** — после базы: какой формат (col-6)
9. **Поведенческие критерии** — правила клуба (full-width, 3 колонки)
10. **Видео-блок** — видеоуроки + видеоанализ (2 колонки)
11. **Автоматизация** — удобство (full-width, 3 колонки)
12. **Отзывы** (full-width, 2 колонки)
13. **FAQ** (full-width)
14. **CTA + Контакты** (Cover)

### 3. Проверка ценностей (скрипт)

После вёрстки текста проверить, все ли ценности клиента отражены:

```python
# В execute_code
with open("page.html", "r") as f:
    content = f.read().lower()

values = {
    "Ценность 1": "ключевое слово 1",
    "Ценность 2": "ключевое слово 2",
}
for label, keyword in values.items():
    if keyword.lower() in content:
        print(f"✅ {label}")
    else:
        print(f"❌ {label} — не найдено: '{keyword}'")
```

### 4. Создание схематичного прото-лейаута (ч/б, grid)

HTML-страница с:
- **CSS Grid (12 колонок):** `.col-full { grid-column: 1 / -1; }`, `.col-6 { grid-column: span 6; }` и т.д.
- **Только чёрно-белые тона** — никаких цветов (border: 2px solid #000, placeholder: серый)
- **Placeholder-изображения** — `border: 1px dashed #888; background: #f0f0f0;` с текстом-подсказкой
- **Блоки с метками** — абсолютно позиционированная метка с типом блока (Cover, Media & Text, 2 колонки, Таблица)
- **Адаптивность** — на <768px все колонки схлопываются в 1

Шаблон ч/б стилей:
```css
body { font-family: system-ui, sans-serif; color: #000; background: #fff; }
.page-grid { max-width: 1100px; margin: 0 auto; padding: 20px; display: grid; grid-template-columns: repeat(12, 1fr); gap: 20px; }
.col-full { grid-column: 1 / -1; }
.col-6 { grid-column: span 6; }
.col-4 { grid-column: span 4; }
.col-3 { grid-column: span 3; }
.block { border: 2px solid #000; padding: 20px; position: relative; }
.block-label { position: absolute; top: -11px; left: 12px; background: #fff; padding: 0 6px; font-size: 11px; font-weight: 600; text-transform: uppercase; }
.placeholder-img { border: 1px dashed #888; background: #f0f0f0; display: flex; align-items: center; justify-content: center; font-size: 13px; color: #888; min-height: 160px; }
.card { border: 1px solid #888; padding: 14px; }
.card-grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.card-grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }
@media (max-width: 768px) { .col-6, .col-4, .col-3 { grid-column: span 12; } .card-grid-3, .card-grid-2 { grid-template-columns: 1fr; } }
```

### 5. Делегирование копирайтеру

Передать subagent-у через delegate_task:

```
Копирайтер, прочитай файлы:
1. articles/article-1.md, article-2.md, article-3.md — исходные материалы
2. task-description.md — ценности, структура, стиль

Напиши живой текст для каждого блока. Стиль: [стиль клиента].
Без маркетинговых штампов, без воды.
Сохрани в output.md.
```

Subagent получает: статьи (живой стиль), список ценностей, структуру блоков, ч/б прототип для понимания объёма.

### 6. Критические питфоллы

| Ошибка | Симптом | Исправление |
|--------|---------|-------------|
| Перекос на взрослых | Детей нет или мало | Сделать равные карточки для обоих направлений в блоке 4 |
| Слишком длинный текст | Клиент говорит "сократи" | Убрать развёрнутые объяснения, оставить суть списками |
| Маркетинговые штампы | "уникальная методика", "мы лучшие" | Заменить на факты: "единая методика", "2+ тренера на группу" |
| scp → 403 Forbidden | Файл не открывается | chmod 644 после scp |
| Контент не совпадает с ценностями | Клиент говорит "а где X?" | Прогнать проверку скриптом до показа клиенту |
