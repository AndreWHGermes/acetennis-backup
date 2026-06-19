# Cloud Code JS Pitfalls — дашборды и интерактивный HTML

> Обнаружено: 17 июня 2026, при отладке дашборда Бизнес-Машины (2859 строк HTML/CSS/JS).

## Проблема: сломанная интерполяция в onclick

Cloud Code (Claude Code через DeepSeek) при генерации HTML смешивает два несовместимых синтаксиса:

### ❌ Антипаттерн (так делает Cloud Code)

```javascript
// Cloud Code пишет ТАК:
html += `<tr onclick="toggleSkillDetail(\' + i + \')">`;
```

**Результат в HTML:** `onclick="toggleSkillDetail(' + i + ')"` — буквальный текст, не индекс.

### ✅ Правильный паттерн

```javascript
// Чистая конкатенация, без template literals:
html += '<tr onclick="toggleSkillDetail(' + i + ')">';
```

**Результат в HTML:** `onclick="toggleSkillDetail(0)"` — реальный индекс.

## Причина

Cloud Code пытается использовать template literals (`` `...` ``) внутри строк, которые собираются через `+=` с переменными. Обратные кавычки и escaping кавычек (`\'`) вступают в конфликт: `' + i + '` не вычисляется, а вставляется как литерал.

## Как обнаружить

1. После генерации Cloud Code — всегда `node -c` на JS:
```bash
sed -n '/<script>/,/<\/script>/p' index.html | sed '1d;$d' > /tmp/js.js
node -c /tmp/js.js
```

2. Искать паттерн `\' +` в onclick/onchange атрибутах:
```bash
grep -n "\\\\' +" index.html
```

3. Проверять интерактивность в браузере: раскрытие блоков, модалки, кнопки.

## Шаблон исправления (7 паттернов)

| Сломанный Cloud Code | Исправленная версия |
|---|---|
| `` html += `<tr onclick="fn(\' + i + \')">` `` | `html += '<tr onclick="fn(' + i + ')">'` |
| `` html += `<button onclick="fn(\\'id\\')">` `` | `html += '<button onclick="fn(\'id\')">'` |
| `` html += `<button onclick="window.open(\\'/p/\\', \\'_b\\')">` `` | `html += '<button onclick="window.open(\'/p/\', \'_b\')">'` |

## Связанные баги

- **CSS `@media` пропадает:** Cloud Code иногда пишет `(max-width: 768px) {` без `@media`. Искать: `grep -n "^ (max-width" index.html`.
- **Прогресс-бары:** если `style="width:' + pct + '%"` записано через template literal — ширина не вычисляется.

## Профилактика

В брифе для Cloud Code (`dashboard-brief-template.md`) всегда добавлять раздел:

```markdown
## Правила генерации JS (ЖЁСТКО)

- НИКОГДА не использовать template literals (`` ` ``) для onclick
- Все обработчики — ТОЛЬКО через конкатенацию: `'onclick="fn(' + i + ')"'`
- Проверить КАЖДЫЙ обработчик после генерации
```
