#!/opt/hermes/.venv/bin/python3
"""
pipeline-report.py — Генератор прозрачных отчётов для мультиагентного конвейера.

Режимы (action):
  vote       — отчёт о голосовании (priority-vote результаты)
  status     — текущий статус pipeline
  progress   — промежуточный отчёт после завершения агента
  summary    — финальный отчёт после завершения pipeline

Формат вывода: чистый текст для Telegram (без pipe-таблиц).

Использование:
  pipeline-report.py vote --data '<json>'
  pipeline-report.py status --data '<json>'
  pipeline-report.py progress --data '<json>'
  pipeline-report.py summary --data '<json>'
"""

import argparse
import json
import os
from datetime import datetime

CHAINS_FILE = "/opt/data/chains.json"
RATINGS_FILE = "/opt/data/state/agent_ratings.json"

AGENT_EMOJI = {
    "meta-agent": "🤖", "business-assistant": "🤵", "growth-agent": "📈",
    "architect-agent": "🏗", "scout": "🔍", "rlm-analyst": "🔬",
    "designer": "🎨", "copywriter": "✍️", "chief-programmer": "👨‍💻",
    "synthesizer": "🧩", "critic": "🎯", "keeper": "📜", "master-keys": "🔑",
}

AGENT_NAMES = {
    "meta-agent": "Meta-Agent", "business-assistant": "Бизнес Ассистент",
    "growth-agent": "Growth Agent", "architect-agent": "Architect Agent",
    "scout": "Scout", "rlm-analyst": "RLM Analyst", "designer": "Designer",
    "copywriter": "Copywriter", "chief-programmer": "Chief Programmer",
    "synthesizer": "Synthesizer", "critic": "Critic", "keeper": "Keeper",
    "master-keys": "Master Keys",
}

INTENT_EMOJI = {"website": "🌐", "research": "🔬", "design": "🎨",
    "copy": "✍️", "code": "👨‍💻", "mixed": "📦", "strategy": "🧠",
    "sales": "💰", "seo_lead_gen": "📈"}


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def fmt_time(seconds):
    if seconds >= 3600:
        return f"{int(seconds//3600)}ч {int((seconds%3600)//60)}м {int(seconds%60)}с"
    elif seconds >= 60:
        return f"{int(seconds//60)}м {int(seconds%60)}с"
    else:
        return f"{int(seconds)}с"


def agent_label(agent_id):
    emoji = AGENT_EMOJI.get(agent_id, "❓")
    name = AGENT_NAMES.get(agent_id, agent_id)
    return f"{emoji} {name}"


def report_vote(result):
    lines = ["⚖️ **Голосование Приоритета**", ""]
    intent = result.get("intent", {})
    if intent:
        itype = intent.get("type", "unknown")
        lines.append(f"📌 **Запрос:** «{result.get('query', '—')}»")
        lines.append(f"   Тип: {INTENT_EMOJI.get(itype, '📋')} {itype.upper()} | Домен: {intent.get('domain','any')} | Цель: {intent.get('goal','any')}")
        lines.append("")
    chains = result.get("chains", [])
    selected = result.get("selected_chain", "")
    if chains:
        lines.append("**📋 Подходящие цепочки:**")
        for c in chains:
            agents_str = " → ".join(agent_label(a) for a in c.get("agents", []))
            r = c.get("rating", 0)
            mark = "◀ **ВЫБРАНА**" if c.get("id") == selected else ""
            lines.append(f"  • {agents_str}")
            lines.append(f"    Рейтинг: {r:.1f} {'⭐'*min(5,max(1,round(r)))} {mark}")
        lines.append("")
    weights = result.get("weights", {})
    if weights:
        lines.append("**📊 Веса агентов:**")
        lines.append("```")
        lines.append(f"{'Агент':<28} {'Вес':>6} {'Статус':<12}")
        lines.append("-" * 48)
        for aid, w in sorted(weights.items(), key=lambda x: x[1], reverse=True):
            label = agent_label(aid)
            status = "✅ активный" if w >= 70 else ("⚡ ожидает" if w >= 40 else "💤 спит")
            lines.append(f"{label:<28} {w:>6.1f} {status:<12}")
        lines.append("```")
        lines.append("")
    pipeline = result.get("pipeline", [])
    if pipeline:
        lines.append("**🏗️ Pipeline:**")
        lines.append(f"```\n{' → '.join(agent_label(a) for a in pipeline)}\n```")
        lead = result.get("lead", "")
        if lead:
            lines.append(f"🏆 **Lead:** {agent_label(lead)}")
        lines.append("")
    lines.append(f"⏱ Время голосования: {fmt_time(result.get('timing', 0))}")
    return "\n".join(lines)


