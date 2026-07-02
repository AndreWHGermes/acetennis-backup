# Categories API — полный референс

## API endpoint: `/api/categories.php`

### GET — список категорий

```bash
curl http://server:8093/api/categories.php
```

Ответ:
```json
[
  {"id": "main", "name": "Основное", "order": 0},
  {"id": "promo", "name": "Акции и предложения", "order": 1},
  {"id": "info", "name": "Полезная информация", "order": 2}
]
```

### POST — создать/обновить

```bash
curl -X POST http://server:8093/api/categories.php \
  -H 'Content-Type: application/json' \
  -d '{"id": "new-cat", "name": "Новая категория"}'
```

Если `id` существует — обновляет `name` (и `order`, если передан).  
Если `id` не существует — создаёт новую категорию с `order = count`.

### DELETE — удалить

```bash
curl -X DELETE http://server:8093/api/categories.php?id=main
```

Секции с удалённой категорией НЕ удаляются — только теряют группировку в UI.

## defaults (создаются при первом GET)

```php
$default = [
    ['id' => 'main', 'name' => 'Основное', 'order' => 0],
    ['id' => 'promo', 'name' => 'Акции и предложения', 'order' => 1],
    ['id' => 'info', 'name' => 'Полезная информация', 'order' => 2]
];
```

## PHP implementation

Полный код PHP-обработчика — в `api/categories.php`. Логика:
- GET → `json_encode(loadCategories())`
- POST → `array_merge` существующей или append новой
- DELETE → `array_filter` по id, `array_values` для переиндексации
