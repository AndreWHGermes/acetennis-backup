#!/usr/bin/env python3
"""
auto-self-improve.py — Автоматический self-referral v1.0
======================================================
Перед тем как делегировать задачу агенту, Hermes вызывает этот скрипт.

Что делает:
1. Читает рейтинг агента
2. Если рейтинг низкий (< 5.0 или 2+ consecutive_low)
3. Запускает Scout для поиска материалов по слабой теме
4. Возвращает Hermes: контекст с материалами для улучшения

Использование:
  # Проверить агента перед делегированием
  python3 auto-self-improve.py --agent designer --task "сделать лендинг"
  
  # Принудительно: найти материалы по теме
  python3 auto-self-improve.py --agent copywriter --topic "CTA"
"""

import json, sys, os, subprocess, argparse
from datetime import datetime
from pathlib import Path

RATING_TOOL = "/opt/data/tools/rating-system.py"
AGENT_RATINGS = "/opt/data/state/agent_ratings.json"

def load_ratings():
    with open(AGENT_RATINGS, 'r') as f:
        return json.load(f)

def check_agent(agent_id):
    """Проверить рейтинг агента. Вернуть (need_improvement, reason, topic)"""
    result = subprocess.run(
        [RATING_TOOL, "--agent", agent_id, "--action", "get", "--json"],
        capture_output=True, text=True, timeout=10
    )
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return False, "Не удалось прочитать рейтинг", None
    
    if "error" in data:
        return False, data["error"], None
    
    quality = data.get("quality_composite", 10)
    consecutive = data.get("consecutive_low", 0)
    need_ref = data.get("need_self_referral", False)
    
    if need_ref:
        # Определяем тему: смотрим critic_scores с контекстом
        topic = f"Повышение качества {data.get('emoji','')} {data.get('agent','')}"
        return True, f"quality={quality}, consecutive_low={consecutive}", topic
    
    return False, f"quality={quality} — OK", None

def run_scout(agent_id, topic, task=""):
    """
    Запустить Scout через Hermes (delegate_task).
    На практике: возвращаем промпт для Scout, который Hermes выполнит.
    """
    prompt = f"""🔍 Scout · Self-referral для {agent_id}

Агенту {agent_id} требуется улучшение по теме: {topic}

Найди:
1. **Лучшие практики** по этой теме — что должен знать агент
2. **Фреймворки и методологии** — конкретные инструменты
3. **Примеры успешных решений** — как это делают профессионалы
4. **Конкретные рекомендации** — что агенту делать иначе

Запрос пользователя: {task if task else 'общее улучшение'}

Верни структурированный ответ с:
- Что улучшить (конкретно)
- Как улучшить (пошаговая инструкция)
- Ресурсы для изучения
"""
    return prompt

def get_self_referral_context(agent_id, task=""):
    """
    Главная функция: проверить агента и вернуть контекст для улучшения.
    Hermes вызывает ЭТУ функцию перед делегированием.
    """
    need, reason, topic = check_agent(agent_id)
    
    if not need:
        return {
            "need_improvement": False,
            "reason": reason,
            "scout_prompt": None,
            "message": f"✅ {agent_id} в порядке"
        }
    
    scout_prompt = run_scout(agent_id, topic, task)
    
    return {
        "need_improvement": True,
        "reason": reason,
        "topic": topic,
        "scout_prompt": scout_prompt,
        "message": f"⚠️ {agent_id} нуждается в улучшении ({reason}). Запусти Scout с промптом."
    }

def main():
    parser = argparse.ArgumentParser(description="Авто self-referral для агентов")
    parser.add_argument("--agent", required=True, help="ID агента")
    parser.add_argument("--task", default="", help="Текущая задача агента")
    parser.add_argument("--topic", default="", help="Конкретная тема для улучшения")
    parser.add_argument("--json", action="store_true", help="Вывод JSON")
    
    args = parser.parse_args()
    
    if args.topic:
        # Принудительный self-referral по конкретной теме
        scout_prompt = run_scout(args.agent, args.topic, args.task)
        result = {
            "need_improvement": True,
            "topic": args.topic,
            "scout_prompt": scout_prompt,
            "message": f"⚠️ {args.agent} — принудительный self-referral по теме: {args.topic}"
        }
    else:
        result = get_self_referral_context(args.agent, args.task)
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["need_improvement"]:
            print(f"\n⚠️ {result['message']}")
            print(f"\n📋 Промпт для Scout:\n{result['scout_prompt']}")
        else:
            print(f"✅ {result['message']}")

if __name__ == "__main__":
    main()