def report_status(data):
    lines = ["📊 **Статус Pipeline**", ""]
    steps = data.get("steps", [])
    total = len(steps)
    completed = sum(1 for s in steps if s.get("status") == "completed")
    bar_len = 20
    filled = int(bar_len * completed / max(total, 1))
    bar = "█" * filled + "░" * (bar_len - filled)
    lines.append(f"[{bar}] {completed}/{total} завершено")
    lines.append("")
    for i, s in enumerate(steps, 1):
        agent_id = s.get("agent", "?")
        status = s.get("status", "pending")
        desc = s.get("description", "")
        t = s.get("timing", 0)
        label = agent_label(agent_id)
        if status == "completed":
            icon, tail = "✅", f"({fmt_time(t)})" if t else "(готово)"
        elif status == "running":
            icon, tail = "⏳", f"({fmt_time(t)} в работе...)"
        elif status == "error":
            icon, tail = "❌", f"— {s.get('error','ошибка')}"
        else:
            icon, tail = "⏹", "(ожидает)"
        lines.append(f"  {icon} **{i}/{total}** {label}")
        if desc:
            lines.append(f"     {desc}")
        lines.append(f"     {tail}")
        lines.append("")
    elapsed = data.get("elapsed", 0)
    if elapsed:
        lines.append(f"⏱ Прошло: {fmt_time(elapsed)}")
    return "\n".join(lines)


def report_progress(data):
    lines = []
    agent_id = data.get("agent", "?")
    status = data.get("status", "completed")
    if status == "completed":
        lines.append(f"✅ **{agent_label(agent_id)} — завершён**")
    elif status == "error":
        lines.append(f"❌ **{agent_label(agent_id)} — ошибка**")
    else:
        lines.append(f"⏳ **{agent_label(agent_id)} — {status}**")
    if data.get("description"):
        lines.append(f"📋 {data['description']}")
    if data.get("timing"):
        lines.append(f"⏱ {fmt_time(data['timing'])}")
    if data.get("result"):
        lines.append(f"📦 {data['result']}")
    cs = data.get("critic_score")
    if cs is not None:
        lines.append(f"🎯 Оценка Critic: {cs}/10 {'⭐'*min(5,max(1,round(cs/2)))}")
        _save_critic(agent_id, cs)
    if data.get("handed_to"):
        lines.append(f"➡️ Передано: {agent_label(data['handed_to'])}")
    return "\n".join(lines)


def _save_critic(agent_id, score):
    ratings = load_json(RATINGS_FILE)
    if agent_id not in ratings:
        ratings[agent_id] = {"scores": [], "quality_composite": 5.0}
    ratings[agent_id]["scores"].append({"score": score, "timestamp": datetime.now().isoformat()})
    old = ratings[agent_id].get("quality_composite", 5.0)
    ratings[agent_id]["quality_composite"] = round(old + 0.2 * ((score/2) - old), 2)
    os.makedirs(os.path.dirname(RATINGS_FILE), exist_ok=True)
    with open(RATINGS_FILE, "w") as f:
        json.dump(ratings, f, indent=2, ensure_ascii=False)


def report_summary(data):
    lines = ["🏁 **Pipeline завершён!**", ""]
    pipeline = data.get("pipeline", [])
    if pipeline:
        lines.append(f"**Pipeline:** {' → '.join(agent_label(a) for a in pipeline)}")
        lines.append("")
    lead = data.get("lead", "")
    if lead:
        lines.append(f"🏆 **Lead:** {agent_label(lead)}")
        lines.append("")
    total = data.get("total_time", 0)
    if total:
        lines.append(f"⏱ **Общее время:** {fmt_time(total)}")
        lines.append("")
    steps = data.get("steps", [])
    if steps:
        lines.append("**📋 Этапы:**")
        lines.append("```")
        lines.append(f"{'#':<3} {'Агент':<22} {'Время':<8} {'Оценка':<8}")
        lines.append("-" * 42)
        for i, s in enumerate(steps, 1):
            a = AGENT_NAMES.get(s.get("agent",""), s.get("agent","?"))
            t = fmt_time(s.get("timing", 0))
            cs = s.get("critic_score", "-")
            lines.append(f"{i:<3} {a:<22} {t:<8} {str(cs)+'/10' if cs!='-' else '-':<8}")
        lines.append("```")
        lines.append("")
    result = data.get("result", "")
    if result:
        lines.append(f"📦 **Результат:** {result}")
        lines.append("")
    for d in data.get("deliverables", []):
        lines.append(f"  • {d}")
    lines.append("")
    lines.append("💬 **Оцени результат от 1 до 5**")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["vote","status","progress","summary"])
    p.add_argument("--data","-d", default="{}")
    p.add_argument("--file","-f")
    args = p.parse_args()
    data = json.load(open(args.file)) if args.file else json.loads(args.data)
    fns = {"vote": report_vote, "status": report_status, "progress": report_progress, "summary": report_summary}
    print(fns[args.action](data))

if __name__ == "__main__":
    main()
