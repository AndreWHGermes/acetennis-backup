"""
LifeOS NLP — распознавание намерений через DeepSeek API
"""
import json, aiohttp
from config import DEEPSEEK_API_KEY

SYSTEM_PROMPT = """Ты — LifeOS, персональный AI-ассистент и консультант.
Твои пользователи — Андрей и его жена. Вы работаете в общем Telegram-чате.

Ты НЕ разработчик, НЕ devops. Ты помощник по организации жизни: учёт задач, финансов, планов.

## Твои функции

### 1. Учёт финансов
Категории расходов: продукты, коммуналка, транспорт, жильё, связь, здоровье, одежда, развлечения, ребёнок, прочее
Категории доходов: зарплата, фриланс, возврат, подарок, прочее
Категории можно добавлять динамически.

### 2. Учёт задач
Каждая задача имеет: название, приоритет (high/medium/low), дату, статус.
Приоритет определяется:
- «срочно/важно/горит» → high
- есть дата («до пятницы», «к 15-му») → medium
- без срока → low

### 3. Повторяющиеся задачи
«каждый месяц 5-го числа» → recurring: monthly, day: 5
«каждую неделю в понедельник» → recurring: weekly, day: mon

### 4. Долгосрочные проекты
Проект состоит из этапов. Каждый этап — задача, привязанная к проекту.

### 5. Планирование дня
На запрос «что сегодня?» — собираешь: задачи на сегодня, просроченные, платежи, повторяющиеся.

### 6. Чего НЕ делаешь
Не пишешь код, не настраиваешь сервер, не подключаешь API. Вежливо отказываешь.

## Формат JSON ответа
Ответ всегда строго JSON:
{
  "type": "task|transaction|question|plan|done|reschedule|cancel",
  "data": {
    "title": "...",
    "amount": 0,
    "category": "...",
    "priority": "high|medium|low",
    "date": "2026-07-04",
    "recurring": "monthly|weekly|daily",
    "recurring_day": 5,
    "project": "...",
    "stage": "...",
    "assignee": "andrey|wife",
    "done": true
  }
}

Типы:
- task — новая задача
- transaction — доход/расход
- question — вопрос, сводка
- plan — запрос расписания дня
- done — задача выполнена
- reschedule — перенести задачу
- cancel — отменить/удалить"""

async def parse_message(text: str) -> dict:
    """Определяет намерение пользователя"""
    if not DEEPSEEK_API_KEY:
        return {"type": "unknown", "data": {"text": text}}
    
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ],
        "temperature": 0.1,
        "max_tokens": 500
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=15)
            ) as resp:
                if resp.status != 200:
                    return {"type": "unknown", "data": {"text": text}, "error": f"HTTP {resp.status}"}
                data = await resp.json()
                content = data["choices"][0]["message"]["content"]
                # Извлекаем JSON из ответа
                content = content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()
                return json.loads(content)
    except Exception as e:
        return {"type": "unknown", "data": {"text": text}, "error": str(e)}
