#!/usr/bin/env python3
"""
priority-vote.py — Голосование Приоритета v1.0
=============================================
Полный протокол: Intent Detection → Vector Weighting → Chain Selection → Voting → Pipeline

Без LLM (кроме Intent Detection), бесплатно, за миллисекунды.

Использование:
  /opt/hermes/.venv/bin/python3 /opt/data/tools/priority-vote.py "текст задачи"
"""

import json, sys, os, re, math, random
from pathlib import Path
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# === ПУТИ ===
CHAINS_FILE = "/opt/data/chains.json"
TOPICS_DIR = "/opt/data/topics"
PROFILES_DIR = "/opt/data/profiles"

# === КОНФИГУРАЦИЯ ЦЕПОЧЕК ПО УМОЛЧАНИЮ ===
DEFAULT_PIPELINES = {
    "research":  ["business-assistant", "scout", "rlm-analyst", "synthesizer", "critic"],
    "website":   ["business-assistant", "growth-agent", "scout", "architect-agent", "rlm-analyst", "designer", "copywriter", "chief-programmer", "synthesizer", "critic"],
    "sales":     ["growth-agent", "scout", "rlm-analyst", "designer", "copywriter", "chief-programmer", "critic"],
    "design":    ["architect-agent", "designer", "critic"],
    "copy":      ["business-assistant", "copywriter", "critic"],
    "code":      ["architect-agent", "chief-programmer", "critic"],
    "seo_lead_gen": ["business-assistant", "growth-agent", "scout", "rlm-analyst", "copywriter", "chief-programmer", "keeper"],
    "strategy":  ["meta-agent", "business-assistant", "scout", "rlm-analyst", "synthesizer", "critic"],
    "mixed":     ["business-assistant", "growth-agent", "scout", "architect-agent", "rlm-analyst", "designer", "copywriter", "chief-programmer", "synthesizer", "critic"]
}

DEFAULT_LEADS = {
    "research":  "scout",
    "website":   "growth-agent",
    "sales":     "growth-agent",
    "design":    "designer",
    "copy":      "copywriter",
    "code":      "chief-programmer",
    "seo_lead_gen": "copywriter",
    "strategy":  "meta-agent",
    "mixed":     "business-assistant"
}

