#!/opt/hermes/.venv/bin/python3
"""
playbook-engine.py — Organizational Playbook System.

Подсистема накопления организационного опыта.

Режимы:
  add_case    — добавить завершённый кейс
  analyze    — запустить анализ и генерацию правил
  get_rules  — показать правила по категории
  status     — статус Playbook
  add_candidate — Scout добавляет Candidate Pattern
  promote_candidate — подтвердить/отклонить кандидата
"""

import argparse
import json
import os
from datetime import datetime

PLAYBOOK_DIR = "/opt/data/playbook/"
RULES_FILE = os.path.join(PLAYBOOK_DIR, "rules.json")
CASES_FILE = os.path.join(PLAYBOOK_DIR, "cases.json")
CANDIDATES_FILE = os.path.join(PLAYBOOK_DIR, "candidates.json")

CATEGORIES = ["business", "websites", "design", "copywriting", "programming", "ai"]


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except:
        return {}


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_rules():
    data = load_json(RULES_FILE)
    if isinstance(data, dict):
        return data
    return {"rules": [], "cases": [], "candidates": [], "counter": 0}


def save_rules(data):
    with open(RULES_FILE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── ADD CASE ──────────────────────────────────────────────
def add_case(case_data):
    data = load_rules()
    data["counter"] += 1
    now = datetime.now().isoformat()
    
    case = {
        "id": f"CASE-{data['counter']:04d}",
        "timestamp": now,
        "project_type": case_data.get("project_type", "unknown"),
        "goal": case_data.get("goal", "unknown"),
        "agents_used": case_data.get("agents_used", []),
        "chain": case_data.get("chain", ""),
        "critic_score": case_data.get("critic_score", 0),
        "user_score": case_data.get("user_score", 0),
        "execution_time": case_data.get("execution_time", 0),
        "result_status": case_data.get("result_status", "unknown"),
        "notes": case_data.get("notes", ""),
    }
    
    if not isinstance(data.get("cases"), list):
        data["cases"] = []
    data["cases"].append(case)
    save_rules(data)
    print(f"✅ Кейс {case['id']} сохранён")
    return case


# ── ANALYZE ───────────────────────────────────────────────
def analyze():
    data = load_rules()
    cases = data.get("cases", [])
    rules = data.get("rules", [])
    
    if len(cases) < 3:
        print(f"⚠️ Недостаточно кейсов для анализа ({len(cases)}). Нужно минимум 3.")
        return
    
    successful = [c for c in cases if c.get("user_score", 0) >= 4]
    failed = [c for c in cases if c.get("user_score", 0) <= 2]
    
    print(f"📊 Анализ Playbook:")
    print(f"   Всего кейсов: {len(cases)}")
    print(f"   Успешных (≥4): {len(successful)}")
    print(f"   Провальных (≤2): {len(failed)}")
    print(f"   Правил в Playbook: {len(rules)}")
    
    # Success patterns
    if len(successful) >= 3:
        # Most common agents in successful projects
        agent_scores = {}
        for c in successful:
            for a in c.get("agents_used", []):
                if a not in agent_scores:
                    agent_scores[a] = {"count": 0, "total_score": 0}
                agent_scores[a]["count"] += 1
                agent_scores[a]["total_score"] += c.get("user_score", 0)
        
        print(f"\n   🏆 Успешные паттерны:")
        for agent, scores in sorted(agent_scores.items(), key=lambda x: x[1]["count"], reverse=True):
            if scores["count"] >= 2:
                avg = scores["total_score"] / scores["count"]
                print(f"      {agent}: {scores['count']} проектов, ср. оценка {avg:.1f}")
    
    # Create/update rules based on patterns
    new_rules_count = 0
    if len(successful) >= 5:
        # Check for chain patterns
        chain_scores = {}
        for c in successful:
            chain = c.get("chain", "")
            if chain:
                if chain not in chain_scores:
                    chain_scores[chain] = {"count": 0, "total": 0}
                chain_scores[chain]["count"] += 1
                chain_scores[chain]["total"] += c.get("user_score", 0)
        
        for chain, scores in chain_scores.items():
            if scores["count"] >= 3:
                avg = scores["total"] / scores["count"]
                evidence = scores["count"]
                
                # Check if rule already exists
                existing = [r for r in rules if r.get("description", "").startswith(f"Chain {chain}")]
                if not existing:
                    confidence = min(100, evidence * avg * 5)
                    rule = {
                        "rule_id": len(rules) + 1,
                        "category": "general",
                        "type": "success",
                        "confidence": round(confidence, 1),
                        "created": datetime.now().strftime("%Y-%m"),
                        "last_verified": datetime.now().isoformat()[:7],
                        "description": f"Chain {chain} shows {avg:.1f}/5 avg ({evidence} projects)",
                        "evidence_count": evidence,
                    }
                    rules.append(rule)
                    new_rules_count += 1
    
    data["rules"] = rules
    save_rules(data)
    
    if new_rules_count:
        print(f"\n   ✅ Создано новых правил: {new_rules_count}")
    
    print("\n   ✅ Анализ завершён")


# ── GET RULES ──────────────────────────────────────────────
def get_rules(category=None):
    data = load_rules()
    rules = data.get("rules", [])
    if category:
        rules = [r for r in rules if r.get("category") == category]
    
    if not rules:
        print(f"📋 Правила не найдены")
        return
    
    print(f"📋 Правила Playbook ({len(rules)}):")
    print()
    for r in sorted(rules, key=lambda x: x.get("confidence", 0), reverse=True):
        icon = "✅" if r.get("type") == "success" else "⚠️"
        conf = r.get("confidence", 0)
        stars = "🔥" * min(5, max(1, round(conf / 20)))
        print(f"  {icon} #{r['rule_id']} [{r.get('category','?')}] {stars} {conf}%")
        print(f"     {r.get('description', '')[:80]}")
        print(f"     Доказательств: {r.get('evidence_count', 0)}")
        print()


# ── ADD CANDIDATE (Scout) ─────────────────────────────────
def add_candidate(description, category, source="scout"):
    data = load_rules()
    if not isinstance(data.get("candidates"), list):
        data["candidates"] = []
    
    candidate = {
        "id": f"CAND-{len(data['candidates']) + 1:04d}",
        "description": description,
        "category": category,
        "source": source,
        "status": "candidate",
        "created": datetime.now().isoformat(),
        "tests": 0,
        "avg_score": 0,
    }
    data["candidates"].append(candidate)
    save_rules(data)
    print(f"✅ Candidate Pattern добавлен: {candidate['id']}")
    print(f"   {description[:60]}")
    return candidate


# ── PROMOTE CANDIDATE ─────────────────────────────────────
def promote_candidate(cand_id, action):
    data = load_rules()
    candidates = data.get("candidates", [])
    
    for c in candidates:
        if c["id"] == cand_id:
            if action == "promote":
                rule = {
                    "rule_id": len(data.get("rules", [])) + 1,
                    "category": c["category"],
                    "type": "success",
                    "confidence": 60,
                    "created": datetime.now().strftime("%Y-%m"),
                    "last_verified": datetime.now().isoformat()[:7],
                    "description": c["description"],
                    "evidence_count": c.get("tests", 0),
                    "source": "candidate_pattern",
                }
                if not isinstance(data.get("rules"), list):
                    data["rules"] = []
                data["rules"].append(rule)
                c["status"] = "promoted"
                print(f"✅ Candidate {cand_id} повышен до правила #{rule['rule_id']}")
            elif action == "reject":
                c["status"] = "rejected"
                print(f"❌ Candidate {cand_id} отклонён")
            
            save_rules(data)
            return
    
    print(f"❌ Candidate {cand_id} не найден")


# ── STATUS ────────────────────────────────────────────────
def status():
    data = load_rules()
    cases = data.get("cases", [])
    rules = data.get("rules", [])
    candidates = data.get("candidates", [])
    decisions = data.get("decisions", [])
    prompts = data.get("prompts", [])
    experiments = data.get("experiments", [])
    goals = data.get("goals", {})
    
    successful = len([c for c in cases if c.get("user_score", 0) >= 4])
    failed = len([c for c in cases if c.get("user_score", 0) <= 2])
    
    print(f"📊 Статус Organizational Playbook:")
    print(f"   Кейсов: {len(cases)} (успешных {successful}, провальных {failed})")
    print(f"   Правил: {len(rules)}")
    print(f"   Кандидатов: {len(candidates)}")
    print(f"   Решений (Decision Registry): {len(decisions)}")
    print(f"   Промптов (Prompt Registry): {len(prompts)}")
    print(f"   Экспериментов: {len(experiments)}")
    if goals:
        print(f"   KPI: user_rating={goals.get('avg_user_rating','?')} speed={goals.get('avg_speed','?')}")


# ── DECISION REGISTRY ─────────────────────────────────────
def add_decision(decision, alternatives, reasoning, result, domain):
    data = load_rules()
    if not isinstance(data.get("decisions"), list):
        data["decisions"] = []
    
    entry = {
        "id": f"DEC-{len(data['decisions']) + 1:04d}",
        "decision": decision,
        "alternatives": alternatives,
        "reasoning": reasoning,
        "result": result,
        "domain": domain,
        "created": datetime.now().isoformat(),
    }
    data["decisions"].append(entry)
    save_rules(data)
    print(f"✅ Решение {entry['id']} сохранено: {decision}")
    print(f"   Альтернативы: {', '.join(alternatives)}")
    print(f"   Обоснование: {'; '.join(reasoning)}")


def get_decisions(domain=None, limit=10):
    data = load_rules()
    decisions = data.get("decisions", [])
    if domain:
        decisions = [d for d in decisions if d.get("domain") == domain]
    
    for d in decisions[-limit:]:
        icon = "✅" if d.get("result") == "success" else "❌"
        print(f"  {icon} {d['id']}: {d['decision']}")
        print(f"     Альтернативы: {', '.join(d.get('alternatives', []))}")
        print(f"     Обоснование: {'; '.join(d.get('reasoning', []))}")
        print(f"     Результат: {d.get('result')} | Домен: {d.get('domain')}")
        print()


# ── PROMPT REGISTRY ───────────────────────────────────────
def add_prompt(agent, prompt_text, task_type, rating=0):
    data = load_rules()
    if not isinstance(data.get("prompts"), list):
        data["prompts"] = []
    
    entry = {
        "id": f"PRM-{len(data['prompts']) + 1:04d}",
        "agent": agent,
        "prompt": prompt_text[:200],
        "task_type": task_type,
        "rating": rating,
        "uses": 0,
        "created": datetime.now().isoformat(),
    }
    data["prompts"].append(entry)
    save_rules(data)
    print(f"✅ Промпт {entry['id']} сохранён для {agent}")


def rate_prompt(prompt_id, rating):
    data = load_rules()
    for p in data.get("prompts", []):
        if p["id"] == prompt_id:
            # Update moving average
            old = p.get("rating", 0)
            uses = p.get("uses", 0)
            p["rating"] = round((old * uses + rating) / (uses + 1), 1)
            p["uses"] = uses + 1
            save_rules(data)
            print(f"✅ Промпт {prompt_id} оценён: {rating} (средняя: {p['rating']})")
            return
    print(f"❌ Промпт {prompt_id} не найден")


def get_prompts(agent=None, top=True):
    data = load_rules()
    prompts = data.get("prompts", [])
    if agent:
        prompts = [p for p in prompts if p.get("agent") == agent]
    
    if top:
        prompts = sorted(prompts, key=lambda p: p.get("rating", 0), reverse=True)
    
    for p in prompts[:10]:
        stars = "⭐" * min(5, max(1, round(p.get("rating", 0))))
        print(f"  {stars} {p['id']} | {p['agent']} | рейтинг {p['rating']} | {p['uses']} использований")
        print(f"     {p['prompt'][:80]}")
        print()


# ── EXPERIMENT ENGINE ─────────────────────────────────────
def add_experiment(name, description, variant_a, variant_b, category):
    data = load_rules()
    if not isinstance(data.get("experiments"), list):
        data["experiments"] = []
    
    exp = {
        "id": f"EXP-{len(data['experiments']) + 1:04d}",
        "name": name,
        "description": description,
        "variant_a": variant_a,
        "variant_b": variant_b,
        "category": category,
        "status": "running",
        "results_a": [],
        "results_b": [],
        "created": datetime.now().isoformat(),
    }
    data["experiments"].append(exp)
    save_rules(data)
    print(f"🔬 Эксперимент {exp['id']} запущен: {name}")
    print(f"   A: {variant_a}")
    print(f"   B: {variant_b}")


def record_result(exp_id, variant, score):
    data = load_rules()
    for e in data.get("experiments", []):
        if e["id"] == exp_id:
            key = f"results_{variant}"
            e[key].append(score)
            save_rules(data)
            print(f"✅ Результат {variant}={score} записан в {exp_id}")
            
            # Check if we have enough data
            if len(e["results_a"]) >= 3 and len(e["results_b"]) >= 3:
                avg_a = sum(e["results_a"]) / len(e["results_a"])
                avg_b = sum(e["results_b"]) / len(e["results_b"])
                diff = avg_a - avg_b
                winner = "A" if diff > 0 else "B"
                e["status"] = "completed"
                e["winner"] = winner
                e["avg_a"] = round(avg_a, 1)
                e["avg_b"] = round(avg_b, 1)
                save_rules(data)
                print(f"🏆 Эксперимент {exp_id} завершён! Победитель: {winner}")
                print(f"   A: {avg_a:.1f} vs B: {avg_b:.1f}")
            return
    print(f"❌ Эксперимент {exp_id} не найден")


def get_experiments(status=None):
    data = load_rules()
    experiments = data.get("experiments", [])
    if status:
        experiments = [e for e in experiments if e.get("status") == status]
    
    for e in experiments:
        icon = "🔬" if e.get("status") == "running" else "🏆"
        print(f"  {icon} {e['id']}: {e['name']} [{e['status']}]")
        print(f"     A: {e.get('variant_a','?')} vs B: {e.get('variant_b','?')}")
        if e.get("status") == "completed":
            print(f"     Победитель: {e.get('winner','?')} (A={e.get('avg_a','?')} B={e.get('avg_b','?')})")
        print()


# ── ORGANIZATIONAL GOALS ──────────────────────────────────
def update_goals():
    data = load_rules()
    cases = data.get("cases", [])
    
    if not cases:
        print("📊 Нет кейсов для расчёта KPI")
        return
    
    user_scores = [c.get("user_score", 0) for c in cases if c.get("user_score", 0) > 0]
    critic_scores = [c.get("critic_score", 0) for c in cases if c.get("critic_score", 0) > 0]
    times = [c.get("execution_time", 0) for c in cases if c.get("execution_time", 0) > 0]
    
    goals = {
        "total_projects": len(cases),
        "avg_user_rating": round(sum(user_scores) / len(user_scores), 2) if user_scores else 0,
        "avg_critic_score": round(sum(critic_scores) / len(critic_scores), 1) if critic_scores else 0,
        "avg_speed_min": round(sum(times) / len(times) / 60, 1) if times else 0,
        "success_rate": round(len([c for c in cases if c.get("user_score", 0) >= 4]) / len(cases) * 100, 1),
        "rules_count": len(data.get("rules", [])),
        "decisions_count": len(data.get("decisions", [])),
        "updated": datetime.now().isoformat(),
    }
    
    data["goals"] = goals
    save_rules(data)
    
    print(f"📊 KPI системы обновлены:")
    print(f"   Средняя оценка пользователя: {goals['avg_user_rating']}/5")
    print(f"   Средняя оценка Critic: {goals['avg_critic_score']}/50")
    print(f"   Средняя скорость: {goals['avg_speed_min']} мин")
    print(f"   Процент успеха: {goals['success_rate']}%")
    print(f"   Правил в Playbook: {goals['rules_count']}")
    print(f"   Решений в Registry: {goals['decisions_count']}")


def get_goals():
    data = load_rules()
    goals = data.get("goals", {})
    if not goals:
        print("📊 KPI ещё не рассчитаны (запусти update_goals)")
        return
    
    print(f"📊 Organizational Goals:")
    print(f"   🎯 Средняя оценка пользователя: {goals.get('avg_user_rating','?')}/5")
    print(f"   🎯 Средняя оценка Critic: {goals.get('avg_critic_score','?')}/50")
    print(f"   ⏱ Средняя скорость: {goals.get('avg_speed_min','?')} мин")
    print(f"   📈 Процент успеха: {goals.get('success_rate','?')}%")
    print(f"   📋 Правил: {goals.get('rules_count','?')}")
    print(f"   🧠 Решений: {goals.get('decisions_count','?')}")
    print(f"   🏆 Всего проектов: {goals.get('total_projects','?')}")


def main():
    parser = argparse.ArgumentParser(description="Playbook Engine")
    subparsers = parser.add_subparsers(dest="action", required=True)
    
    # add_case
    p_case = subparsers.add_parser("add_case")
    p_case.add_argument("--type", dest="project_type", default="unknown")
    p_case.add_argument("--goal", default="unknown")
    p_case.add_argument("--agents", nargs="*", dest="agents_used", default=[])
    p_case.add_argument("--chain", default="")
    p_case.add_argument("--critic", type=int, dest="critic_score", default=0)
    p_case.add_argument("--user", type=int, dest="user_score", default=0)
    p_case.add_argument("--time", type=int, dest="execution_time", default=0)
    p_case.add_argument("--status", dest="result_status", default="unknown")
    p_case.add_argument("--notes", default="")
    
    # analyze
    subparsers.add_parser("analyze")
    
    # get_rules
    p_rules = subparsers.add_parser("get_rules")
    p_rules.add_argument("--category", choices=CATEGORIES + [None])
    
    # add_candidate
    p_cand = subparsers.add_parser("add_candidate")
    p_cand.add_argument("--description", required=True)
    p_cand.add_argument("--category", choices=CATEGORIES, default="general")
    
    # promote_candidate
    p_prom = subparsers.add_parser("promote_candidate")
    p_prom.add_argument("id")
    p_prom.add_argument("action", choices=["promote", "reject"])
    
    # status
    subparsers.add_parser("status")
    
    # decision
    p_dec = subparsers.add_parser("add_decision")
    p_dec.add_argument("--decision", required=True)
    p_dec.add_argument("--alternatives", nargs="*", default=[])
    p_dec.add_argument("--reasoning", nargs="*", default=[])
    p_dec.add_argument("--result", default="success")
    p_dec.add_argument("--domain", default="general")
    
    p_gd = subparsers.add_parser("get_decisions")
    p_gd.add_argument("--domain", default=None)
    
    # prompt
    p_pr = subparsers.add_parser("add_prompt")
    p_pr.add_argument("--agent", required=True)
    p_pr.add_argument("--prompt", required=True)
    p_pr.add_argument("--task", dest="task_type", default="general")
    p_pr.add_argument("--rating", type=int, default=0)
    
    p_rp = subparsers.add_parser("rate_prompt")
    p_rp.add_argument("id")
    p_rp.add_argument("--rating", type=int, required=True)
    
    p_gp = subparsers.add_parser("get_prompts")
    p_gp.add_argument("--agent", default=None)
    p_gp.add_argument("--worst", action="store_true", dest="worst")
    
    # experiment
    p_ex = subparsers.add_parser("add_experiment")
    p_ex.add_argument("--name", required=True)
    p_ex.add_argument("--desc", dest="description", default="")
    p_ex.add_argument("--variant-a", dest="variant_a", required=True)
    p_ex.add_argument("--variant-b", dest="variant_b", required=True)
    p_ex.add_argument("--category", default="general")
    
    p_rr = subparsers.add_parser("record_result")
    p_rr.add_argument("id")
    p_rr.add_argument("--variant", choices=["a", "b"], required=True)
    p_rr.add_argument("--score", type=int, required=True)
    
    p_ge = subparsers.add_parser("get_experiments")
    p_ge.add_argument("--status", choices=["running", "completed"])
    
    # goals
    subparsers.add_parser("update_goals")
    subparsers.add_parser("get_goals")
    
    args = parser.parse_args()
    
    if args.action == "add_case":
        add_case({
            "project_type": args.project_type,
            "goal": args.goal,
            "agents_used": args.agents_used,
            "chain": args.chain,
            "critic_score": args.critic_score,
            "user_score": args.user_score,
            "execution_time": args.execution_time,
            "result_status": args.result_status,
            "notes": args.notes,
        })
    elif args.action == "analyze":
        analyze()
    elif args.action == "get_rules":
        get_rules(args.category)
    elif args.action == "add_candidate":
        add_candidate(args.description, args.category)
    elif args.action == "promote_candidate":
        promote_candidate(args.id, args.action)
    elif args.action == "status":
        status()
    elif args.action == "add_decision":
        add_decision(args.decision, args.alternatives, args.reasoning, args.result, args.domain)
    elif args.action == "get_decisions":
        get_decisions(args.domain)
    elif args.action == "add_prompt":
        add_prompt(args.agent, args.prompt, args.task_type, args.rating)
    elif args.action == "rate_prompt":
        rate_prompt(args.id, args.rating)
    elif args.action == "get_prompts":
        get_prompts(args.agent, top=not args.worst)
    elif args.action == "add_experiment":
        add_experiment(args.name, args.description, args.variant_a, args.variant_b, args.category)
    elif args.action == "record_result":
        record_result(args.id, args.variant, args.score)
    elif args.action == "get_experiments":
        get_experiments(args.status)
    elif args.action == "update_goals":
        update_goals()
    elif args.action == "get_goals":
        get_goals()


if __name__ == "__main__":
    main()
