"""
LifeOS Vision — распознавание чеков через Gemini Flash API
"""
import json, aiohttp, base64
from config import GEMINI_API_KEY

GEMINI_VISION_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"

VISION_PROMPT = """Ты сканер чеков. Посмотри на фото чека и верни JSON:
{
  "store": "название магазина",
  "amount": сумма цифрами,
  "items": [{"name": "товар", "price": цена}],
  "category": "продукты|транспорт|дом|здоровье|одежда|развлечения|прочее",
  "date": "YYYY-MM-DD"
}
Если не видно сумму — верни null в amount."""

async def scan_receipt(image_bytes: bytes) -> dict:
    """Отправляет фото чека в Gemini Vision"""
    if not GEMINI_API_KEY:
        return {"store": "?", "amount": None, "items": [], "category": "прочее"}
    
    image_b64 = base64.b64encode(image_bytes).decode()
    
    payload = {
        "contents": [{
            "parts": [
                {"text": VISION_PROMPT},
                {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}}
            ]
        }]
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                GEMINI_VISION_URL,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                if resp.status != 200:
                    return {"store": "?", "amount": None, "items": [], "category": "прочее", "error": f"HTTP {resp.status}"}
                data = await resp.json()
                text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                text = text.strip()
                if text.startswith("```"):
                    text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
                return json.loads(text)
    except Exception as e:
        return {"store": "?", "amount": None, "items": [], "category": "прочее", "error": str(e)}
