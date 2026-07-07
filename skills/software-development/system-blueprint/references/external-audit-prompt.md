# External Audit Prompt Template

Шаблон промта для отправки пакета спецификаций сильной LLM (Claude Opus 4.6)
на финальный аудит готовности перед началом кодинга.

## Структура промта

```
# Анализ архитектуры [PROJECT_NAME]

## Контекст
Ты — ведущий архитектор ПО. Тебе передаётся полный пакет спецификаций для [SYSTEM_TYPE],
автоматизирующей [BUSINESS_DOMAIN].

## Твоя задача
1. Прочитай ВСЕ файлы из списка ниже последовательно
2. Проанализируй архитектуру системы целиком
3. Выяви проблемные места, противоречия, недостающие детали
4. Дай рекомендации: с чего начинать кодинг, как организовать работу,
   порядок реализации модулей
5. Оценка готовности: поставь оценку от 1 до 10 — насколько документация
   готова к началу программирования
6. Если есть критические блокеры — укажи их явно

## Файлы для анализа (все в /opt/data/builder/)

### 1. Основная спецификация
- **main-spec**: /opt/data/builder/FILENAME.md — главный документ (N KB).
  [краткое описание содержания]

### 2. Архитектура и дизайн системы
- **tom3-backend**: /opt/data/builder/ФАЙЛ.md — [описание]
- **tom4-telegram**: ...
- **tom5-deploy**: ...
- **tom6-testing**: ...
- **tom7-api**: ...

### 3. Бизнес-логика
- **system-logic**: ...
- **updates**: ...

### 4. Исследования
- **scout-report**: ...
- **rlm-analysis**: ...

### 5. Аудит
- **audit-verdict**: ...

## Формат ответа

Ответ структурируй так:

\`\`\`
# Анализ архитектуры [PROJECT_NAME]

## 1. Общее впечатление
[кратко: что хорошо, что вызывает вопросы]

## 2. Проблемные места и противоречия
[список с указанием файла и раздела]

## 3. Риски архитектуры
[что может сломаться на этапе разработки]

## 4. Пропущенные детали
[чего не хватает для начала кодинга]

## 5. Рекомендации по порядку реализации
[с чего начать, модуль за модулем]

## 6. Оценка готовности: X/10
[аргументированная оценка]

## 7. Итоговый вердикт
[ГОТОВО / НЕ ГОТОВО / УСЛОВНО-ГОТОВО]
\`\`\`

## Важные замечания
- Стек: [TECH_STACK]
- Роли: [ROLES]
- [N] статусов заказа
- Финансовая модель: [FINANCIAL_MODEL]
- [INTERFACE] — основной интерфейс
- Система НЕ использует AI в production
- Язык интерфейса — русский
```

## Отправка через TokenDance (Claude Opus 4.6)

```python
import urllib.request, json, ssl

with open('/opt/data/.td_key') as f:
    key = f.read().strip()

prompt = open('/opt/data/builder/audit_prompt.md').read()

req = urllib.request.Request('https://token.eastai.com/v1/messages',
    data=json.dumps({
        'model': 'claude-opus-4-6',
        'max_tokens': 8192,
        'thinking': {'type': 'disabled'},
        'messages': [
            {'role': 'user', 'content': prompt}
        ]
    }).encode(),
    headers={
        'Authorization': f'Bearer {key}',
        'Content-Type': 'application/json',
        'anthropic-version': '2023-06-01'
    })
resp = urllib.request.urlopen(req, timeout=300, context=ssl.create_default_context())
data = json.loads(resp.read())

for block in data.get('content', []):
    if block.get('type') == 'text':
        print(block['text'])
```

## Отправка через DeepSeek (fallback, 128K контекст)

Если промт слишком большой (>100KB) и TokenDance выдаёт 504:

```bash
# Используй terminal() с Python one-liner
# Ключ DeepSeek в Hermes провайдерах
```

## Примечания

- **Оптимальный размер промта**: <50KB чтобы избежать 504 в TokenDance
- **Большие пакеты**: разбивай на 2-3 части, отправляй последовательно
- **Thinking blocks**: обязательно `'thinking': {'type': 'disabled'}` для Opus
- **Стриминг**: TokenDance поддерживает SSE (`stream: true`), но для аудита проще без
