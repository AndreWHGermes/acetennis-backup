#!/usr/bin/env python3
"""
rating-system.py — Система рейтингов и самообучения агентов v1.0
==============================================================
Позволяет:
- Записывать оценку Critic после каждого выполнения агента
- Записывать оценку пользователя после цепочки
- Читать свой рейтинг любому агенту
- Определять: нужно ли самоулучшение через Scout

Использование:
  # Агент: прочитать свой рейтинг
  python3 rating-system.py --agent designer --action get

  # Critic: записать оценку
  python3 rating-system.py --agent designer --action critic_score --score 8.5

  # Пользователь: оценить цепочку
  python3 rating-system.py --chain kitas_001 --action user_score --score 4

  # Агент: проверить, нужен ли self-referral
  python3 rating-system.py --agent designer --action check_self_referral
"""

import json, sys, os, argparse
from datetime import datetime
from pathlib import Path
import random

RATINGS_FILE = "/opt/data/state/agent_ratings.json"
WEIGHT_HISTORY_FILE = "/opt/data/state/weight_history.json"
CHAINS_FILE = "/opt/data/chains.json"
FEEDBACK_FILE = "/opt/data/state/feedback_history.json"
LESSONS_FILE = "/opt/data/state/lessons.json"

# === Загрузка/сохранение ===
def load_ratings():
    with open(RATINGS_FILE, 'r') as f:
        return json.load(f)

