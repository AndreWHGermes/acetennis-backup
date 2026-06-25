#!/opt/hermes/.venv/bin/python3
"""
reporting-gate.py — автоматический шлюз прозрачной отчётности.

Запускается ПЕРЕД каждым ответом в любом топике супергруппы.
Определяет: нужна ли полная отчётность (Фазы 0-4) или прямой ответ.

Usage:
  reporting-gate.py check "<текст>" [--topic <ID>]
  
Returns JSON:
  {"action": "pipeline", "reason": "task_detected", "intent_hint": {...}} 
  or {"action": "direct", "reason": "meta-question"}
"""

import argparse
import json
import sys
import os

# Task keywords trigger pipeline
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

# Meta keywords = direct answer from secretary
META_KEYWORDS = [
    "почему", "зачем", "как так", "что случилось",
    "объясни", "расскажи", "что это",
    "проверь систему", "статус", "доложи",
    "кто", "когда", "где находится",
    "сколько стоит", "работает ли",
    "не работает"
]

REPORTING_TOPICS = {
    1: "Общий", 4: "Фёдор", 5: "Топик 5", 6: "KITAS",
    9: "Контент-завод", 10: "Топик 10", 11: "Топик 11",
    452: "Топик 452"
}


def classify_message(text):
    text_lower = text.lower().strip()
    if text_lower in ["/reset", "/new", "/start", "/help", "/menu"]:
        return {"action": "direct", "reason": "system_command"}
    if len(text_lower) < 3:
        return {"action": "direct", "reason": "too_short"}
    
    meta_markers = [
        ("объясни", "meta-question"), ("расскажи", "meta-question"),
        ("почему не работ", "meta-question"), ("что случилось", "meta-question"),
        ("доложи статус", "meta-question"), ("проверь систем", "meta-question"),
        ("статус работоспособности", "meta-question"),
    ]
    for marker, reason in meta_markers:
        if marker in text_lower:
            return {"action": "direct", "reason": reason}
    
    task_score = sum(1 for kw in TASK_KEYWORDS if kw in text_lower)
    meta_score = sum(1 for kw in META_KEYWORDS if kw in text_lower)
    
    if task_score > meta_score:
        return {"action": "pipeline", "reason": "task_detected", "intent_hint": {"type": "mixed", "domain": "any", "goal": "any"}}
    elif task_score > 0 and task_score == meta_score:
        return {"action": "pipeline", "reason": "task_detected", "intent_hint": {"type": "mixed", "domain": "any", "goal": "any"}}
    
    return {"action": "direct", "reason": "response_or_clarification"}


def main():
    parser = argparse.ArgumentParser(description="Reporting gate for supergroup")
    parser.add_argument("action", choices=["check"], help="Action")
    parser.add_argument("message", type=str, help="Message text")
    parser.add_argument("--topic", "-t", type=int, help="Topic ID")
    args = parser.parse_args()
    
    result = classify_message(args.message)
    if args.topic:
        result["topic_id"] = args.topic
        result["topic_name"] = REPORTING_TOPICS.get(args.topic, "Unknown")
        result["reporting_enabled"] = True
    
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