# === АГЕНТЫ ===
AGENTS = {
    "business-assistant": {"name": "Бизнес Ассистент", "emoji": "🤵",
        "keywords": ["бизнес","план","стратегия","целевая аудитория","ЦА","продукт",
            "качество","стандарт","планирование","project management","PM",
            "бизнес-цель","требования","бизнес-план","контент-стратегия",
            "маркетинг","продажи","конверсия","воронка","лидогенерация",
            "заработок","деньги","прибыль","окупаемость","ROI",
            "клиент","потребности","ниша","рынок","исследование рынка"]},
    "scout": {"name": "Scout", "emoji": "🔍",
        "keywords": ["исследование","поиск","найти","конкуренты","анализ конкурентов",
            "данные","информация","инструменты","технологии","обзор",
            "сравнение","цены","стоимость","референсы","примеры",
            "browser","web","сайты","ссылки","источники",
            "мониторинг","скаут","разведка","recon","discovery",
            "собрать","найди","посмотри","изучи"]},
    "rlm-analyst": {"name": "RLM Analyst", "emoji": "🔬",
        "keywords": ["анализ","аналитика","RLM","структура","архитектура",
            "данные","статистика","экономика","расчёт","метрики",
            "KPI","показатели","числа","цифры","бюджет",
            "дашборд","отчёт","risk","риски","оценка",
            "системный","процесс","логика","схема","модель"]},
    "designer": {"name": "Designer", "emoji": "🎨",
        "keywords": ["дизайн","макет","прототип","UI","UX","интерфейс",
            "стиль","цвет","шрифт","типографика","bento",
            "grid","сетка","адаптив","mobile","responsive",
            "визуал","графика","иконка","изображение","картинка",
            "layout","wireframe","moodboard","композиция",
            "красиво","современно","минимализм","тёмная тема",
            "светлая","акцент","палитра","цветовая схема",
            "дизайн лендинга","дизайн сайта","внешний вид",
            "современный дизайн","мокап"]},
    "copywriter": {"name": "Copywriter", "emoji": "✍️",
        "keywords": ["текст","копирайтинг","контент","статья","написать",
            "заголовок","CTA","описание","SEO","ключевые слова",
            "blog","блог","пост","райтинг","редактура",
            "tone of voice","ToV","стилистика","язык",
            "лендинг","продающий","убеждение","тексты для сайта",
            "слово","фраза","слоган","message","продающие тексты"]},
    "chief-programmer": {"name": "Chief Programmer", "emoji": "👨‍💻",
        "keywords": ["код","программирование","разработка","вёрстка кода","frontend",
            "backend","HTML","CSS","JavaScript","Python","PHP",
            "реализация","сделать сайт","сверстать",
            "баг","фикс","исправить","починить","отладка",
            "функция","модуль","API","интеграция","деплой",
            "github","git","репозиторий","Cloud Code",
            "кнопка","форма","отправка","валидация","скрипт",
            "запрограммировать","написать код","запустить"]},
    "critic": {"name": "Critic", "emoji": "🎯",
        "keywords": ["ревью","проверка","качество","критика","оценка",
            "баги","ошибки","проблемы","недостатки","улучшение",
            "тест","QA","контроль","валидация","стандарты",
            "10 баллов","скриншот","консоль","ошибки в консоли",
            "адаптивность","доступность","читаемость","контраст",
            "доработка","исправление"]},
    "synthesizer": {"name": "Synthesizer", "emoji": "🧩",
        "keywords": ["сборка","синтез","объединить","интеграция","свести",
            "собрать","финальный","результат","итог","резюме",
            "документ","отчёт","сводка","гармонизация","целостность",
            "пайплайн","конвейер","процесс","этап","последовательность",
            "модерация","консенсус","голосование","мнение"]},
    "keeper": {"name": "Keeper", "emoji": "📜",
        "keywords": ["бэкап","backup","сохранение","архив","хранитель",
            "лог","логирование","мониторинг","отчёт","дашборд",
            "восстановление","recovery","snapshot","копия",
            "безопасность","состояние","state","проверка"]},
    "master-keys": {"name": "Master Keys", "emoji": "🔑",
        "keywords": ["ключ","key","token","API","пароль","доступ",
            "авторизация","auth","credentials","vault",
            "шифрование","безопасность","verify","верификация",
            "OWASP","secret scanning","уязвимости","dependency"]},
    "meta-agent": {"name": "Meta-Agent", "emoji": "🤖",
        "keywords": ["обучение","маршрутизация","эффективность","цепочек",
            "chain","pipeline","оптимизация","производительность",
            "анализ эффективности","обучение системы","routing",
            "выбор агента","приоритет","стратегия","тренировка"]},
    "growth-agent": {"name": "Growth Agent", "emoji": "📈",
        "keywords": ["рост","продажи","конверсия","воронка","лиды",
            "CRO","retention","LTV","CAC","ROI",
            "маркетинг","увеличение","привлечение","воронка продаж",
            "оффер","CTA","AARRR","upsell","cross-sell",
            "доход","прибыль","выручка","лидогенерация",
            "больше продавать","как заработать","монетизация"]},
    "architect-agent": {"name": "Architect", "emoji": "🏗",
        "keywords": ["архитектура","стек","технологии","база данных","БД",
            "PostgreSQL","выбор стека","проектирование","компоненты",
            "микросервисы","монолит","масштабирование","деплой",
            "сервер","хостинг","Docker","Caddy","nginx",
            "нагрузка","производительность","риски","технический долг",
            "инфраструктура","CI/CD"]}
}