def save_ratings(data):
    with open(RATINGS_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_chains():
    with open(CHAINS_FILE, 'r') as f:
        return json.load(f)

def save_chains(data):
    with open(CHAINS_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_feedback():
    try:
        with open(FEEDBACK_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"feedbacks": []}

def save_feedback(data):
    with open(FEEDBACK_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# === EMA обновление ===
def ema_update(old, new, alpha):
    """Exponential Moving Average"""
    if old is None:
        return new
    return old + alpha * (new - old)

# === Действия ===

def get_agent_rating(agent_id):
    """Прочитать рейтинг агента"""
    data = load_ratings()
    agents = data["agents"]
    
    if agent_id not in agents:
        return {"error": f"Агент {agent_id} не найден"}
    
    a = agents[agent_id]
    meta = data["meta"]
    
    # Определяем статус
    q = a["metrics"]["quality_composite"]
    thresholds = meta["thresholds"]
    
    if q >= thresholds["excellent"]:
        status = "✅ Отлично"
    elif q >= thresholds["good"]:
        status = "👍 Хорошо"
    elif q >= thresholds["acceptable"]:
        status = "⚠️ Приемлемо"
    else:
        status = "🔴 Плохо — требуется самоулучшение"
    
    # Нужен ли self-referral?
    need_referral = check_self_referral(a["metrics"], meta)
    
    return {
        "agent": a["name"],
        "emoji": a["emoji"],
        "level": a["level"],
        "critic_avg": round(a["metrics"]["critic_avg"], 1),
        "user_contrib_avg": round(a["metrics"]["user_contrib_avg"], 1),
        "efficiency": round(a["metrics"]["efficiency"], 1),
        "quality_composite": round(a["metrics"]["quality_composite"], 1),
        "total_tasks": a["metrics"]["total_tasks"],
        "consecutive_low": a["metrics"]["consecutive_low"],
        "status": status,
        "need_self_referral": need_referral,
        "last_10_scores": a["metrics"]["last_10_scores"][-10:]
    }

def record_critic_score(agent_id, score, context=""):
    """Critic записывает оценку за выполнение агента"""
    data = load_ratings()
    meta = data["meta"]
    
    if agent_id not in data["agents"]:
        return {"error": f"Агент {agent_id} не найден"}
    
    a = data["agents"][agent_id]
    m = a["metrics"]
    
    # Нормализуем critic score (0-10) к шкале 0-10
    score = max(0, min(10, score))
    
    # Добавляем в историю
    m["critic_scores"].append({
        "score": score,
        "context": context,
        "timestamp": datetime.now().isoformat()
    })
    
    # Обновляем EMA
    m["critic_avg"] = ema_update(m["critic_avg"], score, meta["ema_alpha"]["critic"])
    m["total_tasks"] += 1
    
    # Добавляем в last_10
    m["last_10_scores"].append(score)
    if len(m["last_10_scores"]) > 10:
        m["last_10_scores"] = m["last_10_scores"][-10:]
    
    # Обновляем quality_composite (взвешенное среднее)
    m["quality_composite"] = ema_update(
        m["quality_composite"],
        score * 0.6 + m.get("efficiency", 7.0) * 0.4,
        meta["ema_alpha"]["quality"]
    )
    
    # Проверка consecutive_low
    thresholds = meta["thresholds"]
    if score < thresholds["self_referral_critic"]:
        m["consecutive_low"] += 1
    else:
        m["consecutive_low"] = 0
    
    save_ratings(data)
    
    # Проверяем, нужен ли self-referral
    need_ref = check_self_referral(m, meta)
    
    return {
        "agent": a["name"],
        "score": score,
        "critic_avg_new": round(m["critic_avg"], 1),
        "quality_composite": round(m["quality_composite"], 1),
        "consecutive_low": m["consecutive_low"],
        "need_self_referral": need_ref,
        "message": "Оценка записана" + (" → ТРЕБУЕТСЯ САМОУЛУЧШЕНИЕ" if need_ref else "")
    }

def record_user_score(chain_id, score, comment=""):
    """Пользователь оценивает цепочку (1-5)"""
    chains_data = load_chains()
    score = max(1, min(5, score))
    alpha = load_ratings()["meta"]["ema_alpha"]["user"]
    
    # Ищем цепочку
    found = False
    for chain in chains_data["chains"]:
        if chain["id"] == chain_id:
            chain["uses"] = chain.get("uses", 0) + 1
            chain["scores"].append(score)
            # EMA обновление рейтинга
            old = chain.get("rating", 3.0)
            chain["rating"] = ema_update(old, score, alpha)
            chain["updated"] = datetime.now().strftime("%Y-%m-%d")
            
            # Запись в feedback_history
            fb = load_feedback()
            fb["feedbacks"].append({
                "chain_id": chain_id,
                "pipeline": chain["pipeline"],
                "user_score": score,
                "comment": comment,
                "timestamp": datetime.now().isoformat()
            })
            save_feedback(fb)
            
            found = True
            break
    
    if not found:
        return {"error": f"Цепочка {chain_id} не найдена"}
    
    save_chains(chains_data)
    return {
        "chain_id": chain_id,
        "user_score": score,
        "chain_rating_new": round(chain["rating"], 1),
        "total_ratings": len(chain["scores"]),
        "message": "Спасибо за оценку!"
    }

def check_self_referral(agent_or_metrics, meta=None):
    """
    Проверить: нужен ли агенту self-referral к Scout?
    Условия:
    1. Quality composite < порога
    2. Consecutive low >= порога
    3. Среднее последних 3 < порога
    """
    if isinstance(agent_or_metrics, str):
        data = load_ratings()
        if agent_or_metrics not in data["agents"]:
            return False
        m = data["agents"][agent_or_metrics]["metrics"]
        meta = data["meta"]
    else:
        m = agent_or_metrics
        if meta is None:
            data = load_ratings()
            meta = data["meta"]
    
    thresholds = meta["thresholds"]
    
    # Условие 1: качество ниже порога
    if m["quality_composite"] < thresholds["self_referral_critic"]:
        return True
    
    # Условие 2: две подряд низкие оценки
    if m["consecutive_low"] >= thresholds["self_referral_consecutive"]:
        return True
    
    # Условие 3: последние 3 оценки в среднем ниже порога
    last_scores = m.get("last_10_scores", [])
    if len(last_scores) >= 3:
        avg_last_3 = sum(last_scores[-3:]) / 3
        if avg_last_3 < thresholds["self_referral_critic"]:
            return True
    
    return False

def get_self_referral_topic(agent_id):
    """
    Определить: по какой теме агенту нужно самоулучшение.
    Анализирует последние низкие оценки и контекст.
    """
    data = load_ratings()
    if agent_id not in data["agents"]:
        return None
    
    a = data["agents"][agent_id]
    m = a["metrics"]
    
    # Смотрим последние critic_scores с контекстом
    low_scores = [s for s in m.get("critic_scores", []) if s["score"] < 5]
    
    if not low_scores:
        # Если нет конкретных плохих оценок, но quality низкий — общее улучшение
        return f"Повышение качества работы: {a['name']} (текущий рейтинг: {m['quality_composite']:.1f}/10)"
    
    # Берём последнюю плохую оценку с контекстом
    latest = low_scores[-1]
    return f"Улучшение работы по направлению: {latest.get('context', a['name'])} (оценка: {latest['score']}/10)"

def get_chain_user_score_formatter(chain_id):
    """Сформировать сообщение для Telegram с запросом оценки"""
    chains_data = load_chains()
    
    for chain in chains_data["chains"]:
        if chain["id"] == chain_id:
            pipeline_names = {
                "business-assistant": "🤵 БА",
                "growth-agent": "📈 Growth",
                "architect-agent": "🏗 Architect",
                "scout": "🔍 Scout",
                "rlm-analyst": "🔬 RLM",
                "designer": "🎨 Designer",
                "copywriter": "✍️ Copywriter",
                "chief-programmer": "👨‍💻 Chief",
                "critic": "🎯 Critic",
                "synthesizer": "🧩 Synth",
                "keeper": "📜 Keeper",
                "master-keys": "🔑 Keys",
                "meta-agent": "🤖 Meta"
            }
            pipeline_str = " → ".join([pipeline_names.get(a, a) for a in chain["pipeline"]])
            lead_name = pipeline_names.get(chain.get("lead", ""), chain.get("lead", ""))
            
            return {
                "chain_id": chain_id,
                "pipeline": pipeline_str,
                "lead": lead_name,
                "current_rating": chain.get("rating", "—"),
                "total_ratings": len(chain.get("scores", []))
            }
    
    return None

# === Weight History ===
def load_weight_history():
    try:
        with open(WEIGHT_HISTORY_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"meta": {"version": "1.0", "created": "2026-06-24"}, "votings": []}

def save_weight_history(data):
    with open(WEIGHT_HISTORY_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def record_voting(query, intent, weights, selected_chain, lead, source="tf-idf"):
    """Записать результат голосования в историю весов"""
    data = load_weight_history()
    vote_id = f"vote_{len(data['votings']) + 1:04d}"
    
    data["votings"].append({
        "id": vote_id,
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "intent": intent,
        "weights": weights,
        "selected_chain": selected_chain,
        "lead": lead,
        "source": source,
        "user_score": None,
        "critic_scores": {},
        "notes": ""
    })
    
    save_weight_history(data)
    return vote_id

def add_critic_to_voting(vote_id, agent_id, score):
    """Critic добавляет свою оценку в запись голосования"""
    data = load_weight_history()
    for v in data["votings"]:
        if v["id"] == vote_id:
            v["critic_scores"][agent_id] = score
            save_weight_history(data)
            return True
    return False

def add_user_score_to_voting(vote_id, score):
    """Пользователь добавляет оценку к голосованию"""
    data = load_weight_history()
    for v in data["votings"]:
        if v["id"] == vote_id:
            v["user_score"] = score
            save_weight_history(data)
            return True
    return False

def get_voting(vote_id):
    """Получить запись голосования"""
    data = load_weight_history()
    for v in data["votings"]:
        if v["id"] == vote_id:
            return v
    return None

# === Weight Optimization ===

def analyze_weight_performance(intent_filter=None, min_votes=3):
    """
    Анализирует: какие весовые конфигурации дают лучшие результаты.
    
    На вход: фильтр по типу задачи (опционально)
    На выход: для каждого агента — оптимальный вес под задачу
    """
    data = load_weight_history()
    ratings = load_ratings()
    
    # Собираем голосования, по которым есть оценки
    scored = []
    for v in data["votings"]:
        if v["user_score"] is None and not v["critic_scores"]:
            continue
        if intent_filter:
            # Фильтруем по типу задачи
            for k, val in intent_filter.items():
                if v.get("intent", {}).get(k) != val:
                    break
            else:
                scored.append(v)
        else:
            scored.append(v)
    
    if len(scored) < min_votes:
        return {"status": "need_more_data", "votes": len(scored), "need": min_votes}
    
    # Анализируем каждого агента
    analysis = {}
    for agent_id in ratings["agents"]:
        agent_data = ratings["agents"][agent_id]
        weights_used = []
        critic_scores = []
        user_contrib = []
        
        for v in scored:
            w = v.get("weights", {}).get(agent_id, 0)
            cs = v.get("critic_scores", {}).get(agent_id)
            us = v.get("user_score")
            
            if w > 0 or cs is not None:
                weights_used.append(w)
                if cs is not None:
                    critic_scores.append(cs)
                if us is not None:
                    user_contrib.append(us)
        
        if not weights_used:
            continue
        
        avg_weight = sum(weights_used) / len(weights_used) if weights_used else 0
        avg_critic = sum(critic_scores) / len(critic_scores) if critic_scores else None
        
        # Определяем: завышен ли вес или занижен
        if avg_critic is not None:
            # Идеально: вес = critic_score × 10 (вес в масштабе 0-100, critic 0-10)
            expected_weight = avg_critic * 10
            weight_diff = avg_weight - expected_weight
            
            if weight_diff > 20:
                adjustment = "overweight"  # Вес завышен — агент получает больше веса, чем заслуживает
                correction = -0.15
            elif weight_diff < -20:
                adjustment = "underweight"  # Вес занижен — агент получает меньше, чем заслуживает
                correction = +0.15
            else:
                adjustment = "balanced"
                correction = 0.0
        else:
            adjustment = "unknown"
            correction = 0.0
        
        analysis[agent_id] = {
            "name": agent_data["name"],
            "avg_weight": round(avg_weight, 1),
            "avg_critic": round(avg_critic, 1) if avg_critic else None,
            "adjustment": adjustment,
            "correction": correction,
            "votes_in_analysis": len(weights_used)
        }
    
    return {
        "status": "analyzed",
        "votes_analyzed": len(scored),
        "agents": analysis
    }

def get_adjusted_weights(tfidf_weights, intent):
    """
    Скорректировать TF-IDF веса на основе исторических данных.
    
    Если агент стабильно получает высокие оценки Critic при низком TF-IDF весе
    → его вес повышается (он недооценён)
    Если агент стабильно получает низкие оценки Critic при высоком TF-IDF весе
    → его вес понижается (он переоценён)
    """
    analysis = analyze_weight_performance(intent_filter=intent, min_votes=2)
    
    if analysis["status"] == "need_more_data":
        # Недостаточно данных — возвращаем как есть
        return tfidf_weights
    
    adjusted = {}
    for agent_id, base_weight in tfidf_weights.items():
        adj = analysis.get("agents", {}).get(agent_id, {})
        correction = adj.get("correction", 0.0)
        
        if correction != 0:
            # Применяем коррекцию
            new_weight = base_weight * (1 + correction)
            new_weight = max(0, min(100, new_weight))
            adjusted[agent_id] = round(new_weight, 1)
        else:
            adjusted[agent_id] = base_weight
    
    return adjusted

def get_weight_performance_report(intent=None):
    """Сформировать отчёт о работе весовой системы"""
    data = load_weight_history()
    
    # Фильтруем голосования
    votings = data["votings"]
    if intent:
        filtered = []
        for v in votings:
            match = True
            for k, val in intent.items():
                if v.get("intent", {}).get(k) != val:
                    match = False
                    break
            if match:
                filtered.append(v)
        votings = filtered
    
    if not votings:
        return {"status": "no_data", "message": "Нет данных для анализа"}
    
    # Собираем статистику
    total = len(votings)
    with_scores = [v for v in votings if v["user_score"] is not None]
    avg_user = sum(v["user_score"] for v in with_scores) / len(with_scores) if with_scores else None
    
    # Лучшие и худшие цепочки
    chains_perf = {}
    for v in with_scores:
        cid = v.get("selected_chain", "unknown")
        if cid not in chains_perf:
            chains_perf[cid] = {"scores": [], "count": 0}
        chains_perf[cid]["scores"].append(v["user_score"])
        chains_perf[cid]["count"] += 1
    
    for cid, perf in chains_perf.items():
        perf["avg"] = round(sum(perf["scores"]) / len(perf["scores"]), 1)
    
    return {
        "status": "analyzed",
        "total_votings": total,
        "with_user_feedback": len(with_scores),
        "avg_user_score": round(avg_user, 1) if avg_user else None,
        "chains_performance": chains_perf
    }

# === Lessons & Weekly Review ===
def load_lessons():
    try:
        with open(LESSONS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"meta": {"version": "1.0", "created": datetime.now().strftime("%Y-%m-%d")}, "lessons": []}

def save_lessons(data):
    with open(LESSONS_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def record_lesson(agent, task, critic_score, what_went_wrong, lesson, will_do_differently):
    """Агент записывает урок после получения оценки Critic"""
    data = load_lessons()
    lesson_id = f"lesson_{len(data['lessons']) + 1:04d}"
    
    data["lessons"].append({
        "id": lesson_id,
        "agent": agent,
        "timestamp": datetime.now().strftime("%Y-%m-%d"),
        "task": task,
        "critic_score": critic_score,
        "what_went_wrong": what_went_wrong,
        "lesson": lesson,
        "will_do_differently": will_do_differently,
        "applied_next_time": False
    })
    
    save_lessons(data)
    return lesson_id

def get_agent_lessons(agent_id):
    """Агент читает свои последние уроки"""
    data = load_lessons()
    agent_lessons = [l for l in data["lessons"] if l["agent"] == agent_id]
    return agent_lessons[-5:]  # последние 5

def weekly_review():
    """Сформировать еженедельный отчёт «Чему научились»"""
    data = load_lessons()
    ratings = load_ratings()
    
    lessons = data["lessons"]
    
    # Группируем по агенту
    by_agent = {}
    for l in lessons:
        agent = l["agent"]
        if agent not in by_agent:
            by_agent[agent] = []
        by_agent[agent].append(l)
    
    report = []
    for agent_id, agent_lessons in by_agent.items():
        agent_info = ratings["agents"].get(agent_id, {})
        name = agent_info.get("name", agent_id)
        emoji = agent_info.get("emoji", "🤖")
        quality = agent_info.get("metrics", {}).get("quality_composite", "—")
        
        recent = [l for l in agent_lessons if l.get("applied_next_time")]
        not_applied = [l for l in agent_lessons if not l.get("applied_next_time")]
        
        report.append({
            "agent": agent_id,
            "name": f"{emoji} {name}",
            "quality_composite": quality,
            "total_lessons": len(agent_lessons),
            "applied": len(recent),
            "pending": len(not_applied),
            "lessons": agent_lessons[-3:]  # 3 последних
        })
    
    return report

def mark_lesson_applied(lesson_id):
    """Агент отмечает, что применил урок"""
    data = load_lessons()
    for l in data["lessons"]:
        if l["id"] == lesson_id:
            l["applied_next_time"] = True
            save_lessons(data)
            return True
    return False

# === MAIN ===
def main():
    parser = argparse.ArgumentParser(description="Система рейтингов агентов")
    parser.add_argument("--agent", help="ID агента (например: designer, copywriter)")
    parser.add_argument("--action", choices=["get", "critic_score", "user_score", "check_self_referral", 
                       "chain_info", "record_voting", "add_critic_vote", "add_user_vote",
                       "get_vote", "analyze_weights", "weight_report",
                       "record_lesson", "get_lessons", "weekly_review", "mark_applied"],
                       required=True, help="Действие")
    parser.add_argument("--score", type=float, help="Оценка (0-10 для critic, 1-5 для user)")
    parser.add_argument("--chain", help="ID цепочки")
    parser.add_argument("--vote-id", help="ID голосования")
    parser.add_argument("--query", default="", help="Текст запроса")
    parser.add_argument("--weights", default="{}", help="JSON со весами агентов")
    parser.add_argument("--lead", default="", help="Кто лид")
    parser.add_argument("--intent-type", default="", help="Тп задачи (website, research...)")
    parser.add_argument("--intent-domain", default="", help="Домен")
    parser.add_argument("--intent-goal", default="", help="Цель")
    parser.add_argument("--context", default="", help="Контекст оценки")
    parser.add_argument("--comment", default="", help="Комментарий пользователя")
    parser.add_argument("--json", action="store_true", help="Вывод в JSON")
    
    args = parser.parse_args()
    
    result = {}
    
    if args.action == "get":
        if not args.agent:
            print("Ошибка: требуется --agent")
            sys.exit(1)
        result = get_agent_rating(args.agent)
        
    elif args.action == "critic_score":
        if not args.agent or args.score is None:
            print("Ошибка: требуется --agent и --score")
            sys.exit(1)
        result = record_critic_score(args.agent, args.score, args.context)
        
    elif args.action == "user_score":
        if not args.chain or args.score is None:
            print("Ошибка: требуется --chain и --score")
            sys.exit(1)
        result = record_user_score(args.chain, args.score, args.comment)
        
    elif args.action == "check_self_referral":
        if not args.agent:
            print("Ошибка: требуется --agent")
            sys.exit(1)
        need = check_self_referral(args.agent)
        topic = get_self_referral_topic(args.agent) if need else None
        result = {
            "agent": args.agent,
            "need_self_referral": need,
            "topic": topic
        }
        
    elif args.action == "chain_info":
        if not args.chain:
            print("Ошибка: требуется --chain")
            sys.exit(1)
        result = get_chain_user_score_formatter(args.chain)
        
    elif args.action == "record_voting":
        weights = json.loads(args.weights) if args.weights != "{}" else {}
        intent = {}
        if args.intent_type: intent["type"] = args.intent_type
        if args.intent_domain: intent["domain"] = args.intent_domain
        if args.intent_goal: intent["goal"] = args.intent_goal
        vote_id = record_voting(args.query, intent, weights, args.chain, args.lead)
        result = {"vote_id": vote_id, "status": "recorded"}
        
    elif args.action == "add_critic_vote":
        if not args.vote_id or not args.agent or args.score is None:
            print("Ошибка: требуется --vote-id, --agent и --score")
            sys.exit(1)
        ok = add_critic_to_voting(args.vote_id, args.agent, args.score)
        result = {"vote_id": args.vote_id, "agent": args.agent, "score": args.score, "status": "added" if ok else "not_found"}
        
    elif args.action == "add_user_vote":
        if not args.vote_id or args.score is None:
            print("Ошибка: требуется --vote-id и --score")
            sys.exit(1)
        ok = add_user_score_to_voting(args.vote_id, args.score)
        result = {"vote_id": args.vote_id, "score": args.score, "status": "added" if ok else "not_found"}
        
    elif args.action == "get_vote":
        if not args.vote_id:
            print("Ошибка: требуется --vote-id")
            sys.exit(1)
        result = get_voting(args.vote_id)
        
    elif args.action == "analyze_weights":
        intent = {}
        if args.intent_type: intent["type"] = args.intent_type
        if args.intent_domain: intent["domain"] = args.intent_domain
        if args.intent_goal: intent["goal"] = args.intent_goal
        result = analyze_weight_performance(intent_filter=intent if intent else None)
        
    elif args.action == "weight_report":
        intent = {}
        if args.intent_type: intent["type"] = args.intent_type
        if args.intent_domain: intent["domain"] = args.intent_domain
        if args.intent_goal: intent["goal"] = args.intent_goal
        result = get_weight_performance_report(intent=intent if intent else None)
        
    elif args.action == "record_lesson":
        if not args.agent or not args.context:
            print("Ошибка: требуется --agent и --context")
            sys.exit(1)
        # context — это JSON с полями: task, what_went_wrong, lesson, will_do_differently
        lesson_data = json.loads(args.context)
        lesson_id = record_lesson(
            args.agent,
            lesson_data.get("task", ""),
            args.score or 0,
            lesson_data.get("what_went_wrong", ""),
            lesson_data.get("lesson", ""),
            lesson_data.get("will_do_differently", "")
        )
        result = {"lesson_id": lesson_id, "status": "recorded"}
        
    elif args.action == "get_lessons":
        if not args.agent:
            print("Ошибка: требуется --agent")
            sys.exit(1)
        result = {"agent": args.agent, "lessons": get_agent_lessons(args.agent)}
        
    elif args.action == "weekly_review":
        result = {"report": weekly_review(), "generated": datetime.now().strftime("%Y-%m-%d %H:%M")}
        
    elif args.action == "mark_applied":
        if not args.chain:
            print("Ошибка: требуется --chain (lesson_id)")
            sys.exit(1)
        ok = mark_lesson_applied(args.chain)
        result = {"lesson_id": args.chain, "status": "applied" if ok else "not_found"}
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if isinstance(result, dict):
            for k, v in result.items():
                print(f"{k}: {v}")
        else:
            print(result)

if __name__ == "__main__":
    main()
