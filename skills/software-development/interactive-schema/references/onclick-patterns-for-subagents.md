# Onclick JS patterns for Cloud Code / subagent dashboard builds

## Проблема

Cloud Code (и другие LLM-субагенты) часто путают синтаксис при генерации `onclick`-обработчиков в JS-строках для innerHTML. Две типичные ошибки:

### Ошибка 1: Template literals внутри строковой конкатенации
```javascript
// ❌ СЛОМАНО — Cloud Code смешивает бэктики с конкатенацией:
html += `<div onclick="toggle(\' + i + \')">`;

// Результат: onclick="toggle(' + i + ')" — индекс не подставляется
```

### Ошибка 2: Избыточное экранирование в бэктиках
```javascript
// ❌ СЛОМАНО — двойное/тройное экранирование:
html += `<button onclick="switchTab(\\'tab-projects\\')">`;
html += `<button onclick="window.open(\\\\'/schema/\\\\', \\\\'_blank\\\\')">`;

// Результат: onclick="switchTab(\'tab-projects\')" — обратные слэши попадают в HTML
```

## Правильный паттерн

**ВСЕГДА использовать конкатенацию строк с одинарными кавычками:**

```javascript
// ✅ ПРАВИЛЬНО — простая конкатенация:
html += '<div onclick="toggle(' + i + ')">' + name + '</div>';

// ✅ ПРАВИЛЬНО — строка в onclick экранируется через \':
html += '<button onclick="openModal(\'' + id + '\')">Открыть</button>';

// ✅ ПРАВИЛЬНО — фиксированный URL без переменных:
html += '<button onclick="window.open(\'/schema/\', \'_blank\')">Схема</button>';
```

## Мнемоника

```
НИКОГДА: html += `<tag onclick="...${var}...">`   ← template literal + конкатенация
ВСЕГДА:  html += '<tag onclick="...' + var + '...">'   ← чистая конкатенация
```

## Проверка

После генерации HTML с onclick — всегда проверять JS синтаксис:
```bash
sed -n '/<script>/,/<\/script>/p' index.html | sed '1d;$d' | node -c
```