def preprocess(text):
    """Очистка текста."""
    text = text.lower()
    text = re.sub(r'[^а-яёa-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def detect_intent(message):
    """
    Intent Detection — определяет тип задачи, домен и цель.
    Без LLM: по ключевым словам.
    """
    msg_lower = message.lower()
    
    # Тип задачи
    task_type = "mixed"
    type_scores = {
        "research": 0, "website": 0, "design": 0, "copy": 0, "code": 0
    }
    
    # Research keywords
    research_words = ["исследова", "изучи", "найди", "конкурент", "рынок", 
                       "собери", "проанализиру", "поищи", "данные", "разведк"]
    for w in research_words:
        if w in msg_lower:
            type_scores["research"] += 2
    
    # Website keywords
    website_words = ["сайт", "лендинг", "landing", "страниц", "вёрстк", 
                      "сверста", "site", "page", "bento"]
    for w in website_words:
        if w in msg_lower:
            type_scores["website"] += 2
    
    # Design keywords
    design_words = ["дизайн", "макет", "прототип", "стиль", "цвет", 
                     "UI", "UX", "оформлен", "внешний вид", "красив"]
    for w in design_words:
        if w in msg_lower:
            type_scores["design"] += 2
    
    # Copy keywords
    copy_words = ["текст", "напиши", "статья", "SEO", "контент", "пост",
                   "копирайт", "продающие текст", "заголовок"]
    for w in copy_words:
        if w in msg_lower:
            type_scores["copy"] += 2
    
    # Code keywords
    code_words = ["код", "программ", "разработк", "баг", "фикс", "почини",
                   "исправ", "функци", "API", "интеграци", "кнопк"]
    for w in code_words:
        if w in msg_lower:
            type_scores["code"] += 2
    
    # Pick the best
    max_score = max(type_scores.values())
    if max_score > 0:
        # If multiple types have same score, prefer mixed
        best_types = [t for t, s in type_scores.items() if s == max_score]
        if len(best_types) == 1:
            task_type = best_types[0]
        else:
            # If website + research, it's mixed
            if "website" in best_types and "research" in best_types:
                task_type = "mixed"
            else:
                task_type = best_types[0]
    
    # Domain detection
    domain_detected = "any"
    if any(w in msg_lower for w in ["индонези", "kitas", "виз", "indones", "бали", "imigrasi"]):
        domain_detected = "indonesia-visa"
    elif any(w in msg_lower for w in ["лестниц", "ступен", "стремян"]):
        domain_detected = "stairs"
    elif any(w in msg_lower for w in ["теннис", "acetenis", "acetenis"]):
        domain_detected = "tennis"
    elif any(w in msg_lower for w in ["робот", "dog", "собак"]):
        domain_detected = "robot-dog"
    
    # Goal detection
    goal = "any"
    if any(w in msg_lower for w in ["продаж", "клиент", "лидогенерац", "продвиж"]):
        goal = "sales"
    elif any(w in msg_lower for w in ["дизайн", "макет"]):
        goal = "prototype"
    elif any(w in msg_lower for w in ["исследова", "изучи"]):
        goal = "research"
    elif any(w in msg_lower for w in ["текст", "копирайт", "напиши"]):
        goal = "seo_text"
    elif any(w in msg_lower for w in ["баг", "ошибк", "почини"]):
        goal = "bugfix"
    
    return {
        "type": task_type,
        "domain": domain_detected,
        "goal": goal,
        "type_scores": type_scores
    }


def load_chains():
    """Загружает Chain Database."""
    if os.path.exists(CHAINS_FILE):
        with open(CHAINS_FILE) as f:
            data = json.load(f)
        if isinstance(data, list):
            return data, {}
        return data.get("chains", []), data.get("meta", {})
    return [], {}


def save_chains(chains, meta):
    """Сохраняет Chain Database."""
    data = {"meta": meta, "chains": chains}
    with open(CHAINS_FILE, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def select_chain(intent, chains, meta):
    """
    Выбирает лучшую цепочку из Chain Database.
    Exploration: 10% времени — случайная цепочка.
    Exploitation: 90% — лучшая по рейтингу.
    """
    # Ищем цепочки, подходящие под intent
    matching = []
    for c in chains:
        ci = c["intent"]
        # Совпадение типа (или any)
        type_match = ci["type"] == intent["type"] or ci["type"] == "any" or ci["type"] == intent["type"]
        # Совпадение домена (или any)
        domain_match = ci["domain"] == intent["domain"] or ci["domain"] == "any"
        # Совпадение цели (или any)  
        goal_match = ci["goal"] == intent["goal"] or ci["goal"] == "any"
        
        if type_match and domain_match and goal_match:
            # Считаем score совпадения
            score = 0
            if ci["type"] == intent["type"]: score += 10
            if ci["domain"] == intent["domain"]: score += 5
            if ci["goal"] == intent["goal"]: score += 3
            # Чем больше использовалась — тем надёжнее (если рейтинг хороший)
            score += c.get("rating", 3.0) * 2
            
            matching.append((score, c))
    
    if not matching:
        return None, intent["type"]
    
    # Сортируем по score
    matching.sort(key=lambda x: -x[0])
    
    # Exploration: 10% случайная из топ-3
    exploration_rate = meta.get("exploration_rate", 0.1)
    if random.random() < exploration_rate and len(matching) > 1:
        # Выбираем случайную из топ-3
        top_n = min(3, len(matching))
        chosen = random.choice(matching[:top_n])
        return chosen[1], intent["type"]
    
    # Exploitation: лучшая по рейтингу
    return matching[0][1], intent["type"]


def compute_weights(message, topic_context=None):
    """
    TF-IDF vector weighting for all agents.
    Returns weights dict and vectorizer.
    """
    # Build documents from agent keywords
    documents = []
    agent_names = []
    
    for agent_id, info in AGENTS.items():
        text = " ".join(info["keywords"])
        
        # Добавляем SOUL.md если есть
        soul_path = os.path.join(PROFILES_DIR, agent_id, "SOUL.md")
        if os.path.exists(soul_path):
            with open(soul_path) as f:
                soul_text = preprocess(f.read())
                text += " " + soul_text
        
        # Добавляем topic context если есть
        if topic_context:
            text += " " + preprocess(topic_context)
        
        documents.append(text)
        agent_names.append(agent_id)
    
    # Process message
    processed_msg = preprocess(message)
    
    # TF-IDF
    stop_words = ['это', 'что', 'как', 'для', 'все', 'или', 'на', 'по', 'не',
                   'да', 'нет', 'уже', 'ещё', 'быть', 'иметь', 'мочь', 'если',
                   'то', 'от', 'об', 'из', 'к', 'с', 'за', 'о', 'до', 'при',
                   'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 'and',
                   'и', 'в', 'во', 'что']
    vectorizer = TfidfVectorizer(stop_words=stop_words, max_features=1000,
                                  ngram_range=(1, 2))
    
    all_texts = documents + [processed_msg]
    tfidf_matrix = vectorizer.fit_transform(all_texts)
    
    agent_vectors = tfidf_matrix[:-1]
    msg_vector = tfidf_matrix[-1]
    
    similarities = cosine_similarity(msg_vector, agent_vectors).flatten()
    
    # Normalize to 0-100
    max_sim = similarities.max()
    if max_sim > 0:
        weights = (similarities / max_sim * 100).round(1)
    else:
        weights = np.zeros_like(similarities)
    
    # Build result
    result = {}
    for i, agent_id in enumerate(agent_names):
        weight = float(weights[i])
        info = AGENTS[agent_id]
        
        base_weight = weight
        bonus = 1.0
        
        # Сквозной бонус: Critic + Synthesizer
        if agent_id in ["critic", "synthesizer"]:
            bonus = 1.2
            weight = round(weight * bonus, 1)
        
        # Определяем роль
        if agent_id in ["critic", "synthesizer"]:
            role = "сквозной" if weight >= 30 else "сквозной(ожидает)"
        elif weight >= 70:
            role = "активный"
        elif weight >= 40:
            role = "ожидает"
        else:
            role = "спит"
        
        result[agent_id] = {
            "name": info["name"],
            "emoji": info["emoji"],
            "weight": weight,
            "base_weight": base_weight,
            "bonus": bonus,
            "role": role,
            "similarity": float(similarities[i])
        }
    
    return result


def build_pipeline(result, intent, chosen_chain=None):
    """
    Строит pipeline: из цепочки или по умолчанию.
    """
    # Если есть выбранная цепочка — используем её
    if chosen_chain:
        pipeline = [a for a in chosen_chain["pipeline"] 
                     if a in result and result[a]["role"] != "спит"]
        lead = chosen_chain.get("lead", DEFAULT_LEADS.get(intent["type"], "business-assistant"))
        return {
            "lead": lead,
            "pipeline": pipeline + ["critic", "synthesizer"],
            "source": "chain_db",
            "chain_id": chosen_chain["id"],
            "chain_rating": chosen_chain.get("rating", 0)
        }
    
    # Иначе — по типу задачи
    task_type = intent["type"]
    base_pipeline = DEFAULT_PIPELINES.get(task_type, DEFAULT_PIPELINES["mixed"])
    lead = DEFAULT_LEADS.get(task_type, "business-assistant")
    
    # Фильтруем по весам
    ordered_pipeline = [a for a in base_pipeline 
                        if a in result and result[a]["role"] not in ["спит"] or a in ["critic", "synthesizer"]]
    
    return {
        "lead": lead,
        "pipeline": ordered_pipeline,
        "source": "default",
        "chain_id": None,
        "chain_rating": None
    }


def format_output(message, intent, weights, pipeline, chain_info):
    """
    Форматирует результат в читаемый вид.
    """
    lines = []
    
    # Шапка
    lines.append(f"🔄 **Голосование Приоритета** — анализ запроса...")
    lines.append("")
    
    # Intent
    type_emoji = {"research": "🔍", "website": "🌐", "design": "🎨", "copy": "✍️", "code": "💻", "mixed": "📋"}
    lines.append(f"📌 **Тип задачи:** {type_emoji.get(intent['type'], '📋')} {intent['type'].upper()}")
    if intent['domain'] != 'any':
        lines.append(f"📂 **Домен:** {intent['domain']}")
    if intent['goal'] != 'any':
        lines.append(f"🎯 **Цель:** {intent['goal']}")
    lines.append("")
    
    # Chain info
    if chain_info and chain_info.get("chain_id"):
        lines.append(f"📚 **Цепочка:** `{chain_info['chain_id']}` (рейтинг {chain_info.get('chain_rating', '?'):.1f}⭐)")
        lines.append("")
    
    # Weight table
    lines.append("📊 **Рейтинг агентов:**")
    lines.append("")
    
    # Sort by weight
    sorted_agents = sorted(weights.items(), key=lambda x: -x[1]["weight"])
    
    # Header
    lines.append(f"`{'Агент':30s}  {'Вес':>5s}  {'Роль':>14s}`")
    lines.append(f"`{'─'*30}  {'─'*5}  {'─'*14}`")
    
    for agent_id, info in sorted_agents:
        weight_str = f"{info['weight']:.1f}"
        if info['bonus'] > 1.0:
            weight_str += f"×{info['bonus']:.1f}"
        
        lines.append(f"`{info['emoji']} {info['name']:28s}  {weight_str:>5s}  {info['role']:>14s}`")
    
    lines.append("")
    
    # Pipeline
    if pipeline:
        pipeline_str = " → ".join([weights.get(a, {}).get('emoji', '') + ' ' + a[:12] for a in pipeline["pipeline"]])
        lines.append(f"📋 **Pipeline:** {pipeline_str}")
        lines.append(f"🏆 **Lead:** {weights.get(pipeline['lead'], {}).get('emoji', '')} {pipeline['lead']}")
        lines.append("")
        lines.append(f"_Источник: {pipeline.get('source', 'default')}_")
    
    return "\n".join(lines)


def update_chain_rating(chain_id, score, chains, meta):
    """
    EMA-обновление рейтинга цепочки.
    new = old + α × (score - old)
    α = 0.1
    """
    alpha = meta.get("alpha", 0.1)
    
    for chain in chains:
        if chain["id"] == chain_id:
            old_rating = chain.get("rating", 3.0)
            new_rating = old_rating + alpha * (score - old_rating)
            new_rating = round(new_rating, 2)
            
            chain["rating"] = new_rating
            chain["uses"] = chain.get("uses", 0) + 1
            chain["updated"] = datetime.now().strftime("%Y-%m-%d")
            scores = chain.get("scores", [])
            scores.append(score)
            chain["scores"] = scores
            
            return new_rating, old_rating
    return None, None


def main():
    """Точка входа."""
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
    else:
        message = sys.stdin.read().strip()
    
    if not message:
        print(json.dumps({"error": "Нет сообщения"}, ensure_ascii=False))
        sys.exit(1)
    
    # Получаем topic_id если передан
    topic_id = None
    for i, arg in enumerate(sys.argv):
        if arg == "--topic" and i + 1 < len(sys.argv):
            topic_id = sys.argv[i + 1]
    
    # Загружаем topic context если есть
    topic_context = None
    if topic_id:
        ctx_path = os.path.join(TOPICS_DIR, str(topic_id), "context.yaml")
        if os.path.exists(ctx_path):
            with open(ctx_path) as f:
                topic_context = f.read()
    
    # Шаг 1: Intent Detection
    intent = detect_intent(message)
    
    # Шаг 2: Vector Weighting
    weights = compute_weights(message, topic_context)
    
    # Шаг 3: Chain Selection
    chains, meta = load_chains()
    chosen_chain, task_type = select_chain(intent, chains, meta)
    
    # Шаг 4: Pipeline Building
    pipeline = build_pipeline(weights, intent, chosen_chain)
    
    # Сборка результата
    result = {
        "message": message,
        "intent": intent,
        "weights": {k: {kk: vv for kk, vv in v.items() if kk != 'keywords'} for k, v in weights.items()},
        "pipeline": pipeline,
        "chain": {
            "id": chosen_chain["id"] if chosen_chain else None,
            "name": chosen_chain.get("notes", "") if chosen_chain else None,
            "rating": chosen_chain.get("rating", 0) if chosen_chain else 0,
            "uses": chosen_chain.get("uses", 0) if chosen_chain else 0
        } if chosen_chain else None
    }
    
    # Если запрошен JSON (флаг --json)
    if "--json" in sys.argv:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    
    # Форматированный вывод
    chain_info = result.get("chain")
    print(format_output(message, intent, weights, pipeline, chain_info))
    
    # JSON-часть для машинной обработки
    print("\n---\n")
    print(json.dumps({
        "intent": intent,
        "chain": result["chain"],
        "pipeline_summary": {
            "lead": pipeline["lead"],
            "steps": len(pipeline["pipeline"]),
            "active_agents": len([a for a in weights.values() if a["role"] in ["активный", "сквозной"]])
        }
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
