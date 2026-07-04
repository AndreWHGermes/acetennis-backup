"""
LifeOS NLP — распознавание намерений через DeepSeek API
"""
import json, aiohttp
from config import DEEPSEEK_API_KEY

SYSTEM_PROMPT = """Ты — ассистент LifeOS. Твоя задача — распознавать намерения пользователя из свободного текста.

Пользователь может написать что угодно. Определи тип действия и верни JSON.

Типы действий:
1. task — задача (сделать, купить, запомнить, напомнить)
2. transaction — финансовая операция (купил, заплатил, пришли деньги)
3. question — вопрос (сколько денег, что делать, когда)
4. reminder — напоминание (напомни, не забудь)

Правила:
- Транзакции (transaction): если есть сумма (рубли/доллары/цифры) и что-то куплено/оплачено
- Категории расходов: продукты, транспорт, коммуналка, развлечения, здоровье, одежда, ремонт, дом, связь
- Категории доходов: зарплата, фриланс, подработка, возврат
- Регулярные платежи: если есть "каждый месяц", "ежемесячно", "5-го числа"
- Если пользователь спрашивает совет по покупке — type: question

Если в сообщении фото чека и текст — распознай сумму, магазин, категорию.

Ответ всегда строго JSON:
{"type": "task|transaction|question|reminder", "data": {...}}"""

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
