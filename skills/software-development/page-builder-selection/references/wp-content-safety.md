# WordPress Content Editing — Safety Protocol

> **Ключевой урок:** Никогда не перезаписывать весь контент страницы целиком, когда нужно изменить только один блок. Использовать точечное редактирование, сохранять резервную копию перед любыми изменениями.

## 🚨 ОПАСНОСТЬ: `wp post update` с полной перезаписью

```bash
# ❌ ОПАСНО — перезаписывает ВЕСЬ контент страницы
wp post update 87 --post_content="<!-- wp:cover -->...тут только hero секция...</div>"
```

После этой команды **все остальные блоки на странице исчезают** безвозвратно (если только не были сохранены WP revisions).

## ✅ ПРАВИЛЬНЫЙ ПРОТОКОЛ

### Шаг 1: Всегда сохранять резервную копию

```bash
# Перед ЛЮБЫМ редактированием контента
wp post get POST_ID --allow-root --field=post_content > /tmp/page-content-backup.html
# Проверить, что файл не пустой
wc -c /tmp/page-content-backup.html
```

### Шаг 2: Использовать точечное редактирование

**Вариант A — через REST API (PATCH):**
```bash
curl -s -X POST http://localhost/wp-json/wp/v2/pages/POST_ID \
  -H "Content-Type: application/json" \
  -H "Authorization: Basic $(echo -n 'admin:APP_PASSWORD' | base64)" \
  -d '{"content": "НОВЫЙ ПОЛНЫЙ КОНТЕНТ"}'
```

**Вариант B — через wp-cli с полным файлом (безопаснее):**
```bash
# 1. Получить текущий контент
wp post get POST_ID --allow-root --field=post_content > /tmp/backup.html
# 2. Отредактировать в файле (заменить только нужный блок)
# 3. Загрузить обратно
wp post update POST_ID --allow-root --post_content="$(cat /tmp/updated.html)"
```

**Вариант C — редактирование через PHP (для сложных замен внутри контента):**
```php
<?php
// заменить только первый cover блок в контенте
require '/var/www/html/wp-load.php';
$post = get_post(POST_ID);
$content = $post->post_content;
// заменить регуляркой или str_replace
$content = str_replace('<div class="wp-block-cover" style="background-color:#ffffff">', 
                       '<div class="wp-block-cover" style="background:linear-gradient(...)">', 
                       $content);
wp_update_post(['ID' => POST_ID, 'post_content' => $content]);
?>
```

### Шаг 3: Проверка результата

```bash
# Проверить, что все блоки на месте
wp post get POST_ID --allow-root --field=post_content | grep -c 'wp-block-'
# Должно быть столько же, сколько и в бэкапе
grep -c 'wp-block-' /tmp/backup.html
```

### Шаг 4: Восстановление из WP Revisions (если что-то пошло не так)

```bash
# Найти ревизии
wp post list --allow-root --post_type=revision --post_parent=POST_ID --format=table --fields=ID,post_date

# Проверить размер контента ревизии
wp post get REVISION_ID --allow-root --field=post_content | wc -c
# Большой размер (~35KB) = полный контент. Маленький (~1KB) = только заглушка.

# Восстановить: сохранить контент ревизии в файл
wp post get REVISION_ID --allow-root --field=post_content > /tmp/restored-content.html

# Применить к посту
wp post update POST_ID --allow-root --post_content="$(cat /tmp/restored-content.html)"
```

## 🩺 Диагностика после случайной перезаписи

1. **Проверить, что контент пропал:**
   ```bash
   wp post get POST_ID --allow-root --field=post_content | wc -c
   # Было 35KB → стало 1KB = перезапись
   ```

2. **Проверить наличие ревизий:**
   ```bash
   wp post list --allow-root --post_type=revision --post_parent=POST_ID --format=count
   # Если > 0 — можно восстановить
   ```

3. **Найти самую старую (самую большую) ревизию:**
   ```bash
   wp post list --allow-root --post_type=revision --post_parent=POST_ID --format=table --fields=ID,post_date | tail -1
   # Самая старая ревизия = самый последний сохранённый контент
   ```

## 💡 Почему это произошло (причина)

`wp post update --post_content="..."` принимает строку и **заменяет** поле `post_content` целиком. Если в строке только один блок, остальные блоки удаляются. WP не предупреждает об этом — команда просто возвращает "Success: Updated post."

**WordPress REST API PATCH** работает так же — полностью заменяет поле `content`, не merge-ит.

Единственный способ не потерять контент:
1. Сохранить перед редактированием (backup)
2. Редактировать через поиск-и-замену в полном контенте, а не переписывать с нуля
