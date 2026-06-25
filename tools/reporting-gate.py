#!/opt/hermes/.venv/bin/python3
"""
reporting-gate.py — автоматический шлюз прозрачной отчётности для супергруппы.

Запускается ПЕРЕД каждым ответом в любом топике супергруппы.
Определяет: нужна ли полная отчётность (Фазы 0-4) или прямой ответ.

Использование (вызывается Hermes'ом):
  reporting-gate.py check "<текст сообщения>" [--topic <ID>]
  
Возвращает JSON:
  {"action": "pipeline", "reason": "...", "intent_hint": {}} 
  или
  {"action": "direct", "reason": "meta-question"}
"""

import argparse
import json
import sys
import os

# ── Ключевые слова ───────────────────────────────────────
TASK_KEYWORDS = [
    "сделай", "напиши", "создай", "разработай", "запусти",
    "построй", "сверстай", "нарисуй", "спроектируй",
    "сайт", "лендинг", "страницу", "дизайн", "макет",
    "код", "функцию", "модуль", "бота",
    "текст", "пост", "статью", "описание",
    "исследуй", "проанализируй", "найди", "собери",
    "отчёт", "аналитику", "расчёт",
    "изучи", "поищи", "проверь данные",
    "настрой", "установи", "разверни", "обнови",
    "разработать", "написать", "сделать",
]

META_KEYWORDS = [
    "почему", "зачем", "как так", "что случилось",
    "объясни", "расскажи", "что это",
    "проверь систему", "статус", "доложи",
    "кто", "когда", "где находится",
    "сколько стоит", "работает ли",
    "не работает"
]

# ── Топики для отчётности ────────────────────────────────
REPORTING_TOPICS = {
    1: "Общий", 4: "Фёдор", 5: "Топик 5", 6: "KITAS",
    9: "Контент-завод", 10: "Топик 10", 11: "Топик 11",
    452: "Топик 452"
}


def is_task(text):
    """Определяет, является ли сообщение задачей (нужен pipeline)."""
    text_lower = text.lower().strip()
    
    # Пустое сообщение
    if not text_lower:
        return False
    
    # Если сообщение содержит ключевые слова задачи
    task_score = 0
    meta_score = 0
    
    for kw in TASK_KEYWORDS:
        if kw in text_lower:
            task_score += 1
    
    for kw in META_KEYWORDS:
        if kw in text_lower:
            meta_score += 1
    
    # Если есть и те, и те — сравниваем
    if task_score > meta_score:
        return True
    elif meta_score > task_score:
        return False
    elif task_score > 0:
        return True  # Равны, но есть задача
    
    return False


def classify_message(text):
    """Полная классификация сообщения."""
    text_lower = text.lower().strip()
    
    # 1. Команды сброса/управления
    if text_lower in ["/reset", "/new", "/start", "/help", "/menu"]:
        return {"action": "direct", "reason": "system_command"}
    
    # 2. Пустые / короткие
    if len(text_lower) < 3:
        return {"action": "direct", "reason": "too_short"}
    
    # 3. Мета-вопросы (что случилось, объясни, почему)
    meta_markers = [
        ("объясни", "meta-question"),
        ("расскажи", "meta-question"),
        ("почему не работ", "meta-question"),
        ("что случилось", "meta-question"),
        ("доложи статус", "meta-question"),
        ("проверь систем", "meta-question"),
        ("статус работоспособности", "meta-question"),
    ]
    
    for marker, reason in meta_markers:
        if marker in text_lower:
            return {"action": "direct", "reason": reason}
    
    # 4. Задачи — требуют pipeline
    if is_task(text):
        # Определяем тип задачи (для голосования)
        intent = detect_intent(text_lower)
        return {
            "action": "pipeline",
            "reason": "task_detected",
            "intent_hint": intent
        }
    
    # 5. Ответ на вопрос / уточнение
    return {"action": "direct", "reason": "response_or_clarification"}


def detect_intent(text):
    """Быстрое определение типа задачи (без LLM)."""
    website_kw = ["сайт", "лендинг", "страницу", "site", "landing"]
    design_kw = ["дизайн", "макет", "figma", "шаблон"]
    copy_kw = ["текст", "пост", "статью", "описание", "написать"]
    code_kw = ["код", "функцию", "модуль", "бота", "python", "js"]
    research_kw = ["исследуй", "найди", "поищи", "изучи", "конкуренты"]
    strategy_kw = ["план", "стратегию", "roadmap"]
    sales_kw = ["воронка", "продаж", "лидогенераци", "оффер"]
    
    intent = {"type": "mixed", "domain": "any", "goal": "any"}
    
    for kw in website_kw:
        if kw in text:
            intent["type"] = "website"
            break
    for kw in design_kw:
        if kw in text:
            intent["type"] = "design"
            break
    for kw in copy_kw:
        if kw in text:
            intent["type"] = "copy"
            break
    for kw in code_kw:
        if kw in text:
            intent["type"] = "code"
            break
    for kw in research_kw:
        if kw in text:
            intent["type"] = "research"
            break
    for kw in sales_kw:
        if kw in text:
            intent["goal"] = "sales"
            break
    
    # Определяем домен
    for topic_id, topic_name in REPORTING_TOPICS.items():
        if topic_name.lower() in text:
            intent["domain"] = topic_id
            break
    
    return intent


def main():
    parser = argparse.ArgumentParser(description="Reporting gate for supergroup")
    parser.add_argument("action", choices=["check"], help="Action")
    parser.add_argument("message", type=str, help="Message text")
    parser.add_argument("--topic", "-t", type=int, help="Topic ID")
    
    args = parser.parse_args()
    
    if args.action == "check":
        result = classify_message(args.message)
        
        # Добавляем информацию о топике
        if args.topic:
            result["topic_id"] = args.topic
            result["topic_name"] = REPORTING_TOPICS.get(args.topic, "Unknown")
            result["reporting_enabled"] = True
        
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
